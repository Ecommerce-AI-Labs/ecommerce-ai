from __future__ import annotations

import re
from typing import Any

from data_selector import select_relevant_data
from query_engine import answer_business_question
from question_engine import understand_question
from recommendation_engine import generate_business_recommendations
from business_questions import generate_business_questions
from ai_engine import generate_insights

from app.services.hybrid_ai_router import route_ai_task
from app.services.ai_task_planner import (
    plan_ai_task,
    get_task_execution_policy,
)
from app.services.product_intelligence import analyse_products
from app.services.customer_intelligence import analyse_customers
from app.services.data_normalizer import rows
from app.services.ai_usage import record_ai_usage
from app.services.automated_insights import generate_automated_insights


QUESTION_START = re.compile(
    r"\s+and\s+(?=(?:which|what|how|why|compare|show|tell|identify|list)\b)",
    re.IGNORECASE,
)
def _is_email_field(key: Any) -> bool:
    normalized = re.sub(
        r"([a-z0-9])([A-Z])",
        r"\1_\2",
        str(key).strip(),
    ).lower().replace("-", "_").replace(" ", "_")

    return (
        normalized in {
            "email",
            "email_address",
            "emailaddress",
            "customer_email",
            "customer_email_address",
            "customeremail",
            "customeremailaddress",
        }
        or normalized.endswith("_email")
        or normalized.endswith("_email_address")
    )


def _model_safe_customer_data(value: Any) -> Any:
    """Remove customer email fields before business data reaches an AI model."""
    if isinstance(value, dict):
        return {
            key: _model_safe_customer_data(item)
            for key, item in value.items()
            if not _is_email_field(key)
        }

    if isinstance(value, list):
        return [_model_safe_customer_data(item) for item in value]

    if isinstance(value, tuple):
        return tuple(_model_safe_customer_data(item) for item in value)

    return value



def _split_question(question: str) -> list[str]:
    chunks = [part.strip() for part in re.split(r"[?;\n]+", question) if part.strip()]
    result: list[str] = []

    for chunk in chunks:
        parts = [part.strip() for part in QUESTION_START.split(chunk) if part.strip()]

        if len(parts) > 1:
            first = parts[0]
            result.append(first)

            for part in parts[1:]:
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
    """Coordinate deterministic analytics and optional hybrid AI reasoning."""

    snapshots = historical_snapshots or []
    tasks = _task_questions(question)
    analyses: list[dict[str, Any]] = []

    for task in tasks:
        understanding = understand_question(task)
        intent = understanding.get("intent", "unknown")

        task_product_data = product_data
        requested_product = next(
            (
                product
                for product in product_data.get("products", [])
                if (product.get("product_name") or product.get("title"))
                and str(
                    product.get("product_name") or product.get("title")
                ).lower() in task.lower()
            ),
            None,
        )

        if requested_product is not None:
            task_product_data = {
                **product_data,
                "products": [requested_product],
            }

        selected = select_relevant_data(
            intent=intent,
            store_data=store_data,
            product_data=task_product_data,
            customer_data=customer_data,
            historical_snapshots=snapshots,
            direction=understanding.get("direction"),
        )

        answer_result = answer_business_question(intent, selected)
        confidence = _confidence(
            answer_result,
            float(understanding.get("confidence", 0.0)),
        )

        analyses.append({
            "question": task,
            "understanding": understanding,
            "answer": answer_result.get("answer", ""),
            "evidence": answer_result.get("evidence") or {},
            "confidence": confidence,
        })

    provider_name = "local_analytics"
    hybrid_status = "not_needed"

    unknown = bool(analyses) and all(
        item["understanding"].get("intent") == "unknown"
        for item in analyses
    )

    ai_task_plan = None

    if unknown:
        ai_task_plan = plan_ai_task(question)
        execution_policy = get_task_execution_policy(
            ai_task_plan["task"]
        )

        verified_context = {
            "store": store_data,
            "products": product_data,
            "customers": _model_safe_customer_data(customer_data),
            "historical_snapshots": snapshots[:12],
        }

        from time import perf_counter

        hybrid_started = perf_counter()
        hybrid_result = route_ai_task(
            task=ai_task_plan["task"],
            question=question,
            business_data=verified_context,
            prefer_local=execution_policy["route"] == "local",
            allow_hosted_fallback=execution_policy["allow_hosted_fallback"],
        )
        hybrid_duration_ms = (perf_counter() - hybrid_started) * 1000

        hybrid_status = hybrid_result.get("status", "unknown")

        record_ai_usage(
            provider=hybrid_result.get("provider") or "unavailable",
            task=ai_task_plan["task"],
            status=hybrid_status,
            duration_ms=hybrid_duration_ms,
        )

        if hybrid_status == "completed" and hybrid_result.get("answer"):
            provider_name = hybrid_result.get("provider") or "hybrid"
            analyses = [{
                "question": question,
                "understanding": {
                    "intent": "llm_analysis",
                    "category": ai_task_plan["task"],
                    "confidence": ai_task_plan["confidence"],
                },
                "answer": hybrid_result["answer"],
                "evidence": {
                    "data_sources": [
                        "store",
                        "products",
                        "customers",
                        "historical_snapshots",
                    ],
                    "provider": provider_name,
                    "task": ai_task_plan["task"],
                    "task_route": execution_policy["route"],
                },
                "confidence": ai_task_plan["confidence"],
            }]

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

    first_understanding = (
        analyses[0]["understanding"]
        if analyses
        else {"intent": "unknown", "confidence": 0.0}
    )

    # Convert the Shopify adapter's field names into the deterministic
    # insight service's documented input structure.
    store_summary = store_data.get("store_summary") or {}

    insight_store_metrics = {
        "revenue": store_summary.get("total_revenue"),
        "profit": store_summary.get("total_profit"),
        "cost_records_missing": store_summary.get("uncosted_line_items"),
        "currency": store_summary.get("currency"),
        "order_count": store_summary.get("total_orders"),
    }

    insight_products = [
        {
            "product_id": product.get("shopify_id"),
            "product_name": product.get("product_name"),
            "inventory": product.get("current_stock"),
            "profit": product.get("total_profit"),
            "revenue": product.get("total_revenue"),
        }
        for product in rows(product_data)
    ]

    # Snapshots arrive newest-first. Reverse them so the anomaly detector
    # receives oldest-to-newest observations, with the latest last.
    chronological_snapshots = list(reversed(snapshots))

    historical_metrics = {}
    for metric_name, field_name in (
        ("revenue", "total_revenue"),
        ("profit", "total_profit"),
    ):
        values = [snapshot.get(field_name) for snapshot in chronological_snapshots]
        if len(values) >= 5 and all(value is not None for value in values):
            historical_metrics[metric_name] = values

    automated_insight_result = generate_automated_insights(
        {
            "store_metrics": insight_store_metrics,
            "product_metrics": insight_products,
            "customer_metrics": {},
        },
        historical_metrics=historical_metrics,
    )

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
        "hybrid_status": hybrid_status,
        "ai_task_plan": ai_task_plan,
        "automated_insights": automated_insight_result,
        "product_intelligence": analyse_products(
            rows(product_data),
        ),
        "customer_intelligence": analyse_customers(
            rows(customer_data),
        ),
    }


