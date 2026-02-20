# Upstream Analysis: Crawl4AI and Legado

**Feature**: 002-integrate-upstream-modules  
**Purpose**: Identify and describe book-source–related modules in github/crawl4ai and github/legado and map them to the project's six-module flow and Legado output (FR-001, FR-002).

---

## 1. Crawl4AI modules

Paths under `github/crawl4ai` (or the installed package) relevant to book source generation. The project uses Crawl4AI **via pip only**; the clone is for reference.

| Path / component | Role | Six modules / Legado output |
|------------------|------|-----------------------------|
| `AsyncWebCrawler` | Core async crawler; orchestrates fetch, scrape, and extraction. Used in `src/services/pipeline.py` via `from crawl4ai import AsyncWebCrawler`. | All: single crawl provides markdown/metadata for all six extractors. |
| `CrawlerRunConfig` | Run-time config (e.g. extraction strategy, timeouts). Used in pipeline to set `extraction_strategy`. | All. |
| `BrowserConfig` | Browser and visibility (headless vs visible). Used in `src/services/crawl_config.py`. | All (visible mode for analysis per constitution VI). |
| `LLMExtractionStrategy` / `ExtractionStrategy` | LLM-assisted extraction; chunks page content and calls LLM for structure/selectors. Used when `MOONSHOT_API_KEY` (or other LLM) is set. | All: improves quality of inferred selectors for search, detail, toc, content. |
| Crawl4AI extraction / content filtering | Content scraping and optional filters (e.g. relevant content). | Detail, TOC, content (clean HTML/markdown for rule inference). |

**Currently used**: AsyncWebCrawler, CrawlerRunConfig, BrowserConfig, LLMExtractionStrategy (when configured).  
**Recommended extension**: Deeper use of extraction result (e.g. structured schema from LLM) to fill ruleSearch/ruleBookInfo/ruleToc/ruleContent per field; optional BM25 or content filters for long pages.

---

## 2. Legado modules

Paths under `github/legado` that define book source structure or rule types. The project does **not** import Legado code; it uses Legado as format and rule reference.

| Path / concept | Role | Mapping to output fields |
|----------------|------|---------------------------|
| [Legado 书源规则 source.html](https://mgz0227.github.io/The-tutorial-of-Legado/Rule/source.html) | Authoritative rule grammar (Default, @css:, XPath, JSONPath, regex). | All rule strings (ruleSearch, ruleBookInfo, ruleToc, ruleContent, ruleExplore). |
| `modules/web/src` (e.g. source types) | Book source type definitions (TypeScript). | bookSourceType, bookSourceUrl, searchUrl, ruleSearch, ruleBookInfo, ruleToc, ruleContent, ruleExplore, exploreUrl. |
| `bookSourceEditConfig` / edit UI | Defines which fields are editable and how. | Same field set as above; our output aligns with importable book source JSON. |
| `github/bookSource.json` | Real-world collection of working book sources (format reference). | Field set and structure; generated output consistent with this format. |

**Output alignment**: The project's `src/models/book_source.py` and `src/services/legado_serializer.py` produce ruleSearch, ruleBookInfo, ruleToc, ruleContent, ruleExplore (and exploreUrl, searchUrl) to match this structure.

---

## 3. Mapping table

| Step / output | Crawl4AI components | Legado components | Project components |
|---------------|---------------------|-------------------|--------------------|
| Basic info | AsyncWebCrawler (markdown/metadata) | — | `src/services/extractors/basic_info.py` |
| Search | Same crawl; LLMExtractionStrategy can infer search form/URL | — | `src/services/extractors/search.py`, ruleSearch in serializer |
| Discovery | Same crawl | — | `src/services/extractors/discovery.py`, ruleExplore, exploreUrl |
| Book detail | Same crawl; LLM can infer selectors | ruleBookInfo fields | `src/services/extractors/detail.py`, `legado_serializer._build_rule_book_info` |
| TOC | Same crawl | ruleToc fields | `src/services/extractors/toc.py`, `legado_serializer._build_rule_toc` |
| Content | Same crawl | ruleContent fields | `src/services/extractors/content.py`, `legado_serializer._build_rule_content` |
| Legado output | — | source.html, bookSource schema | `src/models/book_source.py`, `src/services/legado_serializer.py` |

---

## 4. Reference versions and clones

- **Analysis as of**: 2026-02-18. Clone state: optional for analysis; **not required for runtime**.
- **Obtain/update clones**: See [github/README.md](../../github/README.md). Commands: `cd github/crawl4ai && git pull`; `cd github/legado && git pull`.
- **Runtime**: The main program runs **without** the github/ clones. Crawl4AI is used via `pip install crawl4ai`; Legado is referenced via [source.html](https://mgz0227.github.io/The-tutorial-of-Legado/Rule/source.html) and public docs. Clones are for documentation and local analysis only (FR-006).
- **FR-008 (LLM when configured)**: Satisfied by the existing pipeline and `src/lib/llm_config.py`: when `MOONSHOT_API_KEY` (or `OPENAI_API_KEY` / `ANTHROPIC_API_KEY`) is set, Crawl4AI can use LLMExtractionStrategy for deep analysis; otherwise shallow extraction only. Owned by 001/pipeline.

---

## 5. Key-step log points (FR-007)

Emitted in `src/services/pipeline.py` (and referenced in quickstart):

- **URL fetched**: `logger.info("url_fetched url=%s", url)` after crawl.
- **Module started**: `logger.info("module_start module=...", module=basic_info|search|...)`.
- **Module finished**: `logger.info("module_finished module=... extract=%s", _summary(data))`.
- **Selector/rule extracted**: Per-module `_summary(data)` in module_finished; legado_serializer logs `rule_built ruleBookInfo=... ruleToc=...`.
- **Rule/JSON written**: CLI writes to systemout/ and logs path (e.g. "Book source: ... systemout/..._legado_source.json").

---

## 6. Schema alignment (FR-003)

- **Output**: `src/models/book_source.py` and `src/services/legado_serializer.py` produce the same field names and structure as Legado: bookSourceType, bookSourceName, bookSourceUrl, searchUrl, exploreUrl, ruleSearch, ruleBookInfo, ruleToc, ruleContent, ruleExplore. When structured rule* dicts are present, flat bookInfo/toc/content are omitted; when absent, flat strings are emitted for backward compatibility.
- **Intentional differences**: None. Rule strings (selectors, regex) MUST conform to [source.html](https://mgz0227.github.io/The-tutorial-of-Legado/Rule/source.html); format reference is `github/bookSource.json`.

---

## 7. Adoptions (FR-005)

- **Crawl4AI LLMExtractionStrategy**: Used in `src/services/pipeline.py` when Moonshot (or other LLM) API key is configured; see §1 Crawl4AI modules. Traceable to Crawl4AI extraction strategy API.
- **Legado rule\* structure**: `src/models/book_source.py` holds rule_search, rule_book_info, rule_toc, rule_content, rule_explore; `src/services/legado_serializer.py` builds them from extractor output and exports as ruleSearch, ruleBookInfo, ruleToc, ruleContent, ruleExplore. Aligns with Legado book source schema and `github/bookSource.json` (see §2 Legado modules).
- **No upstream code embedded**: All references to github/crawl4ai and github/legado are in this document or in README/specs; `src/` imports only the installed `crawl4ai` package (pip). Verified for FR-004.
