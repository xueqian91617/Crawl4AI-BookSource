# Feature Specification: 参考豆包思路优化书源生成程序设计

**Feature Branch**: `001-doubao-optimize`  
**Created**: 2026-02-15  
**Status**: Draft  
**Input**: User description: 参考豆包给出的思路 doubao.txt 优化设计程序

## 概述与目标

参考 **doubao.txt**（基于语雀书源制作流程与 Legado source.html 整理）中的六步设计思路，对当前书源生成程序进行优化设计，使程序在输入、预分析、语义提取、书源映射、自测与封装等方面与豆包建议的流程与要点对齐，提升可操作性与书源质量。

**设计参考**：doubao.txt 中的六步——(1) 环境搭建，(2) 目标网站预分析，(3) 语义化内容提取（搜索 + 章节/正文），(4) 映射为 Legado 书源 JSON，(5) 自动测试与规则优化，(6) 程序封装。

## Clarifications

### Session 2026-02-19

- Q: 生成的书源是否需要完整格式（含 ruleSearch 等全部 rule*），参考 github/bookSource.json？→ A: 是。生成的书源须为**完整格式**，以 `github/bookSource.json` 单条结构为参考；必须包含 **ruleSearch**（及其中子字段如 bookList、name、author、bookUrl、coverUrl、kind、lastChapter、wordCount 等可解析项）、ruleBookInfo、ruleToc、ruleContent；当站点具备搜索功能时，ruleSearch 不得为空或缺失；无搜索时可输出空对象或约定占位，但顶层 rule* 结构须完整、可直接导入 Legado。
- Q: 搜索地址（searchUrl）的获取方式应如何规定？→ A: C。始终要求通过模拟搜索获取 searchUrl（模拟输入书名/作者名并点击搜索或回车，再通过跳转 URL 或监听网络请求捕获真实搜索链接），不以页面静态解析为准。
- Q: 按照 doubao.txt 补充优化时，规格与 doubao 的对应关系？→ A: C。在 spec 中为 doubao 的「一～六」每一条写对应的验收标准或需求（逐条对齐）。
- Q: 网站分析是否必须调用大模型 API？→ A: 是。必须调用大模型 API（如月之暗面）分析网站；程序须有可追溯的 API 调用记录（如 Crawl4AI/月之暗面调用日志），不得仅依赖启发式而不调用大模型。无 API Key 时应明确报错或提示配置，不得静默降级为纯启发式分析（宪法 II.1）。
- Q: 程序中用于搜索或预分析上下文的测试书名/作者名应使用何种示例？→ A: 使用**中文**书名或作者名；当需默认或随机示例时（如演示、自动化），从预定义中文列表随机选取（如天龙八部、神雕侠侣、寻秦记、金庸、古龙、黄易等）。
- Q: 本项目沟通过程中应使用何种语言回复？→ A: 使用**中文**回复与记录。已写入项目宪法（.specify/memory/constitution.md）Governance「项目沟通语言」条。

### Session 2026-02-20

- Q: 模拟人工搜索在部分站点（如 gashuw.com）未成功，重新设计方向与 Chrome DevTools MCP 的定位？→ A: C（混合）。优先改进现有 Crawl4AI 流程（更精确的搜索表单/按钮选择器、在 hook 内用导航后的 page.url() 或 Playwright 网络监听捕获搜索请求）；失败时再尝试 MCP 辅助或人工辅助，并在 spec 中约定可选接口。
- Q: 当小说站搜索为纯静态 GET 或搜索按钮为新标签页打开（target="_blank"）时，程序应如何获取 searchUrl？→ A: 支持三种方式：（1）同页修改 target 后捕获；（2）新标签页内抓包；（3）**直接按已知 URL 模板构造**（从表单 action + 输入框 name 构造 GET 模板，或使用预分析/LLM 给出的格式；Legado 支持 UTF-8 编码）。程序实现上须增加对「新标签页打开」的检测及 fallback：在模拟搜索无导航时，从当前页表单的 action 与 keyword 参数名构造 GET searchUrl；或使用预分析中的 search_url_format；或文件/CLI 注入。

### 模拟搜索重新设计 & Chrome DevTools MCP 评估

