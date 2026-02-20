# AI-BookSource

从电子书网站 URL 自动生成 Legado 书源（JSON）的 CLI 工具。基于 Crawl4AI，按六模块顺序（基本信息、搜索、发现、详情、目录、正文）分析站点并输出符合 Legado 规范的书源文件与验证日志。

## 当前范围

- **仅支持公开、免登录的电子书站点**。若站点需要登录，工具会报错提示，当前版本不支持登录流程。
- 所有生成物（书源 JSON、验证日志、自测报告）均输出到项目根目录下的 **`systemout/`** 目录，保持项目根与源码区整洁。

## 环境要求

- Python 3.11+
- [Crawl4AI](https://github.com/unclecode/crawl4ai)（见 `requirements.txt`）
- **预分析必须使用大模型 API**（宪法 II.1）：使用 `--test-novel` 或 `--llm` 时，须在项目根目录 `.env` 中配置 `MOONSHOT_API_KEY`（或 `OPENAI_API_KEY`），未配置将报错，不静默降级。仅在不启用预分析时可为无 LLM 模式（如本地调试或 CI）。月之暗面（Moonshot）为默认推荐；也可使用 OpenAI/Anthropic 作为备选。

## 安装

```bash
pip install -r requirements.txt
# 可选：安装 LLM 依赖
# pip install openai anthropic
```

从项目根目录运行（确保 `src` 在 Python 路径中）：

```bash
# 方式一：设置 PYTHONPATH 后运行
set PYTHONPATH=%CD%
python src/cli/main.py https://example-ebook-site.com

# 方式二：以模块方式运行
python -m src.cli.main https://example-ebook-site.com
```

## 用法

```text
python -m src.cli.main [URL] [-o OUTPUT_DIR] [--headless] [--llm] [--self-test] [--test-novel NAME] [--random-novel] [--search-url URL]
python -m src.cli.main --batch N [-o OUTPUT_DIR] [--compare-report-format txt|json]
python -m src.cli.main --search-only [--from-corpus N] [-o OUTPUT_DIR] [--headless]
```

- **URL**（target_url）：目标小说网站首页（如 `https://example.com`）；使用 `--batch` 或 `--search-only` 时可省略。
- **-o, --output-dir**：输出目录，默认 `systemout/`。
- **--headless**：无头浏览器模式（默认为可见窗口，便于调试）。
- **--llm**：启用 LLM 深度分析及预分析（优先使用 `MOONSHOT_API_KEY` 月之暗面；或 `OPENAI_API_KEY` / `ANTHROPIC_API_KEY`）。
- **--test-novel NAME**：测试小说名（如 `三体`），与 URL 配合使用；指定后会先做目标站预分析（网站类型、搜索、编码、反爬、主域名），结果写入 `systemout/{domain}_pre_analysis.json`。
- **--self-test**：生成书源后运行自测并写入 `systemout/{domain}_self_test_report.txt`。
- **--random-novel**：从预定义中文书名/作者名中随机选一个作为 test_novel（与 --llm 配合）。
- **--search-url URL**：模拟搜索失败时使用的 searchUrl 模板（如 `https://example.com/search?q={{key}}`），仅单域运行时生效。
- **--batch N**：批量模式：从 `github/bookSource.json` 读取前 N 条书源，逐条抓取并生成书源，再与参考条目做结构对比与选择器 diff，报告写入 `systemout/{domain}_compare_report.txt`（或 `--compare-report-format json`）。
- **--search-only**：仅搜索框批量（FR-011）：从书源库取前 N 条（默认 10，可用 `--from-corpus N` 指定），仅爬取并提取搜索框 URL，输出 `systemout/search_only_batch_result.json`（每站一条记录：domain、searchUrl、status 等）。

## 输出

- **书源文件**：`systemout/{domain}_legado_source.json`，格式对齐 `github/bookSource.json`（含 bookSourceComment、enabled、lastUpdateTime 等）；**完整格式**（001 FR-010）：始终包含 ruleSearch、ruleBookInfo、ruleToc、ruleContent 等 rule* 键（无数据时为 `{}`），可直接导入 Legado。
- **验证日志**：`systemout/{domain}_validation_log.txt`，记录六模块有效性及错误信息。
- **预分析结果**（使用 `--test-novel` 或 `--llm` 时）：`systemout/{domain}_pre_analysis.json`，含网站类型、是否搜索、搜索 URL 格式、编码、反爬、主域名等。
- **自测报告**（使用 `--self-test` 时）：`systemout/{domain}_self_test_report.txt`，含基础信息、搜索 URL、章节信息、正文内容四项检查及失败时的优化建议（001 doubao-optimize）。

按豆包思路的完整运行步骤与 doubao 一～六 AC 参考见：`specs/001-doubao-optimize/quickstart.md`（target_url、test_novel、预分析/书源/自测产物路径及成功标准）。

## 上游参考（github/）与 002 集成分析

项目根目录下的 **`github/`** 存放上游仓库的克隆，仅作参考与集成分析，**不参与运行**：

- **`github/crawl4ai`**：本工具通过 **`pip install crawl4ai`**（见 `requirements.txt`）安装并调用 Crawl4AI，运行时 `import crawl4ai`。此处克隆用于查阅 API、调试或本地可编辑安装（`pip install -e github/crawl4ai`）。
- **`github/legado`**：Legado 阅读 APP 源码，用于查阅书源规则与字段含义。输出格式以 [Legado 书源规则](https://mgz0227.github.io/The-tutorial-of-Legado/Rule/source.html) 为准。

详见 `github/README.md`。书源字段与规则语法以 [Legado 书源规则](https://mgz0227.github.io/The-tutorial-of-Legado/Rule/source.html) 及 `github/bookSource.json` 为格式参考；与上游对齐说明见 `specs/002-integrate-upstream-modules/upstream-analysis.md` 与 `specs/001-legado-source-generator/contracts/legado-output-reference.md`。

**002 范围**（Crawl4AI 为核心、与 Legado 对齐、不嵌入上游代码）：上游模块与六模块流程的对照、书源与规则语法的对齐说明、可见模式与关键步骤日志的配置，见 **[上游分析文档](specs/002-integrate-upstream-modules/upstream-analysis.md)**；快速步骤见 [quickstart](specs/002-integrate-upstream-modules/quickstart.md)。

## 参考

- [Legado 书源规则](https://mgz0227.github.io/The-tutorial-of-Legado/Rule/source.html)
- [Crawl4AI 文档](https://docs.crawl4ai.com/)
- 项目规范与宪章见 `.specify/memory/constitution.md`、`AI-BookSource.md`。
