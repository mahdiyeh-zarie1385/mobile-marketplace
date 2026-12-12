"""Port for text generation used by AI features."""

from typing import Protocol, runtime_checkable

from app.modules.ai.domain.system_prompt import CatalogItem


@runtime_checkable
class AiTextProvider(Protocol):
    mode: str

    def complete(self, system: str, user: str) -> str: ...

    def answer(self, question: str, items: list[CatalogItem]) -> str: ...