- **设计决策**：采用**混合方案**。主路径为改进 Crawl4AI 下的模拟搜索（选择器精准化、避免误点登录等表单；用导航后 `page.url()` 或 CDP/Playwright 网络监听捕获 GET/POST 搜索请求）；当该路径失败时，支持可选「MCP 辅助」或「人工辅助」获取 searchUrl，并通过约定接口（如配置文件或 CLI 参数注入）将结果回填书源 pipeline。**纯静态 GET + 新标签页（target="_blank"）**：当搜索按钮为 `target="_blank"` 时，当前标签页不会发生导航，当前页的 request 监听也无法捕获新标签页的请求（浏览器机制）；此类站点多为纯静态 GET（如 `search.php?searchkey=关键词URLEncode`）。程序须支持 fallback——从当前页表单的 `action` 与输入框的 `name` 构造 GET 模板（如 `{action}?{name}={{key}}`），或采用预分析/LLM 返回的 search_url_format，或文件/CLI 注入；Legado 支持 UTF-8 编码。
- **Chrome DevTools MCP 必要性**：非必需。当前问题（误入 login.php、result.url 未更新）可在 Crawl4AI/Playwright 内通过选择器与 URL/网络捕获解决；MCP 作为可选增强，用于 Cursor 侧人工或半自动定位搜索地址后回填。
- **Chrome DevTools MCP 可行性**：可行。MCP 以 Node 进程运行、通过 MCP 暴露给 Cursor，可驱动 Chrome 执行搜索并查看网络；与现有 Python pipeline 的对接方式为「约定输入/输出接口」（如指定文件或环境变量传递 searchUrl），实现时需考虑 Node 依赖与 Cursor 配置，不强制改变单次 Python 命令行跑全流程的默认用法。

### Session 2026-02-20（搜索功能判定优化）

- Q: 部分网站有搜索功能但程序判断为无搜索（如 yuwangshe.net），如何优化？→ A: 采用三大核心思路：（1）**DOM 结构特征检测**：输入框（input type=text/search，name/id/class 含 search/keyword/query 等）、触发按钮（button、input[type=submit] 或文本含「搜索」）、表单包裹（form 及 action）、交互验证（模拟输入后是否有跳转/内容更新/网络请求）。（2）**动态渲染与选择器**：等待页面渲染完成再检测；选择器包容、不依赖单一 id；若搜索框初始隐藏（如导航折叠），先滚动到顶部或触发显示再检测；优先用回车提交。（3）**交互验证**：模拟输入并提交后，以跳转 URL、内容更新或网络监听结果作为「有搜索」的最终依据。可选进阶：截图验证、网络请求监听、常见小说 CMS 规则库。
- Q: 「是否具备搜索功能」（has_search）应由谁最终决定？→ A: 不唯一依赖 LLM 预分析。当 **DOM/模拟搜索** 在首页发现可操作的搜索输入并成功触发（或捕获到搜索请求）时，应判定为有搜索；与 LLM 结果取**并集**（任一为 true 则 has_search=true），避免漏判（如 yuwangshe.net 等站点）。
- Q: 站点有搜索且首次触发成功，但程序再次执行搜索时因站点限频（如 30 秒内禁止重复搜索）导致失败，被误判为无搜索，如何优化？→ A: 与 **FR-002**、**AC-2.1** 一致：（1）不得因限频导致的验证/第二次提交失败而判为无搜索；以首次成功捕获的 searchUrl 或 DOM 指纹为准。（2）DOM 指纹：首页同时存在文本输入框与触发元素（搜索/Search/Go）时即可判定有搜索，限频或网络导致验证失败也维持 has_search=true。（3）模拟搜索单次运行只执行一次提交，避免重复触发限频；已捕获 searchUrl 则不再重试提交。

## User Scenarios & Testing *(mandatory)*

### User Story 1 - 预分析输入与首步特征识别 (Priority: P1)

操作者提供目标小说站首页地址（target_url）和测试小说名（test_novel），程序首步使用爬虫与 AI 能力对网站进行预分析，输出网站类型、是否具备搜索功能、搜索 URL 格式、编码、反爬特征、主域名等结构化结果，并可将该结果持久化供后续步骤与人工查看。

