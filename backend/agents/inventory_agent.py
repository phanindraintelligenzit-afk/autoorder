"""InventoryAgent — checks and reserves stock."""

import logging
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models import Order, OrderItem, Inventory, Product, OrderStatus, WorkflowLog

logger = logging.getLogger(__name__)


class InventoryAgent:
    """Checks stock availability and reserves inventory for orders."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.name = "inventory_agent"

    async def process(self, order_id: UUID) -> dict:
        """Check inventory and reserve stock for each item."""
        logger.info("InventoryAgent processing order %s", order_id)

        result = await self.db.execute(
            select(Order).where(Order.id == order_id)
        )
        order = result.scalar_one_or_none()
        if not order:
            return {"success": False, "error": "Order not found"}

        items_result = await self.db.execute(
            select(OrderItem).where(OrderItem.order_id == order_id)
        )
        items = items_result.scalars().all()

        shortages = []
        reserved_items = []

        for item in items:
            inv_result = await self.db.execute(
                select(Inventory).where(Inventory.product_id == item.product_id)
            )
            inventory = inv_result.scalar_one_or_none()

            if not inventory:
                shortages.append({
                    "product_id": str(item.product_id),
                    "reason": "No inventory record found",
                })
                continue

            available = inventory.quantity - inventory.reserved
            if available < item.quantity:
                shortages.append({
                    "product_id": str(item.product_id),
                    "available": available,
                    "requested": item.quantity,
                })
            else:
                inventory.reserved += item.quantity
                reserved_items.append({
                    "product_id": str(item.product_id),
                    "reserved": item.quantity,
                })

        if shortages:
            order.status = OrderStatus.FAILED
            await self._log(order_id, "inventory_shortage", {
                "shortages": shortages,
                "success": False,
            })
            return {"success": False, "error": "Inventory shortage", "shortages": shortages}

        order.status = OrderStatus.PRICING
        await self._log(order_id, "inventory_reserved", {
            "reserved_items": reserved_items,
            "success": True,
        })

        return {"success": True, "order_id": str(order_id), "reserved": reserved_items}

    async def _log(self, order_id: UUID, action: str, result: dict):
        log = WorkflowLog(
            order_id=order_id,
            agent_name=self.name,
            action=action,
            result=result,
        )
        self.db.add(log)