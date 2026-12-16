from __future__ import annotations

import json
from typing import Any, Protocol

from app.config import settings


class AIProvider(Protocol):
    name: str

    def answer_unknown_question(
        self,
        question: str,
        business_data: dict[str, Any],
    ) -> str: ...


class OpenAIProvider:
    name = "openai"

    def __init__(self) -> None:
        if not settings.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY is not configured")
        from openai import OpenAI

        self.client = OpenAI(
            api_key=settings.openai_api_key,
            timeout=settings.openai_timeout_seconds,
            max_retries=2,
        )

    def answer_unknown_question(
        self,
        question: str,
        business_data: dict[str, Any],
    ) -> str:
        response = self.client.chat.completions.create(
            model=settings.openai_model,
            temperature=0.1,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are AgencyGrid, an e-commerce business analyst. "
                        "Use only the supplied data. Do not invent metrics, "
                        "causes, events, or industry benchmarks. If the data "
                        "does not answer the question, say what is missing. "
                        "Clearly distinguish observed facts from hypotheses. "
                        "Keep the answer concise and practical."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"Question: {question}\n\nBusiness data (JSON):\n"
                        + json.dumps(business_data, default=str, allow_nan=False)
                    ),
                },
            ],
        )
        content = response.choices[0].message.content
        if not content:
            raise RuntimeError("The AI provider returned an empty answer")
        return content.strip()


def get_ai_provider() -> AIProvider | None:
    """Return the configured provider, or None for deterministic-only mode."""
    if settings.ai_provider == "openai" and settings.openai_api_key:
        return OpenAIProvider()
    return None
