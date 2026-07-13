"""ValidationAgent — validates customer, SKUs, and credit."""

import logging
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models import Order, OrderItem, Customer, Product, OrderStatus, WorkflowLog

logger = logging.getLogger(__name__)


class ValidationAgent:
    """Validates customer credit, product SKUs, and order integrity."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.name = "validation_agent"

    async def process(self, order_id: UUID) -> dict:
        """Run validation checks on the order."""
        logger.info("ValidationAgent processing order %s", order_id)

        result = await self.db.execute(
            select(Order).where(Order.id == order_id)
        )
        order = result.scalar_one_or_none()
        if not order:
            return {"success": False, "error": "Order not found"}

        customer_result = await self.db.execute(
            select(Customer).where(Customer.id == order.customer_id)
        )
        customer = customer_result.scalar_one_or_none()
        if not customer:
            order.status = OrderStatus.FAILED
            return {"success": False, "error": "Customer not found"}

        items_result = await self.db.execute(
            select(OrderItem).where(OrderItem.order_id == order_id)
        )
        items = items_result.scalars().all()

        # Validate SKUs exist
        for item in items:
            prod_result = await self.db.execute(
                select(Product).where(Product.id == item.product_id)
            )
            product = prod_result.scalar_one_or_none()
            if not product:
                await self._log(order_id, "sku_check", {
                    "error": f"SKU not found for product {item.product_id}",
                    "product_id": str(item.product_id),
                })
                order.status = OrderStatus.FAILED
                return {"success": False, "error": f"Product {item.product_id} not found"}

        # Validate credit limit
        if customer.credit_limit > 0 and order.total > customer.credit_limit:
            await self._log(order_id, "credit_check", {
                "error": "Credit limit exceeded",
                "credit_limit": float(customer.credit_limit),
                "order_total": float(order.total),
                "excess": float(order.total - customer.credit_limit),
            })
            order.status = OrderStatus.FAILED
            return {
                "success": False,
                "error": "Credit limit exceeded",
                "credit_limit": float(customer.credit_limit),
                "order_total": float(order.total),
            }

        order.status = OrderStatus.INVENTORY_CHECK
        await self._log(order_id, "validation_passed", {
            "customer": customer.name,
            "credit_limit": float(customer.credit_limit),
            "order_total": float(order.total),
            "items_validated": len(items),
            "success": True,
        })

        return {"success": True, "order_id": str(order_id)}

    async def _log(self, order_id: UUID, action: str, result: dict):
        log = WorkflowLog(
            order_id=order_id,
            agent_name=self.name,
            action=action,
            result=result,
        )
        self.db.add(log)