<!--
  Sync Impact Report
  Version change: 1.1.0 → 1.2.0
  Modified principles: None
  Added: Governance — Crawl4AI invocation via pip (no embedded source); upstream clones under github/ (crawl4ai, legado) for reference and integration analysis.
  Removed sections: None
  Templates: plan-template.md ✅, spec-template.md ✅, tasks-template.md ✅
  Follow-up TODOs: None
-->

# AI-BookSource Constitution

## Core Principles

### I. Legado Output Compliance

Generated book source JSON MUST conform to the Legado book source specification. All core fields (e.g. `bookSourceType`, `name`, `url`, `searchUrl`, `bookInfo`, `toc`, `content`, `discovery`) and syntax (rule variables, regex replacement, selector priority, pagination) MUST match the official Legado rules. No subset or superset; output MUST be directly importable into Legado.

**Rationale**: The sole deliverable value is a valid, usable book source; non-compliant JSON is unusable.

### II. Crawl4AI as Core Engine

Crawling and extraction MUST use Crawl4AI as the primary engine: AsyncWebCrawler, URL Seeder (e.g. AsyncUrlSeeder), BM25 content filtering, and LLM extraction strategy where needed. Async crawling and BrowserConfig for JS-rendered pages are required. Ad-hoc or parallel scraping stacks MUST NOT replace Crawl4AI for the core six-module flow.

**Rationale**: Consistency, maintainability, and alignment with project goals (Crawl4AI + Legado) require a single, documented stack.

### II.1. 网站分析必须调用大模型 API（NON-NEGOTIABLE）

对目标网站的**预分析与语义化分析** MUST 通过调用大模型 API（如月之暗面 Moonshot）完成。程序 MUST 在日志或可观测输出中留下 API 调用记录（例如 Crawl4AI 调用月之暗面、请求/响应或步骤标记），不得在未调用大模型的情况下仅用启发式规则完成网站分析并产出书源。未配置 API Key 时，程序 MUST 明确报错或提示用户配置，不得静默降级为纯启发式分析；仅在进行本地调试或 CI 等非正式分析场景时，可提供“无 LLM 浅层抓取”的可选模式。

**Rationale**: 无大模型参与的分析无法达到豆包思路与规格所要求的语义化识别与书源质量；可追溯的 API 调用是验收与排障的依据。

### III. Six-Module Flow (NON-NEGOTIABLE)

The program MUST implement the six Legado modules in this order: (1) Basic info, (2) Search, (3) Discovery, (4) Book detail, (5) TOC, (6) Content. Each step’s output feeds the next; the final step MUST consolidate all rules into a single valid Legado JSON file (including header, variables, module rules, filters). Skipping or reordering modules is not permitted.

**Rationale**: The Legado spec and book source workflow are defined around these six modules; reordering or omission breaks interoperability and user expectations.

### IV. CLI Interface & Deterministic Output

- **Input**: E-book site domain/URL (e.g. `https://example.com`); LLM API key 或配置路径（启用预分析时须提供，见 II.1；未提供则报错或提示）。
- **Output**: A file named `{domain}_legado_source.json` and a validation log that indicates per-module rule validity. All generated book source files and debug artifacts MUST be written under `systemout/` (see Principle VII).
- **Optional**: Self-test mode that uses Crawl4AI to verify search, TOC, and content fetching for the generated source.

CLI MUST be the primary interface; output paths and log format MUST be deterministic for scripting and CI.

**Rationale**: Automating book source generation requires repeatable, scriptable runs and clear success/failure signals.

### V. Resilience & Fallback

The program MUST handle exceptions (e.g. anti-scraping, malformed pages, timeouts) with clear error reporting and, where specified, fallback to LLM-assisted rule inference when structure cannot be parsed automatically. Logging MUST be sufficient to debug crawl failures (e.g. which step failed, which URL, which selector). No silent failures for the core flow.

**Rationale**: E-book sites vary widely in structure and robustness; graceful degradation and diagnosability are required for real-world use.

### VI. Crawl4AI Visual Analysis

During website analysis, Crawl4AI MUST run in a visible (observable) mode so the crawl and analysis flow can be watched and adjusted step by step. Headless or fully background modes MUST NOT be the only option when users are tuning rules or debugging; a visible browser or equivalent observable pipeline is required for analysis runs.

