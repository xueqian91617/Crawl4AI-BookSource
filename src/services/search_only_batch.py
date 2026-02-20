"""
Search-only batch (FR-011): crawl sites with Crawl4AI, extract search box only,
write per-site records to systemout/search_only_batch_result.json.
"""
from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

from crawl4ai import AsyncWebCrawler, BrowserConfig

from src.lib.paths import get_output_dir, get_repo_root
from src.models.search_only_result import SearchOnlySiteResult
from src.services.book_source_corpus import domain_from_url, get_book_source_url, load_corpus
from src.services.crawl_config import get_browser_config
from src.services.extractors.search import extract_search_structured

logger = logging.getLogger(__name__)

SEARCH_ONLY_OUTPUT_FILENAME = "search_only_batch_result.json"


def _ensure_url(url: str) -> str:
    url = url.strip()
    if not url.startswith("http"):
        return "https://" + url
    return url


async def run_search_only_batch(
    sites: list[str] | None = None,
    from_corpus_n: int | None = None,
    output_dir: Path | str | None = None,
    headless: bool = False,
) -> list[SearchOnlySiteResult]:
    """
    Load site list (from corpus first N or passed list); for each run Crawl4AI then
    search extraction; collect per-site results; write systemout/search_only_batch_result.json.
    """
    urls: list[str] = []
    if sites:
        urls = [_ensure_url(u) for u in sites]
    elif from_corpus_n is not None and from_corpus_n > 0:
        entries = load_corpus(max_entries=from_corpus_n)
        for ent in entries:
            u = get_book_source_url(ent)
            if u:
                urls.append(_ensure_url(u))
    if not urls:
        logger.warning("search_only_batch no URLs to process")
        return []

    out_dir = Path(output_dir) if output_dir else get_output_dir()
    out_dir = out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    try:
        browser_cfg = get_browser_config(headless=headless)
    except Exception as e:
        logger.warning("browser_config_error error=%s", e)
        browser_cfg = BrowserConfig(headless=headless)

    results: list[SearchOnlySiteResult] = []
    total = len(urls)

    async with AsyncWebCrawler(config=browser_cfg) as crawler:
        for idx, url in enumerate(urls):
            domain = domain_from_url(url)
            logger.info("search_only site=%s (%s/%s)", domain, idx + 1, total)
            crawler_result: Any = None
            try:
                crawler_result = await crawler.arun(url)
                logger.info("search_only url_fetched domain=%s", domain)
            except Exception as e:
                logger.exception("search_only crawl_error domain=%s error=%s", domain, e)
                results.append(
                    SearchOnlySiteResult(
                        domain=domain,
                        search_url=None,
                        form_action="",
                        method="GET",
                        param_keyword="",
                        param_page=None,
                        status="not_detected",
                    )
                )
                continue

            try:
                data = await extract_search_structured(domain, url, crawler_result)
            except Exception as e:
                logger.exception("search_only extract_error domain=%s error=%s", domain, e)
                results.append(
                    SearchOnlySiteResult(
                        domain=domain,
                        search_url=None,
                        form_action="",
                        method="GET",
                        param_keyword="",
                        param_page=None,
                        status="not_detected",
                    )
                )
                continue

            status = data.get("status", "ok")
            search_url = data.get("searchUrl")
            if status == "ok" and search_url:
                logger.info("search_only extracted domain=%s searchUrl=%s", domain, search_url)
            elif status == "not_detected":
                logger.info("search_only skipped domain=%s reason=not_detected", domain)
            else:
                logger.info("search_only skipped domain=%s reason=multiple_forms", domain)

            results.append(
                SearchOnlySiteResult(
                    domain=data.get("domain", domain),
                    search_url=search_url,
                    form_action=data.get("form_action", ""),
                    method=data.get("method", "GET"),
                    param_keyword=data.get("param_keyword", ""),
                    param_page=data.get("param_page"),
                    status=status,
                )
            )

    out_path = out_dir / SEARCH_ONLY_OUTPUT_FILENAME
    payload = [r.to_dict() for r in results]
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    logger.info("search_only_batch written path=%s count=%s", out_path, len(results))
    return results
