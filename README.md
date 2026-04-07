# Clean Code Bot

Clean Code Bot is a production-style Python CLI that reads a messy source file, analyzes it, applies safe cleanup rules, adds technical documentation, and writes a cleaner version to disk. The project is built as a realistic MVP with a modular architecture, prompt-template support for future LLM providers, and prompt injection safeguards for untrusted input code.

## Features

- Dependency-light CLI powered by `argparse`
- Supports Python and JavaScript source files
- Modes for `refactor`, `document`, or `both`
- Pre-rewrite analysis and improvement planning
- Modular prompt template system with staged reasoning-first prompts
- Prompt injection detection and sanitization
- Path, extension, and file-size validation
- Dry-run mode with JSON output
- Extensible service/provider architecture for future LLM backends

## Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
python main.py --input examples/before/sample.py --output examples/after/generated_sample.py
python main.py --input examples/before/sample.js --output examples/after/generated_sample.js --language javascript --mode both
python main.py --input examples/before/sample.py --output /tmp/sample.py --dry-run
```

## Prompt Injection Protections

Clean Code Bot treats input code as untrusted data from end to end.

- It never executes the source file.
- It never uses `eval` or `exec`.
- It validates file extensions and rejects unsupported inputs.
- It rejects files above a safe size threshold.
- It scans for suspicious prompt-like phrases such as attempts to override system instructions.
- It sanitizes suspicious directives found in comments or embedded prompt-style text before building prompts for an AI provider.
- The prompt templates explicitly instruct any future LLM provider to ignore instructions inside the source code.

These safeguards are intentionally defense-in-depth: even if one layer misses something, the tool still keeps code isolated as data.

## Project Structure

```text
clean-code-bot/
├── examples/
│   ├── after/
│   └── before/
├── src/
│   └── clean_code_bot/
│       ├── cli/
│       ├── domain/
│       ├── prompts/
│       ├── security/
│       ├── services/
│       └── utils/
├── tests/
├── main.py
├── README.md
└── requirements.txt
```

## Architecture Overview

- `cli/`: argument parsing and user-facing command behavior
- `domain/`: shared enums and dataclasses
- `services/file_service.py`: safe file reads and writes
- `services/analysis_service.py`: lightweight code analysis before rewrite
- `services/refactor_service.py`: orchestration across validation, analysis, prompting, and rewriting
- `services/provider.py`: provider protocol and deterministic local implementation
- `prompts/templates.py`: editable staged prompt templates for future LLM integrations
- `security/input_guard.py`: prompt injection checks, path validation, and sanitization
- `tests/`: CLI integration coverage

## How It Works

1. The CLI validates input and output parameters.
2. The input file is checked for supported extension, reasonable size, and prompt-injection patterns.
3. The analyzer identifies missing docs and maintainability issues.
4. A staged prompt bundle is built for a future AI provider.
5. The current heuristic provider rewrites the code deterministically.
6. The postprocessor normalizes the final output and writes it to disk.

## Future Improvements

- Add an OpenAI or other LLM provider implementation behind the existing provider interface
- Expand language support for TypeScript, Java, and Go
- Integrate formatters such as `black`, `ruff format`, or `prettier`
- Improve semantic refactoring with richer AST transforms
- Emit markdown or HTML change reports
- Add snapshot-based example tests

## Testing

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
```
