import React, { useEffect, useState } from 'react'
import MetricsPanel from '../components/MetricsPanel'
import { getDashboardMetrics, type DashboardMetrics } from '../services/api'

export default function Dashboard() {
  const [metrics, setMetrics] = useState<DashboardMetrics | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    getDashboardMetrics()
      .then(setMetrics)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false))
  }, [])

  if (error) return <div className="error">Error: {error}</div>

  return (
    <div>
      <div className="page-header">
        <h2>Dashboard</h2>
      </div>
      <MetricsPanel metrics={metrics} loading={loading} />

      {metrics && metrics.orders_by_status && Object.keys(metrics.orders_by_status).length > 0 && (
        <div className="card">
          <h3>Orders by Status</h3>
          <table>
            <thead>
              <tr>
                <th>Status</th>
                <th>Count</th>
              </tr>
            </thead>
            <tbody>
              {Object.entries(metrics.orders_by_status).map(([status, count]) => (
                <tr key={status}>
                  <td style={{ textTransform: 'capitalize' }}>{status.replace(/_/g, ' ')}</td>
                  <td>{count}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}