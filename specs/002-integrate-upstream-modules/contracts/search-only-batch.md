# Contract: Search-Only Batch Mode (FR-011)

**Feature**: 002-integrate-upstream-modules (FR-011)  
**Date**: 2026-02-15

## Purpose

Define the contract for the **dedicated batch command/mode** that crawls multiple e-book sites to extract search box links only, producing per-site Legado searchUrl templates and structured data, without running the full six-module book source pipeline.

## Inputs

- **Site list**: Either (1) a list of URLs or domains (e.g. from a file or CLI args), or (2) the first **N** entries from `github/bookSource.json` (using `bookSourceUrl` as the crawl URL). N SHALL be configurable; target scale 10–50 sites per run.
- **Crawl**: Crawl4AI (AsyncWebCrawler) fetches each site’s root or homepage; no full pipeline (no detail/toc/content extraction).

## Outputs

1. **Per-site Legado searchUrl template**  
   A string usable as Legado `searchUrl`, with placeholders `{{key}}` and optionally `{{page}}` (e.g. `https://site.com/search?keyword={{key}}&page={{page}}`). If the site has no detectable search box or has multiple search forms, this SHALL be **omitted** (null) for that site.

2. **Structured data per site**  
   At least: form action URL, method (GET/POST), keyword param name, page param name (if any), and a **status** field: `ok` | `not_detected` | `multiple_forms`.

3. **Persisted artifact**  
   A single JSON file under `systemout/` (e.g. `search_only_batch_result.json`), containing one record per site with the above. Format: array of objects or object keyed by domain; each record SHALL include `status` and, when status is `ok`, `searchUrl` and the structured fields. When status is `not_detected` or `multiple_forms`, `searchUrl` SHALL be null and the record SHALL still be present for follow-up.

4. **Logging**  
   For each site: log whether search box was detected, skipped (no/multiple forms), or extracted; key-step logs per FR-007.

## URL Normalization

- Extracted search URLs SHALL be normalized to Legado placeholders: the keyword/search parameter → `{{key}}`, the page parameter (if any) → `{{page}}`.
- Common param names (e.g. `q`, `keyword`, `searchkey`, `wd`) SHALL be recognized and mapped to `{{key}}` in the output template.

## Edge Cases

- **No search box detected**: Skip outputting searchUrl; record status `not_detected` in output and log.
- **Multiple search forms**: Skip outputting searchUrl; record status `multiple_forms` in output and log (manual confirmation needed).

## Placement

- Output file: `systemout/search_only_batch_result.json` (or equivalent documented path).
- Logs: same as main pipeline (e.g. stderr or configured logger).

## Acceptance

- Given a list of sites or N from bookSource.json, the system SHALL run only search-box extraction (Crawl4AI crawl + form/URL detection) and SHALL NOT run the full six-module pipeline.
- The system SHALL produce both (1) per-site Legado searchUrl template and (2) structured per-site data, persisted in one JSON file under systemout/.
- The system SHALL support multiple URL patterns (GET/POST, various param names) and SHALL normalize to `{{key}}` and `{{page}}`.
- When a site has no detectable search box or multiple forms, the system SHALL skip searchUrl for that site and SHALL record the status in the output and log.
