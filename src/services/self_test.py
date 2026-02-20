"""
Self-test module: four checks (basic info, search URL, chapter list, content) on generated book source.
Writes report to systemout/ (e.g. {domain}_self_test_report.txt) per contracts/self-test-report.md.
"""
from __future__ import annotations

import logging
from pathlib import Path

from src.lib.paths import get_output_dir, self_test_report_filename
from src.models.book_source import BookSource

logger = logging.getLogger(__name__)

# Labels and suggestion text per contract (FR-005, FR-006)
CHECK_BASIC = "基础信息"
CHECK_SEARCH_URL = "搜索 URL"
CHECK_CHAPTER = "章节信息"
CHECK_CONTENT = "正文内容"
SUGGEST_BASIC = "补全书源必填字段 name、url"
SUGGEST_SEARCH_URL = "将搜索 URL 中的关键词参数改为占位符 {{key}}"
SUGGEST_CHAPTER = "检查详情页章节列表或分页加载"
SUGGEST_CONTENT = "强化正文提取的 AI 提示词或检查分页"


def _check_basic_info(book_source: BookSource) -> tuple[bool, str]:
    """name, url 等必填字段存在且非空."""
    ok = bool((book_source.name or "").strip() and (book_source.url or "").strip())
    return ok, SUGGEST_BASIC if not ok else ""


def _check_search_url(book_source: BookSource) -> tuple[bool, str]:
    """searchUrl 存在且含 {{key}}."""
    su = (book_source.search_url or "").strip()
    ok = bool(su and "{{key}}" in su)
    return ok, SUGGEST_SEARCH_URL if not ok else ""


def _check_chapter(book_source: BookSource) -> tuple[bool, str]:
    """章节列表可解析且非空 (ruleToc.chapterList 或 toc)."""
    rt = book_source.rule_toc or {}
    chapter_list = (rt.get("chapterList") or rt.get("chapterList@") or "").strip()
    toc_flat = (book_source.toc or "").strip()
    ok = bool(chapter_list or toc_flat)
    return ok, SUGGEST_CHAPTER if not ok else ""


def _check_content(book_source: BookSource) -> tuple[bool, str]:
    """正文规则存在 (ruleContent.content 或 content)."""
    rc = book_source.rule_content or {}
    content_rule = (rc.get("content") or rc.get("content@") or "").strip()
    content_flat = (book_source.content or "").strip()
    ok = bool(content_rule or content_flat)
    return ok, SUGGEST_CONTENT if not ok else ""


def run_self_test(
    book_source: BookSource,
    domain: str,
    output_dir: Path | None = None,
) -> dict[str, bool]:
    """
    Run four checks (basic info, search URL, chapter list, content); write report to systemout.
    Returns dict with keys basic_info, search_url, chapter, content and bool values (FR-005, FR-006).
    """
    logger.info("self_test_started domain=%s", domain)
    out_dir = output_dir or get_output_dir()
    out_dir.mkdir(parents=True, exist_ok=True)

    basic_ok, basic_suggest = _check_basic_info(book_source)
    search_ok, search_suggest = _check_search_url(book_source)
    chapter_ok, chapter_suggest = _check_chapter(book_source)
    content_ok, content_suggest = _check_content(book_source)

    result = {"basic_info": basic_ok, "search_url": search_ok, "chapter": chapter_ok, "content": content_ok}

    lines = [f"Self-test report: {domain}"]
    lines.append(f"{CHECK_BASIC}: {'PASS' if basic_ok else 'FAIL'}")
    if not basic_ok:
        lines.append(f"  建议: {basic_suggest}")
    lines.append(f"{CHECK_SEARCH_URL}: {'PASS' if search_ok else 'FAIL'}")
    if not search_ok:
        lines.append(f"  建议: {search_suggest}")
    lines.append(f"{CHECK_CHAPTER}: {'PASS' if chapter_ok else 'FAIL'}")
    if not chapter_ok:
        lines.append(f"  建议: {chapter_suggest}")
    lines.append(f"{CHECK_CONTENT}: {'PASS' if content_ok else 'FAIL'}")
    if not content_ok:
        lines.append(f"  建议: {content_suggest}")

    path = out_dir / self_test_report_filename(domain)
    path.write_text("\n".join(lines), encoding="utf-8")
    logger.info("self_test_finished domain=%s path=%s", domain, str(path))
    return result
