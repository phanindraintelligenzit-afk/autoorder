"""Pydantic schemas for request/response validation."""

from datetime import datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


# ──────────────────────────────────────────────
# Order schemas
# ──────────────────────────────────────────────


class OrderItemCreate(BaseModel):
    product_id: UUID
    quantity: int = Field(ge=1)
    unit_price: Decimal = Field(max_digits=12, decimal_places=2)


class OrderCreate(BaseModel):
    customer_id: UUID
    items: list[OrderItemCreate]


class OrderItemResponse(BaseModel):
    id: UUID
    product_id: UUID
    product_name: str = ""
    sku: str = ""
    quantity: int
    unit_price: Decimal
    line_total: Decimal

    model_config = {"from_attributes": True}


class OrderResponse(BaseModel):
    id: UUID
    customer_id: UUID
    customer_name: str = ""
    status: str
    total: Decimal
    created_at: datetime
    updated_at: datetime
    items: list[OrderItemResponse] = []

    model_config = {"from_attributes": True}


class OrderListResponse(BaseModel):
    orders: list[OrderResponse]
    total: int
    page: int
    page_size: int


# ──────────────────────────────────────────────
# Approval schemas
# ──────────────────────────────────────────────


class ApprovalAction(BaseModel):
    approver_id: UUID
    status: str = Field(pattern="^(approved|rejected)$")
    reason: str = ""


class ApprovalResponse(BaseModel):
    id: UUID
    order_id: UUID
    approver_id: Optional[UUID] = None
    approver_name: str = ""
    status: str
    reason: str
    created_at: datetime

    model_config = {"from_attributes": True}


# ──────────────────────────────────────────────
# Workflow schemas
# ──────────────────────────────────────────────


class WorkflowLogResponse(BaseModel):
    id: UUID
    agent_name: str
    action: str
    result: dict
    timestamp: datetime

    model_config = {"from_attributes": True}


class OrderStatusResponse(BaseModel):
    order_id: UUID
    status: str
    total: Decimal
    created_at: datetime
    updated_at: datetime
    workflow_logs: list[WorkflowLogResponse] = []
    approvals: list[ApprovalResponse] = []

    model_config = {"from_attributes": True}


# ──────────────────────────────────────────────
# Dashboard metrics
# ──────────────────────────────────────────────


class DashboardMetrics(BaseModel):
    total_orders: int = 0
    pending_orders: int = 0
    completed_orders: int = 0
    awaiting_approval: int = 0
    total_revenue: Decimal = Decimal("0.00")
    avg_order_value: Decimal = Decimal("0.00")
    orders_by_status: dict[str, int] = {}