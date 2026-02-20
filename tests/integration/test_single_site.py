"""
Integration test: one public e-book site run (optional; may be skipped if no crawl4ai or network).
"""
import pytest
from pathlib import Path
import sys

# Add repo root
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))


@pytest.mark.integration
@pytest.mark.skip(reason="Requires crawl4ai and network; run manually with: python -m src.cli.main <url>")
def test_run_single_site_produces_output():
    """Run pipeline for one URL and assert systemout/ contains book source and validation log."""
    # Example: asyncio.run(run_pipeline("https://example.com")) then check systemout/
    pass
