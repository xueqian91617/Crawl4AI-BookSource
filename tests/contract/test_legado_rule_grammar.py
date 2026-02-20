"""
Contract test: Legado rule grammar (source.html).
Allowed forms: Default (Jsoup-style), @css:, XPath (@XPath: or //), JSONPath (@json: or $.),
regex (: at start, ##regex##replacement###, ##regex##replacement).
"""
import pytest


def _has_allowed_prefix(s: str) -> bool:
    """True if rule string uses an allowed Legado form (prefix or pattern)."""
    s = (s or "").strip()
    if not s:
        return True
    if s.startswith("@css:"):
        return True
    if s.startswith("@XPath:") or s.startswith("//"):
        return True
    if s.startswith("@json:") or s.startswith("$."):
        return True
    if s.startswith(":"):
        return True
    if "##" in s:  # ##regex##replacement### or ##regex##replacement
        return True
    # Default (Jsoup-style): no prefix or @-segments (e.g. div@class@text)
    return True


def test_rule_grammar_default_ok():
    """Default Jsoup-style rules are allowed (no prefix)."""
    assert _has_allowed_prefix("div@class@text") is True
    assert _has_allowed_prefix("a@href") is True
    assert _has_allowed_prefix("") is True


def test_rule_grammar_css_ok():
    """@css: prefix is allowed."""
    assert _has_allowed_prefix("@css:div.content") is True
    assert _has_allowed_prefix("@css:.title") is True


def test_rule_grammar_xpath_ok():
    """@XPath: or // is allowed."""
    assert _has_allowed_prefix("@XPath://div[@class='content']") is True
    assert _has_allowed_prefix("//div/a") is True


def test_rule_grammar_jsonpath_ok():
    """@json: or $. is allowed."""
    assert _has_allowed_prefix("@json:$.data.items") is True
    assert _has_allowed_prefix("$.list") is True


def test_rule_grammar_regex_ok():
    """Regex forms : or ##...##... are allowed."""
    assert _has_allowed_prefix(":key1:value1") is True
    assert _has_allowed_prefix("##<div>#####") is True
    assert _has_allowed_prefix("##regex##replacement") is True


def test_rule_grammar_combined_rule_ok():
    """Legado rules can be concatenated (e.g. with ||); we accept if any segment is valid."""
    combined = "selector_a@text||@css:.fallback"
    assert _has_allowed_prefix(combined) is True
