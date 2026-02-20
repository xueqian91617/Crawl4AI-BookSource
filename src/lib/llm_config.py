"""
LLM config loading: API key or config path from env or file.
核心能力：月之暗面（Moonshot）API 用于深度抓取与网站分析（见宪章与 spec FR-008）。
Optional: when not set, pipeline runs without LLM (shallow extraction only).
"""
from __future__ import annotations

import os
from pathlib import Path

# 从项目根目录的 .env 加载环境变量（若已安装 python-dotenv）
def _load_dotenv() -> None:
    try:
        from dotenv import load_dotenv
        repo_root = Path(__file__).resolve().parent.parent.parent
        load_dotenv(repo_root / ".env", override=False)
    except ImportError:
        pass

_load_dotenv()

# 月之暗面 API（项目默认 LLM 用于深度分析）
MOONSHOT_API_KEY_ENV = "MOONSHOT_API_KEY"
MOONSHOT_BASE_URL = "https://api.moonshot.cn/v1"  # 国内；国际可用 https://api.moonshot.ai/v1


def get_moonshot_api_key() -> str | None:
    """Return 月之暗面 API key from env or None."""
    return os.environ.get(MOONSHOT_API_KEY_ENV) or None


def get_llm_api_key(env_var: str = "OPENAI_API_KEY") -> str | None:
    """Return LLM API key from env or None (OpenAI/Anthropic fallback)."""
    return os.environ.get(env_var) or os.environ.get("ANTHROPIC_API_KEY")


def get_llm_config_path() -> Path | None:
    """Return path to LLM config file if set (e.g. via LEGADO_LLM_CONFIG)."""
    p = os.environ.get("LEGADO_LLM_CONFIG")
    if not p:
        return None
    path = Path(p)
    return path if path.exists() else None


def is_llm_configured() -> bool:
    """True if Moonshot or other API key or config path is set."""
    return (
        get_moonshot_api_key() is not None
        or get_llm_api_key() is not None
        or get_llm_config_path() is not None
    )


def get_llm_config_for_crawl4ai():  # -> LLMConfig | None
    """
    Return Crawl4AI LLMConfig for 月之暗面 when MOONSHOT_API_KEY is set, else None.
    Used by pipeline to enable LLMExtractionStrategy for deep analysis (FR-008).
    """
    token = get_moonshot_api_key()
    if not token:
        return None
    try:
        from crawl4ai import LLMConfig
        base = os.environ.get("MOONSHOT_BASE_URL", MOONSHOT_BASE_URL)
        # 月之暗面模型名（OpenAI 兼容接口）：moonshot-v1-8k / moonshot-v1-32k / kimi-k2-turbo-preview 等
        model = os.environ.get("MOONSHOT_MODEL", "moonshot-v1-8k")
        return LLMConfig(
            provider=f"openai/{model}",
            api_token=token,
            base_url=base,
        )
    except Exception:
        return None
