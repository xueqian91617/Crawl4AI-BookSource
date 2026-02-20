# Research: Legado Book Source Generator

**Feature**: 001-legado-source-generator  
**Date**: 2025-02-15

## 1. Python Version

**Decision**: Python 3.11+

**Rationale**: Constitution mandates Python; 3.11+ provides asyncio stability and type-hint improvements needed for Crawl4AI async usage and structured output. Crawl4AI supports 3.10+; 3.11 is a safe baseline.

**Alternatives considered**: 3.10 (acceptable but 3.11 preferred for consistency); 3.12 (acceptable if Crawl4AI supports it).

---

## 2. Crawl4AI Visible Mode (Constitution VI)

**Decision**: Use `BrowserConfig(headless=False)` for analysis runs so the crawl and analysis flow are visible. Use `headless=True` only when explicitly running in non-interactive/CI mode if we add that later.

**Rationale**: Constitution Principle VI requires visible/observable mode during website analysis so users can watch and adjust. Crawl4AI exposes this via `BrowserConfig.headless`; set to `False` for the default analysis run.

**Alternatives considered**: Headless-only (rejected: violates constitution); separate "debug" binary (rejected: constitution requires visible as the analysis mode, not an extra tool).

**Reference**: [Crawl4AI 仓库](https://github.com/unclecode/crawl4ai) | [文档](https://docs.crawl4ai.com/) — BrowserConfig, AsyncWebCrawler; `headless=False` 为可见浏览器。

---

## 3. Crawl4AI Components for Six-Module Flow

**Decision**: Use AsyncWebCrawler with BrowserConfig (visible); AsyncUrlSeeder for discovering URLs; BM25ContentFilter for content filtering; LLMExtractionStrategy when LLM is configured for ambiguous or failed extraction.

**Rationale**: Constitution II mandates Crawl4AI as the only engine; AI-BookSource.md and constitution list AsyncWebCrawler, URL Seeder, BM25, LLM extraction. AsyncUrlSeeder fits "discover site structure"; BM25 fits "filter irrelevant content"; LLMExtractionStrategy fits "LLM-assisted rule inference" for fallback.

**Alternatives considered**: Custom scrapers (rejected: constitution); other crawler libraries (rejected: constitution mandates Crawl4AI).

**Reference**: [Crawl4AI 仓库](https://github.com/unclecode/crawl4ai) | [文档](https://docs.crawl4ai.com/) — AsyncWebCrawler, AsyncUrlSeeder, BM25ContentFilter, LLMExtractionStrategy.

---

## 4. Legado Book Source Schema

**Decision**: Follow the official Legado book source rule specification. Core fields: `bookSourceType`, `name`, `url`, `searchUrl`, `bookInfo`, `toc`, `content`, `discovery`, plus header, variables, and filter rules as per spec. Output MUST be valid JSON importable into Legado.

**Rationale**: Constitution I requires full Legado compliance; spec and AI-BookSource.md reference the Legado rule tutorial and example source. Implementation will validate output against Legado expectations (and optionally against a formal schema if we derive one from the docs).

**Alternatives considered**: Subset of fields (rejected: constitution says no subset); custom format (rejected: must be Legado-importable).

**References**:
- Legado rule/source tutorial: https://mgz0227.github.io/The-tutorial-of-Legado/Rule/source.html
- Example book source: https://legado.aoaostar.com/sources/b778fe6b.json

---

## 5. Output Paths and systemout/

**Decision**: Default output directory is `systemout/` at repository root. Book source file: `systemout/{domain}_legado_source.json`; validation log: e.g. `systemout/{domain}_validation_log.txt` (or .json). All debug/temporary outputs under `systemout/`.

**Rationale**: Constitution VII and IV require all generated and debug artifacts under `systemout/`; no files in root or under `src/`. CLI MUST allow override for advanced use but default to `systemout/`.

**Alternatives considered**: Current directory (rejected: constitution); configurable-only (rejected: default must be systemout/).

---

## 6. Optional LLM Integration

**Decision**: LLM is optional. When configured (e.g. API key or config path), use it for: (1) ambiguous page structure, (2) fallback when automatic extraction fails. Do not require LLM for well-structured sites.

**Rationale**: Constitution and spec: "optional LLM"; "API key/config MUST be optional"; "fallback to LLM-assisted rule inference when structure cannot be parsed automatically." Crawl4AI LLMExtractionStrategy aligns with this.

**Alternatives considered**: LLM required (rejected: constitution); no LLM (acceptable for MVP; optional LLM is enhancement).

---

## 7. Self-Test Module Order

**Decision**: Implement the self-test (validation) module after the six core Legado modules. A generated book source is valid only after it passes the validation step; the validation step can be implemented as a separate phase.

**Rationale**: Constitution Deliverables: "The test/validation module is a supplementary module and MAY be implemented last (after the six core Legado modules)." Spec US3 is P3. Implementation order: six modules first, then self-test that runs search/toc/content fetch against the generated source.

**Alternatives considered**: Self-test before six modules (rejected: nothing to test); self-test interleaved (rejected: constitution says supplementary, last).

---

## 8. Testing Strategy

**Decision**: pytest for unit tests (extractors, serialization, pipeline steps), integration tests (single-site run with mocked or small real site), and optional contract tests (Legado JSON shape / required fields). No NEEDS CLARIFICATION; constitution and plan are sufficient.

**Rationale**: Plan specifies pytest; contract tests ensure Legado compliance; integration tests validate end-to-end flow and systemout/ output.

**Alternatives considered**: unittest (pytest preferred for async and fixtures); no contract tests (contract tests recommended for Legado JSON).
