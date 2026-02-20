# Data Model: Integrate Upstream Book-Source Modules

**Feature**: 002-integrate-upstream-modules  
**Date**: 2026-02-15

## Overview

002 is primarily a documentation and alignment feature. It does not introduce new persistent storage or runtime data stores. The artifacts are: (1) the upstream analysis document, (2) alignment criteria and optional diffs for the existing book source and validation log models, (3) key-step log events (existing pipeline, clarified structure).

## Entities

### 1. Upstream Analysis Document

A single markdown artifact that identifies and describes book-source-related modules in `github/crawl4ai` and `github/legado` and maps them to the project's six-module flow and Legado output.

**Logical structure** (from research and FR-001):

| Section / concept | Description | Validation |
|-------------------|-------------|------------|
| Crawl4AI modules | Paths, roles, and which of the six modules or Legado output they support | Each path exists under github/crawl4ai (when clone present) |
| Legado modules | Paths, roles, and mapping to output fields (e.g. bookSourceType, ruleSearch) | Each path exists under github/legado (when clone present) |
| Mapping table | Rows = six modules + Legado output; columns = Crawl4AI, Legado, project components | Table present; project components reference existing src/ paths |
| Reference versions | Clone commit or date; how to obtain/update clones | Documented; runtime does not require clones |

**Relationships**: Produced by 002; consumed by developers and stakeholders. Placed under `specs/002-integrate-upstream-modules/` or `docs/` (FR-002).

**State**: Immutable after publication; may be updated when upstream or project structure changes.

---

### 2. Book Source Schema (Alignment Target)

The existing book source (Legado JSON) produced by the project. 002 does not define a new schema; it defines alignment criteria.

**Alignment criteria** (from FR-003 and spec):

- Field names and structure MUST match Legado definitions (e.g. from source.d.ts, bookSourceEditConfig, or source.html).
- Generated rule strings MUST conform to [Legado rule grammar](https://mgz0227.github.io/The-tutorial-of-Legado/Rule/source.html) (Default, @css:, XPath, JSONPath, regex).
- Intentional differences MUST be documented (e.g. in analysis doc or alignment section).

**Relationships**: Existing entity in 001 (`src/models/book_source.py`, `src/services/legado_serializer.py`). 002 adds contract tests or docs that reference source.html and Legado types.

---

### 3. Validation Log and Key-Step Log Events

The existing validation log (per-module pass/fail) and the requirement for key-step logs (FR-007).

**Key-step log events** (minimal set to support optimization):

| Event type | Description | Example |
|------------|-------------|---------|
| URL fetched / module started | Crawl step began for a URL or module | "basic_info started", "fetching https://..." |
| Module finished | Step completed; optional selector or rule summary | "search finished", "selector: ..." |
| Selector / rule extracted | Extracted value for a module | "ruleSearch.bookList: ..." |
| Rule / JSON written | Output written to file or buffer | "legado_source written to systemout/..." |

**Relationships**: Implemented in `src/services/pipeline.py` and logging layer (`src/lib/logging.py`). Analysis document describes where these are emitted.

---

### 4. Crawl4AI and Legado Clones (Reference Only)

Not a stored entity in the application; directory trees under `github/crawl4ai` and `github/legado` for reference and analysis. No persistence; runtime does not depend on them (Crawl4AI via pip, Legado rules from source.html/public docs).

**Attributes**: Paths, optional commit/date for reproducibility. Documented in analysis doc and `github/README.md`.

---

### 5. Reference Corpus Entry (FR-009)

A single book source object from `github/bookSource.json`. Used as the reference when comparing generator output for the same site (matched by bookSourceUrl or normalized domain).

**Attributes**: Same shape as Legado book source (bookSourceType, bookSourceName, bookSourceUrl, searchUrl, ruleSearch, ruleBookInfo, ruleToc, ruleContent, ruleExplore, exploreUrl, etc.). Loaded in memory or streamed for batch runs; not persisted by the application.

**Relationships**: Input to compare workflow; one reference entry per site URL.

---

### 6. Compare Result / Selector Diff (FR-010)

Result of comparing a **generated** book source to a **reference** entry from the corpus.

**Structure alignment**: Boolean or list of missing/extra top-level keys (e.g. ruleSearch, ruleBookInfo). Used for automated pass/fail (structure-only).

**Selector-level diff**: For each rule* field present in both generated and reference, a tuple or record: `(field_path, generated_value, reference_value)` or a short diff summary. Used as input for tuning, not as a hard pass/fail.

**Output**: MAY be written under systemout/ (e.g. `{domain}_compare_report.txt` or `{domain}_compare_report.json`) with structure pass/fail and per-field diffs.

**Relationships**: Produced by a compare step (script or CLI mode); consumes generated BookSource and reference corpus entry.

---

### 7. Search Module Crawl Output (FR-011)

Artifact produced by the **search-only batch** mode: multi-site search box extraction without running the full six-module book source pipeline.

**Per-site record** (in the persisted JSON):

| Field | Type | Description |
|-------|------|-------------|
| domain / bookSourceUrl | string | Site identifier (from input or bookSource.json entry). |
| searchUrl | string \| null | Legado searchUrl template (e.g. `https://site.com/search?keyword={{key}}&page={{page}}`) or null if skipped. |
| form_action | string | Raw form action URL (before normalization). |
| method | string | "GET" or "POST". |
| param_keyword | string | Name of the keyword/search input (e.g. "keyword", "q"). |
| param_page | string \| null | Name of page param if present. |
| status | string | "ok", "not_detected", or "multiple_forms". |

**Aggregate**: One JSON file under systemout/ (e.g. `search_only_batch_result.json`) containing an array or object keyed by domain, with the above per-site records. Human-readable for review and comparison with reference searchUrl in bookSource.json.

**Validation**: searchUrl when present MUST use Legado placeholders `{{key}}` and optionally `{{page}}`. When status is "not_detected" or "multiple_forms", searchUrl SHALL be null and the record SHALL be present so follow-up or manual entry can be done.

**Relationships**: Input = site list or first N from bookSource.json (via book_source_corpus). Output consumed by developers for tuning and by compare workflow (optional: diff extracted searchUrl vs reference searchUrl).

---

## State Transitions

- **Analysis document**: Draft → Published → (optional) Updated when upstream or project changes.
- **Book source / validation log**: No state changes introduced by 002; alignment is a one-time or periodic verification against Legado and source.html.

---

## Validation Rules (Summary)

1. Analysis document MUST contain Crawl4AI section, Legado section, mapping table, and reference version/clone instructions (FR-001, FR-002, FR-006).
2. Generated book source MUST align with Legado field names and structure; rule strings MUST conform to source.html (FR-003).
3. Key-step logs MUST be emitted at the events above (FR-007).
4. No upstream code embedded; Crawl4AI via pip only (FR-004).
5. When compare is run: structure alignment SHALL be computed (same rule* and core fields); selector-level diff SHALL be produced for fields present in both (FR-010).
