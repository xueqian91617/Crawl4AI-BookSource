# Phase 0: Research

本文档记录 001-doubao-optimize 特性在技术选型与实现方式上的研究结论，用于消除 Technical Context 中的不确定性并指导 Phase 1 设计。

## 1. 模拟搜索中「导航后 URL」的获取方式

**Decision**: 在 Crawl4AI 的 `after_goto` 钩子内，在触发搜索并 `expect_navigation` 成功后，**立即读取 `page.url()`** 并写入与 pipeline 共享的捕获结构（如 `captured["final_url"]`）；pipeline 在 `crawler.arun()` 返回后**优先使用该捕获的 URL** 作为「搜索结果页 URL」，仅当未捕获时再使用 `result.url`。若采用请求监听方案，则在同页内使用 Playwright 的 `page.on("request")` 或 CDP 监听，在导航或 XHR/fetch 发出时记录请求 URL，再与关键词参数匹配以得到 searchUrl。

**Rationale**: 当前 Crawl4AI 返回的 `result.url` 在部分流程下仍为初始请求 URL，不会随 hook 内导航更新。因此必须在 hook 内主动读取 `page.url()` 并带出，否则会误判为「无导航」（如 gashuw.com 案例）。请求监听作为补充，可应对 POST 或 AJAX 搜索（地址栏不变）。

**Alternatives considered**:
- 仅依赖 `result.url`：已证实会错误保留首页 URL，不采纳。
- 完全改用 Chrome DevTools MCP 驱动搜索：增加 Node 与 Cursor 依赖，主路径不采纳；作为失败时可选辅助（spec 已约定）。

---

## 2. 搜索表单/按钮选择器与「避免误点登录」

**Decision**: (1) 优先使用**与搜索强相关的选择器**：输入框优先 `form[action*="search"] input`、`input[name="searchkey"]`、`input[name="keyword"]` 等，且**限定在同一 form 内**；按钮优先同一 form 内的 `input[type="submit"]` 或 `button[type="submit"]`，避免使用全局首个 `input[type="submit"]`（可能对应登录表单）。(2) 在匹配到输入框后，**解析其所在 `<form>` 的 `action` 与 `method`**，若 `action` 含 "login" 或 "log" 则跳过该 form，继续尝试下一候选。(3) 保留现有 SEARCH_INPUT_SELECTORS / SEARCH_BUTTON_SELECTORS 顺序，但增加「仅限当前 form 内」的按钮匹配逻辑。

**Rationale**: gashuw.com 实测中点击了 `input[type="submit"]` 后跳转到 login.php，说明页面上存在多个 form，当前实现匹配到了登录表单的提交按钮。通过「输入框所在 form + 同 form 内 submit」可绑定到正确的搜索表单。

**Alternatives considered**:
- 仅调整选择器顺序：无法保证多 form 时选对，需与 form 作用域结合。
- 用 LLM 识别搜索框：延迟与成本高，且 spec 主路径为 Crawl4AI 自动化，不首选。

---

## 3. Playwright 网络请求监听捕获搜索 URL

**Decision**: 在 `after_goto` 内、执行 fill/click 之前，注册 `page.on("request", handler)`，在 handler 中过滤：请求 URL 包含常见搜索路径（如 `/search`、`search.php`、`/s`）或查询参数含关键词参数名（keyword、key、q、searchkey、wd）；若为 GET，直接记录该 URL 作为候选 searchUrl；若为 POST，记录 URL 与 method/body 用于构建 Legado 的 `,{"method":"POST",...}` 后缀。在 `expect_navigation` 完成或超时后，从已记录请求中选取「与当前关键词匹配且响应成功」的一条作为最终候选，再经现有验证逻辑（关键词或书籍链接）确认。

**Rationale**: 部分站点采用 POST 或 AJAX 搜索，地址栏不变，仅靠 `page.url()` 无法得到 searchUrl；通过请求监听可拿到真实请求 URL 与 method，符合 AC-2.2 与 FR-002b。

