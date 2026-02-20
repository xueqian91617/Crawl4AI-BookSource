"""
Validation log model: per-module pass/fail and errors for the six Legado modules.
Emission/writing is done in pipeline (see tasks T020, T024).
"""
from dataclasses import dataclass, field
from typing import Any


MODULE_NAMES = [
    "basic_info",
    "search",
    "discovery",
    "detail",
    "toc",
    "content",
]


@dataclass
class ModuleResult:
    name: str
    passed: bool
    message: str = ""


@dataclass
class ValidationLog:
    run_id: str = ""  # domain or timestamp
    module_results: list[ModuleResult] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    llm_fallback_used: bool = False

    def set_module_result(self, name: str, passed: bool, message: str = "") -> None:
        for r in self.module_results:
            if r.name == name:
                r.passed = passed
                r.message = message
                return
        self.module_results.append(ModuleResult(name=name, passed=passed, message=message))

    def to_text(self) -> str:
        lines = [f"Validation log: {self.run_id}", ""]
        for m in MODULE_NAMES:
            res = next((r for r in self.module_results if r.name == m), None)
            status = f"PASS: {res.message}" if res and res.passed else f"FAIL: {res.message}" if res else "SKIP"
            lines.append(f"  {m}: {status}")
        if self.llm_fallback_used:
            lines.append("  LLM fallback: used")
        if self.errors:
            lines.append("")
            lines.append("Errors:")
            for e in self.errors:
                lines.append(f"  - {e}")
        return "\n".join(lines)
