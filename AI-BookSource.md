\### 开发目标

基于Crawl4AI（https://github.com/unclecode/crawl4ai）爬虫工具，结合Legado阅读APP（https://github.com/gedoor/legado）的书源规则（https://mgz0227.github.io/The-tutorial-of-Legado/Rule/source.html），开发一个自动化程序：输入电子书网站域名后，自动爬取网站结构/内容，按Legado书源规范生成可直接导入的书源配置（JSON格式），参考书源示例：https://legado.aoaostar.com/sources/b778fe6b.json，书源制作流程参考：https://www.yuque.com/legado/yuan/pe61gy、https://www.bilibili.com/video/BV1V64y1872J/?vd\_source=433b4f5c024a903b59ffb4dc6e2dce53。



\### 核心要求

\#### 1. 程序核心流程

程序需按Legado书源的6大核心模块（基本信息、搜索、发现、详情页、目录、正文），通过Crawl4AI完成自动化分析与配置生成：

\- 步骤1：基础信息采集（Crawl4AI爬取网站根域名，提取网站名称、图标、简介、编码、是否需要登录等）；

\- 步骤2：搜索功能解析（Crawl4AI模拟搜索请求，提取搜索接口/路径、请求方式、参数、结果列表的CSS/XPath规则）；

\- 步骤3：发现页解析（Crawl4AI爬取网站首页/分类页，提取发现页分类列表、轮播、推荐位的CSS/XPath规则）；

\- 步骤4：书籍详情页解析（Crawl4AI爬取任意书籍详情页，提取书名、作者、封面、简介、目录入口的CSS/XPath规则）；

\- 步骤5：目录页解析（Crawl4AI爬取目录页，提取章节名称、章节链接、章节顺序的CSS/XPath规则）；

\- 步骤6：正文页解析（Crawl4AI爬取章节正文页，提取正文内容、上一章/下一章链接的CSS/XPath规则，过滤广告/无关内容）；

\- 步骤7：整合所有规则，生成符合Legado规范的JSON书源文件（包含header、变量、各模块规则、筛选器等）。



\#### 2. 技术栈与工具要求

\- 基于Python开发，核心依赖Crawl4AI（AsyncWebCrawler、URL Seeder、BM25内容过滤、LLM结构化提取）；

\- 支持异步爬取，自动处理JS动态加载页面（Crawl4AI的BrowserConfig配置）；

\- 内置LLM（如GPT/Claude）辅助解析模糊规则（比如通过Crawl4AI提取页面HTML后，调用LLM分析最优CSS/XPath）；

\- 生成的JSON书源需严格匹配Legado规则语法（如规则变量、正则替换、选择器优先级、翻页规则等）；

\- 程序需包含异常处理（如网站反爬、页面结构异常时自动降级为LLM分析）。



\#### 3. 程序交互与输出

\- 命令行交互：输入电子书网站域名（如https://example.com），可选配置LLM API Key；

\- 输出：生成`{域名}\_legado\_source.json`文件，附带规则验证日志（标注各模块规则的有效性）；

\- 可选功能：自动测试书源（调用Crawl4AI验证搜索/目录/正文爬取是否正常）。



\### 参考规范（关键）

1\. Legado书源核心字段：`bookSourceType`（类型）、`name`（名称）、`url`（域名）、`searchUrl`（搜索规则）、`bookInfo`（详情页规则）、`toc`（目录规则）、`content`（正文规则）、`discovery`（发现页规则）等；

2\. Crawl4AI使用要点：

&nbsp;  - 配置BrowserConfig处理动态页面（headless模式、viewport、JS执行）；

&nbsp;  - 使用AsyncUrlSeeder发现网站内URL结构；

&nbsp;  - 用BM25ContentFilter过滤无关内容，提取核心文本；

&nbsp;  - 用LLMExtractionStrategy结构化解析页面元素（如提取正文CSS选择器）。



\### 交付物

1\. 完整可运行的Python程序（含依赖清单requirements.txt）；

2\. 注释清晰，关键步骤（如规则提取、LLM调用、JSON生成）附带说明；

3\. 测试示例（如爬取某公开电子书网站生成书源的演示）。

