# Feature Specification: Integrate Upstream Book-Source Modules

**Feature Branch**: `002-integrate-upstream-modules`
**Created**: 2026-02-15
**Status**: Draft
**Input**: User description: 将 github/crawl4ai 和 github/legado 中关于书源生成的相关模块充分分析后融合入当前的项目。Analyze and integrate book-source related modules from github/crawl4ai and github/legado into the current project.

**Architecture principle**: The project is **Crawl4AI-centric by design**: the six-module flow, logging, and book source output are orchestrated around Crawl4AI's API and capabilities. Crawl4AI is used at runtime only via **pip** (no embedding of Crawl4AI repo code into this project); the clone under `github/crawl4ai` is for reference and documentation only.

**Core capability (项目核心)**: **通过 Crawl4AI 调用月之暗面（Moonshot）API 进行深度抓取与分析网站**。在配置月之暗面 API key 后，系统应使用 Crawl4AI 的 LLM 提取能力（如 LLMExtractionStrategy）对目标站点做深度分析与规则推断，以提升书源质量；未配置时降级为仅基于爬取内容的浅层提取。

## Clarifications

### Session 2026-02-15

- Q: Should the generated book source rule strings (selectors, regex, URL syntax) use the Legado rule tutorial (source.html) as the authoritative reference and align with it? → A: Yes (Option A): [Legado 书源规则说明](https://mgz0227.github.io/The-tutorial-of-Legado/Rule/source.html) is the authoritative reference for rule grammar; generated rule strings MUST conform to the syntax described there (e.g. Default, @css:, XPath, JSONPath, regex forms).
- Q: How deep should "fusing relevant code" from upstream be? → A: Option A: Documentation and structure alignment only. Analysis documents and schema/output alignment with Legado and Crawl4AI; no copying of upstream code into the main project.
- User-requested: Crawl4AI 的抓包/分析全过程须完整展示，关键步骤须有日志输出，便于后续优化改进程序。→ Integrated as FR-007 and observability success criterion.
- Q: 项目以 Crawl4AI 为核心，是否应将 Crawl4AI 的代码完全融合进当前项目？→ A: Option A: 以 Crawl4AI 为架构核心、不嵌入源码。六模块流程、日志与书源输出均围绕 Crawl4AI 的 API 编排；运行时仅通过 pip 使用 Crawl4AI，不将 Crawl4AI 仓库代码拷贝进本项目；github/crawl4ai 仅作参考与文档。
- Q: 书源生成步骤与主程序优化应参考哪些资料？→ A: 书源生成步骤与主程序优化须参考：(1) [Legado 书源规则说明 source.html](https://mgz0227.github.io/The-tutorial-of-Legado/Rule/source.html)；(2) [语雀书源制作流程](https://www.yuque.com/legado/yuan/pe61gy)；(3) 阅读 APP 源码 `github/legado/app/src/main/java/io/legado/app`（如书源编辑、调试、规则解析相关代码）。分析文档与实现优化时据此对齐步骤与结构。
- Q: Crawl4AI 功能强大而当前调用较浅，是否要深化？→ A: 在遵守宪章（仅通过 pip 使用、不嵌入源码）的前提下，项目应在可行范围内深化对 Crawl4AI 的调用（如更多提取策略、内容过滤、可配置项），用于提升抓取与规则提取质量；分析文档须记录所用 Crawl4AI 能力与扩展点。
- Q: 最终书源的标准格式参考？→ A: 生成的书源 JSON 须符合 Legado 规范；除 source.d.ts、bookSourceEditConfig、source.html 外，**以 `github/bookSource.json` 作为字段集合与结构的参考**（大量真实书源汇总），确保输出可直接导入 Legado 并与现有书源格式一致。

### Session 2026-02-17

- Q: 深度抓取与网站分析是否通过 Crawl4AI 调用月之暗面 API 实现并作为核心？→ A: 是。**通过 Crawl4AI 调用月之暗面（Moonshot）API 进行深度抓取与分析网站，是项目的核心能力**；在配置 API key 后，应使用该能力提升抓取与规则提取质量；无 key 时可降级为无 LLM 的浅层抓取。

### Session 2026-02-18

- User-requested: **`github/bookSource.json` 为从网络收集的可正常使用的书源，大部分能正常调取分析**；需结合这些正常书源测试、调试、优化生成书源的程序。思路：**逐个网站先用当前程序分析抓包并生成书源，再参考 bookSource.json 中对应正确书源进行对比与调整优化，逐步完善**；**可先分析前 100 个书源**作为初始迭代范围。
- Q: 生成书源与参考条目「对比」时，以何为准判定通过或优化到位？→ A: **B（结构一致 + 选择器可对比）**：生成结果与参考在 rule* 等结构上一致；在相同字段上可对选择器/规则值做对比或 diff（如 ruleToc.chapterList），作为调优依据。自动通过/失败可仅基于结构；选择器级 diff 作为优化输入。

### Session 2026-02-18（程序目的与格式澄清）

- **程序目的**：通过 **Crawl4AI 爬取目标网站** 生成书源，**不是**从 bookSource.json 中搜索或定位已有书源。书源生成必须基于爬取与解析结果。
- **bookSource.json 角色**：仅作 **训练/参考工具**，用于与生成结果对比、diff、调优程序；**不得**用参考条目覆盖或替换爬取得到的 searchUrl、exploreUrl、rule* 等。
- **输出格式**：生成的书源 JSON **必须严格按 `github/bookSource.json` 单条格式**（顶层字段与 rule* 子结构一致），保证具备应用价值、可直接导入 Legado。
- **预分析与输入**：程序需接收 **target_url**（目标小说站首页）、**test_novel**（测试小说名）；首步为 Crawl4AI 爬取 + AI 特征识别（网站类型、搜索功能/URL、编码、反爬、主域名），详见 [clarify.md](clarify.md)。

### Session 2026-02-15 (Search module refinement)

- Q: 「爬取多个电子书网站的搜索框链接」时，主要产出物是什么？→ A: **Option C**：既产出每站的 Legado searchUrl 模板，也产出结构化数据（站点、表单 action、参数名等），并持久化（如 JSON）便于人工查看、编辑和与参考书源对比。
- Q: 「支持多种格式」主要指哪一类？→ A: **Option A**：多种 URL 形态。不同站点各自的搜索 URL 形式（如 search?q=、search.php?keyword=、POST 表单等），爬虫/解析需能识别并归一为 Legado 占位符（如 {{key}}、{{page}}）。
- Q: 多站点「搜索框链接」爬取应以何种方式接入现有流程？→ A: **Option A**：独立批量命令/模式。新增单独入口（如 --search-only 或子命令），接受站点列表或从 bookSource.json 取前 N 条，仅执行搜索框爬取并输出 searchUrl + 结构化数据，不跑完整六模块书源生成。
- Q: 单次运行中，应对多少站点做搜索框爬取（数量级）？→ A: **Option A**：几十量级。单次运行支持约 10～50 个站点（可与 bookSource.json 前 N 条对齐），便于迭代与对比。
- Q: 当某站点没有检测到搜索框，或存在多个搜索表单时，系统应如何处置？→ A: **Option A**：跳过并记录。该站点不产出 searchUrl；在日志或输出 JSON 中标记「未检测到」或「多个表单需人工确认」，便于后续补录或人工处理。

### Session 2026-02-15 (豆包设计思路 doubao.txt)

- 已根据 **doubao.txt** 对 [clarify.md](clarify.md) 第 6 节做基于原文的对照与更新：豆包六步与当前实现逐项对应、已落实与待优化（含自测与占位符/书源结构说明）；占位符采用 `{{key}}`，书源结构采用 bookSource.json 的 rule*。

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Upstream Analysis and Documentation (Priority: P1)

Stakeholders and developers need a clear picture of which parts of the upstream repositories (github/crawl4ai and github/legado) are relevant to book source generation, so that the current project can align with or reuse them. The system produces a structured analysis document that identifies relevant modules, their roles, and how they map to the current project's six-module flow and Legado output.

**Why this priority**: Without a documented analysis, integration work is ad-hoc and risks drift from upstream; the analysis is the foundation for all fusion work.

**Independent Test**: Deliver an analysis artifact (e.g. under specs or docs) that lists crawl4ai and legado modules relevant to book source generation, with brief descriptions and mapping to current project components; a reader can verify each listed path exists in the upstream clone and understand its purpose.

**Acceptance Scenarios**:

1. **Given** the upstream clones exist under github/crawl4ai and github/legado, **When** the analysis is complete, **Then** the document identifies at least extraction/crawling-related modules in crawl4ai (e.g. extraction strategies, crawler config) and book-source structure/rule definitions in legado (e.g. book source schema, rule types).
2. **Given** the analysis document, **When** a reader opens it, **Then** each relevant module is described with its role and its relationship to the current project (e.g. "used for selector extraction", "defines Legado book source fields").
3. **Given** the current project has a six-module flow (basic info, search, discovery, detail, toc, content), **When** the analysis is read, **Then** it is clear which upstream modules support each step or the final Legado output format.

---

### User Story 2 - Schema and Output Alignment with Upstream (Priority: P2)

The book source JSON and validation outputs produced by the current project must stay aligned with Legado's expected structure and, where applicable, with Crawl4AI's extraction patterns. The system updates or documents the project's data models and serialization so that field names, rule shapes, and optional attributes match the authoritative definitions in the upstream repos (e.g. Legado's book source type definitions and Crawl4AI's extraction interfaces).

**Why this priority**: Alignment ensures generated book sources remain importable and that the project benefits from upstream fixes and extensions without re-discovery.

**Independent Test**: After alignment work, compare the project's book source schema (or a sample output) against the upstream Legado book source definition; document any intentional differences; optionally run the Legado app or its tests to verify import.

**Acceptance Scenarios**:

1. **Given** upstream Legado defines book source fields (e.g. bookSourceType, bookSourceUrl, ruleSearch, ruleBookInfo, ruleToc, ruleContent, ruleExplore), **When** the project generates a book source, **Then** the output uses the same field names and structure as documented in the analysis or upstream type definitions, or differences are explicitly documented.
2. **Given** the project uses Crawl4AI for crawling and extraction, **When** extraction strategies or config are documented or used, **Then** they are consistent with the analyzed crawl4ai modules (e.g. ExtractionStrategy, content filters) and the project constitution (Crawl4AI as core engine).
3. **Given** alignment is complete, **When** a stakeholder reads the project docs or specs, **Then** it is clear where the authoritative reference for book source format is (e.g. github/legado, [source.html](https://mgz0227.github.io/The-tutorial-of-Legado/Rule/source.html) for rule grammar) and how the project stays in sync.
4. **Given** the tool runs with an e-book site URL, **When** the Crawl4AI crawl/analysis runs, **Then** the full process is visible or traceable (e.g. visible browser or step trace), and key steps (e.g. URL fetched, module started/finished, selector extracted, rule written) emit logs so that developers can use them to optimize or improve the program.

---

### User Story 3 - Adopt or Reference Upstream Patterns Where Beneficial (Priority: P3)

Where it reduces duplication and improves maintainability, the project adopts or explicitly references patterns from the upstream repos (e.g. reusing extraction strategy usage from Crawl4AI, or mirroring Legado rule sub-structures in code or contracts). This is done without embedding upstream source code in the main tree; the project continues to use Crawl4AI via pip and Legado as a format reference per constitution.

**Why this priority**: Improves long-term maintainability and keeps the project consistent with upstream evolution; optional so that P1 and P2 can ship first.

**Independent Test**: Identify at least one concrete adoption or reference (e.g. doc update, contract test, or small code pattern) that ties the project to the analyzed upstream modules; verify it does not violate constitution (e.g. no embedding of upstream source, Crawl4AI still via pip).

**Acceptance Scenarios**:

1. **Given** the analysis document exists, **When** implementation chooses to adopt an upstream pattern (e.g. extraction strategy usage, rule sub-field layout), **Then** the adoption is documented and traceable to the analyzed module.
2. **Given** the constitution requires Crawl4AI via pip and Legado repo for reference only, **When** any code or config is added, **Then** the project does not embed upstream source into the main program path; references to github/crawl4ai or github/legado are for documentation, tests, or local dev only.
3. **Given** upstream repos are updated, **When** the project is updated in a later cycle, **Then** the analysis document or checklist can be used to re-verify alignment and adoption.

---

### Edge Cases

- **Search module**: When a site has no detectable search box or has multiple search forms, the system SHALL **skip** outputting a searchUrl for that site and SHALL **record** in the log or in the output artifact (e.g. JSON) a marker such as "not detected" or "multiple forms—manual confirmation needed" so that follow-up or manual entry can be done later.
- What happens when one or both upstream clones (github/crawl4ai, github/legado) are missing or incomplete? The analysis document MUST state dependencies on those paths; the project MUST document how to obtain or update the clones (e.g. via github/README.md) and MUST NOT require the clones for the main program to run (runtime uses pip-installed Crawl4AI and published Legado rules).
- What happens when upstream changes and the project's schema or behavior diverges? The project MUST document the chosen reference version or update process (e.g. "align with legado as of date X" or "re-run analysis when upgrading crawl4ai").
- What happens when Legado and Crawl4AI define overlapping concepts differently? The project MUST prefer Legado for book source output format and Crawl4AI for crawling and extraction behavior; conflicts MUST be resolved in the analysis document with a clear decision.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST produce a structured analysis document that identifies and describes book-source-related modules in github/crawl4ai and github/legado, including their paths, roles, and mapping to the current project's six-module flow and Legado output.
- **FR-002**: System MUST place the analysis artifact in a designated project location so that it is versioned and discoverable. Default path: `specs/002-integrate-upstream-modules/upstream-analysis.md` (alternative: `docs/upstream-analysis.md` with link from specs/002).
- **FR-003**: System MUST align the project's generated book source output (field names, structure, rule shapes) with the authoritative Legado definitions identified in the analysis, or document intentional differences. Generated rule strings (selectors, regex, URL rules) MUST conform to the [Legado rule grammar](https://mgz0227.github.io/The-tutorial-of-Legado/Rule/source.html) (e.g. Default, @css:, XPath, JSONPath, regex) as the authoritative reference. Output structure and field set SHOULD be consistent with `github/bookSource.json` as a format reference (real-world Legado book source collection).
- **FR-004**: System MUST keep the project compliant with the constitution: Crawl4AI used via pip for runtime; Legado and crawl4ai clones under github/ for reference only; no embedding of upstream source into the main program.
- **FR-005**: System MUST document where the project references or adopts upstream patterns (e.g. extraction strategies, rule schemas) so that future updates can re-verify alignment.
- **FR-006**: When upstream clones are absent, the analysis or docs MUST state that the analysis was performed against a specific clone state and how to obtain or update the clones; the main program MUST still run using only pip and published references.
- **FR-007**: The Crawl4AI crawl/analysis process MUST be fully visible or observable (e.g. visible browser or step-by-step trace; see plan.md Constitution Check for visibility option). Key steps (e.g. URL fetched, module started/finished, selector extracted, rule written) MUST emit structured logs so that operators and developers can inspect the run and optimize or improve the program later.
- **FR-008**: When a supported LLM API (default: 月之暗面 Moonshot) is configured, the system MUST use Crawl4AI to invoke it for deep website analysis and rule extraction (e.g. LLM-assisted extraction strategy). Configuration SHALL be optional so that the tool can still run without an API key with shallow extraction only.
- **FR-009**: The system SHALL support a reference-corpus–driven workflow: use `github/bookSource.json` as the set of working book sources; for each entry (or a subset, e.g. first 100), run the generator (crawl target URL → produce book source), then compare or align the output with the reference entry to test and optimize the program. Implementation MAY provide batch or scripted runs over a configurable number of entries.
- **FR-010**: When comparing generated book source to a reference entry (e.g. from bookSource.json), **success** SHALL be defined as: (1) **Structure alignment**: generated output has the same rule* and core fields (ruleSearch, ruleBookInfo, ruleToc, ruleContent, ruleExplore) as the reference; (2) **Selector-level comparison**: where the same field exists in both, the system SHALL support comparing or diffing selector/rule values (e.g. ruleToc.chapterList, ruleContent.content) so that differences can drive tuning. Automated pass/fail MAY be based on structure only; selector diff is used as input for optimization, not necessarily as a hard pass/fail gate.
- **FR-011** (Search module refinement): When crawling multiple e-book sites to extract search box links (e.g. via Crawl4AI), the system SHALL produce **two outputs**: (1) **Per-site Legado searchUrl template** (e.g. `https://site.com/search?keyword={{key}}`) usable directly in generated book sources; (2) **Structured data** per site (e.g. form action URL, parameter names, method) for programmatic use. Both SHALL be persisted in a human-readable format (e.g. JSON) to support review, editing, and comparison with reference entries in `github/bookSource.json`. The system SHALL support **multiple URL patterns** across sites (e.g. GET with `q` or `keyword`, POST forms, path-style or query-string) and SHALL normalize extracted URLs to Legado placeholders (e.g. `{{key}}`, `{{page}}`) in the output template. This multi-site search crawl SHALL be exposed as a **dedicated batch command or mode** (e.g. `--search-only` or a subcommand) that accepts a site list or the first N entries from `github/bookSource.json`, runs only the search-box extraction, and outputs the above artifacts without running the full six-module book source pipeline. The batch SHALL support **on the order of 10–50 sites per run** (configurable N, alignable with first N from bookSource.json) to suit iteration and comparison with reference book sources.

### Key Entities

- **Upstream analysis document**: Artifact that lists crawl4ai and legado modules relevant to book source generation, with descriptions and mapping to the current project; may be markdown under specs or docs.
- **Book source schema (Legado)**: The set of fields and rule types that Legado expects (e.g. from source.d.ts, bookSourceEditConfig, or official rule docs); the authoritative reference for generated JSON shape. **Format reference**: `github/bookSource.json` is used as a reference for field set and structure (real-world book source collection); output MUST remain consistent with it and with source.html/source.d.ts.
- **Reference corpus (`github/bookSource.json`)**: Network-collected, working Legado book sources; most entries can be fetched and analyzed. The system SHALL use this corpus to test and tune the generator: for each site, run the program (crawl → generate book source), then compare with the corresponding reference entry and adjust/optimize; iteration MAY start with the first 100 entries as initial scope.
- **Legado rule grammar**: The [书源规则说明](https://mgz0227.github.io/The-tutorial-of-Legado/Rule/source.html) (source.html) is the authoritative reference for rule string syntax (Default, @css:, XPath, JSONPath, regex, etc.); generated rules MUST conform to it.
- **Crawl4AI extraction/crawl modules**: Components in github/crawl4ai used for crawling, content extraction, or LLM-assisted extraction (e.g. ExtractionStrategy, AsyncWebCrawler, content filters); the project uses these via pip at runtime and may reference the clone for analysis.
- **月之暗面 (Moonshot) API**: Default LLM provider for deep crawl and site analysis; used via Crawl4AI (e.g. LLMExtractionStrategy or equivalent). API key is configurable (e.g. env or config file); absence implies fallback to non-LLM extraction.
- **Search module crawl output**: For multi-site search box extraction, the artifact SHALL include (1) per-site Legado searchUrl template and (2) structured per-site data (form action, param names, method). Persisted as JSON (or similar) for human review and comparison with reference book sources (e.g. bookSource.json).

### Assumptions

- The repository already has github/crawl4ai and github/legado clones for reference; the feature may assume they exist for analysis but must document how to obtain them and must not require them for running the main CLI. The repository has `github/bookSource.json` as both a format reference and a **reference corpus of working book sources**; the generator SHALL be tested and optimized by running it per-site (crawl → generate), then comparing with the matching entry in bookSource.json and iteratively tuning. Initial iteration scope MAY be the first 100 book sources in that file.
- The current project (001-legado-source-generator) already produces Legado book source JSON and validation logs; this feature adds analysis and alignment rather than replacing the core flow. Book source generation steps and main-program optimization SHALL be informed by source.html, the [Yuque tutorial](https://www.yuque.com/legado/yuan/pe61gy), and Legado app source under `github/legado/app/src/main/java/io/legado/app`.
- "Fusion" is limited to documentation and structure/schema alignment: analysis documents, book source and rule grammar alignment with source.html and upstream definitions, and optional documented references to upstream patterns. No upstream code may be copied into the main project; Crawl4AI is used via pip only. The project is Crawl4AI-centric in architecture (orchestration around its API), not by embedding its source. Where beneficial, the project SHALL deepen use of Crawl4AI capabilities (via pip API only)—e.g. extraction strategies, content filters, configurable options—to improve crawl and rule extraction quality. Deepening is verifiable when: (1) the analysis document records the Crawl4AI features currently in use, and (2) it records at least one recommended extension point (e.g. a specific extraction strategy or config option) for future improvement. The analysis document MUST satisfy both (1) and (2).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A reader can open the analysis document and, without leaving the document, understand which parts of crawl4ai and legado are relevant to book source generation and how they relate to the current project.
- **SC-002**: The project's generated book source JSON uses field names and structures that match the documented Legado reference (or differences are explicitly listed).
- **SC-003**: At least one adoption or reference to an analyzed upstream module is documented and verifiable (e.g. contract, doc, or code comment).
- **SC-004**: The main program continues to run without requiring the github/ clones; constitution compliance (Crawl4AI via pip, output under systemout/) is preserved.
- **SC-005**: See FR-007 (Crawl4AI process fully visible; key steps produce logs for optimization).
