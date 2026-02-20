# Contract: Reference-Corpus Compare Workflow

**Feature**: 002-integrate-upstream-modules (FR-009, FR-010)  
**Date**: 2026-02-18

## Purpose

Define the contract for comparing a **generated** Legado book source with a **reference** entry from `github/bookSource.json`: structure alignment (pass/fail) and selector-level diff (for tuning).

## Inputs

- **Generated book source**: One Legado book source object (e.g. from `systemout/{domain}_legado_source.json` or in-memory from the pipeline).
- **Reference entry**: One Legado book source object from `github/bookSource.json`, matched to the same site (by `bookSourceUrl` or normalized domain).

## Outputs

1. **Structure alignment**
   - Whether the generated output has the same **rule\*** and core fields as the reference: at least `ruleSearch`, `ruleBookInfo`, `ruleToc`, `ruleContent`; optionally `ruleExplore`.
   - Result: PASS if all expected rule* keys are present in generated; FAIL if any are missing (or optionally if extra keys are considered strict).
   - Automated pass/fail MAY be based on this only (FR-010).

2. **Selector-level comparison**
   - For each rule* object present in **both** generated and reference:
     - For each sub-field (e.g. `ruleToc.chapterList`, `ruleContent.content`):
       - Emit **generated value** and **reference value** (strings).
       - Optionally emit a diff or equality flag.
   - This output is **input for optimization**, not a hard pass/fail gate.
   - Format: human-readable (e.g. `{domain}_compare_report.txt`) or machine-readable (e.g. `{domain}_compare_report.json` with `{ "field": { "generated": "...", "reference": "..." } }`).

## Placement

- Compare reports MAY be written under `systemout/` (e.g. `{domain}_compare_report.txt` or `.json`).
- Batch mode: for each of the first N entries in bookSource.json, run generator for `bookSourceUrl`, then run compare; aggregate or per-file reports under systemout/.

## Acceptance

- Given a generated book source and a reference entry for the same site, the system SHALL produce a structure pass/fail result.
- Given the same inputs, the system SHALL produce a per-field selector comparison (generated vs reference) for all rule* sub-fields present in both.
- Output format MAY be text or JSON; location SHALL be under systemout/ or documented equivalent.
