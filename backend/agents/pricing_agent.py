"""PricingAgent: Applies pricing rules, discounts, and calculates totals."""
from typing import Any
from datetime import datetime, timezone


class PricingAgent:
    """Applies pricing rules, discounts, and calculates order totals."""

    def __init__(self):
        self.name = "PricingAgent"

    async def process(self, state: dict[str, Any]) -> dict[str, Any]:
        """Calculate pricing for each line item and the order total."""
        items = state.get("normalized_order", {}).get("items", [])
        prices = state.get("_prices", {})
        results = {
            "line_items": [],
            "subtotal": 0.0,
            "discounts": [],
            "total": 0.0,
            "errors": [],
        }

        for item in items:
            pid = item["product_id"]
            qty = item["quantity"]
            unit_price = prices.get(pid, 100.0)
            line_total = unit_price * qty
            results["line_items"].append({
                "product_id": pid,
                "quantity": qty,
                "unit_price": unit_price,
                "line_total": line_total,
            })
            results["subtotal"] += line_total

        # Apply any pricing rules
        rules = state.get("_pricing_rules", [])
        for rule in rules:
            if rule.get("rule_type") == "percentage_discount":
                discount_pct = rule.get("action_json", {}).get("percentage", 0)
                discount_amount = results["subtotal"] * (discount_pct / 100)
                results["discounts"].append({
                    "rule": rule.get("name", "Discount"),
                    "amount": discount_amount,
                })
                results["total"] -= discount_amount

        if not results["discounts"]:
            results["total"] = results["subtotal"]

        state["pricing_result"] = results
        state["pricing_result"]["timestamp"] = datetime.now(timezone.utc).isoformat()
        return state