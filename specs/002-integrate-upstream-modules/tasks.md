# Tasks: Integrate Upstream Book-Source Modules

**Input**: Design documents from `specs/002-integrate-upstream-modules/`  
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: Not explicitly requested in the feature spec; implementation tasks only. Optional contract tests can be added in Polish.

**Organization**: Tasks are grouped by user story (US1, US2, US3) and by feature (Reference corpus & compare, Search-only batch FR-011). Each phase is independently testable.

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[USn]**: User story (US1, US2, US3, US4) for traceability. US4 = Search module refinement (FR-011).
- Include exact file paths in descriptions.

## Path Conventions

- Repository root: `src/`, `tests/`, `systemout/`, `github/`
- Feature docs: `specs/002-integrate-upstream-modules/`
- Analysis deliverable: `specs/002-integrate-upstream-modules/upstream-analysis.md`
- Search-only output: `systemout/search_only_batch_result.json`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Verify project structure and dependencies per plan; ensure 002 deliverables can be placed correctly.

- [x] T001 Verify project structure per plan: directories `src/`, `src/models/`, `src/services/`, `src/cli/`, `src/lib/`, `tests/`, `tests/contract/`, `systemout/`, `github/` exist at repository root
- [x] T002 Verify dependencies in `requirements.txt`: Crawl4AI (pip), python-dotenv; document optional LLM (Moonshot) in README or specs/002 if missing
- [x] T003 [P] Ensure `github/README.md` exists with instructions to obtain/update clones (github/crawl4ai, github/legado); ensure `systemout/` is default output in `src/lib/paths.py` or equivalent

**Checkpoint**: Repo structure and paths ready for 002 deliverables

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Prerequisites that MUST be in place before user story implementation. No user story work starts until this phase is complete.

- [x] T004 Document clone state and how to obtain/update clones in `specs/002-integrate-upstream-modules/upstream-analysis.md` (or a stub) or `github/README.md`: state that runtime does not require clones (FR-006)
- [x] T005 [P] Verify key-step logging in `src/services/pipeline.py`: URL fetched, module started/finished, selector/rule extracted, rule/JSON written; add any missing log points and document them in quickstart or analysis (FR-007)
- [x] T006 Verify constitution compliance: no embedding of Crawl4AI or Legado source in `src/`; Crawl4AI used via pip only; generated output under `systemout/` (FR-004)
- [x] T006a Document or verify in `specs/002-integrate-upstream-modules/upstream-analysis.md` (or plan) that FR-008 (LLM/Moonshot invocation when configured) is satisfied by existing pipeline or 001; add a one-line note if owned elsewhere (FR-008)

**Checkpoint**: Foundation ready—user story implementation can begin

---

## Phase 3: User Story 1 - Upstream Analysis and Documentation (Priority: P1) — MVP

**Goal**: Produce a structured analysis document that lists crawl4ai and legado modules relevant to book source generation, with roles and mapping to the six-module flow and Legado output (FR-001, FR-002).

**Independent Test**: Deliver an analysis artifact under specs or docs; a reader can verify each listed path exists in the upstream clone and understand its purpose. Mapping table links six modules + Legado output to Crawl4AI, Legado, and project components.

- [x] T007 [US1] Create `specs/002-integrate-upstream-modules/upstream-analysis.md` with skeleton sections: Crawl4AI, Legado, Mapping table, Reference versions (FR-002)
- [x] T008 [US1] Populate Crawl4AI section in `specs/002-integrate-upstream-modules/upstream-analysis.md`: list paths under `github/crawl4ai` relevant to crawling/extraction (e.g. extraction strategies, AsyncWebCrawler, BrowserConfig); for each, state role and which of the six modules or Legado output it supports (FR-001)
- [x] T009 [US1] Populate Legado section in `specs/002-integrate-upstream-modules/upstream-analysis.md`: list paths under `github/legado` that define book source structure or rule types (e.g. source.d.ts, bookSourceEditConfig); map to output fields (ruleSearch, ruleBookInfo, etc.) (FR-001)
- [x] T010 [US1] Add mapping table to `specs/002-integrate-upstream-modules/upstream-analysis.md`: rows = six modules (basic info, search, discovery, detail, toc, content) + Legado output; columns = Crawl4AI components, Legado components, project components (e.g. `src/services/extractors/*`, `src/services/legado_serializer.py`) (FR-001)
- [x] T011 [US1] Add reference versions and clone instructions to `specs/002-integrate-upstream-modules/upstream-analysis.md`: clone date/commit, how to update; state that main program runs without clones (FR-006)

