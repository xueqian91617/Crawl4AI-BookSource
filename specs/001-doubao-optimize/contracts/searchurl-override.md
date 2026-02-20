# searchUrl 可选注入接口约定

与 spec 中「失败时 MCP 或人工辅助回填」及 research.md §4 对齐。主路径仍为模拟搜索；本接口仅在模拟搜索失败时生效。

## 1. 文件注入

- **路径**: `{output_dir}/{domain}_search_url.txt`，其中 `output_dir` 默认为 `systemout/`，`{domain}` 为当前目标站主域名（如 `www.gashuw.com` → 文件名可约定为 `www.gashuw.com_search_url.txt` 或与预分析同域的命名）。
- **内容**: 单行，为 Legado 可用的 searchUrl 模板，可含占位符 `{{key}}`、`{{page}}`。前后空白可忽略。
- **生效条件**: 当该次运行中模拟搜索未得到有效 searchUrl（search_url 为空或未验证）时，pipeline 在写入书源前检查该文件；若存在且内容非空，则使用其内容作为 `search_data["search_url"]`，并可在预分析或自测报告中标记「searchUrl 来自文件注入」。

## 2. CLI 参数注入

- **参数**: `--search-url "URL_TEMPLATE"`（建议 URL 用引号包裹）。
- **生效条件**: 单域运行（非 batch）、且模拟搜索未得到有效 searchUrl 时，使用该参数值作为 searchUrl 回填；同样可标记来源为「CLI 注入」。

## 3. 优先级

若同时存在文件与 CLI 参数，建议：CLI 参数优先于文件（便于单次覆盖）。

## 4. 与自测/报告的关系

自测报告或 validation_log 中可增加一项说明「搜索 URL 来源」：simulated_search | file_override | cli_override，便于区分自动捕获与人工/MCP 回填。
