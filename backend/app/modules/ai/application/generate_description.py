"""Seller description generation use case."""

from dataclasses import dataclass

from app.modules.ai.domain.system_prompt import DESCRIPTION_SYSTEM
from app.modules.ai.ports.ai_provider import AiTextProvider


@dataclass(frozen=True)
class DescriptionResult:
    description: str
    ai_mode: str


class GenerateDescription:
    def __init__(self, provider: AiTextProvider) -> None:
        self._provider = provider

    def execute(self, title: str) -> DescriptionResult:
        return DescriptionResult(
            description=self._provider.complete(DESCRIPTION_SYSTEM, title),
            ai_mode=self._provider.mode,
        )
