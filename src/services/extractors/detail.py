"""
Step 4: Detail extractor. Title, author, cover, intro, toc link.
"""
from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger(__name__)


async def extract_detail(url: str, crawler_result: Any) -> dict[str, Any]:
    """
    Extract book detail page rules: title, author, cover, intro, toc link.
    """
    return {
        "title_selector": "h1.title",
        "author_selector": ".author",
        "cover_selector": ".cover img@src",
        "intro_selector": ".intro",
        "toc_link_selector": "a.toc@href",
    }
