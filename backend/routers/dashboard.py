"""Dashboard metrics endpoint."""

from decimal import Decimal

from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models import Order, OrderStatus
from schemas import DashboardMetrics

router = APIRouter()


@router.get("/dashboard/metrics", response_model=DashboardMetrics)
async def get_dashboard_metrics(db: AsyncSession = Depends(get_db)):
    """Return aggregate order metrics for the dashboard."""
    # Total orders
    total_result = await db.execute(select(func.count(Order.id)))
    total_orders = total_result.scalar() or 0

    # Counts by status
    status_result = await db.execute(
        select(Order.status, func.count(Order.id)).group_by(Order.status)
    )
    orders_by_status = {}
    for row in status_result.all():
        orders_by_status[row[0].value] = row[1]

    pending = orders_by_status.get(OrderStatus.PENDING.value, 0)
    completed = orders_by_status.get(OrderStatus.COMPLETED.value, 0)
    awaiting = orders_by_status.get(OrderStatus.AWAITING_APPROVAL.value, 0)

    # Revenue
    revenue_result = await db.execute(select(func.coalesce(func.sum(Order.total), 0)))
    total_revenue = Decimal(str(revenue_result.scalar()))

    avg_order_value = (total_revenue / total_orders) if total_orders > 0 else Decimal("0.00")

    return DashboardMetrics(
        total_orders=total_orders,
        pending_orders=pending,
        completed_orders=completed,
        awaiting_approval=awaiting,
        total_revenue=total_revenue,
        avg_order_value=avg_order_value,
        orders_by_status=orders_by_status,
    )