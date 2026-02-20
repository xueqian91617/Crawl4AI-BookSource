# Phase 1: Data Model

本文档描述 001-doubao-optimize 特性涉及的核心实体、字段与校验规则，与 spec 中的 Key Entities 及 AC 对齐。

## 1. 预分析结果（Pre-analysis Result）

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| site_type | string | 是 | 网站类型，如「小说网站」 |
| has_search | boolean | 是 | 是否具备搜索功能；可与 LLM 预分析取并集，由 DOM/模拟搜索发现可操作搜索时更新为 true（research §7） |
| search_url_format | string | 条件 | 搜索 URL 模板（占位符 {{key}}）；has_search 为 true 时应有 |
| encoding | string | 否 | 网页编码，如 UTF-8、GBK、GB2312 |
| anti_crawl | string | 否 | 反爬特征说明 |
| main_domain | string | 是 | 主域名，如 gashuw.com |
| book_source_group | string | 否 | 书源分组 |
| login_url | string | 否 | 登录页 URL |
| book_url_pattern | string | 否 | 书籍 URL 正则 |
| book_source_comment | string | 否 | 源注释 |
| header | object | 否 | 请求头 |
| test_novel | string | 否 | 本次使用的测试书名/作者名 |
| search_verified | boolean | 否 | 模拟搜索是否验证通过；由 pipeline 写入 |

**持久化**: `systemout/{domain}_pre_analysis.json`（FR-002）。

**校验**: 预分析 MUST 通过大模型 API 产出；占位符 MUST 为 {{key}}/{{page}}（FR-003）。

---

## 2. 书源（Legado Book Source）

与 `src/models/book_source.py` 中 `BookSource` 及 `to_legado_dict()` 对齐；与 github/bookSource.json 单条结构一致。

| 顶层字段 | 类型 | 必填 | 说明 |
|----------|------|------|------|
| bookSourceType | int | 是 | 固定 0 |
| bookSourceName | string | 是 | 书源名称 |
| bookSourceUrl | string | 是 | 书源 URL（首页） |
| searchUrl | string | 条件 | 搜索 URL 模板；有搜索时须有（可为空字符串表示未验证） |
| exploreUrl | string | 否 | 发现页 URL |
| ruleSearch | object | 是 | 搜索规则；有搜索时须含 bookList、name、author、bookUrl 等子字段（AC-3.1） |
| ruleBookInfo | object | 是 | 详情规则 |
| ruleToc | object | 是 | 目录规则 |
| ruleContent | object | 是 | 正文规则 |
| ruleExplore | object | 否 | 发现规则 |

**校验**: 占位符 {{key}}/{{page}}；rule* 结构完整（FR-010、SC-006）。

---

## 3. 模拟搜索捕获（Simulated Search Captured）

内部结构，用于 hook 与 pipeline 间传递（research.md 结论）。

| 字段 | 类型 | 说明 |
|------|------|------|
| search_triggered | boolean | 是否触发了输入与提交 |
| final_url | string | 导航后的 page.url()，由 hook 写入 |
| error | string | 错误信息 |
| input_selector | string | 匹配到的输入框选择器 |
| submit_method | string | 提交方式，如 click:selector 或 Enter |
| navigation_occurred | boolean | 是否发生导航 |
| request_captured_url | string | 可选，由 request 监听捕获的搜索请求 URL |

**校验**: 若使用 final_url，须与首页 URL 不同且通过验证（关键词或书籍链接）；若使用 request_captured_url，须为 GET/POST 可模板化的 URL。

---

## 4. 自测报告（Self-test Report）

| 检查项 | 类型 | 说明 |
|--------|------|------|
| 基础信息 | pass/fail | name、url 等必填字段 |
| 搜索 URL | pass/fail | 存在且占位符正确 |
| 章节信息 | pass/fail | 章节列表非空或可解析 |
| 正文内容 | pass/fail | 正文长度或可获取性 |

**持久化**: `systemout/{domain}_self_test_report.txt`（或等效）；失败时含优化建议（FR-006）。

---

## 5. 可选：searchUrl 注入

- **文件**: `systemout/{domain}_search_url.txt`，内容为单行 URL 模板（可含 `{{key}}`）。
- **CLI**: `--search-url "URL_TEMPLATE"`，单域运行且模拟搜索失败时生效。

无单独数据模型；pipeline 读取后写入 `search_data["search_url"]` 并可在预分析或报告中标记来源为「注入」。
