import React, { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import StatusBadge from '../components/StatusBadge'
import WorkflowTimeline from '../components/WorkflowTimeline'
import { getOrder, getOrderStatus, type Order, type OrderStatus } from '../services/api'

export default function OrderDetail() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const [order, setOrder] = useState<Order | null>(null)
  const [status, setStatus] = useState<OrderStatus | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    if (!id) return
    Promise.all([getOrder(id), getOrderStatus(id)])
      .then(([o, s]) => {
        setOrder(o)
        setStatus(s)
      })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false))
  }, [id])

  if (loading) return <div className="loading">Loading order details...</div>
  if (error) return <div className="error">Error: {error}</div>
  if (!order || !status) return <div className="error">Order not found</div>

  return (
    <div className="order-detail">
      <div className="page-header">
        <div>
          <button className="btn-secondary" onClick={() => navigate('/orders')} style={{ marginRight: 16 }}>
            ← Back
          </button>
          <h2 style={{ display: 'inline' }}>Order {order.id.slice(0, 8)}</h2>
        </div>
        <StatusBadge status={order.status} />
      </div>

      <div className="order-detail-grid">
        <div className="card">
          <h3>Customer</h3>
          <div style={{ fontSize: 16, fontWeight: 600 }}>{order.customer_name}</div>
          <div style={{ color: '#6b7280', fontSize: 13 }}>ID: {order.customer_id.slice(0, 8)}</div>
        </div>

        <div className="card">
          <h3>Total</h3>
          <div className="value" style={{ color: '#1a1a2e', fontSize: 24 }}>
            ${parseFloat(order.total).toFixed(2)}
          </div>
        </div>

        <div className="card">
          <h3>Created</h3>
          <div style={{ fontSize: 14 }}>{new Date(order.created_at).toLocaleString()}</div>
        </div>

        <div className="card">
          <h3>Last Updated</h3>
          <div style={{ fontSize: 14 }}>{new Date(order.updated_at).toLocaleString()}</div>
        </div>

        <div className="card full-width">
          <h3>Items</h3>
          <table className="items-table">
            <thead>
              <tr>
                <th>SKU</th>
                <th>Product</th>
                <th>Qty</th>
                <th>Unit Price</th>
                <th>Line Total</th>
              </tr>
            </thead>
            <tbody>
              {order.items.map((item) => (
                <tr key={item.id}>
                  <td>{item.sku}</td>
                  <td>{item.product_name}</td>
                  <td>{item.quantity}</td>
                  <td>${parseFloat(item.unit_price).toFixed(2)}</td>
                  <td>${parseFloat(item.line_total).toFixed(2)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="card full-width">
          <h3>Workflow Trace</h3>
          <WorkflowTimeline logs={status.workflow_logs} />
        </div>

        {status.approvals && status.approvals.length > 0 && (
          <div className="card full-width">
            <h3>Approvals</h3>
            <table>
              <thead>
                <tr>
                  <th>Status</th>
                  <th>Approver</th>
                  <th>Reason</th>
                  <th>Date</th>
                </tr>
              </thead>
              <tbody>
                {status.approvals.map((a) => (
                  <tr key={a.id}>
                    <td><StatusBadge status={a.status} /></td>
                    <td>{a.approver_name || '—'}</td>
                    <td>{a.reason || '—'}</td>
                    <td>{new Date(a.created_at).toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  )
}