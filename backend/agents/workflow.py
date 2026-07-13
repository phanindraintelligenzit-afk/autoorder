"""Workflow definition: LangGraph-based multi-agent order processing pipeline."""
from typing import Any, Literal
from datetime import datetime, timezone

try:
    from langgraph.graph import StateGraph, END
    LANGGRAPH_AVAILABLE = True
except ImportError:
    LANGGRAPH_AVAILABLE = False

from backend.agents.intake_agent import OrderIntakeAgent
from backend.agents.validation_agent import ValidationAgent
from backend.agents.inventory_agent import InventoryAgent
from backend.agents.pricing_agent import PricingAgent
from backend.agents.orchestration_agent import OrchestrationAgent
from backend.agents.approval_agent import ApprovalAgent
from backend.agents.fulfillment_agent import FulfillmentAgent


def build_workflow() -> Any:
    """Build and return the LangGraph StateGraph for order processing.

    Workflow flow:
        intake -> validation -> inventory -> pricing -> orchestration
            -> (approval if needed) -> fulfillment -> end
    """
    if not LANGGRAPH_AVAILABLE:
        return _build_simple_pipeline()

    workflow = StateGraph(dict)

    # Initialize agents
    intake_agent = OrderIntakeAgent()
    validation_agent = ValidationAgent()
    inventory_agent = InventoryAgent()
    pricing_agent = PricingAgent()
    orchestration_agent = OrchestrationAgent()
    approval_agent = ApprovalAgent()
    fulfillment_agent = FulfillmentAgent()

    # Add nodes
    workflow.add_node("intake", intake_agent.process)
    workflow.add_node("validate", validation_agent.process)
    workflow.add_node("inventory", inventory_agent.process)
    workflow.add_node("pricing", pricing_agent.process)
    workflow.add_node("orchestrate", orchestration_agent.process)
    workflow.add_node("approve", approval_agent.process)
    workflow.add_node("fulfill", fulfillment_agent.process)

    # Add edges
    workflow.add_edge("intake", "validate")
    workflow.add_edge("validate", "inventory")
    workflow.add_edge("inventory", "pricing")
    workflow.add_edge("pricing", "orchestrate")

    def route_from_orchestration(state: dict) -> Literal["approve", "fulfill", "__end__"]:
        orch = state.get("orchestration_result", {})
        status = orch.get("status", "")
        if status == "awaiting_approval":
            return "approve"
        elif status == "ready_for_fulfillment":
            return "fulfill"
        return "__end__"

    def route_from_approval(state: dict) -> Literal["fulfill", "__end__"]:
        approval = state.get("approval_result", {})
        needs_appr = state.get("needs_approval", False)
        if approval.get("requires_approval") or needs_appr:
            return "__end__"  # Wait for human
        return "fulfill"

    workflow.add_conditional_edges("orchestrate", route_from_orchestration)
    workflow.add_conditional_edges("approve", route_from_approval)
    workflow.add_edge("fulfill", "__end__")

    workflow.set_entry_point("intake")
    return workflow.compile()


def _build_simple_pipeline():
    """Fallback: manual pipeline when LangGraph is not installed."""
    import asyncio

    class SimplePipeline:
        def __init__(self):
            self.intake = OrderIntakeAgent()
            self.validation = ValidationAgent()
            self.inventory = InventoryAgent()
            self.pricing = PricingAgent()
            self.orchestration = OrchestrationAgent()
            self.approval = ApprovalAgent()
            self.fulfillment = FulfillmentAgent()

        async def run(self, state: dict) -> dict:
            state["order_id"] = state.get("order_id")
            state["started_at"] = datetime.now(timezone.utc).isoformat()

            state = await self.intake.process(state)
            if not state.get("intake_result", {}).get("valid", False):
                return state

            state = await self.validation.process(state)
            state = await self.inventory.process(state)
            state = await self.pricing.process(state)
            state = await self.orchestration.process(state)

            orch = state.get("orchestration_result", {})
            needs_approval = state.get("needs_approval", False)

            if orch.get("status") == "awaiting_approval" or needs_approval:
                state = await self.approval.process(state)

            if not needs_approval or state.get("approval_result", {}).get("status") == "approved":
                state = await self.fulfillment.process(state)

            state["completed_at"] = datetime.now(timezone.utc).isoformat()
            return state

    return SimplePipeline()


workflow_instance = None


def get_workflow():
    """Get or create the workflow instance."""
    global workflow_instance
    if workflow_instance is None:
        workflow_instance = build_workflow()
    return workflow_instance


async def run_order_pipeline(order_data: dict) -> dict:
    """Run an order through the full AI agent pipeline."""
    initial_state = {
        "raw_order": order_data,
        "needs_approval": False,
        "order_id": order_data.get("id"),
        "_prices": order_data.get("_prices", {}),
        "_inventory": order_data.get("_inventory", {}),
        "_credit_limit": order_data.get("_credit_limit", float("inf")),
        "_pricing_rules": order_data.get("_pricing_rules", []),
    }

    wf = get_workflow()
    if LANGGRAPH_AVAILABLE:
        result = await wf.ainvoke(initial_state)
    else:
        if hasattr(wf, 'run'):
            result = await wf.run(initial_state)
        else:
            result = initial_state

    return result