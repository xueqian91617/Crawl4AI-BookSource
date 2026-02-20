# Tasks: Legado Book Source Generator

**Input**: Design documents from `specs/001-legado-source-generator/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: Test tasks are included only in Polish phase (contract test, integration/demo). Spec does not request TDD; no test-first tasks in user story phases.

**Organization**: Tasks grouped by user story so each story can be implemented and tested independently.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: User story (US1, US2, US3) for story phases only
- Include exact file paths in descriptions

## Path Conventions

- **Single project** (per plan.md): `src/`, `tests/`, `systemout/` at repository root
- Paths: `src/models/`, `src/services/`, `src/cli/`, `src/lib/`, `tests/contract/`, `tests/integration/`, `tests/unit/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Create project structure per plan: `src/models/`, `src/services/`, `src/cli/`, `src/lib/`, `tests/contract/`, `tests/integration/`, `tests/unit/`, `systemout/` at repo root
- [x] T002 Initialize Python 3.11+ project with `requirements.txt` (Crawl4AI, optional LLM SDK) and pyproject.toml or setup.py at repo root
- [x] T003 [P] Configure linting and formatting (e.g. ruff or black + pyproject.toml) at repo root

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story

**CRITICAL**: No user story work can begin until this phase is complete

- [x] T004 Implement output path resolver with default `systemout/` at repo root in `src/lib/paths.py`
- [x] T005 [P] Create Legado book source model (structure for bookSourceType, name, url, searchUrl, bookInfo, toc, content, discovery, etc.) in `src/models/book_source.py`
- [x] T006 [P] Create validation log model (run id, per-module pass/fail, errors) in `src/models/validation_log.py`
- [x] T007 Create Crawl4AI BrowserConfig factory with visible mode (headless=False) for analysis in `src/services/crawl_config.py`
- [x] T008 在 `src/lib/logging.py` 中配置结构化错误处理与日志（步骤失败、URL、选择器）；对“需要登录”等可识别情况输出明确错误信息
- [x] T009 Ensure `systemout/` is created when needed and add to .gitignore or document in README at repo root

**Checkpoint**: Foundation ready - user story implementation can now begin

---

## Phase 3: User Story 1 - Generate Book Source from URL (Priority: P1) MVP

**Goal**: User provides e-book site URL; tool produces one Legado-compliant book source file and validation log in systemout/; analysis runs in visible mode.

**Independent Test**: Run tool with a valid public e-book site URL; confirm `systemout/{domain}_legado_source.json` and `systemout/{domain}_validation_log.*` exist and log shows per-module validity for all six modules.

### Implementation for User Story 1

- [x] T010 [P] [US1] Implement basic info extractor (step 1: site name, icon, intro, encoding, login need) in `src/services/extractors/basic_info.py`
- [x] T011 [P] [US1] Implement search extractor (step 2: search URL, params, result list CSS/XPath) in `src/services/extractors/search.py`
- [x] T012 [P] [US1] Implement discovery extractor (step 3: categories, carousel, recommend) in `src/services/extractors/discovery.py`
- [x] T013 [P] [US1] Implement detail extractor (step 4: title, author, cover, intro, toc link) in `src/services/extractors/detail.py`
- [x] T014 [P] [US1] Implement toc extractor (step 5: chapter name, link, order) in `src/services/extractors/toc.py`
- [x] T015 [P] [US1] Implement content extractor (step 6: body, prev/next, filters) in `src/services/extractors/content.py`
- [x] T016 [US1] Implement six-module pipeline orchestrator (order: basic info → search → discovery → detail → toc → content) using Crawl4AI in `src/services/pipeline.py`
- [x] T017 [US1] Implement Legado JSON serializer (consolidate extracted rules to Legado format) in `src/services/legado_serializer.py`
- [x] T018 [US1] Implement CLI entrypoint: accept URL, resolve output dir via `src/lib/paths.py`, call pipeline, write book source and validation log to systemout/ in `src/cli/main.py`
- [x] T019 [US1] Wire visible BrowserConfig (headless=False) and per-module validation log writing in `src/services/pipeline.py` and `src/cli/main.py`
- [x] T020 [US1] 在 `src/services/pipeline.py` 中生成并写入验证日志（使用 `src/models/validation_log.py` 的模型），包含六模块有效性及明确错误信息，无静默失败

**Checkpoint**: User Story 1 complete - one URL run produces JSON + validation log in systemout/ with visible browser

---

## Phase 4: User Story 2 - Optional LLM for Ambiguous Sites (Priority: P2)

**Goal**: User can optionally configure LLM; system uses it to improve or fallback rule extraction for ambiguous or failed pages.