**Alternatives considered**:
- 仅用 `page.url()`：无法覆盖 POST/AJAX，不充分。
- CDP Network.enable + 解析：与 Playwright 的 request 事件等价，优先用 Playwright 以保持栈统一。

---

## 4. 失败时可选「searchUrl 注入」接口（MCP / 人工）

**Decision**: 约定**可选**接口：(1) **文件注入**：若存在 `systemout/{domain}_search_url.txt`（或约定文件名），且内容为非空 URL 模板（可含 `{{key}}`），则 pipeline 在该域模拟搜索失败时读取该文件作为 searchUrl 回填；(2) **CLI 参数**：如 `--search-url "https://example.com/search?q={{key}}"`，仅当该次运行针对单域且模拟搜索失败时生效。二者均不改变「主路径必须模拟搜索」的语义；仅作为失败后的可选回填，且可在自测报告中标注「searchUrl 来自注入」。

**Rationale**: spec 明确失败时可选用 MCP 辅助或人工辅助；约定文件或 CLI 后，人工或 MCP 侧可将得到的 URL 写入文件或通过参数传入，无需改 Python 内部实现即可回填。

**Alternatives considered**:
- 环境变量：可行但不如文件/CLI 可追溯，作为备选。
- 仅文档说明不实现接口：会降低「可选 MCP/人工」的可操作性，故约定最小接口。

---

## 5. 预分析 LLM 与日志可追溯性

**Decision**: 维持现有预分析流程：调用月之暗面（或配置的 OpenAI/Anthropic）API，在 `pre_analysis.py` 及调用处打日志（如 `llm_api_called`、`llm_pre_analysis_success`、provider/model）。无需新增研究项；宪法 II.1 已满足。

**Rationale**: 当前实现已有 API 调用与日志；spec 与宪法仅要求可追溯，不要求变更供应商。

---

## 6. 纯静态 GET + 新标签页（target="_blank"）fallback

**Decision**: 当模拟搜索**无导航**（如搜索按钮为 `target="_blank"`，当前页不跳转；或表单为 GET 但在新标签打开）且 request 监听未捕获到搜索请求时，程序须支持 **fallback 构造**：(1) 从**当前页已匹配的搜索表单**读取 `form.action` 与搜索输入框的 `name`，构造 GET 模板 `{action}?{name}={{key}}`（相对 action 需与首页 URL 拼接）；(2) 若 pipeline 已有**预分析**结果且含 `search_url_format`，则**优先采用**该模板作为 searchUrl，不再依赖同页导航或 request。Legado 支持 UTF-8 编码，构造出的 URL 可直接使用。

**Rationale**: 新标签页打开的请求不会出现在当前页的 Network/request 监听中（浏览器机制）；此类站点多为纯静态 GET（如 `search.php?searchkey=关键词`）。从表单 action + 参数名或预分析 LLM 输出构造，无需真实跳转即可得到合法 searchUrl，符合 spec FR-002b (2) 与 Edge Case。

**Alternatives considered**:
- 仅依赖文件/CLI 注入：增加人工步骤；程序内 fallback 可自动覆盖 gashuw.com 等站点。
- 在新标签页内打开 DevTools 抓包：非自动化，不纳入主路径。

---

## 总结

- **导航后 URL**：hook 内用 `page.url()` 写入共享 `captured`，pipeline 优先使用。
- **选择器与误点登录**：限定「输入框所在 form + 同 form 内 submit」；排除 action 含 login 的 form。
- **POST/AJAX 搜索**：`page.on("request")` 监听并过滤搜索请求，记录 URL/method/body 作为候选。
- **纯静态 GET / 新标签页**：无导航时从表单 action + 输入 name 构造 GET 模板，或采用预分析 search_url_format。
- **失败回填**：可选 `systemout/{domain}_search_url.txt` 或 `--search-url`，用于 MCP/人工回填。

---

## 7. has_search 并集与 DOM/动态渲染检测

