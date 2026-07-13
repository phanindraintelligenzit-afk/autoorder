import React, { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import StatusBadge from '../components/StatusBadge'
import { listOrders, approveOrder, type Order } from '../services/api'

export default function ApprovalQueue() {
  const [orders, setOrders] = useState<Order[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [actionLoading, setActionLoading] = useState<string | null>(null)
  const navigate = useNavigate()

  const fetchPending = () => {
    setLoading(true)
    listOrders({ status: 'awaiting_approval', page_size: 50 })
      .then((data) => setOrders(data.orders))
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    fetchPending()
  }, [])

  const handleAction = async (orderId: string, status: 'approved' | 'rejected') => {
    setActionLoading(orderId)
    try {
      await approveOrder(orderId, '00000000-0000-0000-0000-000000000000', status, status === 'approved' ? 'Approved by operator' : 'Rejected by operator')
      setOrders((prev) => prev.filter((o) => o.id !== orderId))
    } catch (e: unknown) {
      const msg = e instanceof Error ? e.message : 'Action failed'
      alert(msg)
    } finally {
      setActionLoading(null)
    }
  }

  return (
    <div>
      <div className="page-header">
        <h2>Approval Queue</h2>
        <span style={{ color: '#6b7280' }}>{orders.length} pending</span>
      </div>

      {loading && <div className="loading">Loading approval queue...</div>}
      {error && <div className="error">Error: {error}</div>}

      {!loading && !error && orders.length === 0 && (
        <div className="empty">No orders awaiting approval.</div>
      )}

      {!loading && orders.length > 0 && (
        <table>
          <thead>
            <tr>
              <th>Order ID</th>
              <th>Customer</th>
              <th>Total</th>
              <th>Status</th>
              <th>Date</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {orders.map((order) => (
              <tr key={order.id}>
                <td>
                  <a href="#" onClick={(e) => { e.preventDefault(); navigate(`/orders/${order.id}`) }}>
                    {order.id.slice(0, 8)}
                  </a>
                </td>
                <td>{order.customer_name}</td>
                <td>${parseFloat(order.total).toFixed(2)}</td>
                <td><StatusBadge status={order.status} /></td>
                <td>{new Date(order.created_at).toLocaleDateString()}</td>
                <td>
                  <div className="approval-actions">
                    <button
                      className="btn-approve"
                      disabled={actionLoading === order.id}
                      onClick={() => handleAction(order.id, 'approved')}
                    >
                      {actionLoading === order.id ? '...' : 'Approve'}
                    </button>
                    <button
                      className="btn-reject"
                      disabled={actionLoading === order.id}
                      onClick={() => handleAction(order.id, 'rejected')}
                    >
                      Reject
                    </button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  )
}