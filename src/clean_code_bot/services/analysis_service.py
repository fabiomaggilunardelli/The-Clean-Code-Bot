"""Static analysis helpers used before rewriting source code."""

from __future__ import annotations

import ast
from typing import Iterable


class AnalysisService:
    """Performs lightweight language-specific analysis."""

    def analyze(self, language: str, source_code: str) -> list[str]:
        """Return a list of findings about code quality issues."""
        if language == "python":
            return self._analyze_python(source_code)
        if language == "javascript":
            return self._analyze_javascript(source_code)
        return ["No analyzer available for this language yet."]

    def build_improvement_plan(self, analysis: Iterable[str], mode: str) -> list[str]:
        """Turn analysis findings into a compact improvement plan."""
        plan = [
            "Preserve runtime behavior while simplifying structure and improving readability.",
            "Normalize formatting and naming where it is safe and obvious.",
        ]
        if mode in {"document", "both"}:
            plan.append("Add missing technical documentation for modules and functions.")
        if mode in {"refactor", "both"}:
            plan.append("Reduce code smells by clarifying control flow and extracting intent.")

        analysis_list = list(analysis)
        if analysis_list:
            plan.extend(f"Address finding: {item}" for item in analysis_list[:3])
        return plan

    def _analyze_python(self, source_code: str) -> list[str]:
        findings: list[str] = []
        try:
            tree = ast.parse(source_code)
        except SyntaxError as exc:
            return [f"Python syntax issue detected before refactoring: {exc.msg}"]

        if ast.get_docstring(tree) is None:
            findings.append("Module docstring is missing.")

        function_defs = [node for node in ast.walk(tree) if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))]
        undocumented = [node.name for node in function_defs if ast.get_docstring(node) is None]
        if undocumented:
            findings.append(f"Missing function docstrings: {', '.join(undocumented[:5])}")

        if any(isinstance(node, ast.Global) for node in ast.walk(tree)):
            findings.append("Global state is present and may reduce maintainability.")

        if len(source_code.splitlines()) > 120:
            findings.append("File is relatively long; review opportunities for decomposition.")

        return findings or ["No major issues detected by the static analyzer."]

    def _analyze_javascript(self, source_code: str) -> list[str]:
        findings: list[str] = []
        if "/**" not in source_code:
            findings.append("JSDoc comments are missing or sparse.")
        if "var " in source_code:
            findings.append("Legacy 'var' declarations found; prefer 'const' or 'let'.")
        if source_code.count("function ") > 3:
            findings.append("Several function declarations found; consider smaller, focused units.")
        if len(source_code.splitlines()) > 120:
            findings.append("File is relatively long; review opportunities for decomposition.")
        return findings or ["No major issues detected by the static analyzer."]

