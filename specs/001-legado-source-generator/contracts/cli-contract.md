# CLI Contract: Legado Book Source Generator

**Feature**: 001-legado-source-generator  
**Date**: 2025-02-15

## Entrypoint

- **Primary interface**: Command-line. Single entrypoint (e.g. `python -m src.cli` or `legado-source-gen`).
- **Input**: E-book site URL (required). Optional: LLM config, output dir override, headless override.
- **Output**: Deterministic paths under default `systemout/` (or override): `{domain}_legado_source.json`, `{domain}_validation_log.*`.

## Arguments (required)

| Argument | Description | Example |
|----------|-------------|---------|
| URL / domain | E-book site base URL | `https://example.com` |

## Options (optional)

| Option | Description | Default |
|--------|-------------|---------|
| LLM API key or config path | Enables LLM fallback for ambiguous pages | Not set (no LLM) |
| Output directory | Where to write book source and log | `systemout/` |
| Headless | Run browser headless (analysis runs default visible) | false for analysis |
| Self-test | After generating, run self-test and emit report | false |

## Exit Codes

| Code | Meaning |
|------|---------|
| 0 | Success: book source and validation log written |
| 1 | Failure: input invalid, crawl error, or write error (no silent failure) |

## Stdout / Stderr

- Progress or status MAY go to stdout.
- Errors and diagnostics MUST go to stderr.
- Log format MUST be deterministic for scripting (see spec FR-005, constitution IV).

## Subcommands (optional)

If the tool supports subcommands:

- **generate** (default): URL → crawl six modules → write book source + validation log.
- **self-test**: Path to generated book source JSON → run search/toc/content checks → write report to systemout/.

Exact names and flags are implementation details; this contract only requires CLI as primary interface and deterministic output paths.
