"""Shared domain models used throughout the project."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path


class RefactorMode(str, Enum):
    """Supported processing modes."""

    REFACTOR = "refactor"
    DOCUMENT = "document"
    BOTH = "both"


@dataclass
class SecurityScanResult:
    """Outcome of prompt injection and content safety checks."""

    is_safe: bool
    findings: list[str] = field(default_factory=list)
    sanitized_content: str = ""


@dataclass
class RefactorRequest:
    """Request passed into the refactoring service."""

    source_code: str
    language: str
    mode: RefactorMode
    input_path: Path
    output_path: Path
    scan_result: SecurityScanResult


@dataclass
class RefactorResult:
    """Final result returned by the refactoring service."""

    analysis: list[str]
    improvement_plan: list[str]
    summary: list[str]
    cleaned_code: str
    output_path: Path
