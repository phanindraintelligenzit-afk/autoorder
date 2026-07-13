"""OrchestrationAgent: Manages the workflow state machine and agent coordination."""
from typing import Any, Literal
from datetime import datetime, timezone


class OrchestrationAgent:
    """Central orchestrator that coordinates the order processing workflow."""

    def __init__(self):
        self.name = "OrchestrationAgent"

    async def process(self, state: dict[str, Any]) -> dict[str, Any]:
        """Evaluate current state and determine next steps."""
        intake = state.get("intake_result", {})
        validation = state.get("validation_result", {})
        inventory = state.get("inventory_result", {})
        pricing = state.get("pricing_result", {})
        approval = state.get("approval_result", {})

        results = {
            "current_phase": "",
            "next_phase": "",
            "status": "running",
            "progress": [],
            "decisions": [],
        }

        # Determine current phase based on available results
        if not intake.get("valid", False):
            results["current_phase"] = "intake"
            results["status"] = "failed"
            results["decisions"].append("Order intake validation failed")
            state["needs_approval"] = True
            return state

        if not validation.get("customer_valid"):
            results["current_phase"] = "validation"
            results["status"] = "failed"
            results["decisions"].append("Customer validation failed")
            return state

        if approval.get("requires_approval"):
            results["current_phase"] = "approval"
            results["next_phase"] = "fulfillment"
            results["status"] = "awaiting_approval"
            results["decisions"].append("Order queued for approval")
        else:
            results["current_phase"] = "fulfillment"
            results["next_phase"] = "complete"
            results["status"] = "ready_for_fulfillment"
            results["decisions"].append("Order ready for fulfillment")

        # Compile progress summary
        phases = [
            ("intake", intake.get("valid")),
            ("validation", validation.get("customer_valid")),
            ("inventory", inventory.get("all_available") is not None),
            ("pricing", pricing.get("total") is not None),
        ]
        for phase_name, completed in phases:
            results["progress"].append({
                "phase": phase_name,
                "completed": bool(completed),
            })

        state["orchestration_result"] = results
        state["orchestration_result"]["timestamp"] = datetime.now(timezone.utc).isoformat()
        return state