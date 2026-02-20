"""
Output path resolution. Default output directory is systemout/ at repo root (constitution VII).
"""
from pathlib import Path


def get_repo_root() -> Path:
    """Resolve repository root (directory containing .specify or .git)."""
    cur = Path(__file__).resolve().parent
    for _ in range(6):
        if (cur / ".specify").exists() or (cur / ".git").exists():
            return cur
        cur = cur.parent
    return Path.cwd()


def get_output_dir(override: str | Path | None = None) -> Path:
    """
    Return the directory for generated artifacts (book source, validation log, etc.).
    Default: systemout/ at repo root. override can be a custom path.
    """
    if override is not None:
        out = Path(override).resolve()
    else:
        out = get_repo_root() / "systemout"
    out.mkdir(parents=True, exist_ok=True)
    return out


def book_source_filename(domain: str) -> str:
    """e.g. example.com -> example.com_legado_source.json (sanitize domain for filename)."""
    safe = domain.replace("https://", "").replace("http://", "").strip("/").split("/")[0]
    safe = "".join(c if c.isalnum() or c in ".-" else "_" for c in safe)
    return f"{safe}_legado_source.json"


def validation_log_filename(domain: str, ext: str = "txt") -> str:
    """e.g. example.com -> example.com_validation_log.txt"""
    safe = domain.replace("https://", "").replace("http://", "").strip("/").split("/")[0]
    safe = "".join(c if c.isalnum() or c in ".-" else "_" for c in safe)
    return f"{safe}_validation_log.{ext}"


def pre_analysis_filename(domain: str) -> str:
    """e.g. example.com -> example.com_pre_analysis.json (per contracts/pre-analysis-output.md)."""
    safe = domain.replace("https://", "").replace("http://", "").strip("/").split("/")[0]
    safe = "".join(c if c.isalnum() or c in ".-" else "_" for c in safe)
    return f"{safe}_pre_analysis.json"


def self_test_report_filename(domain: str, ext: str = "txt") -> str:
    """e.g. example.com -> example.com_self_test_report.txt"""
    safe = domain.replace("https://", "").replace("http://", "").strip("/").split("/")[0]
    safe = "".join(c if c.isalnum() or c in ".-" else "_" for c in safe)
    return f"{safe}_self_test_report.{ext}"


def search_url_override_filename(domain: str) -> str:
    """e.g. example.com -> example.com_search_url.txt (contracts/searchurl-override.md)."""
    safe = domain.replace("https://", "").replace("http://", "").strip("/").split("/")[0]
    safe = "".join(c if c.isalnum() or c in ".-" else "_" for c in safe)
    return f"{safe}_search_url.txt"
