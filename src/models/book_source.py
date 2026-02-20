"""
Legado book source model. Structure for JSON output conforming to Legado spec.
See: https://mgz0227.github.io/The-tutorial-of-Legado/Rule/source.html
Supports both flat rules (bookInfo/toc/content) and structured rules (ruleBookInfo/ruleToc/ruleContent/ruleSearch/ruleExplore).
Output aligns with github/bookSource.json single-entry format (see contracts/legado-output-field-diff.md).
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any


@dataclass
class BookSource:
    """
    Legado-compliant book source (one per run).
    Core: bookSourceType, name, url, searchUrl.
    Flat rules: bookInfo, toc, content, exploreUrl (legacy string format).
    Structured rules: ruleSearch, ruleBookInfo, ruleToc, ruleContent, ruleExplore (preferred, matches reference sources).
    """

    book_source_type: int = 0
    name: str = ""
    url: str = ""
    search_url: str = ""
    book_info: str = ""
    toc: str = ""
    content: str = ""
    discovery: str = ""
    # Structured rules (Legado rule* objects, preferred when available)
    rule_search: dict[str, str] = field(default_factory=dict)
    rule_book_info: dict[str, str] = field(default_factory=dict)
    rule_toc: dict[str, str] = field(default_factory=dict)
    rule_content: dict[str, str] = field(default_factory=dict)
    rule_explore: dict[str, str] = field(default_factory=dict)
    # Optional per Legado spec
    header: dict[str, Any] = field(default_factory=dict)
    variables: list[Any] = field(default_factory=list)
    filters: list[Any] = field(default_factory=list)
    extra: dict[str, Any] = field(default_factory=dict)

    def to_legado_dict(self) -> dict[str, Any]:
        """Export as dict for Legado import (array of one object). Aligns with bookSource.json format."""
        now_ms = int(time.time() * 1000)
        d: dict[str, Any] = {
            "bookSourceType": self.book_source_type,
            "bookSourceName": self.name,
            "bookSourceUrl": self.url,
            "searchUrl": self.search_url,
            "exploreUrl": self.discovery,
            "bookSourceComment": "",
            "bookSourceGroup": "",
            "bookUrlPattern": "",
            "customOrder": 0,
            "enabled": True,
            "enabledCookieJar": False,
            "enabledExplore": True,
            "lastUpdateTime": now_ms,
            "respondTime": 0,
            "weight": 0,
        }
        # FR-010/SC-006: Always emit full rule* structure (empty {} when no data) per bookSource.json.
        d["ruleSearch"] = self.rule_search if self.rule_search else {}
        d["ruleBookInfo"] = self.rule_book_info if self.rule_book_info else {}
        d["ruleToc"] = self.rule_toc if self.rule_toc else {}
        d["ruleContent"] = self.rule_content if self.rule_content else {}
        d["ruleExplore"] = self.rule_explore if self.rule_explore else {}
        if not self.rule_book_info:
            d["bookInfo"] = self.book_info
        if not self.rule_toc:
            d["toc"] = self.toc
        if not self.rule_content:
            d["content"] = self.content
        if self.header:
            d["header"] = self.header
        if self.variables:
            d["variable"] = self.variables
        if self.filters:
            d["filter"] = self.filters
        for k in (
            "bookSourceComment", "bookSourceGroup", "bookUrlPattern", "customOrder",
            "enabled", "enabledCookieJar", "enabledExplore", "lastUpdateTime", "respondTime", "weight",
        ):
            if k in self.extra:
                d[k] = self.extra[k]
        for k, v in self.extra.items():
            if k not in d:
                d[k] = v
        return d
