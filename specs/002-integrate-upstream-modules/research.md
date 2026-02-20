# Research: Integrate Upstream Book-Source Modules

**Feature**: 002-integrate-upstream-modules  
**Date**: 2026-02-15

## 1. Upstream Analysis Document Structure

**Task**: How to structure the analysis document that lists crawl4ai and legado modules relevant to book source generation and maps them to the six-module flow.

**Decision**: Use a single markdown document (e.g. `upstream-analysis.md`) under `specs/002-integrate-upstream-modules/` or `docs/`, with sections:

- **Crawl4AI**: For each relevant area (crawler, extraction, config, LLM), list paths under `github/crawl4ai` (e.g. `crawl4ai/extraction_strategy.py`, `AsyncWebCrawler`, `BrowserConfig`), brief role, and which of the six modules (basic info, search, discovery, detail, toc, content) or Legado output it supports.
- **Legado**: List paths under `github/legado` that define book source structure or rule types (e.g. `modules/web/src/source.d.ts`, `config/bookSourceEditConfig.ts`), brief role, and mapping to our output fields (bookSourceType, ruleSearch, ruleBookInfo, etc.).
- **Mapping table**: Rows = six modules + Legado output; columns = Crawl4AI components, Legado components, and project components (e.g. `src/services/extractors/*`, `src/services/legado_serializer.py`).
- **Reference versions**: Document the clone commit or date used for analysis and how to update clones (e.g. `github/README.md`).

**Rationale**: Single document keeps the analysis discoverable and versioned; tables and path lists make it verifiable (reader can open the clone and confirm paths). Mapping to six modules satisfies FR-001 and acceptance scenarios.

**Alternatives considered**: Multiple files per upstream repo (rejected to avoid fragmentation); automated extraction from clones (deferred—manual curation sufficient for one analysis).

---

## 2. Schema and Rule Grammar Alignment

**Task**: How to align the project's book source output with Legado definitions and source.html rule grammar.

**Decision**:

- **Field names and structure**: Use Legado's book source type definitions as authoritative (e.g. from `source.d.ts` / `bookSourceEditConfig.ts` or [Legado rule tutorial](https://mgz0227.github.io/The-tutorial-of-Legado/Rule/source.html)). Compare current `src/models/book_source.py` and `src/services/legado_serializer.py` output against these; document any intentional differences in the analysis doc or a short "alignment" section in specs/002.
- **Rule string grammar**: Generated rule strings (selectors, regex, URL rules) MUST conform to source.html (Default, `@css:`, XPath, JSONPath, regex). Add or update contract tests (e.g. in `tests/contract/`) that validate sample rule strings against allowed forms; document the authoritative reference (source.html) in README or analysis doc.
- **No code copy**: Alignment is done by changing our models/serializer and docs, not by copying Legado or Crawl4AI code into the repo.

**Rationale**: source.html is the maintained, human-readable spec for Legado rule syntax; Legado repo provides field names and structure. Contract tests give a regression check for rule grammar.

**Alternatives considered**: Validating every generated rule string at runtime against a full grammar (rejected as out of scope; contract tests and documentation suffice).

---

## 3. Crawl4AI Process Visibility and Key-Step Logging

**Task**: How to ensure the Crawl4AI crawl/analysis process is fully visible and key steps emit logs (FR-007, SC-005).

**Decision**:

- **Visibility**: Rely on existing constitution (VI) and 001 design: Crawl4AI runs with `BrowserConfig(headless=False)` for analysis so the browser is visible. 002 does not change this; the analysis document will describe where and how Crawl4AI is invoked (e.g. `src/services/crawl_config.py`, `src/services/pipeline.py`) so that visibility is traceable.
- **Key-step logs**: Ensure the pipeline (and any extractors) emit structured logs at: (1) URL fetched / module started, (2) module finished (e.g. basic info, search, …), (3) selector or rule extracted, (4) rule or JSON written. Use the existing `src/lib/logging.py` or equivalent; log levels and format should allow operators to inspect runs and optimize. Document the log points in the analysis doc or quickstart so developers know where to look.

**Rationale**: Constitution already requires visible mode; 002 adds the explicit requirement for key-step logs. Reusing existing logging keeps the change minimal and consistent with 001.

**Alternatives considered**: Separate "trace" file in systemout/ (optional later); no new logging (rejected—FR-007 requires key-step logs).

---

## 4. Where to Place the Analysis Document

**Task**: Designated location for the analysis artifact (FR-002).

**Decision**: Prefer `specs/002-integrate-upstream-modules/upstream-analysis.md` so it lives with the feature spec and plan. If the team prefers a single docs tree, add `docs/upstream-analysis.md` and link from specs/002; both are versioned and discoverable. Plan and README will state the chosen path.

**Rationale**: Same repo, versioned; either under specs (feature-scoped) or docs (project-wide) is acceptable. Specs keep 002 deliverables together.

**Alternatives considered**: Wiki or external doc (rejected—prefer in-repo for versioning and CI).

---

## 5. Dependencies and Clone State

**Task**: How to document clone state and absence of clones (FR-006).

**Decision**: In the analysis document (or its header), state: "Analysis performed against github/crawl4ai and github/legado as of [date/commit]." Link to `github/README.md` for how to obtain or update clones. The main program MUST run without clones (pip-only Crawl4AI; Legado rules from source.html and public docs). If clones are missing, the analysis doc can still be written from prior knowledge and source.html; document "Clone state: not required for runtime; required for re-running analysis."

