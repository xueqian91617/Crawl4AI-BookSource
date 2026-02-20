# Tasks: 参考豆包思路优化书源生成程序设计

**Input**: Design documents from `specs/001-doubao-optimize/`  
**Prerequisites**: plan.md (required), spec.md (required), research.md, data-model.md, contracts/

**Scope**: FR-004（Crawl4AI 语义化提取与 rule* 映射）由既有六模块与 extractors 满足，本特性不新增或重写提取逻辑；FR-009、FR-010 由既有书源输出与六模块满足，不新增对应任务。优化重点为预分析、模拟搜索、自测与 CLI；新增 has_search 并集与 DOM/动态渲染（research §7、§8）、单次只一次提交（research §8）。

**Tests**: Spec 未强制要求每故事的单元/契约测试；本特性不新增 pytest 契约/单元任务，测试策略以 quickstart 端到端验证（T024）为主；plan 中的 pytest（contract/unit/integration）为项目通用能力，非本特性必做项。

**Organization**: 按 User Story 分组，便于独立实现与验收。

## Format: `[ID] [P?] [Story] Description`

- **[P]**: 可并行（不同文件、无未完成依赖）
- **[Story]**: 所属用户故事（US1/US2/US3），仅用户故事阶段任务标注
- 描述中须包含具体文件路径

## Path Conventions

- 单项目：`src/`、`tests/` 位于仓库根；产物默认 `systemout/`
- 路径以仓库根为基准（如 `src/services/simulated_search.py`）

---

## Phase 1: Setup（共享基础设施）

**Purpose**: 确认项目结构与依赖与 plan 一致，满足宪法与合约前提。

- [x] T001 Verify project structure per plan.md: src/cli/, src/services/, src/models/, src/lib/, systemout/ exist at repo root
- [x] T002 [P] Ensure pyproject.toml and requirements.txt list crawl4ai>=0.7.0 and optional LLM deps (e.g. openai, anthropic) per plan Technical Context in repo root
- [x] T003 [P] Document LLM API key config (MOONSHOT_API_KEY or OPENAI_API_KEY) in specs/001-doubao-optimize/quickstart.md and README.md if missing

---

## Phase 2: Foundational（阻塞性前置）

**Purpose**: 模拟搜索重新设计（FR-002b）含新标签页/纯静态 GET fallback、可选 searchUrl 回填、pipeline 输出与日志。所有用户故事依赖本阶段完成后的 pipeline 行为。

**⚠️ CRITICAL**: 未完成本阶段前，不开始用户故事实现。

- [x] T004 In src/services/simulated_search.py after_goto: after successful expect_navigation, set captured["final_url"] = page.url(); in same file after crawler.arun(), use captured.get("final_url") or result.url as final_url for normalization and verification (research.md §1)
- [x] T005 In src/services/simulated_search.py: when matching search input, resolve its containing <form>; only try submit buttons within that form; skip forms whose action attribute contains "login" or "log" (research.md §2)
- [x] T006 In src/services/simulated_search.py: before fill/click, register page.on("request") to capture requests whose URL path or query suggests search (e.g. /search, search.php, param keyword/key/q/searchkey/wd); record GET URL or POST URL+body; after navigation/timeout select best candidate and run existing verification (research.md §3)
- [x] T007 In src/services/simulated_search.py when no navigation and no request_captured_url, from matched search form read action and keyword input name, resolve action to absolute URL, build GET template with {{key}} and set in captured for pipeline; in src/services/pipeline.py when simulated search returns no search_url, use pre_analysis search_url_format if present before checking override file or CLI (FR-002b(2), research.md §6)
- [x] T008 In src/services/pipeline.py: when simulated search returns no search_url, check for override file systemout/{domain}_search_url.txt (or output_dir from -o); if present and non-empty, use its content as search_data["search_url"] and log source (contracts/searchurl-override.md)
- [x] T009 In src/cli/main.py: add --search-url argument; in pipeline invocation pass it when single-url run and use as searchUrl override when simulated search failed (contracts/cli-interface.md, contracts/searchurl-override.md)
- [x] T010 Ensure pipeline and extractors write all artifacts under configurable output_dir defaulting to systemout/, and log pre_analysis start/end, each module extract, book source write, self_test (FR-007, Constitution VII) in src/services/pipeline.py and related services

**Checkpoint**: 模拟搜索可捕获导航后 URL 或请求 URL；无导航时可从表单或预分析构造 searchUrl；可选文件/CLI 回填可用；产物与日志符合宪法。

---

