# Quickstart: 002 Integrate Upstream Modules

**Feature**: 002-integrate-upstream-modules  
**Audience**: Developers and maintainers performing analysis and alignment.

## Prerequisites

- Repository with existing 001 implementation (CLI, pipeline, extractors, systemout/).
- Optional: Clones under `github/crawl4ai` and `github/legado` for analysis (see [github/README.md](../../github/README.md)). Runtime does not require them (Crawl4AI via pip).

## 1. Produce or Update the Analysis Document

1. Open or create the analysis document at `specs/002-integrate-upstream-modules/upstream-analysis.md` (or path chosen in plan).
2. Follow the [analysis document contract](contracts/analysis-document.md):
   - **Crawl4AI**: List paths under `github/crawl4ai` relevant to crawling/extraction; for each, state role and which of the six modules or Legado output it supports.
   - **Legado**: List paths under `github/legado` that define book source structure/rule types; map to output fields.
   - **Mapping table**: Rows = six modules + Legado output; columns = Crawl4AI, Legado, project components.
   - **Reference versions**: Document clone date/commit and how to update clones; state that runtime does not require clones.
3. Save and commit. Ensure the doc is linked from README or specs index if desired.

## 2. Verify Schema and Rule Grammar Alignment

1. **Book source fields**: Compare a generated `systemout/{domain}_legado_source.json` with Legado definitions (e.g. [source.d.ts](https://github.com/gedoor/legado/blob/master/modules/web/src/source.d.ts) or [source.html](https://mgz0227.github.io/The-tutorial-of-Legado/Rule/source.html)). Document any intentional differences in the analysis doc or alignment section.
2. **Rule grammar**: Ensure generated rule strings use allowed forms from [rule-grammar-reference](contracts/rule-grammar-reference.md). Run contract tests if present: e.g. `pytest tests/contract/`.
3. **Authoritative refs**: In README or analysis doc, state that book source format follows Legado and rule grammar follows source.html.

## 3. Verify Crawl4AI Visibility and Key-Step Logs

1. Run the CLI with a public e-book site URL (e.g. `python -m src.cli.main https://example-ebook-site.com` or equivalent).
2. **Visibility**: Confirm the browser window opens (visible mode) during analysis, per constitution VI.
3. **Key-step logs**: Confirm logs appear for: URL fetched / module started, module finished, selector/rule extracted, rule/JSON written. Check `src/services/pipeline.py` and `src/lib/logging.py` for log points; document them in the analysis doc if not already.

## 4. Reference-Corpus Compare Workflow (FR-009, FR-010)

**Batch mode**: Run `python -m src.cli.main --batch N` (e.g. `--batch 5`) to load the first N entries from `github/bookSource.json`, run the generator for each `bookSourceUrl`, then compare generated vs reference and write `systemout/{domain}_compare_report.txt` (or `--compare-report-format json` for JSON). Requires `github/bookSource.json` to exist (if gitignored, copy or symlink it under `github/`).

1. **Single-site compare**: After generating a book source for a URL that exists in `github/bookSource.json`, run the compare step (when implemented): load the reference entry for that URL (match by bookSourceUrl or domain), compute structure alignment (same rule* keys?) and per-field selector diff; write report to `systemout/{domain}_compare_report.txt` or `.json`.
2. **Batch (e.g. first 100)**: Load the first N entries (e.g. 100) from `github/bookSource.json`. For each entry, run the generator on `bookSourceUrl` (or skip if unreachable), then run compare. Collect structure pass/fail and selector diffs; optional summary report under systemout/.
3. **Success**: Structure alignment PASS for generated output having ruleSearch, ruleBookInfo, ruleToc, ruleContent (and ruleExplore when present); selector diff used only for tuning, not as gate. See [compare-workflow contract](contracts/compare-workflow.md).

## 5. Re-verify After Upstream Changes

When Crawl4AI or Legado is upgraded or clones are updated, the analysis document (e.g. upstream-analysis.md) or root README **MUST** state the reference version used for analysis and **how to re-run alignment** (e.g. follow the steps below). This satisfies the spec edge case on upstream divergence.

1. Re-run the mapping in the analysis document (paths may change).
2. Re-check schema and rule grammar alignment; update contract tests if needed.
3. Confirm key-step logging and visibility still work with the new version.
4. Update the "Reference versions and clones" section in upstream-analysis.md with the new date/commit and any change to the update process.

## 5a. Search-Only Batch Mode (FR-011)

**Purpose**: Crawl multiple e-book sites to extract search box links only; output per-site Legado searchUrl templates and structured data for review and comparison with reference book sources.

1. **Run search-only batch**: Run e.g. `python -m src.cli.main --search-only --from-corpus 20` to load the first 20 entries from `github/bookSource.json`, crawl each site, extract search form/URL, and normalize to `{{key}}`/`{{page}}`. Default is 10 if `--from-corpus` is omitted.
2. **Output**: Single JSON file `systemout/search_only_batch_result.json` with per-site records: `domain`, `searchUrl` (Legado template or null), `form_action`, `method`, `param_keyword`, `param_page`, `status` (`ok` | `not_detected` | `multiple_forms`).
3. **No/multiple forms**: Sites with no detectable search box or multiple forms have `searchUrl` null and status `not_detected` or `multiple_forms` so they can be handled manually later.
4. **Scale**: Configurable N (10–50 recommended; 1–500 allowed). See [search-only-batch contract](contracts/search-only-batch.md).

## Commands (Summary)

| Action | Command / step |
|--------|-----------------|
| Update clones | `cd github/crawl4ai && git pull`; `cd ../legado && git pull` (see github/README.md) |
| Run main CLI (001) | As per root README (e.g. `python -m src.cli.main <url>`) |
| Run contract tests | `pytest tests/contract/` |
| Open analysis doc | `specs/002-integrate-upstream-modules/upstream-analysis.md` (or docs/) |
| Batch compare (when impl.) | Load first N from github/bookSource.json; for each, run generator + compare; reports in systemout/ |
| Search-only batch | `python -m src.cli.main --search-only [--from-corpus N]`; output `systemout/search_only_batch_result.json` (see contract) |

## Success Criteria (002)

- Analysis document exists and satisfies [analysis-document contract](contracts/analysis-document.md).
- Book source output aligns with Legado and source.html; differences documented.
- Crawl4AI process is visible and key steps emit logs (FR-007, SC-005).
- No upstream code embedded; Crawl4AI used via pip only (FR-004).
- When compare is implemented: structure alignment and selector-level diff produced per [compare-workflow contract](contracts/compare-workflow.md); optional batch over first N from bookSource.json (FR-009, FR-010).
- Search-only batch: `--search-only [--from-corpus N]` produces `systemout/search_only_batch_result.json` with per-site searchUrl template and structured data; no/multiple forms recorded with status per [search-only-batch contract](contracts/search-only-batch.md) (FR-011).
