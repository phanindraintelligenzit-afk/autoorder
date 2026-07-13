"""Order management REST endpoints."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from database import get_db
from models import Order, OrderItem, OrderStatus, Approval, ApprovalStatus, WorkflowLog
from schemas import (
    OrderCreate,
    OrderResponse,
    OrderListResponse,
    OrderStatusResponse,
    ApprovalAction,
    ApprovalResponse,
    WorkflowLogResponse,
    OrderItemResponse,
)
from agents.workflow import run_order_workflow

router = APIRouter()


@router.post("/orders", response_model=OrderResponse, status_code=201)
async def submit_order(payload: OrderCreate, db: AsyncSession = Depends(get_db)):
    """Submit a new order and trigger the AI workflow."""
    # Create order
    order = Order(customer_id=payload.customer_id, status=OrderStatus.PENDING)
    db.add(order)
    await db.flush()

    items = []
    for item_data in payload.items:
        line_total = item_data.unit_price * item_data.quantity
        item = OrderItem(
            order_id=order.id,
            product_id=item_data.product_id,
            quantity=item_data.quantity,
            unit_price=item_data.unit_price,
            line_total=line_total,
        )
        db.add(item)
        items.append(item)
        order.total += line_total

    await db.flush()
    await db.refresh(order)

    # Run AI workflow asynchronously
    await run_order_workflow(order.id, db)

    return await _order_to_response(order, db)


@router.get("/orders/{order_id}", response_model=OrderResponse)
async def get_order(order_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get order details."""
    order = await _get_order_or_404(order_id, db)
    return await _order_to_response(order, db)


@router.get("/orders", response_model=OrderListResponse)
async def list_orders(
    status: str | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """List orders with optional status filter and pagination."""
    query = select(Order).options(
        selectinload(Order.items).selectinload(OrderItem.product),
        selectinload(Order.customer),
    )

    if status:
        query = query.where(Order.status == OrderStatus(status))

    # Count
    count_query = select(func.count()).select_from(Order)
    if status:
        count_query = count_query.where(Order.status == OrderStatus(status))
    total = (await db.execute(count_query)).scalar() or 0

    # Paginate
    query = query.order_by(Order.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    orders = result.scalars().all()

    return OrderListResponse(
        orders=[await _order_to_response(o, db) for o in orders],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.patch("/orders/{order_id}/approve", response_model=OrderResponse)
async def approve_order(
    order_id: UUID,
    payload: ApprovalAction,
    db: AsyncSession = Depends(get_db),
):
    """Approve or reject an order."""
    order = await _get_order_or_404(order_id, db)

    if order.status not in (OrderStatus.AWAITING_APPROVAL,):
        raise HTTPException(400, f"Order is not awaiting approval (status: {order.status.value})")

    approval_status = ApprovalStatus(payload.status)
    order.status = OrderStatus.APPROVED if approval_status == ApprovalStatus.APPROVED else OrderStatus.REJECTED

    approval = Approval(
        order_id=order.id,
        approver_id=payload.approver_id,
        status=approval_status,
        reason=payload.reason,
    )
    db.add(approval)

    wf_log = WorkflowLog(
        order_id=order.id,
        agent_name="approval_agent",
        action="human_approval",
        result={"status": payload.status, "reason": payload.reason},
    )
    db.add(wf_log)

    await db.flush()
    await db.refresh(order)
    return await _order_to_response(order, db)


@router.get("/orders/{order_id}/status", response_model=OrderStatusResponse)
async def get_order_status(order_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get full workflow status and trace for an order."""
    order = await _get_order_or_404(order_id, db)

    wf_logs_result = await db.execute(
        select(WorkflowLog).where(WorkflowLog.order_id == order_id).order_by(WorkflowLog.timestamp)
    )
    wf_logs = wf_logs_result.scalars().all()

    approvals_result = await db.execute(
        select(Approval).where(Approval.order_id == order_id).order_by(Approval.created_at)
    )
    approvals = approvals_result.scalars().all()

    return OrderStatusResponse(
        order_id=order.id,
        status=order.status.value,
        total=order.total,
        created_at=order.created_at,
        updated_at=order.updated_at,
        workflow_logs=[WorkflowLogResponse.model_validate(l) for l in wf_logs],
        approvals=[ApprovalResponse.model_validate(a) for a in approvals],
    )


# ── Helpers ───────────────────────────────────


async def _get_order_or_404(order_id: UUID, db: AsyncSession) -> Order:
    result = await db.execute(
        select(Order)
        .options(
            selectinload(Order.items).selectinload(OrderItem.product),
            selectinload(Order.customer),
        )
        .where(Order.id == order_id)
    )
    order = result.scalar_one_or_none()
    if not order:
        raise HTTPException(404, f"Order {order_id} not found")
    return order


async def _order_to_response(order: Order, db: AsyncSession) -> OrderResponse:
    items = []
    for item in order.items:
        product = item.product
        items.append(
            OrderItemResponse(
                id=item.id,
                product_id=item.product_id,
                product_name=product.name if product else "",
                sku=product.sku if product else "",
                quantity=item.quantity,
                unit_price=item.unit_price,
                line_total=item.line_total,
            )
        )
    return OrderResponse(
        id=order.id,
        customer_id=order.customer_id,
        customer_name=order.customer.name if order.customer else "",
        status=order.status.value,
        total=order.total,
        created_at=order.created_at,
        updated_at=order.updated_at,
        items=items,
    )