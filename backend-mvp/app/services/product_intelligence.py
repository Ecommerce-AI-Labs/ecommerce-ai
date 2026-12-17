from __future__ import annotations

from typing import Any

from app.services.data_normalizer import optional_number, rows


def analyse_products(
    products: Any,
    *,
    period_days: int | None = None,
    low_stock_threshold: int = 5,
) -> dict[str, Any]:
    """Analyse product profitability and inventory using supplied data only."""
    if low_stock_threshold < 0:
        raise ValueError("low_stock_threshold cannot be negative")

    if period_days is not None and period_days <= 0:
        raise ValueError("period_days must be positive")

    results: list[dict[str, Any]] = []

    for item in rows(products):
        name = item.get("name") or item.get("title") or "Unnamed product"
        revenue = optional_number(item.get("revenue"))
        cost = optional_number(item.get("cost", item.get("unit_cost")))
        units = optional_number(
            item.get("quantity_sold", item.get("units_sold"))
        )
        inventory = optional_number(
            item.get("inventory", item.get("stock", item.get("inventory_quantity")))
        )

        explicit_profit = optional_number(item.get("profit"))
        calculated_profit = None

        if explicit_profit is not None:
            calculated_profit = explicit_profit
        elif revenue is not None and cost is not None and units is not None:
            calculated_profit = revenue - (cost * units)

        margin = (
            calculated_profit / revenue * 100
            if calculated_profit is not None and revenue not in (None, 0)
            else None
        )

        daily_units = (
            units / period_days
            if units is not None and period_days
            else None
        )

        days_cover = (
            inventory / daily_units
            if inventory is not None and daily_units is not None and daily_units > 0
            else None
        )

        signals: list[str] = []

        if inventory is not None and inventory <= low_stock_threshold:
            signals.append("low_inventory")

        if inventory is not None and inventory <= 0:
            signals.append("out_of_stock")

        if days_cover is not None and days_cover <= 7:
            signals.append("low_stock_cover")

        if revenue is not None and cost is None:
            signals.append("cost_data_missing")

        results.append({
            "product_id": item.get("id", item.get("product_id")),
            "product_name": name,
            "revenue": revenue,
            "profit": calculated_profit,
            "profit_margin_percent": margin,
            "units_sold": units,
            "inventory": inventory,
            "days_of_inventory_cover": days_cover,
            "signals": signals,
            "data_quality": {
                "revenue_available": revenue is not None,
                "cost_available": cost is not None,
                "units_sold_available": units is not None,
                "inventory_available": inventory is not None,
            },
        })

    known_profit = [
        product for product in results
        if product["profit"] is not None
    ]
    known_profit.sort(key=lambda product: product["profit"], reverse=True)

    inventory_risks = [
        product for product in results
        if any(signal in product["signals"] for signal in (
            "low_inventory", "out_of_stock", "low_stock_cover"
        ))
    ]

    missing_cost = [
        product for product in results
        if "cost_data_missing" in product["signals"]
    ]

    return {
        "products": results,
        "summary": {
            "product_count": len(results),
            "products_with_known_profit": len(known_profit),
            "products_with_missing_cost_data": len(missing_cost),
            "inventory_risk_count": len(inventory_risks),
            "top_products_by_known_profit": known_profit[:5],
            "inventory_risks": inventory_risks,
        },
        "period_days": period_days,
    }
