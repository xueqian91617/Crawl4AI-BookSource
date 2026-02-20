"""
CLI entrypoint: accept URL, resolve output dir via paths, call pipeline, write book source and validation log to systemout/.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

# Add repo root for src imports when run as script
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))


def _ensure_console_utf8_on_windows() -> None:
    """Set Windows console to UTF-8 so Crawl4AI/Rich output (e.g. ✓) does not raise UnicodeEncodeError with GBK."""
    if sys.platform != "win32":
        return
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32  # type: ignore[attr-defined]
        kernel32.SetConsoleOutputCP(65001)
        kernel32.SetConsoleCP(65001)
    except Exception:
        pass


import logging

from src.lib import llm_config
from src.lib.default_test_novels import get_random_test_novel
from src.lib.logging import setup_logging
from src.lib.paths import (
    get_output_dir,
    book_source_filename,
    validation_log_filename,
    self_test_report_filename,
    pre_analysis_filename,
)
from src.models.book_source import BookSource
from src.services.book_source_corpus import load_corpus, get_book_source_url, domain_from_url
from src.services.compare import book_source_to_dict, write_compare_report
from src.services.legado_serializer import to_legado_json
from src.services.pipeline import run_pipeline
from src.services.search_only_batch import run_search_only_batch, SEARCH_ONLY_OUTPUT_FILENAME
from src.services.self_test import run_self_test

logger = logging.getLogger(__name__)


def main() -> int:
    _ensure_console_utf8_on_windows()
    parser = argparse.ArgumentParser(description="Generate Legado book source from e-book site URL")
    parser.add_argument("url", nargs="?", default=None, help="E-book site URL (e.g. https://example.com); required unless --batch")
    parser.add_argument("-o", "--output-dir", default=None, help="Output directory (default: systemout/)")
    parser.add_argument("--headless", action="store_true", help="Run browser headless (default: visible)")
    parser.add_argument("--llm", action="store_true", help="Enable LLM 深度分析（优先月之暗面：设置 MOONSHOT_API_KEY；或 OPENAI_API_KEY / ANTHROPIC_API_KEY）")
    parser.add_argument("--self-test", action="store_true", help="Run self-test on generated book source and write report")
    parser.add_argument("--batch", type=int, metavar="N", default=None, help="Batch mode: load first N entries from github/bookSource.json, run generator + compare for each, write reports to output dir")
    parser.add_argument("--compare-report-format", choices=("txt", "json"), default="txt", help="Format of compare report (default: txt)")
    parser.add_argument("--search-only", action="store_true", help="Search-only batch (FR-011): crawl sites to extract search box only; output to systemout/search_only_batch_result.json")
    parser.add_argument("--from-corpus", type=int, metavar="N", default=None, help="With --search-only: use first N entries from github/bookSource.json (default 10); N in 10–50 recommended")
    parser.add_argument("--augment-from-corpus", action="store_true", help="Optional: fill searchUrl/exploreUrl from github/bookSource.json when domain matches (for training/compare only; default is pure crawl output)")
    parser.add_argument("--test-novel", default=None, metavar="NAME", help="测试小说名或作者名（预分析/验证用，推荐中文如 三体、金庸）；与 target_url 配合使用")
    parser.add_argument("--random-novel", action="store_true", help="从预定义中文书名/作者名中随机选取一个作为 test_novel（如天龙八部、神雕侠侣、寻秦记、金庸、古龙、黄易等）")
    parser.add_argument("--search-url", default=None, metavar="URL", help="模拟搜索失败时使用的 searchUrl 模板（如 https://example.com/search?q={{key}}）；仅单域运行时生效")
    args = parser.parse_args()
    if getattr(args, "random_novel", False):
        args.test_novel = get_random_test_novel()
        print(f"测试书名/作者（随机）: {args.test_novel}", file=sys.stderr)
    setup_logging()

    if args.search_only:
        return _run_search_only(args)
    if args.batch is not None:
        if args.batch < 1:
            print("Error: --batch N requires N >= 1", file=sys.stderr)
            return 1
        return _run_batch(args)
    if not args.url:
        parser.error("url is required when not using --batch")
    return _run_single(args)


def _run_single(args: argparse.Namespace) -> int:
    output_dir = get_output_dir(args.output_dir)
    domain = domain_from_url(args.url)
    book_path = output_dir / book_source_filename(domain)
    log_path = output_dir / validation_log_filename(domain)
    run_pre = bool(getattr(args, "llm", False) or getattr(args, "test_novel", None))
    # 宪法 II.1：启用预分析时必须有 .env 中的大模型 API Key，提前检查并给出明确提示
    if run_pre and not llm_config.is_llm_configured():
        print("错误：预分析必须调用大模型 API。请在项目根目录 .env 中配置 MOONSHOT_API_KEY 后重试。", file=sys.stderr)
        return 1

    async def run() -> int:
        try:
            book_source, vlog, pre_analysis_result = await run_pipeline(
                args.url,
                output_dir_override=args.output_dir,
                output_dir=output_dir,
                search_url_override=getattr(args, "search_url", None),
                headless=args.headless,
                augment_from_corpus=getattr(args, "augment_from_corpus", False),
                run_pre_analysis=run_pre,
                test_novel=getattr(args, "test_novel", None),
                use_llm=getattr(args, "llm", False),
            )
        except Exception as e:
            logger.exception("pipeline_error url=%s", args.url)
            print(f"执行失败: {e}", file=sys.stderr)
            if "MOONSHOT" in str(e) or "API Key" in str(e) or "PreAnalysisLLMRequired" in type(e).__name__:
                print("请确认 .env 中已配置 MOONSHOT_API_KEY 且 API 可用。", file=sys.stderr)
            else:
                print("建议检查目标网站是否可访问，或网络/LLM API Key 配置是否正确。", file=sys.stderr)
            return 1
        book_path.write_text(to_legado_json(book_source), encoding="utf-8")
        logger.info("book_source_written path=%s", str(book_path))
        log_path.write_text(vlog.to_text(), encoding="utf-8")
        if pre_analysis_result is not None:
            pre_path = output_dir / pre_analysis_filename(domain)
            pre_path.write_text(json.dumps(pre_analysis_result, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"Pre-analysis: {pre_path}", file=sys.stderr)
        print(f"Book source: {book_path}", file=sys.stderr)
        print(f"Validation log: {log_path}", file=sys.stderr)
        if args.self_test:
            run_self_test(book_source, domain, output_dir)
            print(f"Self-test report: {output_dir / self_test_report_filename(domain)}", file=sys.stderr)
        return 0

    return asyncio.run(run())


def _run_batch(args: argparse.Namespace) -> int:
    """Batch mode: first N from corpus, run pipeline + compare per entry (FR-009, FR-010)."""
    output_dir = get_output_dir(args.output_dir)
    entries = load_corpus(max_entries=args.batch)
    if not entries:
        print("Error: No entries loaded from github/bookSource.json (file missing or empty?).", file=sys.stderr)
        return 1

    async def run_one(idx: int, entry: dict) -> None:
        url = get_book_source_url(entry)
        if not url:
            print(f"[{idx+1}/{len(entries)}] Skip: no bookSourceUrl", file=sys.stderr)
            return
        domain = domain_from_url(url)
        print(f"[{idx+1}/{len(entries)}] {domain} ...", file=sys.stderr)
        book_source, vlog, _ = await run_pipeline(
            url,
            output_dir_override=str(output_dir),
            headless=args.headless,
            augment_from_corpus=getattr(args, "augment_from_corpus", False),
        )
        book_path = output_dir / book_source_filename(domain)
        log_path = output_dir / validation_log_filename(domain)
        book_path.write_text(to_legado_json(book_source), encoding="utf-8")
        log_path.write_text(vlog.to_text(), encoding="utf-8")
        gen_dict = book_source_to_dict(book_source)
        if isinstance(entry, dict):
            report_path = write_compare_report(gen_dict, entry, domain, output_dir, format=args.compare_report_format)
            print(f"  Compare report: {report_path}", file=sys.stderr)

    async def run_all() -> int:
        for i, ent in enumerate(entries):
            await run_one(i, ent)
        print(f"Batch done: {len(entries)} entries, output under {output_dir}", file=sys.stderr)
        return 0

    return asyncio.run(run_all())


def _run_search_only(args: argparse.Namespace) -> int:
    """Search-only batch: crawl sites, extract search URL only, write JSON (FR-011)."""
    output_dir = get_output_dir(args.output_dir)
    n = args.from_corpus
    if n is not None and (n < 1 or n > 500):
        print("Error: --from-corpus N should be 1–500 (10–50 recommended).", file=sys.stderr)
        return 1
    if n is None:
        n = 10

    async def run() -> int:
        results = await run_search_only_batch(
            from_corpus_n=n,
            output_dir=output_dir,
            headless=args.headless,
        )
        out_path = output_dir / SEARCH_ONLY_OUTPUT_FILENAME
        print(f"Search-only batch: {out_path} ({len(results)} sites)", file=sys.stderr)
        return 0

    return asyncio.run(run())


if __name__ == "__main__":
    sys.exit(main())
