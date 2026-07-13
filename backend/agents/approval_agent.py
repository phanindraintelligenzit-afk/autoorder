"""ApprovalAgent: Routes orders needing human approval."""
from typing import Any
from datetime import datetime, timezone


class ApprovalAgent:
    """Determines if an order needs human approval and routes it accordingly."""

    def __init__(self):
        self.name = "ApprovalAgent"

    async def process(self, state: dict[str, Any]) -> dict[str, Any]:
        """Check if order needs approval and create approval request if needed."""
        needs_approval = state.get("needs_approval", False)
        validation = state.get("validation_result", {})
        inventory = state.get("inventory_result", {})
        results = {
            "requires_approval": needs_approval,
            "approval_reasons": [],
            "assigned_to": None,
            "status": "not_required",
        }

        if needs_approval:
            results["status"] = "pending_approval"

            if validation.get("warnings"):
                for w in validation["warnings"]:
                    if "credit" in w.lower():
                        results["approval_reasons"].append(f"Credit limit: {w}")

            if inventory.get("warnings"):
                for w in inventory["warnings"]:
                    if "stock" in w.lower():
                        results["approval_reasons"].append(f"Inventory: {w}")

            if not results["approval_reasons"]:
                results["approval_reasons"].append("Manual review required")

            results["assigned_to"] = "admin"  # Default approver role

        state["approval_result"] = results
        state["approval_result"]["timestamp"] = datetime.now(timezone.utc).isoformat()
        return state