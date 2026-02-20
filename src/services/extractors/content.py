"""
Step 6: Content extractor. Body, prev/next, filters.
"""
from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger(__name__)


async def extract_content(url: str, crawler_result: Any) -> dict[str, Any]:
    """
    Extract chapter content rules: body selector, prev/next links, content filters.
    """
    return {
        "content_selector": "#content, .content",
        "prev_link_selector": "a.prev@href",
        "next_link_selector": "a.next@href",
        "filter_regex": "",
    }
