"""File reading and writing utilities."""

from __future__ import annotations

from pathlib import Path


class FileService:
    """Handles file I/O without executing untrusted content."""

    def read_text(self, path: Path) -> str:
        """Read text from a source file."""
        return path.read_text(encoding="utf-8")

    def write_text(self, path: Path, content: str) -> None:
        """Write text to the target file, creating parent directories if needed."""
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

