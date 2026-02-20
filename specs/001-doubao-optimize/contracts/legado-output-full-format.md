# Contract: Legado 书源完整格式输出（FR-010 / SC-006）

**Feature**: 001-doubao-optimize | **Date**: 2026-02-19

## 目的

规定本特性生成的书源 JSON 必须为**完整格式**，与 `github/bookSource.json` 单条结构一致，确保可直接导入 Legado 且无缺失顶层 rule*。

## 必须存在的顶层键

生成的书源 JSON 必须包含以下键（缺失即违反契约）：

| 键 | 说明 | 无数据时的允许值 |
|----|------|------------------|
| **ruleSearch** | 搜索规则 | 有搜索：须含 bookList、name、author、bookUrl、coverUrl 等可解析子字段；无搜索：可为 `{}` 或约定占位，键不得缺失 |
| ruleBookInfo | 书籍详情规则 | 与既有实现一致 |
| ruleToc | 目录规则 | 与既有实现一致 |
| ruleContent | 正文规则 | 与既有实现一致 |
| ruleExplore | 发现规则（若项目已用） | 可选，若已采用则须存在 |

以及 Legado 通用必填：name、url、searchUrl（占位符 `{{key}}`）等。

## 验收

- 任意一次成功生成的书源文件（如 `systemout/{domain}_legado_source.json`）中，**必须出现 `ruleSearch` 键**。
- 当预分析或搜索模块识别到站点有搜索功能时，`ruleSearch` 的值须为非空对象，且包含至少 bookList、name、bookUrl 等可解析子字段。
- 当站点无搜索或未识别到搜索规则时，`ruleSearch` 键仍须存在，值可为 `{}`。

## rule* 子字段（与 doubao 一～六逐条验收对齐）

- **ruleSearch**（AC-3.1）：有搜索时须含 bookList、name、author、kind、wordCount、lastChapter、intro、coverUrl、bookUrl；searchUrl 支持 GET/POST 及 Legado 后缀（如 `,{"charset":"gbk"}`）（AC-3.2）。

## 搜索 URL 与模拟搜索验证（AC-2.2）

模拟人工搜索得到候选 searchUrl 后，**结果须验证**：响应为 HTTP 2xx 且满足下列之一——(a) 结果页正文或 DOM 中包含输入的关键词（书名/作者名），或 (b) 结果页存在至少一个符合书籍详情链接模式的链接（如含 `/book/`、`/info/`、`/xiaoshuo/` 等路径）；验证失败时该次捕获的 URL 不视为有效 searchUrl，按模拟搜索失败处理（留空或标记「搜索未验证」）。
- **ruleBookInfo**（AC-4.1）：name、author、kind、wordCount、lastChapter、intro、coverUrl、tocUrl；可选预处理。
- **ruleToc**（AC-5.1）：chapterList、chapterName、chapterUrl；可选 nextTocUrl、isVip、updateTime。
- **ruleContent**（AC-6.1）：content；可选 nextContentUrl、webJs、sourceRegex、替换规则、图片样式。

## 参考

- `github/bookSource.json` 单条结构；doubao.txt 一～六
- spec.md FR-010、SC-006、AC-1.1～AC-6.2；data-model.md 书源实体
