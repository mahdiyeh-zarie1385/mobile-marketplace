"""Gemini adapter. The API key stays server-side (ADR-0007)."""

import httpx

from app.core.config import Settings
from app.modules.ai.domain.errors import AiUnavailableError
from app.modules.ai.domain.system_prompt import (
    DESCRIPTION_SYSTEM,
    CatalogItem,
    build_system_instruction,
)
from app.modules.ai.ports.ai_provider import AiTextProvider


class GeminiProvider(AiTextProvider):
    mode = "gemini"

    def __init__(self, settings: Settings, rates: dict[str, str]) -> None:
        self._key = settings.gemini_api_key
        self._model = settings.gemini_model
        self._rates = rates

    def complete(self, system: str, user: str) -> str:
        if not self._key:
            raise AiUnavailableError("Gemini API key is not configured.")
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self._model}:generateContent?key={self._key}"
        )
        try:
            response = httpx.post(
                url,
                json={
                    "systemInstruction": {"parts": [{"text": system}]},
                    "contents": [{"parts": [{"text": user}]}],
                },
                timeout=10.0,
            )
            response.raise_for_status()
            data = response.json()
            return str(data["candidates"][0]["content"]["parts"][0]["text"])
        except (httpx.HTTPError, KeyError, IndexError) as exc:
            raise AiUnavailableError("Gemini request failed.") from exc

    def answer(self, question: str, items: list[CatalogItem]) -> str:
        return self.complete(build_system_instruction(items, self._rates), question)


def description_prompt() -> str:
    return DESCRIPTION_SYSTEM