**Why this priority**: 预分析是豆包步骤 2 的核心；无明确输入与首步特征识别则无法与豆包流程对齐，也无法支撑后续搜索与章节提取。

**Independent Test**: 给定 target_url 与 test_novel，运行程序首步后能获得包含网站类型、搜索 URL 格式、编码、反爬、主域名等字段的结构化输出（或文件）；输出中搜索 URL 使用占位符（如 {{key}}）而非具体关键词。

**Acceptance Scenarios**:

1. **Given** 用户提供 target_url 和 test_novel，**When** 执行程序首步，**Then** 系统产出包含网站类型、搜索功能/URL、编码、反爬、主域名等至少五项核心特征的预分析结果。
2. **Given** 预分析结果中包含搜索 URL，**When** 查看该 URL，**Then** 关键词部分以占位符形式呈现（如 {{key}}），便于后续替换为 test_novel 或用户输入。
3. **Given** 预分析完成，**When** 配置要求持久化，**Then** 结果可写入指定路径（如以主域名命名的预分析文件），便于调试与对比。

---

### User Story 2 - 自测四项检查与优化建议 (Priority: P2)

操作者在生成书源后，可运行自测逻辑；系统对「基础信息」「搜索 URL」「章节信息」「正文内容」四项进行检查，并输出可读的测试报告。当某项检查未通过（如占位符错误、正文过短、章节缺失）时，系统给出简明的优化建议（如占位符应替换为 {{key}}、强化正文提取提示词等），便于人工或后续自动化调优。

**Why this priority**: 对应豆包步骤 5；自测与优化建议形成闭环，提升书源可用性与可维护性。

**Independent Test**: 对已生成的书源运行自测后，能获得包含上述四项检查结果的报告；至少一项失败时，报告或日志中出现可操作的优化建议。

**Acceptance Scenarios**:

1. **Given** 已生成书源，**When** 执行自测，**Then** 报告包含基础信息、搜索 URL、章节信息、正文内容四项检查结果（通过/失败或等价状态）。
2. **Given** 搜索 URL 中占位符不符合规范（如缺少或错误），**When** 自测运行，**Then** 报告中标记搜索 URL 异常，并建议使用规范占位符（如 {{key}}）。
3. **Given** 正文内容过短或缺失，**When** 自测运行，**Then** 报告中标明正文检查未通过，并给出可操作的优化建议（如强化正文提取的提示词、考虑分页内容）。
4. **Given** 章节列表为空或异常，**When** 自测运行，**Then** 报告中标明章节检查未通过，并建议检查详情页或分页逻辑。

---

### User Story 3 - 命令行交互与异常处理 (Priority: P3)

操作者通过命令行输入目标 URL 与测试小说名（可选其他参数如是否启用 LLM），程序以可预测的方式执行并输出书源与日志；发生网络错误、解析失败或配置缺失时，程序给出明确错误信息与处理建议，不静默失败；关键步骤有日志可追溯。

**Why this priority**: 对应豆包步骤 6；命令行与健壮性是自动化与人工操作的基础。

**Independent Test**: 通过 CLI 传入 target_url 与 test_novel 可完成一次完整或部分运行；故意传入无效 URL 或断网时，程序输出明确错误信息；关键步骤在日志中可查。

**Acceptance Scenarios**:

1. **Given** 用户通过命令行提供 target_url（及可选 test_novel），**When** 执行程序，**Then** 程序按既定流程运行并可在指定输出目录得到书源或预分析等产物。
2. **Given** 运行中发生网络超时或目标站不可达，**When** 异常发生，**Then** 用户可见明确错误说明（非仅堆栈），并得到可操作的提示（如检查网络或 URL）。
3. **Given** 未配置 LLM API Key 而流程需要（如启用预分析），**When** 程序运行，**Then** 程序明确提示配置缺失并报错，不静默降级（宪法 II.1）；仅在非预分析路径下允许可选“无 LLM”模式。
4. **Given** 任意关键步骤（如预分析、某模块提取、书源写入）执行完毕，**When** 查看日志，**Then** 该步骤有对应日志记录，便于排查与优化。

---

### Edge Cases

