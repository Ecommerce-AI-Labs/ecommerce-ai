from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


def build_evidence(
    *,
    source: str,
    period: dict[str, Any] | None,
    metrics: dict[str, Any],
    definitions: dict[str, str] | None = None,
    limitations: list[str] | None = None,
) -> dict[str, Any]:
    """Attach provenance, metric definitions and data limitations to results."""
    return {
        "source": source,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "period": period,
        "metrics": metrics,
        "metric_definitions": definitions or {},
        "limitations": limitations or [],
    }


def add_metric_limitation(
    evidence: dict[str, Any],
    message: str,
) -> dict[str, Any]:
    updated = dict(evidence)
    updated["limitations"] = list(updated.get("limitations") or [])
    if message not in updated["limitations"]:
        updated["limitations"].append(message)
    return updated
