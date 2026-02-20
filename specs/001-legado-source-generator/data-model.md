# Data Model: Legado Book Source Generator

**Feature**: 001-legado-source-generator  
**Date**: 2025-02-15

## Overview

The feature produces file artifacts (book source JSON, validation log, optional self-test report) and consumes a single input (e-book site URL). No persistent database; all state is in-memory during a run and written to `systemout/`.

## Entities

### 1. Book Source (Legado artifact)

The primary output: a single JSON structure that Legado can import. May be represented as a single object or an array of one object (Legado accepts both; common format is array of one book source object).

**Logical fields** (from Legado spec and constitution):

| Field / concept | Description | Validation |
|-----------------|-------------|------------|
| bookSourceType | Type of source (e.g. 0) | Required; integer |
| name / bookSourceName | Display name of the source | Required |
| url / bookSourceUrl | Base URL of the e-book site | Required; must match input domain |
| searchUrl | Search rule (URL pattern, params, result list selectors) | Required for search module |
| bookInfo | Book detail page rules (title, author, cover, intro, toc link) | Required for detail module |
| toc | Table-of-contents rules (chapter name, link, order) | Required for toc module |
| content | Chapter content rules (body, prev/next links, filters) | Required for content module |
| discovery / exploreUrl | Discovery/explore page rules (categories, carousel, etc.) | Required for discovery module |
| header, variables, filters | Optional header, rule variables, content filters | Per Legado spec |

**Relationships**: Produced by the six-module pipeline; one book source per run. Written to `systemout/{domain}_legado_source.json`.

**State**: Immutable once written. No state transitions.

---

### 2. Validation Log

Per-module validity report for the six modules. Indicates which modules passed or failed (e.g. basic info, search, discovery, detail, toc, content).

**Logical fields**:

| Field / concept | Description |
|-----------------|-------------|
| run identifier | Domain or timestamp for the run |
| module results | One entry per module: name, pass/fail, optional message or selector used |
| errors | Any fatal or non-fatal errors (e.g. timeout, parse failure) |

**Format**: Human-readable text or structured (e.g. JSON). Deterministic for scripting.

**Relationships**: One validation log per run; accompanies the book source file. Written to `systemout/` (e.g. `{domain}_validation_log.txt` or `.json`).

---

### 3. Self-Test Report (optional)

Produced when the user runs the optional self-test. Indicates whether search, toc, and content fetch succeed for the generated book source.

**Logical fields**:

| Field / concept | Description |
|-----------------|-------------|
| search | Pass/fail for search |
| toc | Pass/fail for toc fetch |
| content | Pass/fail for content fetch |
| details | Optional messages or sample URLs |

**Relationships**: References the generated book source; produced after the six-module run. Written to `systemout/` when self-test is invoked.

---

### 4. E-book Site (input)

Not a stored entity; the target of the crawl identified by URL.

**Attributes**: URL (required), optional effective domain for file naming. No persistence.

**Validation**: URL must be reachable; constitution assumes public, no-login sites unless clarified.

---

### 5. Run Configuration

Implicit input: domain URL; optional LLM API key or config path; optional output directory override (default: `systemout/`); optional headless override (default: visible for analysis).

Not persisted; passed via CLI arguments or env/config at runtime.

## Validation Rules (from requirements)

- **FR-002**: Exactly one Legado book source artifact per run; all six modules consolidated.
- **FR-003**: All generated artifacts under `systemout/` (or overridden output dir).
- **FR-005**: Validation log MUST indicate per-module validity for all six modules.
- Constitution: Legado JSON MUST be valid and importable; syntax for variables, regex, selectors, pagination MUST match Legado rules.

## References

- Legado book source rule tutorial: https://mgz0227.github.io/The-tutorial-of-Legado/Rule/source.html
- Example book source: https://legado.aoaostar.com/sources/b778fe6b.json
- contracts/legado-output-reference.md for field-level reference
