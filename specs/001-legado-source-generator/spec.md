# Feature Specification: Legado Book Source Generator

**Feature Branch**: `001-legado-source-generator`
**Created**: 2025-02-15
**Status**: Draft
**Input**: User description from [AI-BookSource.md](../../AI-BookSource.md) — automate Legado book source generation from e-book site URL; six modules; CLI output and validation log under systemout/.
**Engine**: [Crawl4AI](https://github.com/unclecode/crawl4ai)（爬虫与规则分析） | [Crawl4AI 文档](https://docs.crawl4ai.com/)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Generate Book Source from URL (Priority: P1)

User provides an e-book site URL via the command line and receives a single Legado-compliant book source file and a validation log that indicates per-module rule validity. All generated files are written to the project's designated output directory (systemout/). The analysis runs in a visible or observable mode so the user can follow the crawl and adjust as needed.

**Why this priority**: Delivering an importable book source from a URL is the core value; without it there is no product.

**Independent Test**: Run the tool with a valid public e-book site URL; verify that a book source file and a validation log appear in the output directory and that the log indicates which modules passed or failed.

**Acceptance Scenarios**:

1. **Given** a valid public e-book site URL, **When** the user runs the tool with that URL, **Then** a book source file and a validation log are produced in the designated output directory.
2. **Given** the tool is running, **When** the analysis executes, **Then** the crawl/analysis flow is visible or observable so the user can inspect and adjust.
3. **Given** the tool has finished, **When** the user opens the validation log, **Then** each of the six modules (basic info, search, discovery, detail, toc, content) has a clear validity indication.

---

### User Story 2 - Optional LLM for Ambiguous Sites (Priority: P2)

User optionally configures an LLM (e.g. API key or config path) and runs the same flow. The system uses the LLM to improve rule extraction when page structure is ambiguous or complex, producing better selectors or fallback rules.

**Why this priority**: Enhances quality on difficult sites but is not required for the MVP.

**Independent Test**: Run the tool with LLM configured against an e-book site with non-standard structure; verify that the generated book source and log reflect improved or fallback rules where applicable.

**Acceptance Scenarios**:

1. **Given** the user has not configured an LLM, **When** the user runs the tool, **Then** the tool still runs and produces a book source using non-LLM extraction where possible.
2. **Given** the user has configured an LLM, **When** parsing fails or is ambiguous, **Then** the system may use the LLM to infer rules and report this in the log.
3. **Given** LLM is configured, **When** a module's automatic extraction returns no selector or is marked failed, **Then** the system MAY invoke the LLM for that module and report LLM usage in the validation log.
---

### User Story 3 - Optional Self-Test of Generated Source (Priority: P3)

User optionally runs a self-test for the generated book source. The system verifies that search, toc, and content fetch work for the generated source and produces a pass/fail or validation report.

**Why this priority**: Confirms validity of the book source but can be implemented as a supplementary module after the six core modules.

**Independent Test**: Generate a book source, then run the self-test; verify that the report indicates success or failure for search, toc, and content fetch.

**Acceptance Scenarios**:

1. **Given** a generated book source file, **When** the user runs the self-test, **Then** the system produces a report indicating whether search, toc, and content fetch succeed.
2. **Given** the user does not run the self-test, **When** the tool has produced a book source and validation log, **Then** the run is still considered complete.

---

### Edge Cases

- What happens when the site uses anti-scraping or blocks requests? The system MUST report the failure clearly and MUST NOT silently skip or fake results; optional fallback to LLM-assisted inference may be used when specified.
- What happens when the site structure is malformed or non-standard? The system MUST attempt extraction, report which modules failed, and MAY use optional LLM to infer rules where configured.
- What happens when requests time out? The system MUST report timeouts and which step failed; no silent failures.
- What happens when the site requires login? Assumption: initial scope is public e-book sites that do not require login; login-supported sites may be out of scope unless clarified.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST accept an e-book site URL as primary input via the command line.
- **FR-002**: System MUST produce exactly one Legado-compliant book source artifact per run, consolidating all six modules (basic info, search, discovery, detail, toc, content) in the required order.
- **FR-003**: System MUST write all generated artifacts (book source file, validation log, and any debug outputs) to the project's designated output directory (systemout/).
- **FR-004**: System MUST run the analysis in a visible or observable mode so the user can follow the crawl and adjust.
- **FR-005**: System MUST produce a validation log that indicates per-module rule validity for the six modules.
- **FR-006**: System MAY accept optional LLM configuration (e.g. API key or config path). When configured, the system MAY use the LLM to improve or fallback rule extraction when: (a) automatic extraction yields no usable selector for a module, (b) multiple conflicting candidates are found, or (c) a module is marked failed in the validation log and the user has enabled LLM fallback.
- **FR-007**: System MAY provide an optional self-test that verifies search, toc, and content fetch for the generated source and produces a pass/fail or validation report.
- **FR-008**: For the core flow, the system MUST report errors clearly and MUST NOT silently fail. Applicable scenarios (e.g. anti-scraping, timeouts, parse failures) and optional LLM fallback are defined in **Edge Cases** below.

### Key Entities

In this specification, "book source" means the Legado-compliant artifact unless otherwise stated.

- **Book source**: The Legado-compliant artifact (single file) produced by the tool; contains header, variables, module rules, and filters importable into Legado.
- **E-book site**: The target website identified by URL; source of pages to be analyzed for the six modules.
- **Validation log**: Output that indicates per-module rule validity (e.g. which of the six modules passed or failed).
- **Self-test report**: Optional output from the self-test module indicating whether search, toc, and content fetch succeed for the generated source.

### Assumptions

- "Supported" e-book sites mean public sites that do not require login unless otherwise clarified.
- The designated output directory is systemout/ at the project root (per project constitution).
- The six-module order and Legado compliance are governed by the project constitution.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A user can produce an importable Legado book source from a supported public e-book site in a single run.
- **SC-002**: The validation log clearly indicates which of the six modules passed or failed for each run.
- **SC-003**: When the optional self-test is run, the user can see whether search, toc, and content fetch succeed for the generated source.
- **SC-004**: When the site blocks requests or structure is malformed, the user receives clear error reporting and no silent failures for the core flow.
