# Quick Start: 001-doubao-optimize

单次运行书源生成（预分析 + 模拟搜索 + 六模块 + 自测）的快速上手步骤。

## 前置条件

- Python 3.11+
- 已安装依赖：`pip install -e ".[llm]"` 或 `pip install -e .`（若仅做无 LLM 浅层抓取，可选）
- 启用预分析时须配置 LLM API Key（如月之暗面）：在 `.env` 或环境中设置 `MOONSHOT_API_KEY`（或 `OPENAI_API_KEY` / `ANTHROPIC_API_KEY`，视预分析实现而定）

## 单站运行（推荐带 LLM 与自测）

```bash
# 从项目根目录执行
python -m src.cli.main "http://www.example.com/" --llm --random-novel --self-test
```

- `"http://www.example.com/"`：目标小说站首页。
- `--llm`：启用预分析（调用大模型 API）。
- `--random-novel`：从预定义中文书名/作者名中随机选一个作为测试关键词。
- `--self-test`：生成书源后执行四项自测并写报告。

若需指定测试书名：使用 `--test-novel "三体"` 替代 `--random-novel`。

## 输出位置（默认 systemout/）

- 预分析: `systemout/{domain}_pre_analysis.json`
- 书源: `systemout/{domain}_legado_source.json`
- 验证日志: `systemout/{domain}_validation_log.txt`
- 自测报告: `systemout/{domain}_self_test_report.txt`

可通过 `-o DIR` 指定其他输出目录。

## 模拟搜索失败时可选回填 searchUrl

- **方式一**：在运行前或运行后，创建 `systemout/{domain}_search_url.txt`，内容为一行 searchUrl 模板（含 `{{key}}`）。下次运行同一域且模拟搜索仍失败时，pipeline 可读取该文件作为 searchUrl（若已实现该可选接口）。
- **方式二**：使用 `--search-url "https://example.com/search?q={{key}}"`，在单域运行且模拟搜索失败时回填（若已实现）。

## 无头模式（CI/后台）

```bash
python -m src.cli.main "http://www.example.com/" --llm --random-novel --self-test --headless
```

宪法要求分析时支持可见浏览器；headless 可作为可选模式用于自动化或 CI。

## 批量模式

```bash
python -m src.cli.main --batch 5 --llm
```

从 `github/bookSource.json` 取前 5 条，逐条执行并写产物到 systemout/（具体批量行为以当前实现为准）。

## 故障排查

- **预分析报错「未配置 API Key」**：设置 `MOONSHOT_API_KEY` 或相应环境变量。
- **模拟搜索失败 / searchUrl 为空**：查看日志中 `simulated_search` 相关条目（输入框是否找到、是否误点登录、导航后 URL 等）；可尝试手动获取搜索地址后使用上述文件或 `--search-url` 回填（若已实现）。