- 当目标网站无搜索功能或无法识别搜索 URL 时，预分析结果应明确标记「无搜索」或「未识别」，自测中搜索 URL 检查可据此判为不适用或失败并给出建议。
- 当 AI 或解析未返回有效 JSON 时，在启用预分析/LLM 的路径上程序应重试或明确报错并记录日志，不得回退到纯启发式分析（宪法 II.1）；仅在不启用预分析的可选模式下可回退到启发式。不应因单次解析失败导致整次运行无输出。
- 当书源输出中占位符与 Legado 规范不一致（如仅 {key} 而非 {{key}}）时，自测应识别并建议替换为规范形式。
- 当正文或章节依赖多页（分页）时，程序可优先保证首页或首章可用，并在自测或文档中说明分页为后续优化项。
- 当搜索模块未提取到有效规则时，书源输出仍须包含 ruleSearch 键（可为空对象或占位子字段），保证与 bookSource.json 单条结构一致，便于 Legado 导入与后续人工补全。
- 当模拟搜索无法执行或失败（如无搜索框、超时、验证码、请求被拦截、误点登录等非搜索表单）时，程序须明确记录或报错，并在预分析/书源中标记「搜索未验证」或留空 searchUrl；不得静默回退为仅用页面静态解析得到的 URL 作为正式书源输出（与 FR-002b 一致）。此时可走 MCP 辅助或人工辅助接口回填 searchUrl（若实现该可选路径）。
- **当搜索为纯静态 GET 且按钮为 target="_blank"（新标签页打开）时**：当前标签页无导航，当前页 Network/request 监听无法捕获新标签页请求。程序须支持 fallback：从首页表单的 `action` 与搜索输入框的 `name` 构造 GET 模板（如 `{action}?{name}={{key}}`），或使用预分析/LLM 的 search_url_format，或文件/CLI 注入；Legado 支持 UTF-8 编码，可直接构造 searchUrl。
- **当 LLM 判为无搜索但首页存在可操作搜索框时**（如 yuwangshe.net）：程序须通过 DOM 检测或模拟搜索尝试发现输入框/按钮/表单；若可触发搜索（跳转或网络请求），则判定为有搜索并与 LLM 结果取并，执行 searchUrl 捕获与写入，避免漏判。可选实现手段：等待动态渲染、滚动到顶部、遍历可见输入框、优先回车提交；进阶可选截图验证、网络监听、常见小说 CMS 规则库。
- **当站点限频（如 30 秒内禁止重复搜索）导致第二次提交或验证失败时**：不得因该失败判为无搜索；应以首次成功捕获的 searchUrl 或 DOM 指纹为准，维持 has_search=true，且模拟搜索单次运行只执行一次提交（完整规定见 **FR-002**、**AC-2.1**）。

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**：系统 MUST 接受目标小说站首页地址（target_url）与测试小说名（test_novel）作为主要输入；可通过命令行参数或等效方式提供。
- **FR-002**：系统 MUST 将「目标网站预分析」作为首步或紧接爬取的首个逻辑步骤；预分析输出 MUST 包含至少：网站类型、是否具备搜索功能、搜索 URL 格式、编码、反爬特征、主域名；输出可为结构化数据或文件（如 {domain}_pre_analysis.json）。预分析 MUST 通过调用大模型 API（如月之暗面）完成，并在日志中留下可追溯的 API 调用记录；不得仅用启发式而不调用大模型（宪法 II.1）。未配置 API Key 时 MUST 明确报错或提示，不得静默降级为纯启发式。**是否具备搜索功能（has_search）** 不唯一依赖 LLM：须结合 **DOM 结构特征检测**（输入框、按钮、表单、交互验证）与**动态渲染处理**（等待渲染、灵活选择器、必要时触发隐藏搜索框）；当 DOM 或模拟搜索发现可操作搜索时，与 LLM 结果取并集（任一为 true 则 has_search=true），避免漏判。**DOM 指纹**：当首页同时存在文本输入框（input type=text/search 或 name/id/class 含 search/keyword/query）与触发元素（button、input[type=submit] 或可见文本含「搜索」/「Search」/「Go」）时，可判定有搜索，即使后续验证因站点限频（如 30 秒内禁止重复搜索）失败也维持 has_search=true。模拟搜索在单次运行中只执行一次提交，避免重复触发限频。
- **FR-002b**：搜索地址（searchUrl）MUST 通过**模拟人工搜索**获取（混合方案）：(1) **主路径**：在目标站首页使用 Crawl4AI 执行「输入随机书名/作者名 → 点击搜索或回车 → 以导航后 page.url() 或 Playwright/CDP 网络监听捕获跳转 URL 或请求」得到真实搜索链接；须优化选择器与表单识别，避免误点登录等非搜索表单。(2) **新标签页/纯静态 GET fallback**：当检测到搜索表单为 `target="_blank"` 或模拟搜索无导航时，可从当前页表单的 `action` 与搜索输入框的 `name` 构造 GET 模板（如 `{action}?{name}={{key}}`），或采用预分析/LLM 的 search_url_format；Legado 支持 UTF-8 编码。(3) **失败时**：可选用 MCP 或人工辅助，并通过约定接口（文件或 CLI 参数）回填。不得仅依赖首页静态解析作为**唯一**依据；构造出的模板或预分析格式可作为 fallback 的合法来源。适用于所有具备搜索功能的电子书站点。
- **FR-003**：预分析结果中的搜索 URL 模板 MUST 使用 Legado 规范占位符（如 {{key}}、{{page}}），不得在输出中保留用户输入的测试小说名作为固定字符串。
- **FR-004**：系统 MUST 支持基于 Crawl4AI 的语义化内容提取（或等效能力），覆盖搜索结果、章节列表、正文内容等 Legado 书源所需核心字段；提取结果映射到 Legado 书源结构（如 rule* 或项目采用的 bookSource.json 格式）。
- **FR-005**：系统 MUST 提供自测能力，对生成的书源执行至少四项检查：基础信息（如 name、url 等必填字段）、搜索 URL（含占位符正确性）、章节信息（章节列表非空或可解析）、正文内容（正文长度或可获取性）；自测结果 MUST 以可读报告形式输出（如文件或控制台）。
- **FR-006**：当自测中任一项检查未通过时，系统 SHOULD 在报告或日志中给出简明优化建议（如占位符纠错、强化正文提取提示词、检查详情页分页）；每条建议宜控制在两句话以内且包含至少一个可执行动作，非技术用户能理解。
- **FR-007**：系统 MUST 通过命令行作为主入口；关键步骤（预分析开始/结束、各模块提取、书源写入、自测）MUST 有日志输出，便于调试与优化。
- **FR-008**：系统 MUST 对网络错误、解析失败、配置缺失等异常给出明确错误信息与处理建议；核心流程中不得静默忽略导致无书源输出或无效输出。
- **FR-009**：书源输出 MUST 符合 Legado 规范，可直接导入 Legado；占位符与字段结构 MUST 与项目既定标准（如 bookSource.json 的 rule*、{{key}}）一致。
- **FR-010**：书源输出 MUST 为**完整格式**，以 `github/bookSource.json` 单条为参考：必须包含 **ruleSearch**、ruleBookInfo、ruleToc、ruleContent 等 rule* 子结构；当站点有搜索功能时，ruleSearch 须包含可解析子字段（如 bookList、name、author、bookUrl、coverUrl、kind、lastChapter、wordCount 等），不得整体缺失 ruleSearch；无搜索时 ruleSearch 可为空对象或约定占位，但顶层 rule* 键须存在，保证与 bookSource.json 结构一致。

