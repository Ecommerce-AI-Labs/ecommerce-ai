from __future__ import annotations

import json
import math
import os
from typing import Any

import httpx

from app.config import settings
from app.services.ai_providers import get_ai_provider


LOCAL_TASKS = {
    "classification",
    "extraction",
    "summarisation",
    "simple_insight",
}

HOSTED_TASKS = {
    "complex_reasoning",
    "business_strategy",
    "multi_step_analysis",
    "natural_language_answer",
}


def _local_config() -> tuple[str, str, float] | None:
    endpoint = os.getenv("LOCAL_AI_BASE_URL", "").strip().rstrip("/")
    model = os.getenv("LOCAL_AI_MODEL", "").strip()

    try:
        timeout = float(os.getenv("LOCAL_AI_TIMEOUT_SECONDS", "20"))
    except ValueError:
        timeout = 20.0

    if not endpoint or not model or not math.isfinite(timeout) or timeout <= 0:
        return None

    return endpoint, model, timeout


def _call_local_model(system_prompt: str, user_prompt: str) -> str:
    config = _local_config()
    if config is None:
        raise RuntimeError("Local AI provider is not configured.")

    endpoint, model, timeout = config

    response = httpx.post(
        f"{endpoint}/api/chat",
        json={
            "model": model,
            "stream": False,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        },
        timeout=timeout,
    )
    response.raise_for_status()

    payload = response.json()
    content = (payload.get("message") or {}).get("content")

    if not isinstance(content, str) or not content.strip():
        raise RuntimeError("Local AI provider returned an empty response.")

    return content.strip()


def _call_hosted_model(
    question: str,
    business_data: dict[str, Any],
) -> tuple[str | None, str]:
    provider = get_ai_provider()

    if provider is None:
        return None, "hosted_provider_not_configured"

    answer = provider.answer_unknown_question(
        question=question,
        business_data=business_data,
    )
    return answer, provider.name


def route_ai_task(
    *,
    task: str,
    question: str,
    business_data: dict[str, Any],
    system_prompt: str | None = None,
    prefer_local: bool | None = None,
    allow_hosted_fallback: bool = True,
) -> dict[str, Any]:
    if not question or not question.strip():
        raise ValueError("question cannot be empty")

    if not isinstance(business_data, dict):
        raise ValueError("business_data must be a dictionary")

    task_name = (task or "natural_language_answer").strip().lower()

    prompt = system_prompt or (
        "You are the Agency Grid business intelligence assistant. "
        "Use only the supplied business data. Never invent metrics, "
        "dates, products, customers, causes or recommendations. "
        "If information is missing, state that it is unavailable. "
        "Treat supplied calculated metrics as authoritative."
    )

    use_local = (
        prefer_local
        if prefer_local is not None
        else task_name in LOCAL_TASKS
    )

    local_failure = None

    if use_local:
        try:
            answer = _call_local_model(
                prompt,
                (
                    f"Task: {task_name}\n"
                    f"Question: {question}\n"
                    "Verified business data:\n"
                    + json.dumps(business_data, default=str, allow_nan=False)
                ),
            )
            return {
                "answer": answer,
                "provider": "local",
                "task": task_name,
                "fallback_used": False,
                "status": "completed",
            }
        except (httpx.HTTPError, RuntimeError, ValueError, TypeError) as exc:
            local_failure = type(exc).__name__

    if use_local and local_failure and not allow_hosted_fallback:
        return {
            "answer": None,
            "provider": None,
            "task": task_name,
            "fallback_used": False,
            "status": "local_provider_error",
            "local_failure": local_failure,
        }

    try:
        answer, provider_name = _call_hosted_model(
            question,
            {
                **business_data,
                "task_type": task_name,
                "system_instructions": prompt,
            },
        )
    except Exception as exc:
        return {
            "answer": None,
            "provider": None,
            "task": task_name,
            "fallback_used": bool(use_local),
            "status": "provider_error",
            "error_type": type(exc).__name__,
            "local_failure": local_failure,
        }

    if answer is None:
        return {
            "answer": None,
            "provider": None,
            "task": task_name,
            "fallback_used": bool(use_local),
            "status": "no_provider_configured",
            "local_failure": local_failure,
        }

    return {
        "answer": answer,
        "provider": provider_name,
        "task": task_name,
        "fallback_used": bool(use_local),
        "status": "completed",
        "local_failure": local_failure,
    }


def get_hybrid_ai_status() -> dict[str, Any]:
    return {
        "local_configured": _local_config() is not None,
        "local_model": os.getenv("LOCAL_AI_MODEL") or None,
        "hosted_provider_configured": (
            settings.ai_provider == "openai"
            and bool(settings.openai_api_key)
        ),
        "routing": {
            "local_tasks": sorted(LOCAL_TASKS),
            "hosted_tasks": sorted(HOSTED_TASKS),
        },
    }
