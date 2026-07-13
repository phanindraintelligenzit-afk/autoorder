import React, { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import OrderCard from '../components/OrderCard'
import StatusBadge from '../components/StatusBadge'
import { listOrders, type Order } from '../services/api'

const STATUSES = [
  '',
  'pending',
  'validating',
  'inventory_check',
  'pricing',
  'awaiting_approval',
  'approved',
  'rejected',
  'fulfilling',
  'completed',
  'cancelled',
  'failed',
]

export default function Orders() {
  const [orders, setOrders] = useState<Order[]>([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [statusFilter, setStatusFilter] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const pageSize = 20

  const navigate = useNavigate()

  const fetchOrders = () => {
    setLoading(true)
    listOrders({ status: statusFilter || undefined, page, page_size: pageSize })
      .then((data) => {
        setOrders(data.orders)
        setTotal(data.total)
      })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    fetchOrders()
  }, [page, statusFilter])

  const totalPages = Math.ceil(total / pageSize)

  return (
    <div>
      <div className="page-header">
        <h2>Orders</h2>
        <span style={{ color: '#6b7280' }}>{total} total</span>
      </div>

      <div className="filters">
        <select value={statusFilter} onChange={(e) => { setStatusFilter(e.target.value); setPage(1) }}>
          <option value="">All Statuses</option>
          {STATUSES.filter(Boolean).map((s) => (
            <option key={s} value={s}>{s.replace(/_/g, ' ')}</option>
          ))}
        </select>
      </div>

      {loading && <div className="loading">Loading orders...</div>}
      {error && <div className="error">Error: {error}</div>}

      {!loading && !error && orders.length === 0 && (
        <div className="empty">No orders found.</div>
      )}

      {!loading && orders.length > 0 && (
        <>
          {orders.map((order) => (
            <OrderCard
              key={order.id}
              id={order.id}
              customerName={order.customer_name}
              status={order.status}
              total={order.total}
              itemCount={order.items?.length || 0}
              createdAt={order.created_at}
            />
          ))}

          {totalPages > 1 && (
            <div style={{ display: 'flex', gap: 8, justifyContent: 'center', marginTop: 24 }}>
              <button
                className="btn-secondary"
                disabled={page <= 1}
                onClick={() => setPage((p) => Math.max(1, p - 1))}
              >
                Previous
              </button>
              <span style={{ padding: '8px 12px', color: '#6b7280' }}>
                Page {page} of {totalPages}
              </span>
              <button
                className="btn-secondary"
                disabled={page >= totalPages}
                onClick={() => setPage((p) => p + 1)}
              >
                Next
              </button>
            </div>
          )}
        </>
      )}
    </div>
  )
}