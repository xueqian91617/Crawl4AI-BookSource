# Implementation Plan: Integrate Upstream Book-Source Modules

**Branch**: `002-integrate-upstream-modules` | **Date**: 2026-02-15 | **Spec**: [spec.md](./spec.md)  
**Input**: Feature specification from `specs/002-integrate-upstream-modules/spec.md`

## Summary

Integrate book-source–related modules from **github/crawl4ai** and **github/legado** via documentation and structure alignment (no embedding of upstream code). Core capability: deep crawl and site analysis via **Crawl4AI + 月之暗面 (Moonshot) API**; use **github/bookSource.json** as a reference corpus for compare and tuning. **Search module refinement (FR-011)**: Add a dedicated batch command/mode (e.g. `--search-only`) that crawls multiple e-book sites (10–50 per run) with Crawl4AI to extract search box links; output per-site Legado searchUrl templates and structured data (form action, param names, method), persisted as JSON under systemout/ for review and comparison. Support multiple URL patterns (GET/POST, various param names) and normalize to Legado placeholders (`{{key}}`, `{{page}}`). When a site has no detectable search box or multiple forms, skip and record in log/output.

## Technical Context

**Language/Version**: Python 3.11+  
**Primary Dependencies**: Crawl4AI (pip, ≥0.7.0), python-dotenv; optional LLM (Moonshot/OpenAI/Anthropic)  
**Storage**: File-based only. Output under `systemout/` (book source JSON, validation logs, compare reports, search-only batch JSON). Reference corpus: `github/bookSource.json` (read-only).  
**Testing**: pytest; contract tests under `tests/contract/`; integration under `tests/integration/`  
**Target Platform**: Cross-platform CLI (Windows, Linux, macOS)  
**Project Type**: Single Python project (CLI + pipeline + extractors)  
**Performance Goals**: Single-site run: crawl + extract + JSON in minutes; search-only batch: 10–50 sites per run; batch compare over first N entries configurable (e.g. sequential or limited concurrency).  
**Constraints**: Crawl4AI via pip only (no embedded upstream source); Legado output MUST conform to source.html and bookSource.json shape; all generated artifacts under systemout/.  
**Scale/Scope**: 10–50 sites per search-only run; initial compare iteration over first 100 entries in bookSource.json.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Legado Output Compliance | PASS | Generated book source and searchUrl templates conform to Legado; search-only output includes Legado searchUrl template per site. |
| II. Crawl4AI as Core Engine | PASS | Crawl and extraction use Crawl4AI (AsyncWebCrawler, BrowserConfig); search-only batch uses same engine for search-box extraction. |
| III. Six-Module Flow | PASS | Search-only mode runs only the search extraction step; it does not reorder or skip the six modules for the full pipeline—it is a separate entry point. |
| IV. CLI & Deterministic Output | PASS | CLI remains primary interface; search-only adds a dedicated mode/subcommand; output paths deterministic (systemout/). |
| V. Resilience & Fallback | PASS | No search box / multiple forms: skip and record (log + output marker); exceptions and key-step logs required. |
| VI. Crawl4AI Visual Analysis | PASS | Visible mode for analysis runs; search-only batch MAY run headless for automation but visibility option retained. |
| VII. systemout/ | PASS | All generated artifacts (book source, validation log, compare report, search-only batch JSON) under systemout/. |
| Governance (pip, no embed) | PASS | Crawl4AI via pip only; no embedding of github/crawl4ai or github/legado in main program path. |

**No violations.** Search-only batch is an additional mode that does not replace the six-module flow.

## Project Structure

### Documentation (this feature)

```text
specs/002-integrate-upstream-modules/
├── plan.md              # This file
├── research.md          # Phase 0 (includes search module research)
├── data-model.md        # Phase 1 (includes Search module crawl output entity)
├── quickstart.md        # Phase 1 (includes search-only commands)
├── contracts/            # analysis-document, compare-workflow, rule-grammar-reference, search-only-batch
└── tasks.md             # Phase 2 (/speckit.tasks)
```

### Source Code (repository root)

```text
src/
├── models/              # book_source, validation_log
├── services/            # pipeline, extractors (basic_info, search, discovery, detail, toc, content), legado_serializer, book_source_corpus, compare, crawl_config
├── cli/                 # main (single URL, --batch, --search-only when implemented)
└── lib/                 # paths, logging, llm_config

tests/
├── contract/
├── integration/
└── unit/

systemout/               # All generated artifacts (default output dir)
github/                   # bookSource.json, optional clones (crawl4ai, legado)
```

**Structure Decision**: Single project. Search-only batch is implemented as a new CLI mode or subcommand in `src/cli/main.py`, reusing `src/services/extractors/search.py` and Crawl4AI; output written under `systemout/` per constitution.

## Complexity Tracking

No constitution violations requiring justification.
