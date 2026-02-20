"""
目标网站预分析（clarify.md）：Crawl4AI 爬取后做 AI 特征识别或启发式分析。
产出：网站类型、是否搜索、搜索URL格式、编码、反爬特征、主域名。
"""
from __future__ import annotations

import json
import logging
import re
from typing import Any
from urllib.parse import urlparse

from src.services.book_source_corpus import domain_from_url

logger = logging.getLogger(__name__)

# 注意：JSON 示例中的花括号用 {{ }} 转义，仅 {markdown} 为占位符
PRE_ANALYSIS_PROMPT = """请分析该网页内容，并严格按以下 JSON 格式回复（不要其他说明）：
{{
  "site_type": "小说网站 或 其他",
  "has_search": true或false,
  "search_url_format": "如 https://xxx.com/search?keyword=xxx，无则空字符串",
  "encoding": "UTF-8 或 GBK 或 GB2312",
  "anti_crawl": "无 或 验证码/登录/IP限制/动态渲染 等简要说明",
  "main_domain": "如 xxx.com"
}}

网页内容摘要（前8000字）：
---
{markdown}
---
"""


def _markdown_from_result(crawler_result: Any, max_chars: int = 8000) -> str:
    if hasattr(crawler_result, "markdown") and crawler_result.markdown:
        return (crawler_result.markdown or "")[:max_chars]
    if isinstance(crawler_result, dict):
        return (crawler_result.get("markdown") or "")[:max_chars]
    return ""


def _normalize_search_url_format(s: str) -> str:
    """Ensure search URL template uses Legado placeholder {{key}} (FR-003, contracts/pre-analysis-output.md)."""
    if not s or "{{key}}" in s:
        return s
    # Replace common keyword param patterns with {{key}}
    u = re.sub(r"([?&])(keyword|key|q|searchkey|wd)=[^&\s]*", r"\1\2={{key}}", s, flags=re.I)
    if "{{key}}" not in u:
        u = re.sub(r"([?&])[a-z]+=[^&\s]*", r"\1keyword={{key}}", u, count=1, flags=re.I) if "?" in u else (u.rstrip("/") + "?keyword={{key}}" if u else u)
    return u


def _heuristic_pre_analysis(url: str, crawler_result: Any) -> dict[str, Any]:
    """无 LLM 时的启发式预分析。"""
    domain = domain_from_url(url)
    markdown = _markdown_from_result(crawler_result, max_chars=15000)
    encoding = "UTF-8"
    if re.search(r"charset\s*=\s*['\"]?gbk['\"]?", markdown, re.I) or re.search(r"charset\s*=\s*['\"]?gb2312['\"]?", markdown, re.I):
        encoding = "GBK"
    has_search = bool(
        re.search(r"search[\s\.\?]|searchkey|keyword\s*=|q\s*=", markdown, re.I)
        or re.search(r"搜索|搜书", markdown)
    )
    search_url_format = ""
    if has_search:
        m = re.search(r"https?://[^\s\"']+search[^\s\"']*(?:keyword|key|q|searchkey)=[^\s\"']*", markdown, re.I)
        if m:
            u = m.group(0)
            u = re.sub(r"(keyword|key|q|searchkey)=[^&]*", r"\1={{key}}", u, flags=re.I)
            search_url_format = u
        else:
            try:
                parsed = urlparse(url)
                base = f"{parsed.scheme}://{parsed.netloc}"
                search_url_format = f"{base}/search?keyword={{key}}"
            except Exception:
                search_url_format = ""
    out: dict[str, Any] = {
        "site_type": "小说网站" if (re.search(r"小说|书库|章节|阅读", markdown) or has_search) else "其他",
        "has_search": has_search,
        "search_url_format": search_url_format,
        "encoding": encoding,
        "anti_crawl": "无",
        "main_domain": domain or "",
    }
    # AC-1.1: optional fields for book source; leave empty when unknown
    for k in ("book_source_group", "login_url", "book_url_pattern", "book_source_comment"):
        out.setdefault(k, "")
    out.setdefault("header", {})
    return out


