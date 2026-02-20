# Upstream Reference Repositories

此目录存放本项目所依赖或参考的上游仓库克隆，便于本地查阅与集成分析。**主项目不直接嵌入这些代码**，运行期通过依赖与规范引用它们。**主程序运行时不需要本目录下的 clone 即可运行**（Crawl4AI 通过 pip 安装，Legado 仅作规范参考）。

## 目录说明

| 目录 | 上游仓库 | 在本项目中的用途 |
|------|----------|------------------|
| **crawl4ai/** | [unclecode/crawl4ai](https://github.com/unclecode/crawl4ai) | **运行期依赖**：主项目通过 `pip install crawl4ai`（见根目录 `requirements.txt`）安装 Crawl4AI，在代码中 `import crawl4ai` 使用。本克隆仅作源码参考、API 查阅与集成分析，不参与 Python 导入路径。 |
| **legado/** | [gedoor/legado](https://github.com/gedoor/legado) | **规范参考**：Legado 阅读 APP 的书源规则与示例。主项目输出的 JSON 书源格式以 [Legado 书源规则](https://mgz0227.github.io/The-tutorial-of-Legado/Rule/source.html) 为准；本克隆用于查阅书源结构、字段含义与兼容性，不参与构建。 |

## 主项目如何调用 Crawl4AI

- **安装**：在仓库根目录执行 `pip install -r requirements.txt`，会安装 PyPI 上的 `crawl4ai` 包。
- **使用**：`src/services/pipeline.py`、`src/services/crawl_config.py` 等通过 `from crawl4ai import AsyncWebCrawler, CrawlerRunConfig` 调用；浏览器与可见模式由 Crawl4AI 的 `BrowserConfig(headless=False)` 提供。
- **本地开发**：若需基于本地 Crawl4AI 源码调试，可在虚拟环境中 `pip install -e github/crawl4ai` 以可编辑方式安装本目录下的 crawl4ai。

## 更新上游克隆

```bash
cd github/crawl4ai && git fetch && git pull
cd ../legado    && git fetch && git pull
```

建议在需要对齐上游变更或排查兼容性问题时更新。
