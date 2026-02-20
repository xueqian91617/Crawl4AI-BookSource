# CLI 接口约定

与 `src/cli/main.py` 及 FR-001、FR-007、IV 对齐。

## 命令形式

```text
python -m src.cli.main [url] [OPTIONS]
```

## 位置参数

| 参数 | 必填 | 说明 |
|------|------|------|
| url | 条件 | 目标小说站首页 URL；batch 模式下不需要 |

## 选项

| 选项 | 类型 | 默认 | 说明 |
|------|------|------|------|
| -o, --output-dir | path | systemout/ | 输出目录（宪法 VII：默认 systemout/） |
| --headless | flag | False | 无头浏览器（分析时仍应支持可见模式，宪法 VI） |
| --llm | flag | False | 启用 LLM 预分析（须配置 API Key） |
| --self-test | flag | False | 生成书源后执行自测并写报告 |
| --batch N | int | - | 批量模式：从 github/bookSource.json 取前 N 条 |
| --compare-report-format | txt \| json | txt | 比较报告格式 |
| --search-only | flag | False | 仅搜索抓取（FR-011） |
| --from-corpus N | int | - | 与 --search-only 配合 |
| --augment-from-corpus | flag | False | 可选从 corpus 补全 searchUrl/exploreUrl |
| --test-novel | string | - | 测试小说名/作者名（中文） |
| --random-novel | flag | False | 从预定义中文列表随机 test_novel |
| --search-url | string | - | （可选）模拟搜索失败时使用的 searchUrl 模板 |

## 行为约定

- 未提供 url 且非 batch/search-only 时：报错并提示需要 url。
- 启用预分析（--llm 或默认流程需要）且未配置 API Key：明确报错或提示，不静默降级（宪法 II.1）。
- 关键步骤（预分析开始/结束、各模块提取、书源写入、自测）MUST 有日志（FR-007）。
