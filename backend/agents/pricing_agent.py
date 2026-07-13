"""PricingAgent — applies pricing rules to orders."""

import logging
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models import Order, OrderItem, PricingRule, OrderStatus, WorkflowLog

logger = logging.getLogger(__name__)


class PricingAgent:
    """Applies configured pricing rules (discounts, surcharges, promotions)."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.name = "pricing_agent"

    async def process(self, order_id: UUID) -> dict:
        """Apply pricing rules and recalculate order total."""
        logger.info("PricingAgent processing order %s", order_id)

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

        # Fetch active pricing rules
        rules_result = await self.db.execute(select(PricingRule))
        rules = rules_result.scalars().all()

        applied_rules = []
        total_discount = 0

        for rule in rules:
            match = await self._evaluate_rule(rule, order, items)
            if match:
                discount = await self._apply_rule(rule, order, items)
                total_discount += discount
                applied_rules.append({
                    "rule_id": str(rule.id),
                    "rule_name": rule.name,
                    "rule_type": rule.rule_type,
                    "discount_applied": float(discount),
                })

        # Recalculate order total
        base_total = sum(item.line_total for item in items)
        order.total = base_total - total_discount

        order.status = OrderStatus.AWAITING_APPROVAL
        await self._log(order_id, "pricing_applied", {
            "base_total": float(base_total),
            "total_discount": float(total_discount),
            "final_total": float(order.total),
            "rules_applied": applied_rules,
            "success": True,
        })

        return {
            "success": True,
            "order_id": str(order_id),
            "base_total": float(base_total),
            "total_discount": float(total_discount),
            "final_total": float(order.total),
            "rules_applied": applied_rules,
        }

    async def _evaluate_rule(self, rule: PricingRule, order: Order, items: list) -> bool:
        """Evaluate whether a pricing rule's conditions match the order."""
        conditions = rule.conditions_json or {}
        if not conditions:
            return False

        # Example: min_total condition
        min_total = conditions.get("min_total")
        if min_total and float(order.total) < min_total:
            return False

        # Example: category condition
        category = conditions.get("category")
        if category:
            # Check if any item belongs to the required category
            from models import Product
            for item in items:
                prod_result = await self.db.execute(
                    select(Product).where(Product.id == item.product_id)
                )
                product = prod_result.scalar_one_or_none()
                if product and product.category == category:
                    return True
            return False

        return True

    async def _apply_rule(self, rule: PricingRule, order: Order, items: list) -> float:
        """Apply a rule's action and return the discount amount."""
        action = rule.action_json or {}
        discount = 0

        action_type = action.get("type")
        if action_type == "percentage":
            pct = float(action.get("value", 0))
            discount = float(order.total) * pct / 100
        elif action_type == "fixed":
            discount = float(action.get("value", 0))
        elif action_type == "free_shipping":
            discount = float(action.get("shipping_cost", 0))

        return discount

    async def _log(self, order_id: UUID, action: str, result: dict):
        log = WorkflowLog(
            order_id=order_id,
            agent_name=self.name,
            action=action,
            result=result,
        )
        self.db.add(log)