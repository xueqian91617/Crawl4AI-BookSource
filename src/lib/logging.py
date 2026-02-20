"""
Structured error handling and logging. Step failed, URL, selector; clear errors for login-required etc.
"""
import logging
import sys
from typing import Any

LOG_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"


def setup_logging(level: int = logging.INFO) -> None:
    """Configure root logger with structured format."""
    logging.basicConfig(
        level=level,
        format=LOG_FORMAT,
        stream=sys.stderr,
    )


def log_step_failure(
    logger: logging.Logger,
    step: str,
    url: str = "",
    selector: str = "",
    error: str | None = None,
) -> None:
    """Log a pipeline step failure (no silent failures)."""
    msg = f"Step failed: {step}"
    if url:
        msg += f" url={url}"
    if selector:
        msg += f" selector={selector}"
    if error:
        msg += f" error={error}"
    logger.error(msg)


def log_login_required(logger: logging.Logger, url: str = "") -> None:
    """Emit clear error when site requires login (constitution / spec edge case)."""
    logger.error("Site requires login (not supported in current scope). url=%s", url)
