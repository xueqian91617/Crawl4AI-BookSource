"""
Compare generated book source with reference entry: structure alignment + selector-level diff (FR-010).
Reports written to systemout/ per contracts/compare-workflow.md.
"""
from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

RULE_KEYS = ("ruleSearch", "ruleBookInfo", "ruleToc", "ruleContent")
RULE_KEYS_OPTIONAL = ("ruleExplore",)


def structure_alignment(generated: dict[str, Any], reference: dict[str, Any]) -> tuple[bool, list[str]]:
    """
    Check whether generated has the same rule* structure as reference.
    Returns (pass: bool, missing_keys: list).
    """
    missing: list[str] = []
    for key in RULE_KEYS:
        if key in reference and (key not in generated or not generated[key]):
            missing.append(key)
    pass_ = len(missing) == 0
    return pass_, missing


def selector_diff(generated: dict[str, Any], reference: dict[str, Any]) -> dict[str, dict[str, str]]:
    """
    For each rule* object present in both generated and reference, compare sub-fields.
    Returns dict: field_path -> { "generated": str, "reference": str }.
    """
    diff: dict[str, dict[str, str]] = {}
    for key in list(RULE_KEYS) + list(RULE_KEYS_OPTIONAL):
        gen_obj = generated.get(key)
        ref_obj = reference.get(key)
        if not isinstance(gen_obj, dict) or not isinstance(ref_obj, dict):
            continue
        for sub_key in ref_obj:
            gen_val = gen_obj.get(sub_key)
            ref_val = ref_obj.get(sub_key)
            if ref_val is None and gen_val is None:
                continue
            gen_str = str(gen_val) if gen_val is not None else ""
            ref_str = str(ref_val) if ref_val is not None else ""
            if gen_str != ref_str:
                diff[f"{key}.{sub_key}"] = {"generated": gen_str, "reference": ref_str}
    return diff


def compare_report_text(
    generated: dict[str, Any],
    reference: dict[str, Any],
    domain: str,
) -> str:
    """Produce human-readable compare report."""
    pass_, missing = structure_alignment(generated, reference)
    diff = selector_diff(generated, reference)
    lines = [
        f"Compare report: {domain}",
        "",
        "Structure alignment: " + ("PASS" if pass_ else "FAIL"),
    ]
    if missing:
        lines.append("Missing in generated: " + ", ".join(missing))
    lines.append("")
    lines.append("Selector-level diff (generated vs reference):")
    if not diff:
        lines.append("  (none)")
    else:
        for path, vals in sorted(diff.items()):
            lines.append(f"  {path}:")
            lines.append(f"    generated: {vals['generated'][:200]!r}" + ("..." if len(vals["generated"]) > 200 else ""))
            lines.append(f"    reference: {vals['reference'][:200]!r}" + ("..." if len(vals["reference"]) > 200 else ""))
    return "\n".join(lines)


def compare_report_json(
    generated: dict[str, Any],
    reference: dict[str, Any],
    domain: str,
) -> dict[str, Any]:
    """Produce machine-readable compare result."""
    pass_, missing = structure_alignment(generated, reference)
    diff = selector_diff(generated, reference)
    return {
        "domain": domain,
        "structure_pass": pass_,
        "structure_missing": missing,
        "selector_diff": diff,
    }


def write_compare_report(
    generated: dict[str, Any],
    reference: dict[str, Any],
    domain: str,
    output_dir: Path,
    format: str = "txt",
) -> Path:
    """
    Write compare report to output_dir/{domain}_compare_report.txt or .json.
    Returns the path written.
    """
    safe_domain = "".join(c if c.isalnum() or c in ".-" else "_" for c in domain)
    if format == "json":
        data = compare_report_json(generated, reference, domain)
        path = output_dir / f"{safe_domain}_compare_report.json"
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    else:
        text = compare_report_text(generated, reference, domain)
        path = output_dir / f"{safe_domain}_compare_report.txt"
        path.write_text(text, encoding="utf-8")
    logger.info("compare_report_written path=%s structure_pass=%s", path, structure_alignment(generated, reference)[0])
    return path


def book_source_to_dict(book_source: Any) -> dict[str, Any]:
    """Convert BookSource or dict to Legado export dict (for compare)."""
    if hasattr(book_source, "to_legado_dict"):
        return book_source.to_legado_dict()
    if isinstance(book_source, dict):
        return book_source
    return {}
