"""
Contract test: Legado JSON required fields (bookSourceType, name, url, searchUrl, bookInfo, toc, content, discovery).
"""
import json
import pytest
from src.models.book_source import BookSource


REQUIRED_TOP_LEVEL = [
    "bookSourceType",
    "bookSourceName",
    "bookSourceUrl",
    "searchUrl",
    "bookInfo",
    "toc",
    "content",
    "exploreUrl",
]


def test_legado_dict_has_required_fields():
    """BookSource.to_legado_dict() must include all required Legado fields."""
    bs = BookSource(
        name="Test",
        url="https://example.com",
        search_url="https://example.com/search?q={{key}}",
        book_info="",
        toc="",
        content="",
        discovery="",
    )
    d = bs.to_legado_dict()
    for key in REQUIRED_TOP_LEVEL:
        assert key in d, f"Missing required field: {key}"


def test_legado_json_is_array_of_one():
    """Legado common format is array of one book source object."""
    from src.services.legado_serializer import to_legado_json

    bs = BookSource(name="A", url="https://a.com", search_url="", book_info="", toc="", content="", discovery="")
    raw = to_legado_json(bs)
    data = json.loads(raw)
    assert isinstance(data, list)
    assert len(data) == 1
    obj = data[0]
    for key in REQUIRED_TOP_LEVEL:
        assert key in obj, f"Missing required field in JSON: {key}"
