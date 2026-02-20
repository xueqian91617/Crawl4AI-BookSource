# 演示步骤与示例命令

## 前置条件

- Python 3.11+
- `pip install -r requirements.txt`
- 从项目根目录执行

## 一键运行（示例）

```bash
# 设置 Python 路径（Windows）
set PYTHONPATH=%CD%

# 生成书源（将 example.com 替换为实际电子书站点）
python -m src.cli.main https://example.com

# 输出在 systemout/ 目录：
# - example.com_legado_source.json
# - example.com_validation_log.txt
```

## 带自测

```bash
python -m src.cli.main https://example.com --self-test
```

## 无头模式（不弹浏览器）

```bash
python -m src.cli.main https://example.com --headless
```

## 验证

1. 打开 `systemout/{domain}_validation_log.txt` 查看六模块（basic_info, search, discovery, detail, toc, content）有效性。
2. 将 `systemout/{domain}_legado_source.json` 导入 Legado 阅读器验证可用的书源。