### Key Entities

- **target_url**：目标小说站首页 URL，预分析与爬取的入口。
- **test_novel**：测试用小说名或作者名，用于搜索验证与自测上下文；可选但推荐提供。**须使用中文**（如天龙八部、神雕侠侣、寻秦记、金庸、古龙、黄易等）；程序在需默认或随机示例时，应从预定义中文书名/作者名列表中随机选取。
- **预分析结果**：包含网站类型、搜索 URL 格式、编码、反爬、主域名等字段的结构化输出；可持久化为 {domain}_pre_analysis.json。
- **书源（Legado 书源）**：符合 Legado 规范的 JSON，**完整格式**参考 `github/bookSource.json` 单条：含 name、url、searchUrl 及 **ruleSearch**、ruleBookInfo、ruleToc、ruleContent（及可选 ruleExplore）等 rule* 子结构；ruleSearch 须存在且在有搜索时含 bookList、name、author、bookUrl、coverUrl 等子字段；输出路径与命名可配置，默认可写入 systemout/ 或等效目录。
- **自测报告**：包含基础信息、搜索 URL、章节信息、正文内容四项检查结果及失败时的优化建议的可读文档或日志。

### Assumptions

- 当前项目已具备 Crawl4AI 与 Legado 书源生成的基础流程（如六模块或等效）；本规格在既有架构上对齐豆包思路进行优化，不替代既有宪章或技术栈选择。
- 网站分析（预分析及语义化提取）须符合宪法 II.1（见 FR-002）；实现须保证在启用预分析时有可追溯的 API 调用与日志，无 key 时报错或提示。
- 占位符规范以 Legado 现行要求为准（如 {{key}}）；与 doubao.txt 中 {key} 的差异以项目与 Legado 规范为准。
- 书源字段结构以项目既有约定为准（如 rule* 与 bookSource.json 对齐）；与 doubao 示例中的扁平字段名（searchList、bookName 等）的差异已在 002 的 clarify 中说明，本特性不改变既有结构选择。
- 自测可依赖既有 Crawl4AI 或 HTTP 能力对生成的书源进行「搜索 / 目录 / 正文」的可达性检查；实现时可先实现检查逻辑与报告，再逐步增强为真实请求校验。
- 当程序需提供默认或随机测试书名/作者名（如 CLI 未传 --test-novel 时的演示、或自动化脚本）时，须使用中文示例并从预定义列表随机选取（如天龙八部、神雕侠侣、寻秦记、金庸、古龙、黄易等）。

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**：操作者仅需提供 target_url 与 test_novel（或等效输入），即可在一次运行中获得预分析结果与书源（或明确失败原因）。
- **SC-002**：预分析输出中搜索 URL 使用规范占位符的比例为 100%（即凡输出搜索 URL 处均使用 {{key}} 等规范形式）。
- **SC-003**：自测报告包含「基础信息、搜索 URL、章节信息、正文内容」四项检查；至少一项失败时，报告中包含至少一条可操作的优化建议。
- **SC-004**：运行失败或异常时，用户能在日志或控制台看到明确错误说明与处理建议，无需查阅源码即可判断原因。
- **SC-005**：关键步骤（预分析、各模块提取、书源写入、自测）在日志中可追溯，支持在单次运行内定位到具体步骤。当启用预分析或 LLM 时，日志中须可见大模型 API 调用记录（如 Crawl4AI/月之暗面请求或等效标记），不得出现“仅启发式、无 API 调用”的正式分析运行。
- **SC-006**：生成的书源 JSON 包含完整 rule* 结构（含 ruleSearch）；当站点有搜索时，ruleSearch 非空且含至少 bookList、name、bookUrl 等子字段，与 bookSource.json 单条格式一致。

