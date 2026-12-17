from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger("agency_grid.ai_usage")


def record_ai_usage(
    *,
    provider: str,
    task: str,
    status: str,
    duration_ms: float | None = None,
    input_tokens: int | None = None,
    output_tokens: int | None = None,
    business_id: int | None = None,
) -> dict[str, Any]:
    """
    Record operational AI usage without storing prompts or customer data.

    This is structured application logging, not persistent billing metering.
    """

    safe_status = status if status in {
        "completed",
        "provider_error",
        "no_provider_configured",
        "local_provider_error",
        "hosted_provider_not_configured",
        "fallback",
    } else "unknown"

    event = {
        "provider": str(provider)[:40],
        "task": str(task)[:80],
        "status": safe_status,
        "duration_ms": (
            round(max(0.0, float(duration_ms)), 2)
            if duration_ms is not None
            else None
        ),
        "input_tokens": (
            max(0, int(input_tokens))
            if input_tokens is not None
            else None
        ),
        "output_tokens": (
            max(0, int(output_tokens))
            if output_tokens is not None
            else None
        ),
        "business_id": business_id,
    }

    logger.info("ai_usage event=%s", event)
    return event