**Rationale**: Visibility of the crawl process supports iterative refinement and debugging of selectors and rules.

### VII. Output and Debug Artifacts in `systemout/`

All intermediate test programs, generated book source files, validation logs, and other debug or temporary outputs MUST be written under the repository root’s `systemout/` directory. The main program directory (source tree and repo root) MUST remain clean; temporary test scripts and book source files MUST NOT be created arbitrarily in the root or under `src/`. The program MUST configure default output paths so that generated artifacts go to `systemout/` unless explicitly overridden.

**Rationale**: A clean root and source tree improves maintainability and avoids accidental commits of transient artifacts.

## Technology Stack & Tools

- **Language**: Python; dependencies MUST be listed in `requirements.txt`.
- **Crawl**: Crawl4AI (AsyncWebCrawler, BrowserConfig with visible mode for analysis, AsyncUrlSeeder, BM25ContentFilter, LLMExtractionStrategy as needed).
- **Output**: Legado-compliant JSON only; primary artifact path under `systemout/`.
- **LLM（宪法强制）**：网站分析**必须**调用大模型 API（如月之暗面 Moonshot）。程序须有可追溯的 API 调用记录（如日志中可见 Crawl4AI/月之暗面调用），不得仅依赖启发式而不调用大模型完成分析。无 API Key 时应明确报错或提示配置，不得静默降级为纯启发式分析；可选兼容模式（无 key 时仅做浅层抓取）仅用于本地调试或 CI 环境，不作为正式分析流程。

## Deliverables & Quality

- **Deliverable**: A single runnable Python program (or entrypoint) that produces `{domain}_legado_source.json` and a validation log under `systemout/`.
- **Validity**: A generated book source is considered valid only after it passes the validation/test step. The test/validation module is a supplementary module and MAY be implemented last (after the six core Legado modules).
- **Documentation**: Clear comments for critical steps (rule extraction, LLM calls, JSON generation); `requirements.txt` present and accurate.
- **Demonstration**: At least one test or demo that crawls a public e-book site and produces a valid Legado book source (or documents why a given site cannot be fully automated).

## Governance

This constitution overrides ad-hoc implementation choices. All implementation plans and feature specs MUST pass a Constitution Check (plan-template.md) before implementation. Amendments MUST be documented with a version bump and, where applicable, a short migration note.

- **项目沟通语言**：本项目沟通过程中（含规格澄清、计划、任务讨论及与 AI 助手/贡献者的交互）应使用**中文**回复与记录，以便于团队理解与追溯。
- **Runtime references**: Use `AI-BookSource.md` and the official Legado and Crawl4AI documentation as the primary references. **Crawl4AI** (核心爬虫引擎): 仓库 <https://github.com/unclecode/crawl4ai>，文档 <https://docs.crawl4ai.com/>；实现与分析均基于其 API（AsyncWebCrawler、BrowserConfig、CrawlerRunConfig、LLMExtractionStrategy 等）。主项目通过 **pip 安装** `crawl4ai`（`requirements.txt`）在运行时调用，不嵌入其源码。
- **Upstream clones**: Upstream source trees MAY be kept under the repository root’s `github/` directory (e.g. `github/crawl4ai`, `github/legado`) for reference, integration analysis, and local inspection. The runnable program MUST use Crawl4AI via the installed package (pip), not by adding `github/crawl4ai` to the Python path unless explicitly for local development. Legado repo in `github/legado` is for book-source rule and format reference only.
- **README.md**: The root `README.md` MUST be kept up to date with project status, usage, setup, and any constitution or workflow changes that affect users or contributors. Update it whenever deliverables, CLI, or project structure change.

**Version**: 1.4.0 | **Ratified**: 2025-02-15 | **Last Amended**: 2026-02-19

**Changelog 1.4.0**: Governance 新增「项目沟通语言」：本项目沟通过程中应使用中文回复与记录。  
**Changelog 1.3.0**: 新增 II.1「网站分析必须调用大模型 API」；Technology Stack & Tools 中 LLM 改为宪法强制，要求可追溯的 API 调用记录，无 key 时须报错或提示，不得静默降级为纯启发式分析。
