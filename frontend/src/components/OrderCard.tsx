import React from 'react'
import { useNavigate } from 'react-router-dom'
import StatusBadge from './StatusBadge'

interface Props {
  id: string
  customerName: string
  status: string
  total: string
  itemCount: number
  createdAt: string
}

export default function OrderCard({ id, customerName, status, total, itemCount, createdAt }: Props) {
  const navigate = useNavigate()
  const date = new Date(createdAt).toLocaleDateString()

  return (
    <div
      className="card"
      style={{ cursor: 'pointer', marginBottom: 12 }}
      onClick={() => navigate(`/orders/${id}`)}
    >
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <strong style={{ fontSize: 16 }}>Order {id.slice(0, 8)}</strong>
          <span style={{ marginLeft: 12, color: '#6b7280' }}>{customerName}</span>
        </div>
        <StatusBadge status={status} />
      </div>
      <div style={{ marginTop: 8, display: 'flex', gap: 24, color: '#6b7280', fontSize: 13 }}>
        <span>${parseFloat(total).toFixed(2)}</span>
        <span>{itemCount} item{itemCount !== 1 ? 's' : ''}</span>
        <span>{date}</span>
      </div>
    </div>
  )
}