# Contract: 预分析输出（Pre-Analysis Output）

**Feature**: 001-doubao-optimize | **Consumers**: pipeline、CLI、人工查看

## 用途

定义首步「目标网站预分析」产出的结构与放置位置，满足 FR-002、FR-003。

## 输出位置

- 默认：`systemout/{domain}_pre_analysis.json`
- `{domain}` 由预分析结果中的主域名得到（或从 target_url 解析）；与书源文件命名一致。

## 结构（JSON）

以下字段为必选或强烈推荐；实现可增加额外字段（如 has_search 的布尔形式）。

| 字段 | 类型 | 必选 | 说明 |
|------|------|------|------|
| site_type | string | 推荐 | 网站类型，如 "小说网站"、"其他" |
| has_search | boolean 或 string | 推荐 | 是否具备小说搜索功能；可与 DOM/模拟搜索取并集，pipeline 发现可操作搜索时可更新为 true |
| search_url_format | string | 有搜索时必选 | 搜索 URL 模板，关键词处 MUST 使用 `{{key}}`，不得为 test_novel 原文 |
| encoding | string | 推荐 | 如 "UTF-8"、"GBK"、"GB2312" |
| anti_crawl | string | 推荐 | 如 "无"、"验证码"、"动态渲染"、"登录" |
| main_domain / domain | string | 必选 | 主域名，用于相对 URL 补全 |

## 校验规则

- 若存在 `search_url_format`，则必须包含子串 `{{key}}`（Legado 规范）。
- 文件编码为 UTF-8。

## 与 doubao 步骤 2 的对应

- doubao 中的 `search_url`、`charset`、`anti_crawl`、`domain` 与本契约字段一一对应；占位符以本项目规范 `{{key}}` 为准。