def _call_llm_for_pre_analysis(markdown: str) -> dict[str, Any] | None:
    """调用 OpenAI 兼容接口（月之暗面/OpenAI）做预分析。宪法 II.1：须有可追溯的 API 调用记录。"""
    try:
        from openai import OpenAI
    except ImportError:
        logger.debug("openai not installed, skip LLM pre-analysis")
        return None

    from src.lib import llm_config

    api_key = llm_config.get_moonshot_api_key() or llm_config.get_llm_api_key()
    base_url = getattr(llm_config, "MOONSHOT_BASE_URL", "https://api.moonshot.cn/v1")
    if not api_key:
        return None
    model = "moonshot-v1-8k"
    provider = "moonshot"
    if llm_config.get_llm_api_key() and not llm_config.get_moonshot_api_key():
        base_url = "https://api.openai.com/v1"
        model = "gpt-3.5-turbo"
        provider = "openai"
    prompt = PRE_ANALYSIS_PROMPT.format(markdown=markdown[:8000])
    try:
        # 宪法 II.1 / SC-005：可追溯的大模型 API 调用记录
        logger.info("llm_api_called provider=%s base_url=%s model=%s", provider, base_url, model)
        client = OpenAI(api_key=api_key, base_url=base_url)
        resp = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
        )
        logger.info("llm_pre_analysis_success provider=%s", provider)
        text = (resp.choices[0].message.content or "").strip()
        # 尝试从回复中提取 JSON
        start = text.find("{")
        end = text.rfind("}") + 1
        if start >= 0 and end > start:
            obj = json.loads(text[start:end])
            for key in ("site_type", "has_search", "search_url_format", "encoding", "anti_crawl", "main_domain"):
                if key not in obj:
                    obj[key] = "" if key != "has_search" else False
            for key in ("book_source_group", "login_url", "book_url_pattern", "book_source_comment"):
                obj.setdefault(key, "")
            obj.setdefault("header", {})
            return obj
    except Exception as e:
        logger.warning("llm_pre_analysis_error error=%s", e)
    return None


class PreAnalysisLLMRequiredError(Exception):
    """预分析必须调用大模型 API（宪法 II.1），未配置 API Key 时抛出。"""


def run_pre_analysis(
    url: str,
    crawler_result: Any,
    test_novel: str | None = None,
    use_llm: bool = True,
) -> dict[str, Any]:
    """
    对爬取结果做预分析，返回结构化特征。
    当 use_llm=True 时 MUST 调用大模型 API（.env 中 MOONSHOT_API_KEY）；未配置则抛出 PreAnalysisLLMRequiredError，不静默降级（宪法 II.1）。
    返回键：site_type, has_search, search_url_format, encoding, anti_crawl, main_domain[, test_novel]
    """
    from src.lib import llm_config

    markdown = _markdown_from_result(crawler_result)
    if use_llm:
        api_key = llm_config.get_moonshot_api_key() or llm_config.get_llm_api_key()
        if not api_key:
            raise PreAnalysisLLMRequiredError(
                "未配置大模型 API Key，预分析必须调用大模型 API（宪法 II.1）。请在项目根目录 .env 中配置 MOONSHOT_API_KEY，或设置环境变量 MOONSHOT_API_KEY / OPENAI_API_KEY。"
            )
        if not markdown:
            raise PreAnalysisLLMRequiredError("爬取结果无正文，无法进行 LLM 预分析。")
        result = _call_llm_for_pre_analysis(markdown)
        if result is None:
            logger.warning("llm_pre_analysis_retry first attempt returned no valid JSON, retrying once")
            result = _call_llm_for_pre_analysis(markdown)
        if result is None:
            logger.error("llm_pre_analysis_failed after retry: no valid JSON or API failure")
            raise PreAnalysisLLMRequiredError(
                "LLM 预分析未返回有效结果（API 调用失败或解析失败）。请检查 .env 中 MOONSHOT_API_KEY、网络与 API 可用性后重试。"
            )
    else:
        result = _heuristic_pre_analysis(url, crawler_result)
    if result.get("search_url_format"):
        result["search_url_format"] = _normalize_search_url_format(str(result["search_url_format"]))
    if test_novel:
        result["test_novel"] = test_novel
    logger.info("pre_analysis site_type=%s has_search=%s main_domain=%s", result.get("site_type"), result.get("has_search"), result.get("main_domain"))
    return result
