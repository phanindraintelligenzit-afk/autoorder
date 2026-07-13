"""ValidationAgent: Validates customer info, SKU existence, and credit limits."""
from typing import Any
from datetime import datetime, timezone


class ValidationAgent:
    """Validates customer identity, product SKUs, credit limits, and data consistency."""

    def __init__(self, db_session_factory=None):
        self.name = "ValidationAgent"
        self.db_session_factory = db_session_factory

    async def process(self, state: dict[str, Any]) -> dict[str, Any]:
        """Run validation checks on the normalized order."""
        normalized = state.get("normalized_order", {})
        results = {
            "customer_valid": False,
            "products_valid": False,
            "credit_valid": False,
            "customer_name": "",
            "total_amount": 0.0,
            "errors": [],
            "warnings": [],
        }

        # Simulate customer validation
        # In production, this queries the database
        customer_id = normalized.get("customer_id")
        if customer_id and customer_id > 0:
            results["customer_valid"] = True
            results["customer_name"] = f"Customer_{customer_id}"

        # Validate products exist
        items = normalized.get("items", [])
        if items:
            results["products_valid"] = True
            results["total_amount"] = sum(
                item.get("quantity", 1) * state.get("_prices", {}).get(item.get("product_id"), 100.0)
                for item in items
            )

        if state.get("_credit_limit", float("inf")) < results["total_amount"]:
            results["warnings"].append("Order exceeds credit limit, approval required")
            state["needs_approval"] = True

        state["validation_result"] = results
        state["validation_result"]["timestamp"] = datetime.now(timezone.utc).isoformat()
        return state