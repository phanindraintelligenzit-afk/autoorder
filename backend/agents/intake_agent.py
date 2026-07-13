"""OrderIntakeAgent — parses and normalizes incoming orders."""

import logging
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models import Order, OrderItem, Product, Customer, OrderStatus, WorkflowLog

logger = logging.getLogger(__name__)


class OrderIntakeAgent:
    """Responsible for parsing and normalizing incoming order data."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.name = "intake_agent"

    async def process(self, order_id: UUID) -> dict:
        """Validate and normalize the order. Returns a result dict."""
        logger.info("IntakeAgent processing order %s", order_id)

        result = await self.db.execute(
            select(Order).where(Order.id == order_id)
        )
        order = result.scalar_one_or_none()
        if not order:
            return {"success": False, "error": "Order not found"}

        # Verify customer exists
        customer_result = await self.db.execute(
            select(Customer).where(Customer.id == order.customer_id)
        )
        customer = customer_result.scalar_one_or_none()
        if not customer:
            await self._log(order_id, "customer_check", {"error": "Customer not found"})
            order.status = OrderStatus.FAILED
            return {"success": False, "error": "Customer not found"}

        # Verify all products exist
        items_result = await self.db.execute(
            select(OrderItem).where(OrderItem.order_id == order_id)
        )
        items = items_result.scalars().all()

        for item in items:
            prod_result = await self.db.execute(
                select(Product).where(Product.id == item.product_id)
            )
            product = prod_result.scalar_one_or_none()
            if not product:
                await self._log(order_id, "product_check", {
                    "error": f"Product {item.product_id} not found",
                    "product_id": str(item.product_id),
                })
                order.status = OrderStatus.FAILED
                return {"success": False, "error": f"Product {item.product_id} not found"}

        # Normalize: recalculate totals
        total = sum(item.line_total for item in items)
        order.total = total

        order.status = OrderStatus.VALIDATING
        await self._log(order_id, "intake_complete", {
            "customer": customer.name,
            "items_count": len(items),
            "total": float(total),
            "success": True,
        })

        return {"success": True, "order_id": str(order_id), "total": float(total)}

    async def _log(self, order_id: UUID, action: str, result: dict):
        log = WorkflowLog(
            order_id=order_id,
            agent_name=self.name,
            action=action,
            result=result,
        )
        self.db.add(log)