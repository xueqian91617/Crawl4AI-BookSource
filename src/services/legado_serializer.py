"""
Legado JSON serializer. Consolidate extracted rules into Legado-compliant format.
Outputs structured ruleSearch/ruleBookInfo/ruleToc/ruleContent/ruleExplore to align with
reference sources (e.g. github/bookSource.json).
"""
from __future__ import annotations

import json
import logging
from typing import Any

from src.models.book_source import BookSource

logger = logging.getLogger(__name__)


def to_legado_json(book_source: BookSource) -> str:
    """
    Serialize BookSource to Legado JSON (array of one object).
    """
    d = book_source.to_legado_dict()
    return json.dumps([d], ensure_ascii=False, indent=2)


def book_source_from_extracts(
    base_url: str,
    basic: dict,
    search: dict,
    discovery: dict,
    detail: dict,
    toc: dict,
    content: dict,
) -> BookSource:
    """Build BookSource from six module extract outputs. Prefer structured rule* objects."""
    name = basic.get("name", base_url)
    # AC-2.2, AC-3.2: searchUrl may include Legado suffix (e.g. ,{"charset":"gbk"} or ,{"method":"POST","body":"..."})
    search_url = (search.get("search_url", "") or "") + (search.get("search_url_suffix", "") or "")
    explore_url = discovery.get("explore_url", "")

    rule_book_info = _build_rule_book_info(detail)
    rule_toc = _build_rule_toc(toc)
    rule_content = _build_rule_content(content)
    rule_search = _build_rule_search(search)
    rule_explore = _build_rule_explore(discovery)

    book_info_flat = _legado_rule(detail)
    toc_flat = _legado_rule(toc)
    content_flat = _legado_rule(content)

    # AC-1.1: optional bookSourceGroup, loginUrl, bookUrlPattern, bookSourceComment, header from basic_info/pre_analysis
    extra: dict[str, Any] = {}
    for legado_key, basic_key in (
        ("bookSourceGroup", "book_source_group"),
        ("bookUrlPattern", "book_url_pattern"),
        ("bookSourceComment", "book_source_comment"),
        ("loginUrl", "login_url"),
    ):
        if basic.get(basic_key):
            extra[legado_key] = basic.get(basic_key) or ""
    header = basic.get("header")
    if isinstance(header, dict):
        pass
    else:
        header = {}

    bs = BookSource(
        book_source_type=0,
        name=name,
        url=base_url,
        search_url=search_url,
        book_info=book_info_flat,
        toc=toc_flat,
        content=content_flat,
        discovery=explore_url,
        rule_search=rule_search,
        rule_book_info=rule_book_info,
        rule_toc=rule_toc,
        rule_content=rule_content,
        rule_explore=rule_explore,
        header=header,
        extra=extra,
    )
    logger.info(
        "rule_built ruleBookInfo=%s ruleToc=%s ruleContent=%s ruleSearch=%s ruleExplore=%s",
        bool(rule_book_info),
        bool(rule_toc),
        bool(rule_content),
        bool(rule_search),
        bool(rule_explore),
    )
    return bs


def _build_rule_book_info(d: dict) -> dict[str, str]:
    """Map detail extractor to Legado ruleBookInfo (name, author, coverUrl, intro, tocUrl, etc.)."""
    out: dict[str, str] = {}
    if d.get("title_selector"):
        out["name"] = d["title_selector"]
    if d.get("author_selector"):
        out["author"] = d["author_selector"]
    if d.get("cover_selector"):
        out["coverUrl"] = d["cover_selector"]
    if d.get("intro_selector"):
        out["intro"] = d["intro_selector"]
    if d.get("toc_link_selector"):
        out["tocUrl"] = d["toc_link_selector"]
    for k in ("kind", "lastChapter", "wordCount"):
        if d.get(k):
            out[k] = d[k]
    return out


def _build_rule_toc(d: dict) -> dict[str, str]:
    """Map toc extractor to Legado ruleToc (chapterList, chapterName, chapterUrl, isVolume, updateTime)."""
    out: dict[str, str] = {}
    if d.get("chapter_list_selector"):
        out["chapterList"] = d["chapter_list_selector"]
    if d.get("chapter_name_selector"):
        out["chapterName"] = d["chapter_name_selector"]
    if d.get("chapter_link_selector"):
        out["chapterUrl"] = d["chapter_link_selector"]
    if d.get("chapter_is_volume") is not None:
        out["isVolume"] = str(d["chapter_is_volume"]).lower()
    if d.get("update_time_selector"):
        out["updateTime"] = d["update_time_selector"]
    return out


def _build_rule_content(d: dict) -> dict[str, str]:
    """Map content extractor to Legado ruleContent (content, imageStyle, replaceRegex)."""
    out: dict[str, str] = {}
    content_val = d.get("content_selector", "")
    if content_val and d.get("filter_regex"):
        out["content"] = f"{content_val}##{d['filter_regex']}"
    elif content_val:
        out["content"] = content_val
    if d.get("image_style") is not None:
        out["imageStyle"] = str(d["image_style"])
    if d.get("replace_regex"):
        out["replaceRegex"] = d["replace_regex"]
    return out


def _build_rule_search(d: dict) -> dict[str, str]:
    """Map search extractor to Legado ruleSearch (bookList, bookUrl, name, author, coverUrl, intro, kind, lastChapter, wordCount)."""
    out: dict[str, str] = {}
    if d.get("result_list_selector"):
        out["bookList"] = d["result_list_selector"]
    if d.get("result_item_link"):
        out["bookUrl"] = d["result_item_link"]
    if d.get("result_item_title"):
        out["name"] = d["result_item_title"]
    for k, legado_k in (
        ("result_item_author", "author"),
        ("result_item_cover", "coverUrl"),
        ("result_item_last_chapter", "lastChapter"),
        ("result_item_kind", "kind"),
        ("result_item_intro", "intro"),
        ("result_item_word_count", "wordCount"),
    ):
        if d.get(k):
            out[legado_k] = d[k]
    return out


def _build_rule_explore(d: dict) -> dict[str, str]:
    """Map discovery extractor to Legado ruleExplore (bookList, bookUrl, name, author, coverUrl, intro, kind, lastChapter, wordCount)."""
    out: dict[str, str] = {}
    for our_k, legado_k in (
        ("explore_book_list_selector", "bookList"),
        ("explore_item_link", "bookUrl"),
        ("explore_item_title", "name"),
        ("explore_item_author", "author"),
        ("explore_item_cover", "coverUrl"),
        ("explore_item_intro", "intro"),
        ("explore_item_kind", "kind"),
        ("explore_item_last_chapter", "lastChapter"),
        ("explore_item_word_count", "wordCount"),
    ):
        if d.get(our_k):
            out[legado_k] = d[our_k]
    return out


def _legado_rule(d: dict) -> str:
    """Turn extractor dict into Legado rule string (simplified). Fallback for flat bookInfo/toc/content."""
    parts = []
    for k, v in d.items():
        if v and "selector" in k:
            parts.append(f"{k}:{v}")
    return "||".join(parts) if parts else ""
