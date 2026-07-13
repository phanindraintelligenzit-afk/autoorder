"""ApprovalAgent — routes orders for human approval if needed."""

import logging
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models import Order, OrderItem, Customer, PricingRule, OrderStatus, WorkflowLog

logger = logging.getLogger(__name__)


class ApprovalAgent:
    """Determines if an order needs human approval and routes accordingly."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.name = "approval_agent"

    async def process(self, order_id: UUID) -> dict:
        """Check if order requires human approval based on business rules."""
        logger.info("ApprovalAgent processing order %s", order_id)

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

        reasons = []

        # Rule 1: High-value orders need approval
        high_value_threshold = 10000
        if float(order.total) > high_value_threshold:
            reasons.append(f"Order total (${float(order.total):.2f}) exceeds ${high_value_threshold:.2f}")

        # Rule 2: New customers with no order history
        if customer:
            history_result = await self.db.execute(
                select(Order).where(
                    Order.customer_id == customer.id,
                    Order.status.in_([OrderStatus.COMPLETED, OrderStatus.FULFILLING]),
                )
            )
            previous_orders = history_result.scalars().all()
            if not previous_orders:
                reasons.append(f"New customer ({customer.name}) has no order history")

        # Rule 3: Customer near credit limit
        if customer and customer.credit_limit > 0:
            usage_pct = float(order.total) / float(customer.credit_limit) * 100
            if usage_pct > 80:
                reasons.append(f"Order uses {usage_pct:.0f}% of credit limit (${float(customer.credit_limit):.2f})")

        if reasons:
            # Order needs human approval
            order.status = OrderStatus.AWAITING_APPROVAL
            await self._log(order_id, "approval_required", {
                "reasons": reasons,
                "requires_approval": True,
            })
            return {
                "success": True,
                "requires_approval": True,
                "reasons": reasons,
                "order_id": str(order_id),
            }
        else:
            # Auto-approve
            order.status = OrderStatus.APPROVED
            await self._log(order_id, "auto_approved", {
                "reason": "No approval rules triggered",
                "requires_approval": False,
            })
            return {
                "success": True,
                "requires_approval": False,
                "order_id": str(order_id),
            }

    async def _log(self, order_id: UUID, action: str, result: dict):
        log = WorkflowLog(
            order_id=order_id,
            agent_name=self.name,
            action=action,
            result=result,
        )
        self.db.add(log)