上述 SC（SC-001～SC-006）通过各用户故事的 Independent Test / Checkpoint 及 tasks 中的 T024（quickstart 场景验证）进行验收。

## 与 doubao.txt 一～六的逐条验收对齐

以下验收与 doubao.txt 中「一、基本」至「六、正文」逐条对应，作为可测试的完成标准。

### 一、基本（对应预分析 + 基础信息模块）

- **AC-1.1**：程序爬取目标站首页后，书源输出或预分析结果中须包含：书源 URL（bookSourceUrl/主域名）、书源名称（bookSourceName）、可选书源分组（bookSourceGroup）、可选登录 URL（loginUrl）、可选书籍 URL 正则（bookUrlPattern）、可选请求头（header）、可选源注释（bookSourceComment）。
- **AC-1.2**：预分析或基础信息输出须包含网页编码（UTF-8/GBK/GB2312）及反爬特征说明（如验证码/登录/IP 限制/动态渲染）。

### 二、搜索检测与抓取（对应预分析 + 搜索模块）

- **AC-2.1**：程序能检测目标站是否具备搜索功能：结合 **DOM 结构特征**（输入框 type=text/search、name/id/class 含 search/keyword/query；触发元素：button、input[type=submit] 或可见文本含「搜索」/「Search」/「Go」；表单、交互验证）、**动态渲染**（等待页面渲染、灵活选择器、必要时滚动或触发隐藏搜索框）、与 **LLM 预分析取并**；并在预分析或书源中明确标记。当首页**同时存在**文本输入框与上述触发元素时，即可判定有搜索（DOM 指纹），即使后续验证因站点限频失败也维持 has_search=true。不得仅凭 LLM 判无搜索即跳过模拟搜索；模拟搜索单次运行只执行一次提交，避免重复触发限频。
- **AC-2.2**：若存在搜索，须**通过模拟人工搜索**抓取搜索地址（searchUrl）（混合方案）：主路径为 Crawl4AI 在首页模拟输入随机书名或作者名、点击**正确的搜索表单/按钮**或回车触发搜索，再通过**跳转后的 page.url()** 或**监听网络请求**（如 page.on("request")）捕获真实搜索链接或 AJAX/API 接口；选择器须优先匹配搜索表单、避免误点登录等非搜索表单。当模拟搜索无导航（如 target="_blank" 或纯静态 GET）时，可从当前页表单的 action 与搜索输入框的 name 构造 GET 模板，或采用预分析/LLM 的 search_url_format。失败时可选用 MCP 辅助或人工辅助并通过约定接口回填。不得仅依赖首页 HTML/Markdown 静态解析。支持 GET 形式（含 {{key}}、可选 {{page}}）；若为 POST 或需编码，须支持 Legado 约定写法。**结果须验证**：响应为 HTTP 2xx 且满足下列之一——(a) 结果页正文或 DOM 中包含输入的关键词，或 (b) 结果页存在至少一个符合书籍详情链接模式的链接；验证失败时该次捕获的 URL 不视为有效 searchUrl，按模拟搜索失败处理（见 Edge Cases）。若验证失败系因站点限频（如 30 秒内禁止重复搜索）或网络原因，见 Edge Case：不丢弃已通过导航或表单 fallback 获得的 searchUrl，维持 has_search=true。
- **AC-2.3**：搜索 URL 中关键词处 MUST 使用占位符 {{key}}（或 {{page}} 表示页码），不得在最终书源中保留用户输入的测试小说名作为固定字符串。

