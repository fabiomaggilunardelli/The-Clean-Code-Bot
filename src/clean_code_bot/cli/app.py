"""Command-line interface for Clean Code Bot."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from clean_code_bot.domain.models import RefactorMode
from clean_code_bot.security.input_guard import InputGuard
from clean_code_bot.services.file_service import FileService
from clean_code_bot.services.refactor_service import RefactorService


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="clean-code-bot",
        description="Analyze and clean messy source code files safely.",
    )
    parser.add_argument("--input", dest="input_path", type=Path, required=True, help="Input source file path.")
    parser.add_argument("--output", dest="output_path", type=Path, required=True, help="Output file path.")
    parser.add_argument(
        "--language",
        choices=["python", "javascript"],
        default=None,
        help="Optional source language override.",
    )
    parser.add_argument(
        "--mode",
        choices=[mode.value for mode in RefactorMode],
        default=RefactorMode.BOTH.value,
        help="Whether to refactor code, add documentation, or do both.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print JSON output without writing the cleaned file.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the Clean Code Bot CLI."""
    parser = build_parser()
    args = parser.parse_args(argv)

    file_service = FileService()
    guard = InputGuard()
    service = RefactorService(file_service=file_service, input_guard=guard)

    try:
        result = service.process_file(
            input_path=args.input_path,
            output_path=args.output_path,
            language=args.language,
            mode=RefactorMode(args.mode.lower()),
            dry_run=args.dry_run,
        )
    except ValueError as exc:
        parser.exit(status=2, message=f"Error: {exc}\n")
    except OSError as exc:
        parser.exit(status=2, message=f"File operation failed: {exc}\n")

    if args.dry_run:
        payload = {
            "analysis": result.analysis,
            "improvement_plan": result.improvement_plan,
            "summary": result.summary,
            "cleaned_code": result.cleaned_code,
        }
        print(json.dumps(payload, indent=2))
        return 0

    print(f"Cleaned code written to: {result.output_path}")
    print("Summary:")
    for item in result.summary:
        print(f"- {item}")
    return 0
