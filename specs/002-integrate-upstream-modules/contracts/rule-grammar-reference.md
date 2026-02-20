# Contract: Legado Rule Grammar Reference

**Feature**: 002-integrate-upstream-modules  
**Purpose**: Authoritative reference for generated rule strings (FR-003, spec Clarifications).

## Authority

Generated book source **rule strings** (selectors, regex, URL rules) MUST conform to the syntax described in:

- **[Legado 书源规则说明 (source.html)](https://mgz0227.github.io/The-tutorial-of-Legado/Rule/source.html)**

## Allowed Rule Forms (Summary)

The following forms are recognized by Legado; generated rules MUST use these or document any exception:

| Form | Prefix / pattern | Use |
|------|------------------|-----|
| Default (Jsoup-style) | `@`-separated segments; class, id, tag, text, children; positions; text, href, src, html, etc. | General HTML extraction |
| CSS | `@css:` | CSS selectors |
| XPath | `@XPath:` or `//` | XPath expressions |
| JSONPath | `@json:` or `$.` | JSON APIs |
| Regex (AllInOne) | `:` at start | Search/discovery/toc lists |
| Regex (OnlyOne) | `##regex##replacement###` | Single match/replace |
| Regex (purify) | `##regex##replacement` | Chained replace |

## Validation

- Contract tests (e.g. in `tests/contract/`) MAY validate sample rule strings against allowed prefixes/patterns.
- Documentation and analysis document MUST reference source.html as the authoritative rule grammar.
- Any intentional deviation (e.g. unsupported or experimental form) MUST be documented.
