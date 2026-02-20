# 与参考书源对齐的设计说明

## 目标

生成的书源 JSON 在**结构**上对齐社区参考（如 `github/bookSource.json`），便于直接导入 Legado，并为后续从占位规则升级为真实选择器预留扩展点。

## 参考书源 vs 原生成格式

| 维度 | 参考书源 (ujxsw.com) | 原生成格式 |
|------|----------------------|------------|
| 规则形态 | **结构化**：ruleSearch / ruleBookInfo / ruleToc / ruleContent / ruleExplore 对象，每项为独立 Legado 规则串 | **扁平**：bookInfo / toc / content 为单条 `key:value\|\|` 拼接串 |
| 搜索 | searchUrl 相对路径 `searchbooks.php?searchkey={{key}}`；ruleSearch 含 bookList、bookUrl、name、author 等 | searchUrl 完整 URL；无 ruleSearch |
| 发现 | exploreUrl 多行 `分类::path/{{page}}/\n...`；ruleExplore 含 bookList、bookUrl、name 等 | exploreUrl 空；无 ruleExplore |
| 正文 | ruleContent.content 带 `##正则##替换` 净化广告 | content 单选择器，无净化 |

## 已做优化

1. **数据模型**（`BookSource`）  
   - 增加可选字段：`rule_search`、`rule_book_info`、`rule_toc`、`rule_content`、`rule_explore`（均为 `dict[str, str]`）。  
   - 导出时：若存在结构化规则则输出 ruleSearch / ruleBookInfo / ruleToc / ruleContent / ruleExplore；否则回退到扁平 bookInfo / toc / content。

2. **序列化**（`legado_serializer`）  
   - 从六个 extractor 的返回值**统一映射**到 Legado 子段名：  
     - detail → ruleBookInfo（name, author, coverUrl, intro, tocUrl）  
     - toc → ruleToc（chapterList, chapterName, chapterUrl）  
     - content → ruleContent（content；若有 filter_regex 则拼成 `选择器##正则`）  
     - search → ruleSearch（bookList, bookUrl, name, 以及可选的 author/coverUrl/lastChapter/kind）  
     - discovery → ruleExplore（bookList, bookUrl, name, author 等）  
   - searchUrl 占位符使用 `{{key}}`（与 Legado 规范一致）。

3. **契约与规范**  
   - `specs/001-legado-source-generator/contracts/legado-output-reference.md` 中补充了“Structured Rules”一节，说明 rule* 与扁平字段的对应关系及实现偏好。

## 后续可做（提升到参考书源级质量）

- **选择器来源**：当前 extractor 仍为占位选择器。可：  
  - 用 LLM（如已接入的月之暗面）根据 `crawler_result.markdown` / 页面结构输出**真实**的 Legado 规则串；或  
  - 从参考书源（同站或同模板）做域名/模板匹配，复用或微调 rule*。  
- **searchUrl**：从页面中解析搜索表单的 action / 请求 URL（或 LLM 推断），生成相对路径如 `searchbooks.php?searchkey={{key}}`。  
- **exploreUrl**：在 discovery 阶段解析分类链接，拼成 `分类名::path/{{page}}/\n...`。  
- **正文净化**：在 content 提取中识别广告/无关块，输出 `content##regex##replacement` 形式的 ruleContent.content。

这样，程序在**结构**上已与参考书源对齐；**选择器与 URL 的准确性**可随 LLM 或站点模板规则逐步增强。
