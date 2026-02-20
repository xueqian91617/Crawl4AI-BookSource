"""
Crawl4AI BrowserConfig factory. Visible mode (headless=False) for analysis runs (constitution VI).
"""
from crawl4ai import BrowserConfig


def get_browser_config(headless: bool = False) -> BrowserConfig:
    """
    Return BrowserConfig for analysis. Default: visible (headless=False) so user can watch and adjust.
    """
    return BrowserConfig(
        headless=headless,
        verbose=True,
    )
