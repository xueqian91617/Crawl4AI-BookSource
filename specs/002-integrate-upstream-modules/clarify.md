# Clarifications for 002-integrate-upstream-modules

本文档记录与豆包设计思路的对照及对当前程序的优化指引，供实现与自测对齐。

## 预分析与输入（与 spec 一致）

- **target_url**：目标小说站首页。
- **test_novel**：测试小说名，用于搜索与验证。
- **首步**：Crawl4AI 爬取首页 + AI 特征识别，输出网站类型、搜索功能/URL、编码、反爬、主域名等，写入 `{domain}_pre_analysis.json`。

---

## 6. 参考豆包设计思路的对应与优化

豆包设计来源于 `doubao.txt`（语雀 + Legado source.html 整理的书源制作步骤），以 Crawl4AI 为核心、面向 Claude/Cursor/Trae 生成自动书源程序。以下按 doubao.txt 六步与当前实现逐项对应，并标出已落实与待优化。

### 6.1 豆包六步概要（doubao.txt 原文）

| 步骤 | 名称 | 要点 |
|------|------|------|
| 1 | 环境搭建 | Crawl4AI + Playwright，验证环境；Python 3.8+，playwright install chromium。 |
| 2 | 目标网站预分析 | 输入 target_url、test_novel；爬首页，AI 输出 JSON：网站类型、搜索 URL 格式、编码、反爬、主域名；占位符 {key}。 |
| 3 | 语义化内容提取 | 3.1 搜索结果（searchList/bookName 等）；3.2 章节列表 + 正文；AI 强制 JSON；URL 补全；占位符 {key}。 |
| 4 | 映射为 Legado 书源 JSON | 严格字段映射、反爬适配（enableCookie, useAjax）、可导入。 |
| 5 | 自动测试与规则优化 | 测试：基础信息、搜索 URL、章节信息、正文内容；占位符纠错、正文过短时强化提示词等。 |
| 6 | 程序封装 | 命令行交互、异常处理、API Key 配置。 |

### 6.2 与当前实现的逐步对应表

| 豆包步骤 | 当前实现 | 说明 |
|----------|----------|------|
| 1 环境搭建 | 依赖：Crawl4AI + Playwright（pip）；无独立 verify_env 入口 | 环境由调用方/CLI 保证；可选在 CLI 启动时做 warmup。 |
| 2 预分析 | `pre_analysis.py` + CLI `--llm`，输出 site_type, has_search, search_url_format, encoding, anti_crawl, main_domain | 与 doubao 步骤 2 对齐；占位符采用 `{{key}}`（见 6.4）。 |
| 3.1 搜索结果提取 | 六模块中的 search/discovery/detail 等，基于首页或单次爬取 + LLM/启发式 | 当前为首页一次爬取 + 六模块；若需「搜索页 → 详情页」多步爬取可后续扩展。 |
| 3.2 章节与正文 | 六模块 toc/content，LLM 提取规则与正文 | 语义提取与 doubao 一致；XPath 未给出时可用 class/id 兜底（文档约定）。 |
| 4 Legado 映射 | `BookSource` + `legado_serializer.py`，rule* 与 bookSource.json 一致 | 与 doubao 示例的扁平字段（searchList/bookName）不同，采用 bookSource 的 rule* 结构（见 6.4）。 |
| 5 自动测试与优化 | `self_test.py`：当前为占位，search/toc/content 均 PASS，报告固定 | **待优化**：实现「基础信息 / 搜索 URL / 章节信息 / 正文内容」四项检查及简单优化建议。 |
| 6 程序封装 | CLI：url, --test-novel, --llm；异常与日志 | 与 doubao 封装意图一致。 |

### 6.3 已落实与待优化

- **已落实**
  - 预分析输入（target_url、test_novel）与 AI 特征识别（网站类型、搜索 URL、编码、反爬、主域名）。
  - 六模块流程与 Crawl4AI 编排；书源输出符合 Legado，顶层字段与 rule* 与 bookSource.json 对齐。
  - 占位符统一为 `{{key}}`（Legado 规范）；书源结构采用 rule*，不采用 doubao 示例中的扁平字段名。
  - CLI 与异常处理、预分析结果写入 `{domain}_pre_analysis.json`。

- **待优化**
  - **自测（步骤 5）**：在 `self_test.py` 中实现真实请求与四项检查（基础信息、搜索 URL、章节信息、正文内容），输出类似 doubao 的测试报告；正文过短或占位符错误时给出简单优化建议（如强化正文提示词、占位符替换为 `{{key}}`）。
  - **多步爬取（可选）**：若需与 doubao 完全一致的「搜索页 → 详情页 → 章节页」流程，可在 pipeline 或新模块中增加按 test_novel 请求搜索页再进入详情/章节的流程（当前以首页一次爬取 + 六模块为主）。

### 6.4 占位符与书源结构说明

- **占位符**：doubao.txt 中写为 `{key}`，Legado 规范为 `{{key}}`（及 `{{page}}` 等）。当前项目**一律采用 `{{key}}`**，生成 searchUrl 时按此输出。
- **书源结构**：doubao 示例使用扁平字段（如 searchList, bookName, chapterList, contentXPath）。当前项目以 **`github/bookSource.json`** 为字段与结构参考，使用 **ruleSearch / ruleBookInfo / ruleToc / ruleContent** 等 rule* 子结构，与 Legado 现行格式一致；语义上与「搜索结果列表 / 书名 / 章节列表 / 正文」一一对应，仅字段名与层级不同。

---

以上内容已根据 **doubao.txt** 原文对照更新，用于与 speckit.clarify 流程一致地减少歧义并指导实现与自测优化。
