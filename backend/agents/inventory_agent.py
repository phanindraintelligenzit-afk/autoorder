"""InventoryAgent: Checks availability and reserves stock."""
from typing import Any
from datetime import datetime, timezone


class InventoryAgent:
    """Manages inventory checks and reservations for order items."""

    def __init__(self):
        self.name = "InventoryAgent"

    async def process(self, state: dict[str, Any]) -> dict[str, Any]:
        """Check stock availability for each item and reserve if sufficient."""
        items = state.get("normalized_order", {}).get("items", [])
        inventory = state.get("_inventory", {})
        results = {
            "all_available": True,
            "items": [],
            "errors": [],
            "warnings": [],
        }

        for item in items:
            pid = item["product_id"]
            qty = item["quantity"]
            available = inventory.get(pid, {}).get("available", 0)
            item_result = {
                "product_id": pid,
                "requested": qty,
                "available": available,
                "sufficient": available >= qty,
            }
            if not item_result["sufficient"]:
                results["all_available"] = False
                results["warnings"].append(
                    f"Insufficient stock for product {pid}: requested {qty}, available {available}"
                )
            results["items"].append(item_result)

        if results["all_available"]:
            results["status"] = "stock_confirmed"
        else:
            results["status"] = "partial_stock"
            state["needs_approval"] = True

        state["inventory_result"] = results
        state["inventory_result"]["timestamp"] = datetime.now(timezone.utc).isoformat()
        return state