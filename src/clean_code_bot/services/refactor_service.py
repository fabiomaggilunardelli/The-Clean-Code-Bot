"""Main orchestration service for code analysis and rewriting."""

from __future__ import annotations

from pathlib import Path

from clean_code_bot.domain.models import RefactorMode, RefactorRequest, RefactorResult
from clean_code_bot.prompts.templates import PromptTemplateBuilder
from clean_code_bot.security.input_guard import InputGuard
from clean_code_bot.services.analysis_service import AnalysisService
from clean_code_bot.services.file_service import FileService
from clean_code_bot.services.postprocessor import Postprocessor
from clean_code_bot.services.provider import HeuristicRefactorProvider, RefactorProvider


class RefactorService:
    """Coordinates validation, analysis, prompt-building, and rewriting."""

    def __init__(
        self,
        *,
        file_service: FileService,
        input_guard: InputGuard,
        analysis_service: AnalysisService | None = None,
        prompt_builder: PromptTemplateBuilder | None = None,
        postprocessor: Postprocessor | None = None,
        provider: RefactorProvider | None = None,
    ) -> None:
        self._file_service = file_service
        self._input_guard = input_guard
        self._analysis_service = analysis_service or AnalysisService()
        self._prompt_builder = prompt_builder or PromptTemplateBuilder()
        self._postprocessor = postprocessor or Postprocessor()
        self._provider = provider or HeuristicRefactorProvider()

    def process_file(
        self,
        *,
        input_path: Path,
        output_path: Path,
        language: str | None,
        mode: RefactorMode,
        dry_run: bool,
    ) -> RefactorResult:
        """Process a source file and return the cleaned result."""
        self._input_guard.validate_path(input_path)
        detected_language = language.lower() if language else self._input_guard.detect_language(input_path)

        source_code = self._file_service.read_text(input_path)
        scan_result = self._input_guard.scan_content(source_code)
        analysis = self._analysis_service.analyze(detected_language, source_code)
        improvement_plan = self._analysis_service.build_improvement_plan(analysis, mode.value)

        request = RefactorRequest(
            source_code=source_code,
            language=detected_language,
            mode=mode,
            input_path=input_path,
            output_path=output_path,
            scan_result=scan_result,
        )
        prompt_bundle = self._prompt_builder.build(
            language=request.language,
            mode=request.mode,
            sanitized_code=request.scan_result.sanitized_content,
        )
        provider_response = self._provider.rewrite(
            language=request.language,
            mode=request.mode,
            source_code=request.source_code,
            prompt_bundle=prompt_bundle,
            analysis=analysis,
            improvement_plan=improvement_plan,
        )
        cleaned_code = self._postprocessor.clean(provider_response.cleaned_code)
        summary = list(provider_response.summary)
        if scan_result.findings:
            summary.append("Sanitized suspicious prompt-like content before building prompts.")

        if not dry_run:
            self._file_service.write_text(output_path, cleaned_code)

        return RefactorResult(
            analysis=analysis,
            improvement_plan=improvement_plan,
            summary=summary,
            cleaned_code=cleaned_code,
            output_path=output_path,
        )