**Rationale**: Meets FR-006 and edge case (clones missing). Keeps runtime dependency only on pip and published references.

---

---

## 6. Reference Corpus and Compare Workflow (FR-009, FR-010)

**Task**: How to use `github/bookSource.json` as a reference corpus and define "compare" (structure + selector diff) for tuning the generator.

**Decision**:

- **Corpus**: `github/bookSource.json` is the reference: network-collected, working Legado sources. The system SHALL support running the generator for each entry (or a subset, e.g. first 100); match by `bookSourceUrl` or normalized domain to the generated output.
- **Structure alignment**: Pass/fail is based on presence of the same rule* and core fields (ruleSearch, ruleBookInfo, ruleToc, ruleContent, ruleExplore) in generated vs reference. Automated pass/fail MAY be structure-only.
- **Selector-level comparison**: For each field present in both generated and reference, the system SHALL support producing a diff (e.g. ruleToc.chapterList: generated value vs reference value). This diff is **input for optimization**, not a hard pass/fail gate. Output can be a report file under systemout/ (e.g. `{domain}_compare_report.txt` or JSON with per-field generated/reference/diff).
- **Batch**: Implementation MAY provide a script or CLI mode (e.g. `--batch N` or `--from-bookSource N`) that loads up to N entries from bookSource.json, runs the generator for each URL, and writes per-site book source + optional compare report. Initial scope: first 100 entries.

**Rationale**: Clarification B (structure + selector comparison) is encoded in FR-010; research consolidates how to implement it without blocking on full Legado runtime checks.

**Alternatives considered**: Automated Legado runtime check (deferred—complex; structure + diff sufficient for tuning); no batch (rejected—FR-009 requires workflow over entries).

---

## 7. Search Module Refinement: Multi-Site Search Box Crawl (FR-011)

**Task**: How to implement crawling multiple e-book sites to extract search box links, support multiple URL patterns, and produce Legado searchUrl + structured data as a dedicated batch mode.

**Decision**:

- **Entry point**: Expose a **dedicated batch command or mode** (e.g. `--search-only` or subcommand like `search-only`) in the CLI. Input: site list (e.g. from file) or first N entries from `github/bookSource.json` (using existing `book_source_corpus.load_corpus(max_entries=N)` and `get_book_source_url(entry)`). No full six-module pipeline—only Crawl4AI crawl of each site’s root (or known homepage) and extraction of search form/URL.
- **Extraction**: Use Crawl4AI to fetch each site; from the crawled content (e.g. markdown or DOM), detect search forms: `<form action="...">`, `<input name="q">` / `name="keyword"` / `name="searchkey"`, links containing search paths. Parse form method (GET/POST), action URL, and input names. If **no** search box detected or **multiple** forms found: **skip** outputting searchUrl for that site; **record** in the output JSON and log a marker (e.g. `"status": "not_detected"` or `"status": "multiple_forms"`) for later manual follow-up (FR-011 + Edge Case).
- **URL normalization**: Map extracted URLs to Legado placeholders: keyword param → `{{key}}`, page param → `{{page}}`. Support common patterns: GET with `q`, `keyword`, `searchkey`, `wd`; POST form action; path-style or query-string. Output template must be a single string usable as Legado `searchUrl` (e.g. `https://site.com/search?keyword={{key}}&page={{page}}`).
- **Output artifact**: Persist under `systemout/` a single JSON file (e.g. `search_only_batch_result.json`) containing: for each site (keyed by domain or bookSourceUrl), (1) `searchUrl` (Legado template string or null if skipped), (2) structured data: `form_action`, `method`, `param_keyword`, `param_page` (if any), and `status` (e.g. `ok`, `not_detected`, `multiple_forms`). Human-readable and comparable with reference searchUrl in bookSource.json.
- **Scale**: Support **10–50 sites per run** (configurable N). Reuse existing corpus loading; optional rate limiting or sequential crawl to avoid overload.

**Rationale**: Dedicated mode keeps the full six-module flow unchanged and allows iterative tuning of search extraction across many sites. Skip-and-record avoids polluting output with wrong guesses. JSON output supports both programmatic use and manual comparison with reference book sources.

**Alternatives considered**: Integrating into the existing single-URL pipeline (rejected—spec chose dedicated batch mode); outputting only Legado searchUrl without structured data (rejected—spec requires both for review and comparison).

---

## Summary Table

| Topic | Decision | Outcome |
|-------|----------|---------|
| Analysis doc structure | Single markdown, Crawl4AI + Legado sections, mapping table, reference versions | research.md + plan; doc in Phase 1 |
| Schema/rule alignment | Legado types + source.html; contract tests for rule grammar; document differences | data-model/contracts + analysis doc |
| Visibility & logging | Visible browser (existing); key-step logs in pipeline/extractors; document log points | Plan + analysis doc; implementation in tasks |
| Doc location | specs/002/upstream-analysis.md (or docs/) | FR-002 satisfied |
| Clone state | Document in analysis; runtime does not require clones | FR-006 satisfied |
| Reference corpus & compare | bookSource.json as corpus; structure alignment for pass/fail; selector diff for tuning; optional batch (e.g. first 100) | FR-009, FR-010; compare-workflow contract; data-model + quickstart |
| Search module (FR-011) | Dedicated --search-only batch; Crawl4AI per site; extract form/URL; normalize to {{key}}/{{page}}; output searchUrl + structured JSON; skip+record for no/multiple forms; 10–50 sites/run | research §7; data-model Search module output; contract search-only-batch; quickstart |
