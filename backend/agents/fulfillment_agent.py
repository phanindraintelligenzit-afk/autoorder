"""FulfillmentAgent — pushes approved orders to external systems."""

import logging
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models import Order, OrderItem, Inventory, OrderStatus, WorkflowLog

logger = logging.getLogger(__name__)


class FulfillmentAgent:
    """Pushes approved orders to fulfillment / external systems."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.name = "fulfillment_agent"

    async def process(self, order_id: UUID) -> dict:
        """Mark order as fulfilled (simulates push to external WMS/ERP)."""
        logger.info("FulfillmentAgent processing order %s", order_id)

        result = await self.db.execute(
            select(Order).where(Order.id == order_id)
        )
        order = result.scalar_one_or_none()
        if not order:
            return {"success": False, "error": "Order not found"}

        if order.status != OrderStatus.APPROVED:
            return {
                "success": False,
                "error": f"Order must be approved before fulfillment (status: {order.status.value})",
            }

        # Simulate pushing to external system
        items_result = await self.db.execute(
            select(OrderItem).where(OrderItem.order_id == order_id)
        )
        items = items_result.scalars().all()

        fulfillment_details = []
        for item in items:
            # Deduct reserved stock from actual quantity
            inv_result = await self.db.execute(
                select(Inventory).where(Inventory.product_id == item.product_id)
            )
            inventory = inv_result.scalar_one_or_none()
            if inventory:
                inventory.quantity -= item.quantity
                inventory.reserved -= item.quantity

            fulfillment_details.append({
                "product_id": str(item.product_id),
                "quantity": item.quantity,
                "status": "fulfilled",
            })

        order.status = OrderStatus.COMPLETED

        await self._log(order_id, "fulfillment_complete", {
            "items_fulfilled": len(items),
            "fulfillment_details": fulfillment_details,
            "success": True,
        })

        return {
            "success": True,
            "order_id": str(order_id),
            "fulfillment_details": fulfillment_details,
        }

    async def _log(self, order_id: UUID, action: str, result: dict):
        log = WorkflowLog(
            order_id=order_id,
            agent_name=self.name,
            action=action,
            result=result,
        )
        self.db.add(log)