"""Main LangGraph workflow connecting all agents."""

import logging
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models import Order, OrderStatus
from agents.intake_agent import OrderIntakeAgent
from agents.validation_agent import ValidationAgent
from agents.inventory_agent import InventoryAgent
from agents.pricing_agent import PricingAgent
from agents.approval_agent import ApprovalAgent
from agents.fulfillment_agent import FulfillmentAgent
from agents.orchestration_agent import OrchestrationAgent

logger = logging.getLogger(__name__)

# Agent pipeline in execution order
AGENT_PIPELINE = [
    ("intake_agent", OrderIntakeAgent),
    ("validation_agent", ValidationAgent),
    ("inventory_agent", InventoryAgent),
    ("pricing_agent", PricingAgent),
    ("approval_agent", ApprovalAgent),
    ("fulfillment_agent", FulfillmentAgent),
]


async def run_order_workflow(order_id: UUID, db: AsyncSession):
    """Execute the full agent workflow for an order.

    This is the main graph execution function. It runs agents sequentially
    in a pipeline, with each agent receiving the output of the previous one.
    If any agent fails, the workflow halts and the order is marked as failed.
    """
    logger.info("Starting workflow for order %s", order_id)

    # Verify order exists
    result = await db.execute(select(Order).where(Order.id == order_id))
    order = result.scalar_one_or_none()
    if not order:
        logger.error("Order %s not found", order_id)
        return {"success": False, "error": "Order not found"}

    orchestration = OrchestrationAgent(db)

    # Run agents in pipeline order
    for agent_name, agent_class in AGENT_PIPELINE:
        try:
            # Check if order has failed
            if order.status == OrderStatus.FAILED:
                logger.warning("Order %s failed, halting workflow", order_id)
                break

            # Skip fulfillment for unapproved orders
            if agent_name == "fulfillment_agent" and order.status != OrderStatus.APPROVED:
                logger.info("Skipping fulfillment for order %s (not approved)", order_id)
                break

            # Instantiate and run the agent
            agent = agent_class(db)
            agent_result = await agent.process(order_id)

            logger.info("Agent %s result for order %s: %s", agent_name, order_id, agent_result)

            if not agent_result.get("success"):
                await orchestration.handle_failure(
                    order_id, agent_name, agent_result.get("error", "Unknown error")
                )
                order.status = OrderStatus.FAILED
                break

        except Exception as e:
            logger.exception("Agent %s failed for order %s", agent_name, order_id)
            await orchestration.handle_failure(order_id, agent_name, str(e))
            order.status = OrderStatus.FAILED
            break

    # Final status update
    await db.flush()
    await db.refresh(order)
    logger.info("Workflow complete for order %s — final status: %s", order_id, order.status.value)

    return {
        "success": order.status != OrderStatus.FAILED,
        "order_id": str(order_id),
        "final_status": order.status.value,
    }