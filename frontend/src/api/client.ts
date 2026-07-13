const API_BASE = '/api';

export interface OrderItem {
  id: number;
  product_id: number;
  product_name: string;
  sku: string;
  quantity: number;
  unit_price: number;
  line_total: number;
}

export interface Order {
  id: number;
  customer_id: number;
  customer_name: string;
  status: string;
  total: number;
  notes?: string;
  items: OrderItem[];
  created_at: string;
  updated_at: string;
}

export interface WorkflowLog {
  id: number;
  agent_name: string;
  action: string;
  result?: string;
  status: string;
  timestamp: string;
}

export interface OrderStatus {
  order_id: number;
  status: string;
  workflow_logs: WorkflowLog[];
}

export interface DashboardMetrics {
  total_orders: number;
  pending_orders: number;
  approved_orders: number;
  fulfilled_orders: number;
  total_revenue: number;
  avg_order_value: number;
  pending_approvals: number;
}

export interface SubmitOrderPayload {
  customer_id: number;
  items: { product_id: number; quantity: number }[];
  notes?: string;
}

export interface ApprovalPayload {
  approver_id: number;
  status: 'approved' | 'rejected';
  reason?: string;
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...options?.headers },
    ...options,
  });
  if (!res.ok) {
    const err = await res.text();
    throw new Error(`API error ${res.status}: ${err}`);
  }
  return res.json();
}

export const api = {
  getMetrics: () => request<DashboardMetrics>('/orders/dashboard/metrics'),
  listOrders: (params?: { status?: string; customer_id?: number }) => {
    const qs = new URLSearchParams();
    if (params?.status) qs.set('status', params.status);
    if (params?.customer_id) qs.set('customer_id', String(params.customer_id));
    const q = qs.toString();
    return request<Order[]>(`/orders${q ? `?${q}` : ''}`);
  },
  getOrder: (id: number) => request<Order>(`/orders/${id}`),
  getOrderStatus: (id: number) => request<OrderStatus>(`/orders/${id}/status`),
  createOrder: (data: SubmitOrderPayload) =>
    request<Order>('/orders', { method: 'POST', body: JSON.stringify(data) }),
  approveOrder: (id: number, data: ApprovalPayload) =>
    request<Order>(`/orders/${id}/approve`, { method: 'PATCH', body: JSON.stringify(data) }),
};