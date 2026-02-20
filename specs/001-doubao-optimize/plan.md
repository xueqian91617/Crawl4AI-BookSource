# Implementation Plan: 参考豆包思路优化书源生成程序设计

**Branch**: `001-doubao-optimize` | **Date**: 2026-02-15 | **Spec**: [spec.md](./spec.md)  
**Input**: Feature specification from `specs/001-doubao-optimize/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

参考 doubao.txt 六步流程，对书源生成程序进行优化：**(1)** 预分析（目标站首页 + 大模型 API）产出网站类型、是否具备搜索、搜索 URL 格式、编码、反爬、主域名；**(2)** 通过**模拟人工搜索**获取 searchUrl（Crawl4AI 内填词/回车，以导航后 URL 或网络监听捕获）；**(3)** 语义化内容提取并映射为 Legado 书源；**(4)** 自测四项（基础信息、搜索 URL、章节、正文）与优化建议；**(5)** CLI 主入口与异常/日志可追溯。**技术要点**：预分析必须调用大模型 API（宪法 II.1）；has_search 不唯一依赖 LLM，与 DOM/模拟搜索取**并集**（任一为 true 则 has_search=true）；**DOM 指纹**（首页同时存在文本输入框与触发元素「搜索」/Search/Go）可判定有搜索，限频导致验证失败时维持 has_search 与已获 searchUrl；模拟搜索**单次运行只执行一次提交**（仅 Enter，无按钮重试），避免触发站点限频；新标签页/纯 GET 时从表单 action+name 构造 fallback；失败时可选用文件/CLI 注入 searchUrl。研究结论见 `research.md`，无遗留 NEEDS CLARIFICATION。

## Technical Context

**Language/Version**: Python 3.11+  
**Primary Dependencies**: Crawl4AI (AsyncWebCrawler, BrowserConfig, AsyncUrlSeeder, BM25ContentFilter, LLMExtractionStrategy), python-dotenv；可选 openai/anthropic 用于预分析 LLM。  
**Storage**: N/A（文件输出：systemout/ 下预分析 JSON、书源 JSON、自测报告、可选 search_url.txt）。  
**Testing**: pytest（contract/unit/integration）为项目通用能力；本特性测试以自测模块四项检查及 quickstart 端到端验证为主，不强制新增契约/单元任务。  
**Target Platform**: Windows/Linux/macOS，Crawl4AI 驱动浏览器（可见模式为默认，headless 可选）。  
**Project Type**: 单项目 CLI（src/services、cli、models、lib）。  
**Performance Goals**: 单站一次运行可接受（预分析 + 爬取 + 自测）；无硬性延迟指标。  
**Constraints**: 预分析必须调用大模型 API，无 key 时报错/提示；输出路径确定（systemout/）；书源须符合 Legado 规范；模拟搜索单次仅一次提交以防限频。  
**Scale/Scope**: 单域或批量多域；书源单条完整 rule* 结构，与 github/bookSource.json 单条一致。

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| 原则 | 结果 | 说明 |
|------|------|------|
| I. Legado Output Compliance | ✓ PASS | 书源输出符合 Legado 规范，rule* 完整，占位符 {{key}}。 |
| II. Crawl4AI as Core Engine | ✓ PASS | 爬取与模拟搜索以 Crawl4AI/Playwright 为主，无替代栈。 |
| II.1 网站分析必须调用大模型 API | ✓ PASS | 预分析通过大模型 API 完成，日志可追溯；无 key 时报错。 |
| III. Six-Module Flow | ✓ PASS | 六模块顺序不变：基础信息、搜索、发现、详情、目录、正文。 |
| IV. CLI Interface & Deterministic Output | ✓ PASS | CLI 主入口；输出至 systemout/，命名与格式确定。 |
| V. Resilience & Fallback | ✓ PASS | 异常明确报错与建议；模拟搜索失败可 fallback 构造或注入。 |
| VI. Crawl4AI Visual Analysis | ✓ PASS | 分析时默认可见浏览器；headless 为可选。 |
| VII. Output in systemout/ | ✓ PASS | 预分析、书源、自测报告、验证日志均写 systemout/。 |
| Governance（语言、引用、README） | ✓ PASS | 沟通过程使用中文；Crawl4AI 通过 pip 使用；README 需随交付更新。 |

**Overall**: PASS — 无违规，无需 Complexity Tracking。

## Project Structure

### Documentation (this feature)

```text
specs/001-doubao-optimize/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
src/
├── models/              # 书源等数据模型
├── services/            # pipeline, pre_analysis, simulated_search, legado_serializer 等
├── cli/                 # main 入口与参数
└── lib/                 # paths 等工具

tests/
├── contract/
├── integration/
└── unit/
```

**Structure Decision**: 单项目结构；核心逻辑在 `src/services`（pipeline 协调预分析、模拟搜索、六模块、自测），CLI 在 `src/cli`，输出与路径在 `src/lib/paths.py` 中配置，符合宪法与 spec。

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

无违规，本表留空。
