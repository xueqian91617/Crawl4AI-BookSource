# Contract: 自测报告（Self-Test Report）

**Feature**: 001-doubao-optimize | **Consumers**: 用户、后续调优脚本

## 用途

定义自测四项检查结果的输出格式与放置位置，满足 FR-005、FR-006。

## 输出位置

- 默认：`systemout/{domain}_self_test_report.txt`（或同路径的 .json 等，由实现选择）
- `{domain}` 与书源/预分析一致。

## 四项检查

| 检查项 | 通过条件 | 失败时建议（示例） |
|--------|----------|---------------------|
| 基础信息 | name、url 等必填字段存在且非空 | 补全书源必填字段 name、url |
| 搜索 URL | searchUrl 存在且含 `{{key}}` | 将搜索 URL 中的关键词参数改为占位符 {{key}} |
| 章节信息 | 章节列表（如 ruleToc）可解析且非空 | 检查详情页章节列表或分页加载 |
| 正文内容 | 正文规则存在且（若执行请求）正文长度/可获取性达标 | 强化正文提取的 AI 提示词或检查分页 |

## 报告内容要求

- 每项检查 MUST 有明确结果：PASS 或 FAIL（或等价表述）。
- 当至少一项为 FAIL 时，报告 MUST 包含至少一条可操作的优化建议（可来自上表或等价文案）。
- 报告为人类可读（纯文本或简单 key-value）；便于非技术用户理解。

## 文本格式示例（非强制）

```text
Self-test report: {domain}
基础信息: PASS
搜索 URL: FAIL - 占位符错误
  建议: 将搜索 URL 中的关键词参数改为占位符 {{key}}
章节信息: PASS
正文内容: FAIL - 正文过短
  建议: 强化正文提取的 AI 提示词或检查分页
```

## 与 doubao 步骤 5 的对应

- doubao 的 test_legado_source 输出「基础信息」「搜索URL」「章节信息」「正文内容」及优化建议；本契约与之对齐并约束为至少一条建议。
