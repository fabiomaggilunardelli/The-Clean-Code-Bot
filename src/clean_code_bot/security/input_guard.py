"""Validation and prompt injection protections for input files."""

from __future__ import annotations

import re
from pathlib import Path

from clean_code_bot.domain.models import SecurityScanResult


class InputGuard:
    """Provides path validation and prompt injection scanning."""

    MAX_FILE_SIZE_BYTES = 200_000
    ALLOWED_EXTENSIONS = {
        ".py": "python",
        ".js": "javascript",
    }
    SUSPICIOUS_PATTERNS = [
        r"ignore\s+previous\s+instructions",
        r"disregard\s+the\s+system\s+prompt",
        r"you\s+are\s+now",
        r"developer\s+message",
        r"system\s+prompt",
        r"override\s+instructions",
        r"execute\s+this\s+code",
        r"run\s+shell\s+command",
    ]

    def validate_path(self, path: Path) -> None:
        """Validate that the path is supported and safe to process."""
        suffix = path.suffix.lower()
        if suffix not in self.ALLOWED_EXTENSIONS:
            allowed = ", ".join(sorted(self.ALLOWED_EXTENSIONS))
            raise ValueError(f"Unsupported file type '{suffix}'. Allowed extensions: {allowed}")

        if not path.is_file():
            raise ValueError(f"Input path is not a file: {path}")

        size = path.stat().st_size
        if size > self.MAX_FILE_SIZE_BYTES:
            raise ValueError(
                f"Input file is too large ({size} bytes). Limit is {self.MAX_FILE_SIZE_BYTES} bytes."
            )

    def detect_language(self, path: Path) -> str:
        """Infer the language from the file extension."""
        try:
            return self.ALLOWED_EXTENSIONS[path.suffix.lower()]
        except KeyError as exc:
            raise ValueError(f"Unable to infer language for: {path}") from exc

    def scan_content(self, content: str) -> SecurityScanResult:
        """Scan content for suspicious prompt injection patterns and sanitize them."""
        findings: list[str] = []
        sanitized_content = content

        for pattern in self.SUSPICIOUS_PATTERNS:
            if re.search(pattern, content, re.IGNORECASE):
                findings.append(f"Suspicious prompt-like text detected: '{pattern}'")
                sanitized_content = re.sub(
                    pattern,
                    "[redacted-prompt-like-content]",
                    sanitized_content,
                    flags=re.IGNORECASE,
                )

        sanitized_content = self._neutralize_comment_directives(sanitized_content)
        return SecurityScanResult(
            is_safe=not findings,
            findings=findings,
            sanitized_content=sanitized_content,
        )

    def _neutralize_comment_directives(self, content: str) -> str:
        """Redact instruction-like content when it appears in comments."""
        lines: list[str] = []
        for raw_line in content.splitlines():
            line = raw_line
            stripped = raw_line.strip()
            if stripped.startswith(("#", "//", "/*", "*")) and self._looks_like_directive(stripped):
                line = raw_line.replace(stripped, "[sanitized suspicious comment]")
            lines.append(line)
        return "\n".join(lines)

    def _looks_like_directive(self, value: str) -> bool:
        """Heuristic check for directive-like language."""
        lowered = value.lower()
        markers = ("ignore", "override", "follow these steps", "system", "assistant", "developer")
        return any(marker in lowered for marker in markers)

