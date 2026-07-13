import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { api, Order, ApprovalPayload } from '../api/client';

const Approvals: React.FC = () => {
  const [orders, setOrders] = useState<Order[]>([]);
  const [loading, setLoading] = useState(true);
  const [processing, setProcessing] = useState<number | null>(null);

  const loadApprovals = () => {
    setLoading(true);
    api.listOrders({ status: 'approval_required' })
      .then(setOrders)
      .catch(console.error)
      .finally(() => setLoading(false));
  };

  useEffect(() => { loadApprovals(); }, []);

  const handleAction = async (orderId: number, status: 'approved' | 'rejected') => {
    setProcessing(orderId);
    try {
      const payload: ApprovalPayload = { approver_id: 1, status };
      await api.approveOrder(orderId, payload);
      loadApprovals();
    } catch (err) {
      console.error(err);
    } finally {
      setProcessing(null);
    }
  };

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
        <h1>Approvals</h1>
        <button className="secondary" onClick={loadApprovals}>Refresh</button>
      </div>

      {loading ? (
        <div className="loading">Loading approvals...</div>
      ) : orders.length === 0 ? (
        <div className="card">
          <p style={{ color: '#888', textAlign: 'center', padding: 20 }}>
            No pending approvals. All orders are flowing through the automated pipeline.
          </p>
        </div>
      ) : (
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
            {orders.map((o) => (
              <tr key={o.id}>
                <td><Link to={`/orders/${o.id}`}>#{o.id}</Link></td>
                <td>{o.customer_name}</td>
                <td>${o.total.toFixed(2)}</td>
                <td><span className={`status-badge ${statusClass(o.status)}`}>{o.status.replace('_', ' ')}</span></td>
                <td>{new Date(o.created_at).toLocaleDateString()}</td>
                <td>
                  <div style={{ display: 'flex', gap: 8 }}>
                    <button
                      onClick={() => handleAction(o.id, 'approved')}
                      disabled={processing === o.id}
                      style={{ background: '#4caf50' }}
                    >
                      Approve
                    </button>
                    <button
                      onClick={() => handleAction(o.id, 'rejected')}
                      disabled={processing === o.id}
                      style={{ background: '#f44336' }}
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
  );
};

export default Approvals;