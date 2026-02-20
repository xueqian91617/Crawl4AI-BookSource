"""
Step 1: Basic info extractor. Site name, icon, intro, encoding, login need.
Uses Crawl4AI; output feeds next steps.
"""
from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger(__name__)


async def extract_basic_info(url: str, crawler_result: Any) -> dict[str, Any]:
    """
    Extract basic site info from root URL crawl.
    Returns dict with name, icon, intro, encoding, login_required (or similar).
    """
    # Placeholder: real implementation would parse crawler_result (e.g. markdown/HTML)
    # and use LLM or heuristics for name, icon, intro, encoding, login detection.
    name = crawler_result.get("metadata", {}).get("title", "") if isinstance(crawler_result, dict) else ""
    if not name and hasattr(crawler_result, "metadata"):
        name = getattr(crawler_result.metadata, "title", "") or url
    return {
        "name": name or url,
        "icon": "",
        "intro": "",
        "encoding": "utf-8",
        "login_required": False,
    }
