import React from 'react'
import type { DashboardMetrics } from '../services/api'

interface Props {
  metrics: DashboardMetrics | null
  loading: boolean
}

export default function MetricsPanel({ metrics, loading }: Props) {
  if (loading) return <div className="loading">Loading metrics...</div>
  if (!metrics) return null

  const cards = [
    { label: 'Total Orders', value: metrics.total_orders, color: '#4361ee' },
    { label: 'Pending', value: metrics.pending_orders, color: '#f59e0b' },
    { label: 'Completed', value: metrics.completed_orders, color: '#10b981' },
    { label: 'Awaiting Approval', value: metrics.awaiting_approval, color: '#ec4899' },
    { label: 'Total Revenue', value: `$${parseFloat(metrics.total_revenue).toLocaleString()}`, color: '#1a1a2e' },
    { label: 'Avg Order Value', value: `$${parseFloat(metrics.avg_order_value).toFixed(2)}`, color: '#6b7280' },
  ]

  return (
    <div className="metrics-grid">
      {cards.map((card) => (
        <div key={card.label} className="card">
          <h3>{card.label}</h3>
          <div className="value" style={{ color: card.color }}>{card.value}</div>
        </div>
      ))}
    </div>
  )
}