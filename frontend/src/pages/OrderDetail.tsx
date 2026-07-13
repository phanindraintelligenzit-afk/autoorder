import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { api, Order, OrderStatus, WorkflowLog } from '../api/client';

const OrderDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const [order, setOrder] = useState<Order | null>(null);
  const [statusData, setStatusData] = useState<OrderStatus | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!id) return;
    const orderId = parseInt(id);
    Promise.all([
      api.getOrder(orderId),
      api.getOrderStatus(orderId),
    ])
      .then(([o, s]) => { setOrder(o); setStatusData(s); })
      .catch(console.error)
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) return <div className="loading">Loading order...</div>;
  if (!order) return <div className="loading">Order not found.</div>;

  const statusClass = (s: string) => {
    const map: Record<string, string> = {
      approved: 'status-approved', pending: 'status-pending', fulfilled: 'status-fulfilled',
      rejected: 'status-rejected', approval_required: 'status-pending', processing: 'status-processing',
    };
    return map[s] || 'status-pending';
  };

  return (
    <div>
      <div className="page-header">
        <h1>Order #{order.id}</h1>
        <Link to="/orders"><button className="secondary">Back to Orders</button></Link>
      </div>

      <div className="card">
        <h3>Order Details</h3>
        <table>
          <tbody>
            <tr><td><strong>Customer</strong></td><td>{order.customer_name}</td></tr>
            <tr><td><strong>Status</strong></td><td><span className={`status-badge ${statusClass(order.status)}`}>{order.status.replace('_', ' ')}</span></td></tr>
            <tr><td><strong>Total</strong></td><td>${order.total.toFixed(2)}</td></tr>
            <tr><td><strong>Created</strong></td><td>{new Date(order.created_at).toLocaleString()}</td></tr>
            <tr><td><strong>Updated</strong></td><td>{new Date(order.updated_at).toLocaleString()}</td></tr>
            {order.notes && <tr><td><strong>Notes</strong></td><td>{order.notes}</td></tr>}
          </tbody>
        </table>
      </div>

      <div className="card">
        <h3>Order Items</h3>
        <table>
          <thead>
            <tr><th>SKU</th><th>Product</th><th>Qty</th><th>Unit Price</th><th>Line Total</th></tr>
          </thead>
          <tbody>
            {order.items.map((item) => (
              <tr key={item.id}>
                <td>{item.sku}</td>
                <td>{item.product_name}</td>
                <td>{item.quantity}</td>
                <td>${item.unit_price.toFixed(2)}</td>
                <td>${item.line_total.toFixed(2)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="card">
        <h3>Workflow Timeline</h3>
        {statusData?.workflow_logs && statusData.workflow_logs.length > 0 ? (
          <div className="workflow-timeline" style={{ marginTop: 16 }}>
            {statusData.workflow_logs.map((log) => (
              <div className="workflow-step" key={log.id}>
                <div className="step-agent">{log.agent_name}</div>
                <div className="step-action">Action: {log.action}</div>
                <div className="step-action" style={{ color: log.status === 'success' ? '#4caf50' : '#f44336' }}>
                  Status: {log.status}
                </div>
                {log.result && <div className="step-action">Result: {log.result}</div>}
              </div>
            ))}
          </div>
        ) : (
          <p style={{ marginTop: 12, color: '#888' }}>No workflow logs available.</p>
        )}
      </div>
    </div>
  );
};

export default OrderDetail;