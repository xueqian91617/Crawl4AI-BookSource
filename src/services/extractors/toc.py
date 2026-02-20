"""
Step 5: TOC extractor. Chapter name, link, order.
"""
from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger(__name__)


async def extract_toc(url: str, crawler_result: Any) -> dict[str, Any]:
    """
    Extract table-of-contents rules: chapter name, link, order.
    """
    return {
        "chapter_list_selector": ".chapter-list a",
        "chapter_name_selector": "@text",
        "chapter_link_selector": "@href",
    }
