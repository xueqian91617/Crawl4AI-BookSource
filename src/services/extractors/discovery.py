"""
Step 3: Discovery extractor. Categories, carousel, recommend.
"""
from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger(__name__)


async def extract_discovery(url: str, crawler_result: Any) -> dict[str, Any]:
    """
    Extract discovery/explore rules: categories, carousel, recommend selectors.
    """
    return {
        "explore_url": "",
        "category_list_selector": "",
        "carousel_selector": "",
        "recommend_selector": "",
    }
