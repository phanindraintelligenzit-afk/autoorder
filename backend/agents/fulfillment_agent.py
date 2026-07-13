"""FulfillmentAgent: Pushes approved orders to external systems (ERP, WMS)."""
from typing import Any
from datetime import datetime, timezone


class FulfillmentAgent:
    """Handles final order submission to ERP/WMS and generates confirmations."""

    def __init__(self):
        self.name = "FulfillmentAgent"

    async def process(self, state: dict[str, Any]) -> dict[str, Any]:
        """Push order to downstream systems and generate confirmations."""
        results = {
            "erp_status": "pending",
            "confirmation_sent": False,
            "order_external_id": None,
            "fulfillment_notes": [],
            "errors": [],
        }

        # Simulate ERP push
        order_id = state.get("order_id")
        if order_id:
            results["erp_status"] = "submitted"
            results["order_external_id"] = f"ERP-{order_id}-{int(datetime.now().timestamp())}"
            results["fulfillment_notes"].append("Order submitted to ERP")
            results["confirmation_sent"] = True

        state["fulfillment_result"] = results
        state["fulfillment_result"]["timestamp"] = datetime.now(timezone.utc).isoformat()
        return state