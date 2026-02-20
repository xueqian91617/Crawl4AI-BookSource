"""
Simulated search for searchUrl (FR-002b, AC-2.2).

程序具体操作流程（便于对照日志定位问题）：
1. 使用 Crawl4AI 打开站点首页（homepage_url），等待 body 加载。
2. 进入 after_goto 钩子后，按顺序尝试 SEARCH_INPUT_SELECTORS 中的选择器：
   - 若找到输入框则填入 keyword，并标记 search_triggered=True。
   - 再按顺序尝试 SEARCH_BUTTON_SELECTORS：找到则点击并 expect_navigation(timeout) 等待跳转；
   - 若没有任何按钮可用，则对当前焦点按 Enter 并同样等待导航。
3. 若某次 expect_navigation 成功，则页面 URL 会变为搜索结果页；若表单为 POST 或 JS 提交，
   地址栏可能不变，expect_navigation 会超时，最终 result.url 仍为首页。
4. 爬虫返回后：用 result.url 作为 final_url，若 final_url 与首页相同则判定为「无导航」并返回错误
   （如 no navigation after search (POST or JS search?)）；否则将 final_url 规范为 {{key}} 模板。
5. 验证：结果页内容需包含关键词或至少一条书籍详情链接（BOOK_LINK_PATTERNS），否则视为验证失败。

日志关键字：simulated_search start/after_goto/crawl_done/no_navigation/verify/success/pipeline start|end
"""
from __future__ import annotations

import asyncio
import logging
import re
from typing import Any
from urllib.parse import parse_qs, urljoin, urlparse

from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, CacheMode

from src.services.crawl_config import get_browser_config
from src.services.extractors.search import _normalize_to_legado_template

logger = logging.getLogger(__name__)

# Common selectors for novel site search inputs and submit (order matters).
# research §7: flexible selectors for type=text/search, name/id/class containing search/keyword/query.
SEARCH_INPUT_SELECTORS = [
    'input[name="keyword"]',
    'input[name="key"]',
    'input[name="q"]',
    'input[name="searchkey"]',
    'input[name="wd"]',
    'input[name="search"]',
    'input[type="search"]',
    'input[id*="search"]',
    'input[class*="search"]',
    'input[name*="query"]',
    'input[id*="keyword"]',
    'input[class*="keyword"]',
    'input[type="text"]',
    "#search input",
    ".search input",
    "form[action*='search'] input[type='text']",
    "form input[name]",
]
SEARCH_BUTTON_SELECTORS = [
    'input[type="submit"]',
    'button[type="submit"]',
    'button',
    '.search button',
    'form[action*="search"] button',
    'form input[type="submit"]',
    'a.search-btn',
]
# URL path patterns that suggest book-detail page (contract verification)
BOOK_LINK_PATTERNS = re.compile(
    r"/book/|/info/|/xiaoshuo/|/novel/|/detail/|/article/|book\.php|info\.php",
    re.I,
)
KEY_PARAM_NAMES = ("keyword", "key", "q", "searchkey", "wd")
# Path substrings that suggest search request (research §3)
SEARCH_PATH_HINTS = ("/search", "search.php", "/s?", "search?", "query=")


def _extract_key_param_from_url(url: str) -> str | None:
    """Return the keyword param name if present in URL query."""
    parsed = urlparse(url)
    if not parsed.query:
        return None
    q = parse_qs(parsed.query)
    for k in KEY_PARAM_NAMES:
        if k in q:
            return k
    return None


def _normalize_captured_url_to_template(final_url: str, keyword: str) -> str:
    """Replace the actual keyword in URL with {{key}}, preserve page param as {{page}}."""
    key_param = _extract_key_param_from_url(final_url)
    if not key_param:
        return final_url
    return _normalize_to_legado_template(final_url, key_param, "page")


def _url_looks_like_search_request(url: str) -> bool:
    """True if URL path or query suggests a search request (for request listener)."""
    if not url:
        return False
    parsed = urlparse(url)
    path_lower = (parsed.path or "").lower()
    if any(h in path_lower or h in (parsed.query or "") for h in SEARCH_PATH_HINTS):
        return True
    return _extract_key_param_from_url(url) is not None


def _verify_search_result(
    url: str,
    content_markdown_or_html: str,
    keyword: str,
) -> bool:
    """
    Verify per contract: HTTP 2xx implied by successful load;
    (a) content contains keyword or (b) at least one book-detail link.
    """
    if not url or not content_markdown_or_html:
        return False
    text = (content_markdown_or_html or "")[:100000]
    if keyword and keyword in text:
        return True
    if BOOK_LINK_PATTERNS.search(text):
        return True
    return False