### 三、搜索规则 ruleSearch（书源 ruleSearch 子字段）

- **AC-3.1**：有搜索时，书源 ruleSearch 须包含：书籍列表规则（bookList）、书名（name）、作者（author）、可选分类（kind）、字数（wordCount）、最新章节（lastChapter）、简介（intro）、封面（coverUrl）、详情页 URL（bookUrl 或等效），与 Legado 规则语法一致。
- **AC-3.2**：searchUrl 支持 GET 与 POST 两种形态；需要时支持 charset 等配置（与 doubao 示例一致）。

### 四、详情规则 ruleBookInfo

- **AC-4.1**：书源 ruleBookInfo 须支持并尽可能输出：书名（name）、作者（author）、分类（kind）、字数（wordCount）、最新章节（lastChapter）、简介（intro）、封面（coverUrl）、目录 URL（tocUrl）；可选预处理规则。
- **AC-4.2**：提取规则须符合 Legado 选择器/正则语法（如 @text、@href、## 替换等）。

### 五、目录规则 ruleToc

- **AC-5.1**：书源 ruleToc 须包含：目录列表（chapterList）、章节名称（chapterName）、章节 URL（chapterUrl）；可选 isVip、updateTime、目录下一页（nextTocUrl）等。
- **AC-5.2**：当目录分页时，宜输出 nextTocUrl 或等效规则，或在文档/自测中说明为后续优化项。

### 六、正文规则 ruleContent

- **AC-6.1**：书源 ruleContent 须包含正文规则（content）；可选正文下一页（nextContentUrl）、webView 脚本（webJs）、资源正则（sourceRegex）、替换规则、图片样式等。
- **AC-6.2**：正文提取须过滤广告/无关内容；分页正文时宜输出 nextContentUrl 或说明为后续优化项。