**Decision**: **(1) has_search 不唯一依赖 LLM**。最终 `has_search` = LLM 预分析结果 **OR** DOM/模拟搜索发现可操作搜索（任一为 true 则 has_search=true）。**(2) Pipeline**：无论预分析中 `has_search` 为何，均**执行一次** DOM/模拟搜索尝试；若在首页发现可操作搜索输入并成功触发（跳转或捕获到搜索请求），则视该站为有搜索，并更新预分析/书源中的 has_search 为 true，执行 searchUrl 捕获与写入。**(3) DOM 与动态渲染**：在模拟搜索或独立预检中实现或强化——输入框检测（input type=text/search，name/id/class 含 search/keyword/query 等）；按钮/表单检测且限定在同一 form 内；等待页面渲染完成后再检测；选择器包容、不依赖单一 id；若搜索在折叠/隐藏区域则滚动到顶或触发显示后再检测；优先尝试回车提交。**(4) 交互验证**：以跳转 URL、内容更新或网络监听作为「有搜索」的最终依据（与现有逻辑一致）。可选进阶：截图验证、网络监听、常见小说 CMS 规则库（可列为后续优化）。

**Rationale**: 部分站点（如 yuwangshe.net）LLM 判为无搜索但首页实有可操作搜索框；仅靠 LLM 会漏判并跳过模拟搜索，导致 searchUrl 缺失。与 LLM 取并集 + 始终尝试 DOM/模拟搜索可避免漏判，符合 spec Session 2026-02-20（搜索功能判定优化）与 FR-002、AC-2.1。

**Alternatives considered**:
- 仅信任 LLM：会导致漏判，不采纳。
- 仅信任 DOM/模拟搜索：LLM 可提供 search_url_format 等有用信息，保留并取并集。

---

## 8. 单次只一次提交与限频

**Decision**: **(1) 单次运行只执行一次提交**：模拟搜索在单次运行中仅执行**一次**提交动作（优先 Enter，不在此次运行内再尝试点击搜索按钮），避免重复触发站点限频（如 30 秒内禁止重复搜索）。若 Enter 后无导航/超时，**不再**尝试按钮点击，直接使用表单 fallback（form action + input name 构造 GET）或已有捕获结果。**(2) 限频导致验证失败**：不得因限频或网络原因导致的验证失败而丢弃已通过导航或表单 fallback 获得的 searchUrl；维持 has_search=true，书源中保留已获得的 searchUrl（见 spec AC-2.2 与 Edge Case）。**(3) DOM 指纹**：当首页同时存在文本输入框（含 search/keyword/query 等）与触发元素（搜索/Search/Go）时，可判定具备搜索功能，即使后续验证因限频失败也维持 has_search=true。

**Rationale**: 部分站点在短时间重复提交后会限频，若先 Enter 再点按钮会导致第二次提交触发限频并误判为无搜索；单次只提交一次可避免。限频/网络失败不应推翻已成功捕获的 searchUrl 与 DOM 判定。

**Alternatives considered**:
- Enter 失败后再试按钮：会触发限频，不采纳。
- 限频时丢弃 searchUrl：与 spec Edge Case 冲突，不采纳。

---

## 总结（更新）

- **导航后 URL**：hook 内用 `page.url()` 写入共享 `captured`，pipeline 优先使用。
- **选择器与误点登录**：限定「输入框所在 form + 同 form 内 submit」；排除 action 含 login 的 form。
- **POST/AJAX 搜索**：`page.on("request")` 监听并过滤搜索请求，记录 URL/method/body 作为候选。
- **纯静态 GET / 新标签页**：无导航时从表单 action + 输入 name 构造 GET 模板，或采用预分析 search_url_format。
- **失败回填**：可选 `systemout/{domain}_search_url.txt` 或 `--search-url`，用于 MCP/人工回填。
- **has_search 并集**：与 LLM 取并；无论 LLM 结果如何都执行 DOM/模拟搜索，发现可操作搜索则 has_search=true 并执行 searchUrl 捕获。
- **单次一次提交与限频**：单次运行仅 Enter 一次，不重试按钮；限频/网络失败不丢弃已获 searchUrl，维持 has_search；DOM 指纹可判定有搜索。

上述结论无 NEEDS CLARIFICATION 遗留，可直接进入 Phase 1 设计与合约编写。
