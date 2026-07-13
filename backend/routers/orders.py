"""Order management API router."""
from datetime import datetime, timezone
import random
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query

from backend.schemas import (
    OrderCreate, OrderResponse, OrderStatusResponse, OrderItemResponse,
    OrderApproveRequest, WorkflowLogResponse, DashboardMetrics
)
from backend.agents.workflow import run_order_pipeline

router = APIRouter(prefix="/api/orders", tags=["orders"])

# In-memory store for demo (replace with DB in production)
_orders = {}
_workflow_logs = {}
_next_id = 1


@router.post("", response_model=OrderResponse, status_code=201)
async def create_order(order_data: OrderCreate):
    """Submit a new order for AI-powered processing."""
    global _next_id
    order_id = _next_id
    _next_id += 1

    # Create mock data for the pipeline
    mock_prices = {item.product_id: random.uniform(10.0, 500.0) for item in order_data.items}
    mock_inventory = {
        item.product_id: {"available": random.randint(5, 100)} for item in order_data.items
    }

    pipeline_input = order_data.model_dump()
    pipeline_input["id"] = order_id
    pipeline_input["_prices"] = mock_prices
    pipeline_input["_inventory"] = mock_inventory
    pipeline_input["_credit_limit"] = random.choice([10000, 50000, 100000])
    pipeline_input["_pricing_rules"] = [
        {
            "name": "Early Payment Discount",
            "rule_type": "percentage_discount",
            "action_json": {"percentage": 2},
        }
    ]

    result = await run_order_pipeline(pipeline_input)

    # Build response
    pricing = result.get("pricing_result", {})
    items_response = []
    for i, item in enumerate(order_data.items):
        prices = mock_prices
        items_response.append(OrderItemResponse(
            id=i + 1,
            product_id=item.product_id,
            product_name=f"Product_{item.product_id}",
            sku=f"SKU-{item.product_id:04d}",
            quantity=item.quantity,
            unit_price=prices.get(item.product_id, 0),
            line_total=prices.get(item.product_id, 0) * item.quantity,
        ))

    status_map = {
        "ready_for_fulfillment": "approved",
        "awaiting_approval": "approval_required",
        "failed": "rejected",
    }
    orch = result.get("orchestration_result", {})
    status = status_map.get(orch.get("status", ""), "processing")

    order_resp = OrderResponse(
        id=order_id,
        customer_id=order_data.customer_id,
        customer_name=f"Customer_{order_data.customer_id}",
        status=status,
        total=pricing.get("total", 0),
        notes=order_data.notes,
        items=items_response,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    )

    _orders[order_id] = order_resp
    _workflow_logs[order_id] = _extract_logs(result)

    return order_resp


@router.get("", response_model=list[OrderResponse])
async def list_orders(
    status: Optional[str] = Query(None),
    customer_id: Optional[int] = Query(None),
    limit: int = Query(50, le=100),
    offset: int = Query(0, ge=0),
):
    """List all orders with optional filters."""
    orders = list(_orders.values())
    if status:
        orders = [o for o in orders if o.status == status]
    if customer_id:
        orders = [o for o in orders if o.customer_id == customer_id]
    return orders[offset:offset + limit]


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(order_id: int):
    """Get detailed information about a specific order."""
    order = _orders.get(order_id)
    if not order:
        raise HTTPException(status_code=404, detail=f"Order {order_id} not found")
    return order


@router.get("/{order_id}/status", response_model=OrderStatusResponse)
async def get_order_status(order_id: int):
    """Get the full workflow trace for an order."""
    order = _orders.get(order_id)
    if not order:
        raise HTTPException(status_code=404, detail=f"Order {order_id} not found")

    logs = _workflow_logs.get(order_id, [])
    return OrderStatusResponse(
        order_id=order_id,
        status=order.status,
        workflow_logs=logs,
    )


@router.patch("/{order_id}/approve", response_model=OrderResponse)
async def approve_order(order_id: int, approval: OrderApproveRequest):
    """Approve or reject an order that requires human approval."""
    order = _orders.get(order_id)
    if not order:
        raise HTTPException(status_code=404, detail=f"Order {order_id} not found")

    if approval.status == "approved":
        order.status = "approved"
        # Run fulfillment
        result = await run_order_pipeline({
            "id": order_id,
            "_prices": {},
            "_inventory": {},
            "_already_approved": True,
        })
        order.status = "fulfilled"
    else:
        order.status = "rejected"

    order.updated_at = datetime.now(timezone.utc)
    return order


@router.get("/dashboard/metrics", response_model=DashboardMetrics)
async def get_dashboard_metrics():
    """Get aggregate order metrics for the dashboard."""
    all_orders = list(_orders.values())
    metrics = DashboardMetrics(
        total_orders=len(all_orders),
        pending_orders=sum(1 for o in all_orders if o.status in ("pending", "processing")),
        approved_orders=sum(1 for o in all_orders if o.status == "approved"),
        fulfilled_orders=sum(1 for o in all_orders if o.status == "fulfilled"),
        total_revenue=sum(o.total for o in all_orders),
        avg_order_value=sum(o.total for o in all_orders) / max(len(all_orders), 1),
        pending_approvals=sum(1 for o in all_orders if o.status == "approval_required"),
    )
    return metrics


def _extract_logs(result: dict) -> list[WorkflowLogResponse]:
    """Extract workflow log entries from pipeline result."""
    log_entries = []
    agent_results = {
        "OrderIntakeAgent": "intake_result",
        "ValidationAgent": "validation_result",
        "InventoryAgent": "inventory_result",
        "PricingAgent": "pricing_result",
        "OrchestrationAgent": "orchestration_result",
        "ApprovalAgent": "approval_result",
        "FulfillmentAgent": "fulfillment_result",
    }

    for agent_name, key in agent_results.items():
        data = result.get(key, {})
        if data:
            log_entries.append(WorkflowLogResponse(
                id=len(log_entries) + 1,
                agent_name=agent_name,
                action=f"processing",
                result=data.get("status", data.get("valid", str(data)[:100])),
                status="success",
                timestamp=data.get("timestamp", datetime.now(timezone.utc)),
            ))

    return log_entries