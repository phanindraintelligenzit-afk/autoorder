"""OrderIntakeAgent: Parses and normalizes incoming orders."""
import json
from typing import Any
from datetime import datetime, timezone


class OrderIntakeAgent:
    """Ingests raw order data from various sources and normalizes to canonical format."""

    def __init__(self):
        self.name = "OrderIntakeAgent"

    async def process(self, state: dict[str, Any]) -> dict[str, Any]:
        """Parse incoming order request, normalize items, return enriched state."""
        raw = state.get("raw_order", {})
        normalized = {
            "customer_id": raw.get("customer_id"),
            "notes": raw.get("notes", ""),
            "items": [],
            "source": raw.get("source", "api"),
            "errors": [],
            "warnings": [],
        }

        for i, item in enumerate(raw.get("items", [])):
            try:
                qty = int(item.get("quantity", 1))
                if qty < 1:
                    normalized["errors"].append(f"Item {i}: quantity must be >= 1")
                    continue
                normalized["items"].append({
                    "product_id": int(item.get("product_id")),
                    "quantity": qty,
                })
            except (ValueError, TypeError) as e:
                normalized["errors"].append(f"Item {i}: invalid data - {str(e)}")

        state["normalized_order"] = normalized
        state["intake_result"] = {
            "valid": len(normalized["errors"]) == 0,
            "items_count": len(normalized["items"]),
            "errors": normalized["errors"],
            "warnings": normalized["warnings"],
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        return state