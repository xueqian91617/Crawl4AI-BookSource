"""
Step 2: Search extractor. Search URL and result list/item selectors.
For search-only batch (FR-011): structured extraction with status (ok | not_detected | multiple_forms).
"""
from __future__ import annotations

import logging
import re
from typing import Any
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

# Param names that map to Legado {{key}}
KEY_PARAM_NAMES = ("keyword", "key", "q", "searchkey", "wd")


def _normalize_to_legado_template(url: str, key_param: str, page_param: str | None) -> str:
    """Replace keyword and page param values with {{key}} and {{page}} (param name preserved)."""
    u = re.sub(r"(keyword|key|q|searchkey|wd)=[^&]*", r"\1={{key}}", url, flags=re.I)
    if page_param:
        u = re.sub(r"page=\d+", "page={{page}}", u, flags=re.I)
        if "{{page}}" not in u:
            u = u + ("&" if "?" in u else "?") + "page={{page}}"
    return u


def _origin_from_url(url: str, fallback_domain: str = "") -> str:
    """Return scheme + netloc (e.g. https://example.com) for default search URL."""
    u = url.split("#")[0].strip()
    if not u.startswith("http"):
        u = "https://" + u
    try:
        p = urlparse(u)
        if p.scheme and p.netloc:
            return f"{p.scheme}://{p.netloc}"
    except Exception:
        pass
    return f"https://{fallback_domain}" if fallback_domain else "https://example.com"


async def extract_search(url: str, crawler_result: Any) -> dict[str, Any]:
    """
    Extract search rules from root URL crawl (e.g. from page markdown).
    Detects real search URL patterns (search.php, searchkey=, etc.) and normalizes to {{key}}/{{page}}.
    """
    base = _origin_from_url(url)
    search_url = base + "/search?keyword={{key}}"
    result_list_selector = ""
    result_item_link = ""
    result_item_title = ""

    markdown = ""
    if hasattr(crawler_result, "markdown"):
        markdown = (crawler_result.markdown or "")[:50000]
    elif isinstance(crawler_result, dict):
        markdown = (crawler_result.get("markdown") or "")[:50000]

    if markdown:
        # Detect common search URL patterns
        for pattern, key_param, page_param in [
            (r"search\.php\?[^\"'\s]*?(keyword|key|q|searchkey|wd)=([^\"'\s&]*)", "keyword", "page"),
            (r"search[^\"'\s]*\?(?:[^\"'\s]*&)*[^\"'\s]*(keyword|key|q|searchkey|wd)=([^\"'\s&]*)", "keyword", "page"),
            (r"/(search|s)[/?\s][^\"']*", "key", "page"),
        ]:
            m = re.search(pattern, markdown, re.I)
            if m:
                try:
                    path_match = re.search(r"https?://[^/]+/([^\"'\s?]+\?[^\"'\s]*)", markdown)
                    if path_match:
                        u = path_match.group(0)
                        u = re.sub(r"(keyword|key|q|searchkey|wd)=[^&]+", "{{key}}", u, flags=re.I)
                        u = re.sub(r"page=\d+", "{{page}}", u, flags=re.I)
                        if "{{page}}" not in u and "page" in u.lower():
                            u = u + ("&" if "?" in u else "?") + "page={{page}}"
                        search_url = u
                except Exception:
                    pass
                break

    return {
        "search_url": search_url,
        "result_list_selector": result_list_selector,
        "result_item_link": result_item_link,
        "result_item_title": result_item_title,
    }


async def extract_search_structured(domain: str, url: str, crawler_result: Any) -> dict[str, Any]:
    """
    For search-only batch (FR-011): extract search URL and structured data; set status
    ok | not_detected | multiple_forms. Returns dict with searchUrl, form_action, method,
    param_keyword, param_page, status for one site.
    """
    base = _origin_from_url(url, domain)
    default_search = base + "/search?keyword={{key}}"

    markdown = ""
    if hasattr(crawler_result, "markdown"):
        markdown = (crawler_result.markdown or "")[:50000]
    elif isinstance(crawler_result, dict):
        markdown = (crawler_result.get("markdown") or "")[:50000]

    found_urls: list[tuple[str, str, str | None]] = []  # (full_url, key_param, page_param)
    # Full URL pattern (scheme + host + path?query with keyword param)
    full_url_pat = re.compile(
        r"(https?://[^/]+/[^\"'\s?]*\?[^\"'\s]*(?:keyword|key|q|searchkey|wd)=[^&]+[^\"'\s]*)",
        re.I,
    )
    for m in full_url_pat.finditer(markdown):
        raw = m.group(1)
        key_m = re.search(r"(keyword|key|q|searchkey|wd)=[^&]*", raw, re.I)
        key_param = key_m.group(1).lower() if key_m else "keyword"
        page_param = "page" if "page=" in raw.lower() else None
        found_urls.append((raw, key_param, page_param))
    # Path-only patterns: build full URL from base
    path_patterns = [
        r"search\.php\?[^\"'\s]*?(keyword|key|q|searchkey|wd)=[^\"'\s&]*[^\"'\s]*",
        r"/search[^\"'\s]*\?[^\"'\s]*(?:keyword|key|q|searchkey|wd)=[^&]*[^\"'\s]*",
    ]
    for pat in path_patterns:
        for m in re.finditer(pat, markdown, re.I):
            key_m = re.search(r"(keyword|key|q|searchkey|wd)=[^&]*", m.group(0), re.I)
            key_param = key_m.group(1).lower() if key_m else "keyword"
            path_query = m.group(0).lstrip("/")
            full = f"{base.rstrip('/')}/{path_query}" if not path_query.startswith("http") else path_query
            page_param = "page" if "page=" in full.lower() else None
            found_urls.append((full, key_param, page_param))
    # Dedupe by normalized form (path + key param)
    seen: set[str] = set()
    unique: list[tuple[str, str, str | None]] = []
    for u, kp, pp in found_urls:
        key = (u.split("?")[0], kp, pp)
        if key not in seen:
            seen.add(key)
            unique.append((u, kp, pp))

    if len(unique) > 1:
        status = "multiple_forms"
        search_url = None
        form_action = unique[0][0].split("?")[0] if unique else ""
        method = "GET"
        param_keyword = unique[0][1] if unique else ""
        param_page = unique[0][2] if unique else None
    elif len(unique) == 1:
        status = "ok"
        raw_url, key_param, page_param = unique[0]
        search_url = _normalize_to_legado_template(raw_url, key_param, page_param)
        form_action = raw_url.split("?")[0]
        method = "GET"
        param_keyword = key_param
        param_page = page_param
    else:
        status = "not_detected"
        search_url = default_search
        form_action = base.rstrip("/") + "/search"
        method = "GET"
        param_keyword = "keyword"
        param_page = None

    return {
        "domain": domain,
        "searchUrl": search_url,
        "form_action": form_action,
        "method": method,
        "param_keyword": param_keyword,
        "param_page": param_page,
        "status": status,
    }
