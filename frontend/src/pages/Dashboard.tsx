import React, { useEffect, useState } from 'react';
import { api, DashboardMetrics } from '../api/client';

const Dashboard: React.FC = () => {
  const [metrics, setMetrics] = useState<DashboardMetrics | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.getMetrics().then(setMetrics).catch(console.error).finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="loading">Loading dashboard...</div>;
  if (!metrics) return <div className="loading">Failed to load metrics.</div>;

  const cards = [
    { label: 'Total Orders', value: metrics.total_orders },
    { label: 'Pending', value: metrics.pending_orders },
    { label: 'Approved', value: metrics.approved_orders },
    { label: 'Fulfilled', value: metrics.fulfilled_orders },
    { label: 'Pending Approvals', value: metrics.pending_approvals },
    { label: 'Revenue', value: `$${metrics.total_revenue.toFixed(2)}` },
  ];

  return (
    <div>
      <div className="page-header">
        <h1>Dashboard</h1>
      </div>
      <div className="metrics-grid">
        {cards.map((c) => (
          <div className="metric-card" key={c.label}>
            <div className="label">{c.label}</div>
            <div className="value">{c.value}</div>
          </div>
        ))}
      </div>
      <div className="card">
        <h3>System Overview</h3>
        <p style={{ marginTop: 8, color: '#888' }}>
          AutoOrder processes orders through a pipeline of 7 AI agents powered by LangGraph.
          Orders flow through intake, validation, inventory check, pricing, orchestration,
          approval (if needed), and fulfillment stages.
        </p>
        <div style={{ marginTop: 16, display: 'flex', gap: 8, flexWrap: 'wrap' }}>
          {['OrderIntakeAgent', 'ValidationAgent', 'InventoryAgent', 'PricingAgent',
            'OrchestrationAgent', 'ApprovalAgent', 'FulfillmentAgent'
          ].map((agent) => (
            <span key={agent} className="status-badge status-processing">{agent}</span>
          ))}
        </div>
      </div>
    </div>
  );
};

export default Dashboard;