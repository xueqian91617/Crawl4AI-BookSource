"""
预定义中文书名/作者名列表，用于 --test-novel 的随机示例（spec 澄清：须使用中文如天龙八部、金庸等）。
"""
from __future__ import annotations

import random

# 书名与作者名（中文），程序在需随机测试小说名时从此列表选取
DEFAULT_TEST_NOVELS_ZH: tuple[str, ...] = (
    "天龙八部",
    "神雕侠侣",
    "寻秦记",
    "金庸",
    "古龙",
    "黄易",
    "三体",
    "斗破苍穹",
    "庆余年",
    "凡人修仙传",
    "雪中悍刀行",
    "诡秘之主",
    "全职高手",
    "一念永恒",
    "大奉打更人",
)


def get_random_test_novel() -> str:
    """从预定义中文书名/作者名中随机返回一个，用于预分析或搜索上下文。"""
    return random.choice(DEFAULT_TEST_NOVELS_ZH)
