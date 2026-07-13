"""OrchestrationAgent — manages the workflow state machine."""

import logging
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from models import Order, OrderStatus, WorkflowLog

logger = logging.getLogger(__name__)


class OrchestrationAgent:
    """Coordinates the order workflow state machine and agent execution order."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.name = "orchestration_agent"

    async def process(self, order_id: UUID, current_status: OrderStatus) -> dict:
        """Determine next step in the workflow based on current state."""
        logger.info("OrchestrationAgent: order %s status=%s", order_id, current_status)

        transitions = {
            OrderStatus.PENDING: {
                "next_agent": "intake_agent",
                "next_status": OrderStatus.VALIDATING,
                "action": "route_to_intake",
            },
            OrderStatus.VALIDATING: {
                "next_agent": "validation_agent",
                "next_status": OrderStatus.INVENTORY_CHECK,
                "action": "route_to_validation",
            },
            OrderStatus.INVENTORY_CHECK: {
                "next_agent": "inventory_agent",
                "next_status": OrderStatus.PRICING,
                "action": "route_to_inventory",
            },
            OrderStatus.PRICING: {
                "next_agent": "pricing_agent",
                "next_status": OrderStatus.AWAITING_APPROVAL,
                "action": "route_to_pricing",
            },
            OrderStatus.AWAITING_APPROVAL: {
                "next_agent": "approval_agent",
                "next_status": OrderStatus.APPROVED,
                "action": "route_to_approval",
            },
            OrderStatus.APPROVED: {
                "next_agent": "fulfillment_agent",
                "next_status": OrderStatus.COMPLETED,
                "action": "route_to_fulfillment",
            },
        }

        transition = transitions.get(current_status)
        if not transition:
            await self._log(order_id, "no_transition", {
                "current_status": current_status.value,
                "error": "No transition defined for this status",
            })
            return {
                "success": False,
                "error": f"No transition defined for status {current_status.value}",
            }

        await self._log(order_id, transition["action"], {
            "from_status": current_status.value,
            "to_status": transition["next_status"].value,
            "next_agent": transition["next_agent"],
        })

        return {
            "success": True,
            "next_agent": transition["next_agent"],
            "next_status": transition["next_status"].value,
            "action": transition["action"],
        }

    async def handle_failure(self, order_id: UUID, agent_name: str, error: str) -> dict:
        """Handle agent failure and update order status."""
        logger.error("OrchestrationAgent: failure in %s for order %s: %s", agent_name, order_id, error)

        await self._log(order_id, "workflow_failure", {
            "failed_agent": agent_name,
            "error": error,
        })

        return {"success": False, "error": error, "failed_agent": agent_name}

    async def _log(self, order_id: UUID, action: str, result: dict):
        log = WorkflowLog(
            order_id=order_id,
            agent_name=self.name,
            action=action,
            result=result,
        )
        self.db.add(log)