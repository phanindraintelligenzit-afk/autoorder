"""Pydantic schemas for API request/response validation."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


# ── Order Schemas ──

class OrderItemCreate(BaseModel):
    product_id: int
    quantity: int = Field(ge=1)


class OrderCreate(BaseModel):
    customer_id: int
    items: list[OrderItemCreate] = Field(min_length=1)
    notes: Optional[str] = None


class OrderItemResponse(BaseModel):
    id: int
    product_id: int
    product_name: str = ""
    sku: str = ""
    quantity: int
    unit_price: float
    line_total: float

    model_config = {"from_attributes": True}


class OrderResponse(BaseModel):
    id: int
    customer_id: int
    customer_name: str = ""
    status: str
    total: float
    notes: Optional[str] = None
    items: list[OrderItemResponse] = []
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class OrderStatusResponse(BaseModel):
    order_id: int
    status: str
    workflow_logs: list["WorkflowLogResponse"] = []


class WorkflowLogResponse(BaseModel):
    id: int
    agent_name: str
    action: str
    result: Optional[str] = None
    status: str
    timestamp: datetime

    model_config = {"from_attributes": True}


class OrderApproveRequest(BaseModel):
    approver_id: int
    status: str = Field(pattern="^(approved|rejected)$")
    reason: Optional[str] = None


# ── Product Schemas ──

class ProductCreate(BaseModel):
    sku: str
    name: str
    description: Optional[str] = None
    price: float = Field(gt=0)
    category: Optional[str] = None


class ProductResponse(BaseModel):
    id: int
    sku: str
    name: str
    description: Optional[str] = None
    price: float
    category: Optional[str] = None

    model_config = {"from_attributes": True}


# ── Customer Schemas ──

class CustomerCreate(BaseModel):
    name: str
    email: Optional[str] = None
    credit_limit: float = 0.0
    payment_terms: str = "net30"


class CustomerResponse(BaseModel):
    id: int
    name: str
    email: Optional[str] = None
    credit_limit: float
    payment_terms: str

    model_config = {"from_attributes": True}


# ── Inventory Schemas ──

class InventoryResponse(BaseModel):
    id: int
    product_id: int
    product_name: str = ""
    warehouse: str
    quantity: int
    reserved: int
    available: int

    model_config = {"from_attributes": True}


# ── Dashboard Schemas ──

class DashboardMetrics(BaseModel):
    total_orders: int = 0
    pending_orders: int = 0
    approved_orders: int = 0
    fulfilled_orders: int = 0
    total_revenue: float = 0.0
    avg_order_value: float = 0.0
    pending_approvals: int = 0