"""Post-processing helpers for cleaned code output."""

from __future__ import annotations


class Postprocessor:
    """Applies final output cleanup after rewriting."""

    def clean(self, content: str) -> str:
        """Normalize trailing whitespace and file-ending newlines."""
        lines = [line.rstrip() for line in content.splitlines()]
        normalized = "\n".join(lines).strip() + "\n"
        return normalized

