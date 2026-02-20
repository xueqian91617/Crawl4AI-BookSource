"""
Per-site record for search-only batch output (FR-011, data-model entity 7).
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class SearchOnlySiteResult:
    """
    One site's result from search-only batch: Legado searchUrl template (or null)
    and structured data for review/comparison.
    """
    domain: str = ""
    search_url: str | None = None
    form_action: str = ""
    method: str = "GET"
    param_keyword: str = ""
    param_page: str | None = None
    status: str = "ok"  # ok | not_detected | multiple_forms

    def to_dict(self) -> dict:
        """Serialize for JSON output (contract search-only-batch)."""
        return {
            "domain": self.domain,
            "searchUrl": self.search_url,
            "form_action": self.form_action,
            "method": self.method,
            "param_keyword": self.param_keyword,
            "param_page": self.param_page,
            "status": self.status,
        }