## Phase 3: User Story 1 - 预分析输入与首步特征识别 (Priority: P1) 🎯 MVP

**Goal**: 给定 target_url 与 test_novel，首步产出含网站类型、搜索功能/URL 格式、编码、反爬、主域名的预分析结果并持久化；搜索 URL 以占位符形式输出；has_search 与 DOM/模拟搜索取并集，避免漏判；单次运行只执行一次提交，避免限频（research §8）。

**Independent Test**: 给定 target_url 与 test_novel 执行首步，获得含网站类型、搜索 URL 格式、编码、反爬、主域名的结构化输出；搜索 URL 处为占位符（如 {{key}}）。当 LLM 判无搜索但首页有可操作搜索时，程序仍执行模拟搜索并可将 has_search 更新为 true。

### Implementation for User Story 1

- [x] T011 [US1] In src/services/pre_analysis.py ensure LLM API is called (moonshot/openai/anthropic) and log provider/model (FR-002, Constitution II.1)
- [x] T012 [US1] In src/services/pre_analysis.py and pipeline: ensure pre_analysis output includes site_type, has_search, search_url_format, encoding, anti_crawl, main_domain and other AC-1.1 fields (e.g. book_source_group, login_url, book_url_pattern, header, book_source_comment) per data-model.md; persist to {output_dir}/{domain}_pre_analysis.json
- [x] T013 [US1] In src/services/pre_analysis.py: ensure search_url_format uses {{key}}/{{page}} only; never emit raw test_novel in pre_analysis output (FR-003)
- [x] T014 [US1] In src/services/pre_analysis.py or pipeline: when LLM/pre_analysis returns invalid or non-JSON response, retry once or fail with clear error and log; do not silent fallback to heuristic-only (spec Edge Cases, Constitution II.1)
- [x] T015 [US1] In src/services/pipeline.py: run simulated search regardless of pre_analysis has_search; when simulated search finds operable search and captures searchUrl (or constructs from form), set has_search = true (union with LLM result) and update pre_analysis result and book source; persist updated has_search to pre_analysis JSON (FR-002, AC-2.1, research §7)
- [x] T016 [US1] In src/services/simulated_search.py: strengthen DOM detection and dynamic rendering—wait for page load before detecting inputs; use flexible selectors for search inputs (type=text/search, name/id/class containing search/keyword/query); scroll to top or trigger visible if search in collapsed area; single submit only (Enter only, no button retry after timeout to avoid rate limit; research §8); use form fallback when no navigation (research §7, spec Edge Case 限频)

**Checkpoint**: User Story 1 可独立验收——运行首步即得到预分析文件且占位符正确；LLM 判无搜索时仍尝试模拟搜索，发现可操作搜索则 has_search=true 并写入 searchUrl；单次仅一次提交。

---

## Phase 4: User Story 2 - 自测四项检查与优化建议 (Priority: P2)

**Goal**: 生成书源后可运行自测；报告含基础信息、搜索 URL、章节信息、正文内容四项结果；任一项失败时报告含可操作优化建议。

**Independent Test**: 对已生成书源执行自测，报告含四项检查结果；至少一项失败时报告或日志中有可操作建议。

### Implementation for User Story 2

- [x] T017 [US2] In src/services/self_test.py implement or ensure four checks: basic info (name, url), search URL (presence and {{key}}), chapter list (non-empty or parseable), content (length or fetchable) (FR-005)
- [x] T018 [US2] In src/services/self_test.py write report to {output_dir}/{domain}_self_test_report.txt with pass/fail per check (FR-005 自测报告)
- [x] T019 [US2] In src/services/self_test.py when a check fails add at least one short optimization suggestion in report (e.g. use {{key}}, strengthen content extractor, check detail page) (FR-006)

**Checkpoint**: User Story 2 可独立验收——自测报告含四项结果且失败时有建议。

---

## Phase 5: User Story 3 - 命令行交互与异常处理 (Priority: P3)

**Goal**: CLI 接受 url、test_novel、--llm、--self-test 等；未配置 API Key 时明确报错；关键步骤有日志。

**Independent Test**: CLI 传入 target_url 与 test_novel 可完成一次运行；故意无效 URL 或断网时输出明确错误；关键步骤在日志可查。

### Implementation for User Story 3

- [x] T020 [US3] In src/cli/main.py ensure positional url and options --test-novel, --random-novel, --llm, --self-test, --headless, -o/--output-dir per contracts/cli-interface.md
- [x] T021 [US3] In src/cli/main.py or pre_analysis/pipeline: when pre_analysis/LLM is required and API key is missing, fail with clear message and do not silent fallback (FR-008, Constitution II.1)
- [x] T022 [US3] In src/services/pipeline.py and src/cli/main.py ensure logging for: pre_analysis start/end, each module extract, book source write, self_test (FR-007)