**Checkpoint**: User Story 1 complete—analysis document exists and satisfies analysis-document contract

---

## Phase 4: User Story 2 - Schema and Output Alignment with Upstream (Priority: P2)

**Goal**: Align generated book source output (field names, structure, rule shapes) with Legado definitions and source.html rule grammar; document authoritative references and any intentional differences (FR-003).

**Independent Test**: Compare a generated `systemout/{domain}_legado_source.json` with Legado definitions; document differences. Confirm key-step logs and visibility per quickstart.

- [x] T012 [US2] Compare `src/models/book_source.py` and `src/services/legado_serializer.py` output to Legado rule* fields (ruleSearch, ruleBookInfo, ruleToc, ruleContent, ruleExplore); document any intentional differences in `specs/002-integrate-upstream-modules/upstream-analysis.md` or a short alignment subsection (FR-003)
- [x] T013 [US2] Ensure generated rule strings conform to source.html; add or update rule-grammar check in `specs/002-integrate-upstream-modules/contracts/rule-grammar-reference.md` or `tests/contract/` if present (FR-003)
- [x] T014 [US2] Document authoritative reference for book source format in `README.md` or `specs/002-integrate-upstream-modules/upstream-analysis.md`: Legado source.html and source.d.ts; bookSource.json as format reference; how the project stays in sync (FR-003)

**Checkpoint**: User Story 2 complete—schema/rule alignment documented; output matches Legado structure

---

## Phase 5: User Story 3 - Adopt or Reference Upstream Patterns (Priority: P3)

**Goal**: Document at least one concrete adoption or reference to an analyzed upstream module (e.g. LLMExtractionStrategy, rule* sub-structure); verify no upstream source is embedded (FR-005, FR-004).

**Independent Test**: Identify one adoption documented and traceable to an analyzed module; confirm no github/crawl4ai or github/legado code in main program path.

- [x] T015 [US3] Document at least one adoption or reference in `specs/002-integrate-upstream-modules/upstream-analysis.md`: e.g. Crawl4AI LLMExtractionStrategy usage in `src/services/pipeline.py`, or Legado rule* structure in `src/models/book_source.py` and `src/services/legado_serializer.py`; link to analyzed module path (FR-005)
- [x] T016 [US3] Verify no upstream source embedded: grep or review confirms references to `github/crawl4ai` and `github/legado` are only in docs, specs, or tests—not in `src/` import or runtime path (FR-004)

**Checkpoint**: User Story 3 complete—adoption documented; constitution compliance confirmed

---

## Phase 6: Reference Corpus & Compare (FR-009, FR-010)

**Purpose**: Implement reference-corpus–driven workflow: load entries from `github/bookSource.json`, run generator per site, compare output with reference (structure alignment + selector-level diff), write reports under systemout/. Initial scope: first N entries (e.g. 100).

**Independent Test**: For a site present in bookSource.json, run generator then compare; structure pass/fail and per-field selector diff report appear under systemout/. Optional: batch over first N entries.

- [x] T017 Implement loader for `github/bookSource.json`: read JSON array, optionally take first N entries (e.g. 100), resolve `bookSourceUrl` per entry; add module in `src/services/book_source_corpus.py` (FR-009)
- [x] T018 Implement structure alignment in `src/services/compare.py`: given generated book source dict and reference entry dict, compute pass/fail—expected rule* keys (ruleSearch, ruleBookInfo, ruleToc, ruleContent; optionally ruleExplore) present in generated (FR-010)
- [x] T019 Implement selector-level diff in `src/services/compare.py`: for each rule* object present in both generated and reference, for each sub-field emit generated value and reference value; write report to `systemout/{domain}_compare_report.txt` or `systemout/{domain}_compare_report.json` per contracts/compare-workflow.md (FR-010)
- [x] T020 Add CLI mode in `src/cli/main.py` (e.g. `--batch N`): for each of first N entries from bookSource.json, run pipeline for bookSourceUrl, then run compare, write per-site book source and compare report to systemout/ (FR-009)

