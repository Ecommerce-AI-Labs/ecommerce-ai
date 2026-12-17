from __future__ import annotations

from typing import Any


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


def plan_ai_task(question: str) -> dict[str, Any]:
    """
    Select an AI task using conservative keyword classification.

    This planner does not calculate metrics or decide whether a user
    is authorised to access business data.
    """

    text = (question or "").strip().lower()

    if not text:
        return {
            "task": "classification",
            "route": "local",
            "confidence": 1.0,
            "reason": "empty_question",
        }

    strategy_terms = (
        "business strategy",
        "strategic plan",
        "long term strategy",
        "growth strategy",
        "scale my business",
        "competitive strategy",
    )

    multi_step_terms = (
        "compare and explain",
        "analyse and recommend",
        "analyze and recommend",
        "step by step",
        "multiple factors",
        "across the business",
        "overall performance",
    )

    reasoning_terms = (
        "why",
        "why is",
        "why are",
        "explain why",
        "what caused",
        "root cause",
        "what should i do",
        "how can i improve",
        "what would happen if",
    )

    summary_terms = (
        "summarise",
        "summarize",
        "overview",
        "give me a summary",
        "recap",
    )

    extraction_terms = (
        "extract",
        "list all",
        "show me all",
        "identify all",
    )

    insight_terms = (
        "insight",
        "trend",
        "unusual",
        "anomaly",
        "what stands out",
    )

    if any(term in text for term in strategy_terms):
        task = "business_strategy"
        confidence = 0.90
        reason = "strategy_language"
    elif any(term in text for term in multi_step_terms):
        task = "multi_step_analysis"
        confidence = 0.85
        reason = "multi_step_language"
    elif any(term in text for term in reasoning_terms):
        task = "complex_reasoning"
        confidence = 0.80
        reason = "reasoning_language"
    elif any(term in text for term in summary_terms):
        task = "summarisation"
        confidence = 0.85
        reason = "summary_language"
    elif any(term in text for term in extraction_terms):
        task = "extraction"
        confidence = 0.85
        reason = "extraction_language"
    elif any(term in text for term in insight_terms):
        task = "simple_insight"
        confidence = 0.75
        reason = "insight_language"
    else:
        task = "natural_language_answer"
        confidence = 0.50
        reason = "general_question"

    route = (
        "local" if task in LOCAL_TASKS
        else "hosted" if task in HOSTED_TASKS
        else "deterministic"
    )

    return {
        "task": task,
        "route": route,
        "confidence": confidence,
        "reason": reason,
    }


def get_task_execution_policy(task: str) -> dict[str, Any]:
    """
    Return execution constraints for the selected task.
    """

    if task in LOCAL_TASKS:
        return {
            "route": "local",
            "allow_hosted_fallback": True,
            "requires_verified_evidence": True,
            "may_calculate_authoritative_metrics": False,
        }

    if task in HOSTED_TASKS:
        return {
            "route": "hosted",
            "allow_hosted_fallback": False,
            "requires_verified_evidence": True,
            "may_calculate_authoritative_metrics": False,
        }

    return {
        "route": "deterministic",
        "allow_hosted_fallback": False,
        "requires_verified_evidence": True,
        "may_calculate_authoritative_metrics": True,
    }
