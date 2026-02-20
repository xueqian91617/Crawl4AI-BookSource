# Implementation Plan: Legado Book Source Generator

**Branch**: `001-legado-source-generator` | **Date**: 2025-02-15 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `specs/001-legado-source-generator/spec.md`

## Summary

Build a CLI tool that, given an e-book site URL, crawls the site in six ordered steps (basic info, search, discovery, detail, toc, content) using Crawl4AI in visible mode, consolidates extracted rules into a single Legado-compliant JSON book source, and writes the file plus a per-module validation log under `systemout/`. Optional LLM for ambiguous pages; optional self-test module after the six core modules. All artifacts go to `systemout/`; analysis is observable for tuning.

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: Crawl4AI (AsyncWebCrawler, AsyncUrlSeeder, BM25ContentFilter, LLMExtractionStrategy), BrowserConfig with visible mode for analysis; optional LLM client (e.g. OpenAI/Anthropic SDK) when configured
**Storage**: N/A (file output only; all generated files under `systemout/`)

**Core engine — Crawl4AI (如何通过它做分析)**:
- **仓库**: <https://github.com/unclecode/crawl4ai>
- **文档**: <https://docs.crawl4ai.com/>
- **本项目的用法**: 使用 `AsyncWebCrawler` + `CrawlerRunConfig` 发起爬取；`BrowserConfig(headless=False)` 实现可见窗口分析；六模块依次访问站点（根页→搜索→发现→详情→目录→正文），每步用爬取结果做规则提取；可选 `LLMExtractionStrategy` 在规则歧义或失败时做 LLM 回退。安装后需执行 `crawl4ai-setup`（或 `python -m playwright install chromium`）以安装浏览器。


**Testing**: pytest (unit for extractors/serialization; integration for single-site flow; optional contract tests for Legado JSON shape)
**Target Platform**: Windows/Linux/macOS (local CLI)
**Project Type**: single (CLI application)
**Performance Goals**: Single-site run time is site-dependent (no fixed SLA); visible browser acceptable for analysis mode
**Constraints**: Output MUST go to `systemout/`; Crawl4AI MUST run visibly during analysis; Legado JSON MUST be valid and importable
**Scale/Scope**: Single user, one site per run; one book source file + one validation log per run

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Gate | Status |
|-----------|------|--------|
| I. Legado Output Compliance | Generated JSON conforms to Legado spec; all core fields and syntax | Plan uses Legado spec; output schema in contracts |
| II. Crawl4AI as Core Engine | Crawl4AI only for six-module flow; no ad-hoc scrapers | Plan specifies Crawl4AI throughout |
| III. Six-Module Flow | Order: basic info → search → discovery → detail → toc → content; single JSON | Plan enforces order and consolidation |
| IV. CLI & Deterministic Output | CLI input URL; output `{domain}_legado_source.json` + validation log under systemout/ | Plan: CLI entrypoint; paths under systemout/ |
| V. Resilience & Fallback | Clear errors; no silent failures; optional LLM fallback | Plan: error reporting and optional LLM |
| VI. Crawl4AI Visual Analysis | Visible/observable mode during analysis | Plan: BrowserConfig visible mode |
| VII. Output in systemout/ | All generated/debug artifacts under systemout/ | Plan: default output dir systemout/ |

**Result**: All gates pass. No violations.

## Project Structure

### Documentation (this feature)

```text
specs/001-legado-source-generator/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # CLI contract, Legado output reference
└── tasks.md             # /speckit.tasks output (Phase 2)
```

### Source Code (repository root)

```text
src/
├── models/              # Book source / Legado JSON model, validation log model
├── services/            # Six-module pipeline, Crawl4AI orchestration, LLM fallback
├── cli/                 # CLI entrypoint, args, output paths
└── lib/                 # Shared utilities (path resolution, logging)

tests/
├── contract/            # Legado JSON schema / contract tests
├── integration/         # End-to-end single-site run tests
└── unit/                # Extractor, serializer, pipeline steps

systemout/               # All generated book sources, validation logs, debug output (constitution)
```

**Structure Decision**: Single project. One CLI entrypoint under `src/cli/`; six-module pipeline and Crawl4AI usage under `src/services/`; Legado and log models under `src/models/`. Output directory `systemout/` at repo root is the only write target for generated artifacts.

## Complexity Tracking

Not applicable; no constitution violations to justify.