**Checkpoint**: Reference corpus workflow functional; compare reports under systemout/

---

## Phase 7: Search-Only Batch Mode (FR-011) [US4]

**Goal**: Dedicated batch command/mode that crawls multiple e-book sites (10–50 per run) with Crawl4AI to extract search box links only; output per-site Legado searchUrl template and structured data to `systemout/search_only_batch_result.json`; support multiple URL patterns and normalize to `{{key}}`/`{{page}}`; skip and record when no search box or multiple forms (FR-011, contracts/search-only-batch.md).

**Independent Test**: Run `--search-only --from-corpus 5` (or equivalent); `systemout/search_only_batch_result.json` exists with per-site records (domain, searchUrl or null, form_action, method, param_keyword, param_page, status). Sites with no/multiple forms have status `not_detected` or `multiple_forms` and searchUrl null.

- [x] T021 [P] [US4] Add dataclass or typed structure in `src/models/search_only_result.py` for search-only per-site record: domain, searchUrl (str | None), form_action, method, param_keyword, param_page, status (ok | not_detected | multiple_forms) per data-model.md entity 7
- [x] T022 [US4] Extend or add search-box extraction in `src/services/extractors/search.py`: from Crawl4AI crawl result (markdown or DOM), detect search form (form action URL, method GET/POST, input names for keyword and page); return structured data and normalized Legado searchUrl template string or None; set status not_detected when no form found, multiple_forms when more than one; recognize common param names (q, keyword, searchkey, wd) (FR-011)
- [x] T023 [US4] Implement URL normalization in `src/services/extractors/search.py` or shared helper: map extracted search URL to Legado placeholders `{{key}}` and `{{page}}` in output template string (FR-011, contract search-only-batch.md)
- [x] T024 [US4] Implement search-only batch runner in `src/services/` (e.g. `src/services/search_only_batch.py`): load site list from `src/services/book_source_corpus.py` (first N) or from passed list; for each site run Crawl4AI crawl then search extraction; collect per-site results; write `systemout/search_only_batch_result.json` with array or object of per-site records; log per site (detected / skipped with reason) (FR-011)
- [x] T025 [US4] Add CLI entry in `src/cli/main.py`: `--search-only` and `--from-corpus N` (or equivalent subcommand/args); invoke search-only batch runner; output path `systemout/search_only_batch_result.json`; support configurable N in 10–50 range (FR-011)
- [x] T026 [US4] Add key-step logging for search-only run in `src/services/search_only_batch.py`: per site log whether search box detected, skipped (not_detected / multiple_forms), or extracted searchUrl (FR-007)

**Checkpoint**: Search-only batch mode functional; JSON artifact and logs per contract

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Documentation updates and final validation.

- [x] T027 [P] Update `specs/002-integrate-upstream-modules/quickstart.md` and root `README.md` with reference corpus, compare workflow, and search-only batch steps (batch, compare report location, `--search-only --from-corpus N`, output `systemout/search_only_batch_result.json`, success criteria) (FR-009, FR-010, FR-011)
- [x] T028 Run quickstart validation: produce/update analysis doc, verify schema alignment, confirm Crawl4AI visibility and key-step logs; if Phase 6 done, run single-site or batch compare; if Phase 7 done, run search-only batch and confirm `systemout/search_only_batch_result.json` and logs

