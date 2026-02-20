"""
Load reference book sources from github/bookSource.json for batch/compare and optional augment.
"""
from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from src.lib.paths import get_repo_root

logger = logging.getLogger(__name__)

CORPUS_PATH = "github/bookSource.json"


def _corpus_file() -> Path:
    return get_repo_root() / CORPUS_PATH


def load_corpus(max_entries: int | None = None) -> list[dict[str, Any]]:
    """
    Load book source entries from github/bookSource.json.
    Returns at most max_entries (or all if max_entries is None).
    """
    path = _corpus_file()
    if not path.exists():
        logger.warning("corpus_not_found path=%s", path)
        return []
    try:
        raw = path.read_text(encoding="utf-8")
        data = json.loads(raw)
    except (json.JSONDecodeError, OSError) as e:
        logger.warning("corpus_load_error path=%s error=%s", path, e)
        return []
    if not isinstance(data, list):
        return []
    entries = data[:max_entries] if max_entries is not None else data
    logger.info("corpus_loaded path=%s count=%s", path, len(entries))
    return entries


def get_book_source_url(entry: dict[str, Any]) -> str | None:
    """Extract book source URL from a corpus entry (bookSourceUrl)."""
    url = entry.get("bookSourceUrl") or entry.get("bookSourceURL")
    if not url or not isinstance(url, str):
        return None
    return url.strip()


def domain_from_url(url: str) -> str:
    """
    Return host (domain) from URL, without fragment or path.
    e.g. https://www.example.com/path#hash -> www.example.com
    """
    if not url:
        return ""
    url = url.split("#")[0].strip()
    if "://" not in url:
        url = "https://" + url
    try:
        parsed = urlparse(url)
        host = (parsed.netloc or parsed.path or "").split("/")[0]
        return host.lower() or ""
    except Exception:
        return url.replace("https://", "").replace("http://", "").strip("/").split("/")[0]


def find_reference_by_domain(domain: str) -> dict[str, Any] | None:
    """
    Find first corpus entry whose bookSourceUrl domain matches the given domain.
    Used to augment searchUrl/exploreUrl from reference when generating a book source.
    """
    entries = load_corpus(max_entries=None)
    target = domain.lower()
    for ent in entries:
        u = get_book_source_url(ent)
        if not u:
            continue
        if domain_from_url(u) == target:
            return ent
    return None
