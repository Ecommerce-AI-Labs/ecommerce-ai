from __future__ import annotations

import re
from typing import Any

from data_selector import select_relevant_data
from query_engine import answer_business_question
from question_engine import understand_question
from recommendation_engine import generate_business_recommendations
from business_questions import generate_business_questions
from ai_engine import generate_insights

from app.services.ai_providers import get_ai_provider


QUESTION_START = re.compile(
    r"\s+and\s+(?=(?:which|what|how|why|compare|show|tell|identify|list)\b)",
    re.IGNORECASE,
)


def _split_question(question: str) -> list[str]:
    chunks = [part.strip() for part in re.split(r"[?;\n]+", question) if part.strip()]
    result: list[str] = []
    for chunk in chunks:
        parts = [part.strip() for part in QUESTION_START.split(chunk) if part.strip()]
        if len(parts) > 1:
            first = parts[0]
            result.append(first)
            for part in parts[1:]:
                # Carry the subject into elliptical clauses: "which has ..."
                if re.search(r"\bproduct(s)?\b", first, re.I) and not re.search(r"\bproduct(s)?\b", part, re.I):
                    part = re.sub(r"^which\b", "which product", part, flags=re.I)
                    if not re.search(r"\bproduct(s)?\b", part, re.I):
                        part = "product " + part
                elif re.search(r"\bcustomer(s)?\b", first, re.I) and not re.search(r"\bcustomer(s)?\b", part, re.I):
                    part = "customer " + part
                result.append(part)
        else:
            result.extend(parts)
    return result or [question.strip()]


def _task_questions(question: str) -> list[str]:
    parts = _split_question(question)
    if len(parts) == 1:
        text = parts[0].lower()
        has_product = bool(re.search(r"\b(products?|items?|skus?)\b", text))
        has_revenue = bool(re.search(r"\b(revenue|sales|turnover)\b", text))
        has_profit = bool(re.search(r"\b(profit|profitable|margin|profitability)\b", text))
        if has_product and has_revenue and has_profit:
            return [
                "Which product generates the most revenue?",
                "Which product generates the most profit?",
            ]
    return parts[:5]


def _confidence(result: dict[str, Any], classifier_confidence: float) -> float:
    evidence = result.get("evidence") or {}
    answer = str(result.get("answer") or "").lower()
    if not evidence or "not enough" in answer or "unavailable" in answer:
        return round(min(classifier_confidence, 0.45), 2)
    return round(max(0.55, min(classifier_confidence, 0.95)), 2)


def process_business_question(
    *,
    question: str,
    store_data: dict[str, Any],
    product_data: dict[str, Any],
    customer_data: dict[str, Any],
    historical_snapshots: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Coordinate question parsing, deterministic analytics and evidence."""
    snapshots = historical_snapshots or []
    tasks = _task_questions(question)
    analyses: list[dict[str, Any]] = []

    for task in tasks:
        understanding = understand_question(task)
        intent = understanding.get("intent", "unknown")
        task_product_data = product_data
        requested_product = next(
            (
                product for product in product_data.get("products", [])
                if (product.get("product_name") or product.get("title"))
                and str(product.get("product_name") or product.get("title")).lower() in task.lower()
            ),
            None,
        )
        if requested_product is not None:
            task_product_data = {**product_data, "products": [requested_product]}
        selected = select_relevant_data(
            intent=intent,
            store_data=store_data,
            product_data=task_product_data,
            customer_data=customer_data,
            historical_snapshots=snapshots,
            direction=understanding.get("direction"),
        )
        answer_result = answer_business_question(intent, selected)
        confidence = _confidence(answer_result, float(understanding.get("confidence", 0.0)))
        analyses.append({
            "question": task,
            "understanding": understanding,
            "answer": answer_result.get("answer", ""),
            "evidence": answer_result.get("evidence") or {},
            "confidence": confidence,
        })

    unknown = all(item["understanding"].get("intent") == "unknown" for item in analyses)
    provider_name = "local_analytics"
    if unknown:
        try:
            provider = get_ai_provider()
        except Exception:
            provider = None
        if provider is not None:
            try:
                answer = provider.answer_unknown_question(
                    question,
                    {
                        "store": store_data,
                        "products": product_data,
                        "customers": customer_data,
                        "historical_snapshots": snapshots[:12],
                    },
                )
                provider_name = provider.name
                analyses = [{
                    "question": question,
                    "understanding": {"intent": "llm_analysis", "category": "general", "confidence": 0.5},
                    "answer": answer,
                    "evidence": {"data_sources": ["store", "products", "customers", "historical_snapshots"]},
                    "confidence": 0.5,
                }]
            except Exception:
                # Deterministic fallback remains available if the provider is unavailable.
                pass

    answer_text = "\n\n".join(
        item["answer"] for item in analyses if item.get("answer")
    ) or "I could not determine how to answer this business question yet."
    confidence = round(
        sum(item["confidence"] for item in analyses) / max(1, len(analyses)),
        2,
    )
    evidence = {
        "analyses": [
            {
                "question": item["question"],
                "intent": item["understanding"].get("intent"),
                "values": item["evidence"],
            }
            for item in analyses
        ],
        "data_quality": store_data.get("data_quality", {}),
        "historical_periods_available": len(snapshots),
    }
    first_understanding = analyses[0]["understanding"] if analyses else {"intent": "unknown", "confidence": 0.0}

    return {
        "answer": answer_text,
        "understanding": first_understanding,
        "analyses": analyses,
        "evidence": evidence,
        "confidence": confidence,
        "recommendations": generate_business_recommendations(
            store_data=store_data,
            product_data=product_data,
            customer_data=customer_data,
            historical_snapshots=snapshots,
        ),
        "suggested_questions": generate_business_questions(
            store_data=store_data,
            product_data=product_data,
            customer_data=customer_data,
            historical_snapshots=snapshots,
        ),
        "insights": generate_insights(
            store_data=store_data,
            product_data=product_data,
            customer_data=customer_data,
            historical_snapshots=snapshots,
        ),
        "source": provider_name,
    }
