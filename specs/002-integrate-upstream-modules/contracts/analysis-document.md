# Contract: Upstream Analysis Document

**Feature**: 002-integrate-upstream-modules  
**Purpose**: Define the required structure of the analysis document (FR-001, FR-002).

## Required Sections

The document MUST contain the following sections (or equivalent headings). Order may vary.

1. **Crawl4AI modules**
   - List of paths under `github/crawl4ai` relevant to book source generation (e.g. extraction, crawler config, content filters).
   - For each: path, brief role, and which of the six modules (basic info, search, discovery, detail, toc, content) or Legado output it supports.
   - The document MUST record which Crawl4AI features are currently used and at least one recommended extension point for deepening usage (e.g. extraction strategy or config option).

2. **Legado modules**
   - List of paths under `github/legado` that define book source structure or rule types (e.g. source.d.ts, bookSourceEditConfig).
   - For each: path, brief role, and mapping to output fields (e.g. bookSourceType, ruleSearch, ruleBookInfo, ruleToc, ruleContent, ruleExplore).

3. **Mapping table**
   - Rows: six modules + Legado output (or equivalent).
   - Columns: Crawl4AI components, Legado components, project components (e.g. `src/services/extractors/*`, `src/services/legado_serializer.py`).
   - Enables a reader to see which upstream and project parts support each step.

4. **Reference versions and clones**
   - Date or commit of analysis (e.g. "Analysis as of YYYY-MM-DD" or "clones at commit … / tag"); include commit hash or tag when available so the clone state is reproducible (FR-006).
   - How to obtain or update clones (link to `github/README.md` or equivalent).
   - Statement that the main program does not require clones at runtime (pip-only Crawl4AI; Legado rules from source.html/public docs).

## Optional Sections

- **Key-step log points**: Where the pipeline and extractors emit logs (URL fetched, module started/finished, selector extracted, rule written) for optimization (FR-007).
- **Intentional differences**: Any deliberate deviations from Legado field names or structure, with rationale.
- **Consistency with github/bookSource.json**: Note on how generated output aligns with the field set and structure of `github/bookSource.json` (format reference).

## Acceptance

- A reader can verify each listed path exists in the upstream clone (when present) and understand its role and mapping (spec acceptance scenarios).
- The document is versioned and discoverable under `specs/002-integrate-upstream-modules/` or `docs/` (FR-002).
