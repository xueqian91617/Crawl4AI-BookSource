# Quickstart: Legado Book Source Generator

**Feature**: 001-legado-source-generator  
**Date**: 2025-02-15

## Prerequisites

- Python 3.11+
- Dependencies installed: `pip install -r requirements.txt` (from repo root after implementation)
- Crawl4AI and browser dependencies (see Crawl4AI docs; e.g. Chromium for visible mode)
- Optional: LLM API key if using LLM fallback for ambiguous sites

## One-Run Flow

1. **Clone and setup** (from repo root):
   ```text
   git clone <repo> && cd Ai-BookSource
   pip install -r requirements.txt
   ```

2. **Run the generator** with an e-book site URL:
   ```text
   python -m src.cli https://example-ebook-site.com
   ```
   (Exact command may be `legado-source-gen` or as defined in implementation.)

3. **Output** (default under `systemout/`):
   - `systemout/example-ebook-site.com_legado_source.json` — Legado book source
   - `systemout/example-ebook-site.com_validation_log.txt` (or .json) — per-module validity

4. **Optional**: Configure LLM (e.g. env var or config file) and re-run for sites with ambiguous structure.

5. **Optional**: Run self-test on the generated source to verify search/toc/content fetch (subcommand or flag as implemented).

## Verification

- Open the validation log and confirm each of the six modules (basic info, search, discovery, detail, toc, content) has a pass/fail or validity indication.
- Import the generated JSON into Legado (or a Legado-compatible app) and confirm it is accepted.
- If self-test was run, check the self-test report in `systemout/`.

## Troubleshooting

- **Browser not visible**: Ensure headless is false for analysis runs (constitution VI); check CLI flag or config.
- **Output not in systemout/**: Ensure default output dir is `systemout/` or pass the correct override.
- **Crawl errors**: Check stderr and validation log for which step failed; optional LLM may help for malformed pages (constitution V).
- **Legado rejects JSON**: Validate output against Legado spec and example source; run contract tests if available.

## References

- Spec: [spec.md](spec.md)
- Plan: [plan.md](plan.md)
- Research: [research.md](research.md)
- Constitution: `.specify/memory/constitution.md`
- AI-BookSource.md (repo root)
- Legado rule tutorial: https://mgz0227.github.io/The-tutorial-of-Legado/Rule/source.html
- Crawl4AI docs: https://docs.crawl4ai.com/
