import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 15000,
})

export interface DashboardMetrics {
  total_orders: number
  pending_orders: number
  completed_orders: number
  awaiting_approval: number
  total_revenue: string
  avg_order_value: string
  orders_by_status: Record<string, number>
}

export interface OrderItem {
  id: string
  product_id: string
  product_name: string
  sku: string
  quantity: number
  unit_price: string
  line_total: string
}

export interface Order {
  id: string
  customer_id: string
  customer_name: string
  status: string
  total: string
  created_at: string
  updated_at: string
  items: OrderItem[]
}

export interface OrderList {
  orders: Order[]
  total: number
  page: number
  page_size: number
}

export interface WorkflowLog {
  id: string
  agent_name: string
  action: string
  result: Record<string, unknown>
  timestamp: string
}

export interface Approval {
  id: string
  order_id: string
  approver_id: string | null
  approver_name: string
  status: string
  reason: string
  created_at: string
}

export interface OrderStatus {
  order_id: string
  status: string
  total: string
  created_at: string
  updated_at: string
  workflow_logs: WorkflowLog[]
  approvals: Approval[]
}

// ── API Calls ──

export async function getDashboardMetrics(): Promise<DashboardMetrics> {
  const { data } = await api.get('/dashboard/metrics')
  return data
}

export async function listOrders(params?: {
  status?: string
  page?: number
  page_size?: number
}): Promise<OrderList> {
  const { data } = await api.get('/orders', { params })
  return data
}

export async function getOrder(id: string): Promise<Order> {
  const { data } = await api.get(`/orders/${id}`)
  return data
}

export async function getOrderStatus(id: string): Promise<OrderStatus> {
  const { data } = await api.get(`/orders/${id}/status`)
  return data
}

export async function approveOrder(
  id: string,
  approverId: string,
  status: 'approved' | 'rejected',
  reason: string
): Promise<Order> {
  const { data } = await api.patch(`/orders/${id}/approve`, {
    approver_id: approverId,
    status,
    reason,
  })
  return data
}

export default api