async def run_simulated_search(
    homepage_url: str,
    keyword: str,
    headless: bool = False,
    timeout_ms: int = 15000,
) -> dict[str, Any]:
    """
    Run simulated search: open homepage, fill search box, trigger search, capture URL.
    Returns dict with:
      - search_url: Legado template ({{key}}) or "" if failed
      - verified: bool (True if result page contains keyword or book link)
      - error: str or None
    """
    if not keyword or not homepage_url.strip():
        return {"search_url": "", "verified": False, "error": "missing url or keyword"}

    homepage_url = homepage_url.strip()
    if not homepage_url.startswith("http"):
        homepage_url = "https://" + homepage_url

    try:
        browser_cfg = get_browser_config(headless=headless)
    except Exception as e:
        logger.warning("simulated_search browser_config error=%s", e)
        browser_cfg = BrowserConfig(headless=headless)

    captured: dict[str, Any] = {
        "search_triggered": False,
        "error": None,
        "input_selector": None,
        "submit_method": None,
        "navigation_occurred": None,
        "final_url": None,
        "request_urls": [],
        "form_action": None,
        "input_name": None,
    }

    def _on_request(request):
        try:
            req_url = getattr(request, "url", None) or ""
            if _url_looks_like_search_request(req_url):
                method = (getattr(request, "method", None) or "GET").upper()
                captured["request_urls"].append({"url": req_url, "method": method})
                logger.debug("simulated_search request_captured method=%s url=%s", method, req_url[:80])
        except Exception:
            pass

    async def after_goto(page, context, url, **kwargs):
        try:
            page.on("request", _on_request)
            # research §7: scroll to top and wait for dynamic content before detecting inputs
            try:
                await page.evaluate("window.scrollTo(0, 0)")
                await asyncio.sleep(0.5)
            except Exception as scroll_e:
                logger.debug("simulated_search scroll/wait error=%s", scroll_e)
            logger.info("simulated_search after_goto url=%s trying %s input selectors", url, len(SEARCH_INPUT_SELECTORS))
            for sel in SEARCH_INPUT_SELECTORS:
                try:
                    el = await page.query_selector(sel)
                    if el:
                        form_action = await el.evaluate(
                            "el => { const f = el.closest('form'); return f ? (f.getAttribute('action') || '').toLowerCase() : '' }"
                        )
                        if form_action and ("login" in form_action or "log" in form_action):
                            logger.debug("simulated_search skip form with action containing login/log action=%s", form_action[:80])
                            continue
                        try:
                            captured["form_action"] = await el.evaluate(
                                "el => { const f = el.closest('form'); return f ? (f.getAttribute('action') || '').trim() : ''; }"
                            )
                            captured["input_name"] = await el.evaluate("el => (el.getAttribute('name') || '').trim()")
                        except Exception:
                            pass
                        captured["input_selector"] = sel
                        logger.info("simulated_search input_found selector=%s filling keyword=%s", sel, keyword[:20] if len(keyword) > 20 else keyword)
                        await el.fill(keyword)
                        captured["search_triggered"] = True
                        # spec: 单次运行只执行一次提交，避免重复触发站点限频（Enter 优先，不再尝试按钮）
                        logger.info("simulated_search single_submit Enter only (wait navigation %s ms)", timeout_ms)
                        try:
                            async with page.expect_navigation(timeout=timeout_ms):
                                await page.keyboard.press("Enter")
                            captured["submit_method"] = "Enter"
                            captured["navigation_occurred"] = True
                            captured["final_url"] = page.url or ""
                            logger.info("simulated_search navigation_after_Enter new_url=%s", page.url[:80] if page.url else "")
                            return page
                        except Exception as nav_e:
                            captured["navigation_occurred"] = False
                            logger.debug("simulated_search Enter no navigation, use form fallback (single submit only) error=%s", nav_e)
                        return page
                except Exception as fill_e:
                    logger.debug("simulated_search input_try selector=%s error=%s", sel, fill_e)
                    continue
            captured["error"] = "no search input found"
            logger.warning("simulated_search no input matched any of %s selectors", len(SEARCH_INPUT_SELECTORS))
        except Exception as e:
            captured["error"] = str(e)
            logger.warning("simulated_search after_goto error=%s", e)
        return page

    run_cfg = CrawlerRunConfig(
        cache_mode=CacheMode.BYPASS,
        wait_for="body",
    )
    search_url = ""
    verified = False
    logger.info("simulated_search start homepage=%s keyword=%s timeout_ms=%s", homepage_url, keyword[:30], timeout_ms)
    try:
        async with AsyncWebCrawler(config=browser_cfg) as crawler:
            try:
                crawler.crawler_strategy.set_hook("after_goto", after_goto)
                logger.debug("simulated_search hook after_goto registered")
            except Exception as hook_e:
                logger.warning("simulated_search set_hook failed (continue without hook?) error=%s", hook_e)
            result = await crawler.arun(homepage_url, config=run_cfg)
            success = getattr(result, "success", True)
            final_url = captured.get("final_url") or getattr(result, "url", None) or ""
            content = getattr(result, "markdown", None) or getattr(result, "html", None) or ""
            logger.info(
                "simulated_search crawl_done success=%s final_url=%s content_len=%s captured_triggered=%s input_sel=%s submit=%s nav_occurred=%s",
                success, final_url[:80] if final_url else "", len(content), captured.get("search_triggered"),
                captured.get("input_selector"), captured.get("submit_method"), captured.get("navigation_occurred"),
            )
            if not success and getattr(result, "error_message", None):
                err = getattr(result, "error_message", "crawl failed")
                logger.warning("simulated_search crawl failed error=%s", err)
                return {"search_url": "", "verified": False, "error": err}

            if not captured.get("search_triggered"):
                err = captured.get("error") or "search box not found or search not triggered"
                logger.warning("simulated_search search_triggered=false error=%s", err)
                return {"search_url": "", "verified": False, "error": err}

            # Same URL as homepage => try request listener capture (POST/AJAX search)
            if final_url.rstrip("/") == homepage_url.rstrip("/"):
                req_urls = captured.get("request_urls") or []
                for rec in req_urls:
                    req_url = rec.get("url") or ""
                    if _extract_key_param_from_url(req_url) or any(h in req_url for h in SEARCH_PATH_HINTS):
                        final_url = req_url
                        logger.info("simulated_search using_captured_request_url url=%s", final_url[:80])
                        break
                if final_url.rstrip("/") == homepage_url.rstrip("/"):
                    # FR-002b(2), research §6: fallback from form action + input name when no navigation
                    form_action = captured.get("form_action")
                    input_name = (captured.get("input_name") or "").strip()
                    if input_name and form_action is not None:
                        base = urljoin(homepage_url, (form_action or "").strip())
                        if not base or base == "about:blank":
                            base = homepage_url.rstrip("/")
                        sep = "&" if "?" in base else "?"
                        constructed = base.split("#")[0] + sep + input_name + "={{key}}"
                        logger.info("simulated_search fallback from form action+name constructed=%s", constructed[:80])
                        return {"search_url": constructed, "verified": False, "error": None}
                    logger.warning(
                        "simulated_search no_navigation final_url same as homepage (form may be POST or JS) homepage=%s",
                        homepage_url[:80],
                    )
                    return {
                        "search_url": "",
                        "verified": False,
                        "error": "no navigation after search (POST or JS search?)",
                    }

            search_url = _normalize_captured_url_to_template(final_url, keyword)
            # POST form: final_url may be search.php with no query; add {{key}} from form action+name
            if "{{key}}" not in search_url:
                form_action = captured.get("form_action")
                input_name = (captured.get("input_name") or "").strip()
                if input_name and form_action is not None:
                    base = urljoin(homepage_url, (form_action or "").strip())
                    if not base or base == "about:blank":
                        base = final_url.split("?")[0].split("#")[0]
                    sep = "&" if "?" in base else "?"
                    search_url = base.split("#")[0] + sep + input_name + "={{key}}"
                    logger.info("simulated_search POST form: use form action+name for template url=%s", search_url[:80])
            verified = _verify_search_result(final_url, content, keyword)
            keyword_ok = keyword in (content or "")[:100000]
            book_link_ok = bool(BOOK_LINK_PATTERNS.search((content or "")[:100000]))
            logger.info(
                "simulated_search verify final_url=%s normalized=%s verified=%s keyword_in_page=%s book_link_in_page=%s",
                final_url[:80], search_url[:80], verified, keyword_ok, book_link_ok,
            )
            if not verified:
                logger.warning("simulated_search verification failed url=%s", final_url[:80])
                return {"search_url": "", "verified": False, "error": "verification failed (no keyword or book link)"}

            logger.info("simulated_search success search_url=%s", search_url[:80])
            return {"search_url": search_url, "verified": True, "error": None}
    except Exception as e:
        logger.exception("simulated_search run error=%s", e)
        return {"search_url": "", "verified": False, "error": str(e)}