**Independent Test**: Run without LLM (tool still works); run with LLM config against ambiguous site and confirm log reflects LLM use when applicable.

### Implementation for User Story 2

- [x] T021 [P] [US2] Add LLM config loading (API key or config path from env/file) in `src/lib/llm_config.py`
- [x] T022 [US2] Integrate LLMExtractionStrategy fallback in pipeline when extraction fails or is ambiguous in `src/services/pipeline.py`
- [x] T023 [US2] Add optional LLM CLI flag or env in `src/cli/main.py`
- [x] T024 [US2] 在 `src/services/pipeline.py` 中在触发 LLM 回退时向验证日志追加记录（使用 `src/models/validation_log.py` 的模型）

**Checkpoint**: User Story 2 complete - optional LLM improves ambiguous sites and is reported in log

---

## Phase 5: User Story 3 - Optional Self-Test of Generated Source (Priority: P3)

**Goal**: User can run self-test on generated book source; report indicates search, toc, and content fetch pass/fail.

**Independent Test**: Generate a book source, run self-test, confirm report in systemout/ with search/toc/content results.

### Implementation for User Story 3

- [x] T025 [US3] Implement self-test module (run search, toc, content fetch using generated book source and Crawl4AI) in `src/services/self_test.py`
- [x] T026 [US3] Add self-test subcommand or flag to CLI in `src/cli/main.py`
- [x] T027 [US3] Write self-test report to systemout/ (e.g. `{domain}_self_test_report.*`) in `src/services/self_test.py`

**Checkpoint**: User Story 3 complete - self-test produces report in systemout/

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Documentation, quality, and validation across all stories

- [x] T028 [P] 更新根目录 README.md：项目状态、用法、安装、输出目录（systemout/）及当前范围说明（仅支持公开、免登录的电子书站点；遇需登录站点时工具会报错提示） per constitution Governance
- [x] T029 [P] Add contract test for Legado JSON required fields (bookSourceType, name, url, searchUrl, bookInfo, toc, content, discovery) in `tests/contract/test_legado_output.py`
- [x] T030 添加集成测试与演示说明：在 `tests/integration/test_single_site.py` 中实现至少一个公开电子书站点的端到端测试；在 `docs/demo.md` 中记录演示步骤与示例命令（至少完成其一：集成测试或 demo 文档）
- [x] T031 Run quickstart.md validation (prerequisites, one-run flow, verification steps)
- [x] T032 Add clear comments for rule extraction, LLM calls, and JSON generation in `src/services/` and `src/models/` per constitution Deliverables

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - start immediately
- **Foundational (Phase 2)**: Depends on Setup - BLOCKS all user stories
- **User Story 1 (Phase 3)**: Depends on Foundational only
- **User Story 2 (Phase 4)**: Depends on Foundational; integrates with US1 pipeline
- **User Story 3 (Phase 5)**: Depends on Foundational and US1 (needs generated book source to test)
- **Polish (Phase 6)**: Depends on completed user stories

### User Story Dependencies

- **US1 (P1)**: After Phase 2 - no dependency on US2/US3
- **US2 (P2)**: After Phase 2 - extends pipeline and CLI from US1
- **US3 (P3)**: After Phase 2 and US1 - consumes US1 output for self-test

### Within Each User Story

- Extractors (T010-T015) can be implemented in parallel
- Pipeline (T016) depends on all extractors
- Serializer (T017) and validation log (T020) used by pipeline; CLI (T018, T019) depends on pipeline

### Parallel Opportunities

- Phase 1: T003 [P] with T001/T002 after structure exists
- Phase 2: T005 [P], T006 [P] (models in parallel)
- Phase 3: T010–T015 [P] (all six extractors in parallel); T017 can proceed after T016 design
- Phase 4: T021 [P] (LLM config) in parallel with T022–T024
- Phase 6: T028 [P], T029 [P] in parallel

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Run with one URL; check systemout/ and validation log
5. Demo MVP

### Incremental Delivery

1. Setup + Foundational → foundation ready
2. US1 → test independently → MVP
3. US2 → optional LLM → test independently
4. US3 → optional self-test → test independently
5. Polish → README, contract test, quickstart validation

### Parallel Team Strategy

- After Foundational: Developer A (US1), Developer B (US2 prep/LLM config), Developer C (US3 design)
- US1 extractors T010–T015 can be split across developers in parallel

---

## Notes

- [P] = different files, no dependencies on same-phase tasks
- [USn] = task belongs to User Story n for traceability
- Each user story is independently testable per spec
- Output paths MUST default to systemout/ (constitution VII)
- Visible browser (headless=False) for analysis runs (constitution VI)