**Checkpoint**: User Story 3 可独立验收——CLI 行为与错误/日志符合 spec。

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: 文档与端到端验证。

- [x] T023 [P] Update README.md with usage, default output systemout/, and LLM key requirement per Constitution Governance and quickstart.md
- [x] T024 Run quickstart.md scenario (single-url with --llm --random-novel --self-test) and confirm pre_analysis + book source + self_test report under systemout/

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: 无依赖，可立即开始
- **Phase 2 (Foundational)**: 依赖 Phase 1；阻塞所有用户故事
- **Phase 3 (US1)**: 依赖 Phase 2
- **Phase 4 (US2)**: 依赖 Phase 2（可与 US1 并行或在其后）
- **Phase 5 (US3)**: 依赖 Phase 2（可与 US1/US2 并行或在其后）
- **Phase 6 (Polish)**: 依赖 Phase 3–5 完成

### User Story Dependencies

- **US1 (P1)**: 仅依赖 Foundational；可先于 US2/US3 完成并验收；T014 为预分析无效 JSON 处理（Edge Case），T015/T016 为 has_search 并集与 DOM/单次提交增强，建议顺序 T014 → T015 → T016
- **US2 (P2)**: 依赖 Foundational；依赖 pipeline 产出书源（与 US1 同流程），可于 US1 后实现自测逻辑
- **US3 (P3)**: 依赖 Foundational；CLI 与错误/日志可与 US1/US2 并行实现

### Within Each User Story

- 先实现预分析/管道逻辑，再强化模拟搜索（T016）
- T014（预分析无效 JSON 处理）→ T015（pipeline 条件放宽）→ T016（强化 simulated_search DOM/单次提交）建议顺序执行

### Parallel Opportunities

- Phase 1: T002、T003 可并行
- Phase 3–5: 不同故事可由不同人并行（需先完成 Phase 2）
- Phase 6: T023 可与其他收尾并行

---

## Parallel Example: User Story 1

```bash
# 完成 Phase 2 后，可单独实现并验收 US1（建议顺序）：
T011 确保 pre_analysis 调用 LLM 并打日志 (src/services/pre_analysis.py)
T012 确保预分析输出字段与持久化路径 (src/services/pre_analysis.py, pipeline)
T013 确保占位符 {{key}}/{{page}} (src/services/pre_analysis.py)
T014 预分析/LLM 返回无效 JSON 时重试或明确报错并记录日志 (src/services/pre_analysis.py or pipeline)
T015 pipeline 无论 has_search 均尝试模拟搜索，取并更新 has_search (src/services/pipeline.py)
T016 simulated_search 增强 DOM 检测与动态渲染、单次只一次提交 (src/services/simulated_search.py)
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. 完成 Phase 1 + Phase 2
2. 完成 Phase 3（US1，含 T014、T015、T016）
3. **STOP and VALIDATE**: 运行首步得到预分析文件，检查占位符与持久化；对 yuwangshe.net 等站验证 has_search 并集与单次提交
4. 再推进 US2/US3 或交付演示

### Incremental Delivery

1. Phase 1 + 2 → 基础与模拟搜索/回填（含新标签页 fallback）就绪
2. + US1（含无效 JSON 处理 T014、has_search 并集与 DOM/单次提交 T015/T016）→ 预分析可独立验收（MVP）
3. + US2 → 自测报告可独立验收
4. + US3 → CLI 与错误/日志完整
5. + Polish → 文档与 quickstart 验证

### Parallel Team Strategy

- Phase 2 完成后：开发者 A 做 US1，开发者 B 做 US2，开发者 C 做 US3（按优先级也可顺序：US1 → US2 → US3）

---

## Notes

- [P] 表示不同文件、无依赖，可并行
- [USn] 便于追溯到 spec 用户故事
- 每故事应可独立完成并独立验收
- 每任务描述中含明确文件路径，便于 LLM 执行
- 提交建议：每任务或逻辑组完成后 commit
- T014 对应 spec Edge Cases（AI/解析未返回有效 JSON 时重试或报错）；T015/T016 对应 spec Session 2026-02-20（搜索功能判定优化）、research §7 与 §8（单次只一次提交与限频）。Success Criteria SC-001～SC-006 通过各 Phase checkpoint 与 T024 验证。