**Checkpoint**: Docs and quickstart aligned; full quickstart pass

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies—start immediately.
- **Phase 2 (Foundational)**: Depends on Phase 1—blocks all user stories.
- **Phase 3 (US1)**: Depends on Phase 2—no dependency on US2/US3/US4.
- **Phase 4 (US2)**: Depends on Phase 2; benefits from US1 (analysis doc) but can proceed with spec + plan only.
- **Phase 5 (US3)**: Depends on Phase 2 and ideally Phase 3 (analysis doc exists to document adoption).
- **Phase 6 (Reference corpus)**: Depends on Phase 2; pipeline and systemout/ must exist; can run after or in parallel with US1–US3.
- **Phase 7 (Search-only, US4)**: Depends on Phase 2 **and on T017** (corpus loader from Phase 6); reuses `src/services/book_source_corpus.py` and Crawl4AI. Complete T017 before Phase 7 when using `--from-corpus N`; can run in parallel with US1–US3 once T017 is done.
- **Phase 8 (Polish)**: Depends on completion of desired prior phases.

### User Story Dependencies

- **US1 (P1)**: After Foundational only—delivers analysis doc.
- **US2 (P2)**: After Foundational; alignment doc can reference US1 analysis.
- **US3 (P3)**: After Foundational; adoption doc references US1 analysis.
- **Reference corpus (Phase 6)**: Independent of US1–US3; only needs pipeline and bookSource.json.
- **US4 Search-only (Phase 7)**: After Foundational; reuses corpus loader (T017) for --from-corpus; independent of US1–US3.

### Within Each Phase

- Phase 3: T007 before T008–T011 (skeleton then content).
- Phase 6: T017 (loader) before T018–T020; T018 and T019 in same module; T020 uses T017–T019.
- Phase 7: T021 [P] can be first; T022–T023 (extraction + normalization) before T024 (batch runner); T024 before T025 (CLI); T026 (logging) with T024.

### Parallel Opportunities

- Phase 1: T003 [P] with T001/T002 if different owners.
- Phase 2: T005 [P] and T006a can run in parallel with T004/T006.
- Phase 3: T008 and T009 [US1] can be parallel after T007.
- Phase 4: T013 [P] can be parallel with T012.
- Phase 7: T021 [P] (dataclass) in parallel with other prep; T022 and T023 in same file sequentially.

---

## Parallel Example: User Story 1

```text
# After T007 skeleton exists:
T008: Populate Crawl4AI section in specs/002-integrate-upstream-modules/upstream-analysis.md
T009: Populate Legado section in specs/002-integrate-upstream-modules/upstream-analysis.md
# Then T010 mapping table, T011 reference versions.
```

---

## Parallel Example: Search-Only Batch (Phase 7)

```text
# T021: Add per-site record type in src/models/ or src/services/
# T022+T023: Implement extraction + normalization in src/services/extractors/search.py
# T024: Implement batch runner in src/services/search_only_batch.py
# T025: Add --search-only and --from-corpus N in src/cli/main.py
# T026: Add logging in search_only_batch.py
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001–T003).
2. Complete Phase 2: Foundational (T004–T006).
3. Complete Phase 3: User Story 1 (T007–T011).
4. **STOP and VALIDATE**: Reader can open upstream-analysis.md and verify paths and mapping.
5. Deliver analysis document as first increment.

### Incremental Delivery

1. Setup + Foundational → foundation ready.
2. US1 (T007–T011) → analysis doc deliverable (MVP).
3. US2 (T012–T014) → schema/rule alignment documented.
4. US3 (T015–T016) → adoption documented; constitution check.
5. Phase 6 (T017–T020) → reference corpus and compare workflow.
6. Phase 7 (T021–T026) → search-only batch mode (FR-011).
7. Polish (T027–T028) → quickstart and README updated; full validation.

### Optional Parallel Team

- After Phase 2: Developer A → US1; Developer B → US2; Developer C → Phase 6 (corpus + compare).
- After T017: Developer D → Phase 7 (search-only batch) using corpus loader.

---

## Notes

- [P] = different files or no ordering constraint; safe to run in parallel.
- [USn] maps task to user story for traceability; US4 = Search module refinement (FR-011).
- Each user story phase is independently testable per Independent Test in spec.
- Commit after each task or logical group.
- All tasks include explicit file or path references.
- Format: every task uses `- [ ] Tnnn [P?] [USn?] Description with path`.
