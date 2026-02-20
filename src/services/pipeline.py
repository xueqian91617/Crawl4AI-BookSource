"""
Pipeline: crawl URL with Crawl4AI → run six extractors → build BookSource and ValidationLog.
By default output is purely from crawl; optional augment from github/bookSource.json (for training/compare only).
"""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from crawl4ai import AsyncWebCrawler, BrowserConfig

from src.models.book_source import BookSource
from src.models.validation_log import MODULE_NAMES, ValidationLog
from src.services.book_source_corpus import domain_from_url, find_reference_by_domain
from src.services.crawl_config import get_browser_config
from src.services.extractors import basic_info, content, detail, discovery, search, toc
from src.lib import llm_config
from src.lib.paths import search_url_override_filename
from src.services.legado_serializer import book_source_from_extracts
from src.services.pre_analysis import run_pre_analysis as do_pre_analysis
from src.services.simulated_search import run_simulated_search
from src.lib.default_test_novels import get_random_test_novel

logger = logging.getLogger(__name__)


async def run_pipeline(
    url: str,
    *,
    output_dir_override: str | Path | None = None,
    output_dir: Path | None = None,
    search_url_override: str | None = None,
    headless: bool = False,
    augment_from_corpus: bool = False,
    run_pre_analysis: bool = False,
    test_novel: str | None = None,
    use_llm: bool = False,
) -> tuple[BookSource, ValidationLog, dict[str, Any] | None]:
    """
    Crawl url, optionally run pre-analysis (clarify.md), then extract six modules, build BookSource and ValidationLog.
    Returns (book_source, vlog, pre_analysis_result). pre_analysis_result is None unless run_pre_analysis=True.
    """
    url = url.strip()
    if not url.startswith("http"):
        url = "https://" + url
    domain = domain_from_url(url)
    vlog = ValidationLog(run_id=domain)

    try:
        browser_cfg = get_browser_config(headless=headless)
    except Exception as e:
        logger.warning("browser_config_error error=%s", e)
        browser_cfg = BrowserConfig(headless=headless)

    crawler_result: Any = None
    try:
        async with AsyncWebCrawler(config=browser_cfg) as crawler:
            crawler_result = await crawler.arun(url)
        logger.info("url_fetched url=%s", url)
    except Exception as e:
        logger.exception("crawl_error url=%s", url)
        vlog.errors.append(f"Crawl failed: {e}")
        vlog.set_module_result("basic_info", False, str(e))
        for name in MODULE_NAMES:
            if name != "basic_info":
                vlog.set_module_result(name, False, "no crawl result")
        empty = book_source_from_extracts(
            url, {"name": domain, "icon": "", "intro": "", "encoding": "utf-8", "login_required": False},
            {"search_url": url.rstrip("/") + "/search?keyword={{key}}", "result_list_selector": "", "result_item_link": "", "result_item_title": ""},
            {"explore_url": "", "category_list_selector": "", "carousel_selector": "", "recommend_selector": ""},
            {},
            {},
            {},
        )
        return empty, vlog, None

    # Pre-analysis is the first logical step after crawl (FR-002, 宪法 II.1).
    # 启用预分析时 MUST 使用大模型 API（.env 中 MOONSHOT_API_KEY），无 key 时报错不降级。
    pre_analysis_result: dict[str, Any] | None = None
    if run_pre_analysis:
        if not llm_config.is_llm_configured():
            raise RuntimeError(
                "预分析已启用但未配置大模型 API Key（宪法 II.1）。请在 .env 中配置 MOONSHOT_API_KEY 或设置环境变量后重试。"
            )
        logger.info("pre_analysis started url=%s", url)
        pre_analysis_result = do_pre_analysis(url, crawler_result, test_novel=test_novel, use_llm=True)
        logger.info("pre_analysis done site_type=%s", pre_analysis_result.get("site_type"))

    logger.info("module_started module=basic_info")
    basic = await basic_info.extract_basic_info(url, crawler_result)
    # AC-1.1: merge pre_analysis optional fields into basic so book source gets bookSourceGroup, loginUrl, bookUrlPattern, header, bookSourceComment
    if pre_analysis_result:
        for key in ("book_source_group", "login_url", "book_url_pattern", "book_source_comment", "header"):
            if key in pre_analysis_result and pre_analysis_result[key] not in (None, ""):
                basic[key] = pre_analysis_result[key]
    vlog.set_module_result("basic_info", True, basic.get("name", ""))
    logger.info("module_started module=search")
    search_data = await search.extract_search(url, crawler_result)
    # FR-002b, AC-2.2, research §7: run simulated search whenever we have pre_analysis (has_search union: LLM OR DOM/sim).
    if pre_analysis_result:
        keyword = (test_novel or get_random_test_novel()).strip() or get_random_test_novel()
        logger.info("simulated_search pipeline start domain=%s homepage=%s keyword=%s", domain, url, keyword[:40])
        try:
            sim = await run_simulated_search(homepage_url=url, keyword=keyword, headless=headless)
            logger.info(
                "simulated_search pipeline end domain=%s search_url=%s verified=%s error=%s",
                domain, (sim.get("search_url") or "")[:80], sim.get("verified"), sim.get("error"),
            )
            if sim.get("search_url"):
                search_data["search_url"] = sim["search_url"]
                pre_analysis_result["has_search"] = True  # union with LLM (AC-2.1, research §7)
                pre_analysis_result["search_verified"] = bool(sim.get("verified"))
                logger.info("search_url from simulated_search url=%s has_search_updated=true", search_data["search_url"][:80])
            else:
                search_data["search_url"] = ""
                pre_analysis_result["search_verified"] = False
                logger.warning("simulated_search failed or unverified domain=%s error=%s", domain, sim.get("error"))
                # FR-002b(2), T007: pre_analysis search_url_format first, then override file, then CLI
                fmt = (pre_analysis_result.get("search_url_format") or "").strip()
                if fmt and "{{key}}" in fmt:
                    search_data["search_url"] = fmt
                    logger.info("search_url from pre_analysis search_url_format url=%s", search_data["search_url"][:80])
                elif search_url_override and search_url_override.strip():
                    search_data["search_url"] = search_url_override.strip()
                    logger.info("search_url from cli override url=%s", search_data["search_url"][:80])
                elif output_dir:
                    override_file = output_dir / search_url_override_filename(domain)
                    if override_file.exists():
                        try:
                            file_content = override_file.read_text(encoding="utf-8").strip()
                            if file_content:
                                search_data["search_url"] = file_content
                                logger.info("search_url from file override path=%s", str(override_file))
                        except Exception as e:
                            logger.debug("search_url override file read error path=%s error=%s", override_file, e)
        except Exception as e:
            search_data["search_url"] = ""
            pre_analysis_result["search_verified"] = False
            logger.warning("simulated_search exception domain=%s error=%s", domain, e)
    # AC-2.2, AC-3.2: append Legado searchUrl suffix for non-UTF-8 encoding when pre_analysis provided it
    if pre_analysis_result:
        enc = (pre_analysis_result.get("encoding") or "").strip().upper()
        if enc in ("GBK", "GB2312") and not search_data.get("search_url_suffix"):
            search_data["search_url_suffix"] = ',{"charset":"gbk"}'
    vlog.set_module_result("search", bool(search_data.get("search_url")), search_data.get("search_url", "") or "—")
    logger.info("module_started module=discovery")
    discovery_data = await discovery.extract_discovery(url, crawler_result)
    vlog.set_module_result("discovery", True, discovery_data.get("explore_url", "") or "—")
    logger.info("module_started module=detail")
    detail_data = await detail.extract_detail(url, crawler_result)
    vlog.set_module_result("detail", True, "—")
    logger.info("module_started module=toc")
    toc_data = await toc.extract_toc(url, crawler_result)
    vlog.set_module_result("toc", True, "—")
    logger.info("module_started module=content")
    content_data = await content.extract_content(url, crawler_result)
    vlog.set_module_result("content", True, "—")
    logger.info("all_modules_finished")

    book_source = book_source_from_extracts(
        url, basic, search_data, discovery_data, detail_data, toc_data, content_data,
    )

    if augment_from_corpus:
        ref = find_reference_by_domain(domain)
        if ref:
            if ref.get("searchUrl"):
                book_source.search_url = ref["searchUrl"]
                if isinstance(book_source.rule_search, dict):
                    book_source.rule_search = dict(book_source.rule_search)
                logger.info("reference_augment domain=%s searchUrl from corpus", domain)
            if ref.get("exploreUrl"):
                book_source.discovery = ref["exploreUrl"]
                if book_source.rule_explore is not None:
                    book_source.rule_explore = dict(book_source.rule_explore)
                logger.info("reference_augment domain=%s exploreUrl from corpus", domain)

    return book_source, vlog, pre_analysis_result
