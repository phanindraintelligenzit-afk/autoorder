import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { api, Order, SubmitOrderPayload } from '../api/client';

const Orders: React.FC = () => {
  const [orders, setOrders] = useState<Order[]>([]);
  const [loading, setLoading] = useState(true);
  const [statusFilter, setStatusFilter] = useState('');
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState<SubmitOrderPayload>({
    customer_id: 1,
    items: [{ product_id: 1, quantity: 1 }],
  });

  const loadOrders = () => {
    setLoading(true);
    api.listOrders(statusFilter ? { status: statusFilter } : undefined)
      .then(setOrders)
      .catch(console.error)
      .finally(() => setLoading(false));
  };

  useEffect(() => { loadOrders(); }, [statusFilter]);

  const handleSubmit = async () => {
    try {
      await api.createOrder(form);
      setShowForm(false);
      loadOrders();
    } catch (err) {
      console.error(err);
    }
  };

  const statusClass = (s: string) => {
    const map: Record<string, string> = {
      approved: 'status-approved',
      pending: 'status-pending',
      fulfilled: 'status-fulfilled',
      rejected: 'status-rejected',
      approval_required: 'status-pending',
      processing: 'status-processing',
    };
    return map[s] || 'status-pending';
  };

  return (
    <div>
      <div className="page-header">
        <h1>Orders</h1>
        <button onClick={() => setShowForm(!showForm)}>
          {showForm ? 'Cancel' : '+ New Order'}
        </button>
      </div>

      {showForm && (
        <div className="card">
          <h3>Submit Test Order</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 12, marginTop: 12, maxWidth: 400 }}>
            <div>
              <label>Customer ID</label>
              <input
                type="number"
                value={form.customer_id}
                onChange={(e) => setForm({ ...form, customer_id: parseInt(e.target.value) || 1 })}
                style={{ display: 'block', width: '100%', padding: 8, marginTop: 4, background: 'rgba(255,255,255,0.05)', border: '1px solid rgba(255,255,255,0.2)', borderRadius: 8, color: 'white' }}
              />
            </div>
            <div>
              <label>Product ID</label>
              <input
                type="number"
                value={form.items[0]?.product_id || 1}
                onChange={(e) => setForm({ ...form, items: [{ product_id: parseInt(e.target.value) || 1, quantity: form.items[0]?.quantity || 1 }] })}
                style={{ display: 'block', width: '100%', padding: 8, marginTop: 4, background: 'rgba(255,255,255,0.05)', border: '1px solid rgba(255,255,255,0.2)', borderRadius: 8, color: 'white' }}
              />
            </div>
            <div>
              <label>Quantity</label>
              <input
                type="number"
                value={form.items[0]?.quantity || 1}
                min={1}
                onChange={(e) => setForm({ ...form, items: [{ product_id: form.items[0]?.product_id || 1, quantity: parseInt(e.target.value) || 1 }] })}
                style={{ display: 'block', width: '100%', padding: 8, marginTop: 4, background: 'rgba(255,255,255,0.05)', border: '1px solid rgba(255,255,255,0.2)', borderRadius: 8, color: 'white' }}
              />
            </div>
            <button onClick={handleSubmit}>Submit Order</button>
          </div>
        </div>
      )}

      <div className="filters">
        <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
          <option value="">All Statuses</option>
          <option value="pending">Pending</option>
          <option value="processing">Processing</option>
          <option value="approval_required">Approval Required</option>
          <option value="approved">Approved</option>
          <option value="fulfilled">Fulfilled</option>
          <option value="rejected">Rejected</option>
        </select>
      </div>

      {loading ? (
        <div className="loading">Loading orders...</div>
      ) : (
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Customer</th>
              <th>Items</th>
              <th>Total</th>
              <th>Status</th>
              <th>Date</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {orders.map((o) => (
              <tr key={o.id}>
                <td>#{o.id}</td>
                <td>{o.customer_name}</td>
                <td>{o.items.length}</td>
                <td>${o.total.toFixed(2)}</td>
                <td><span className={`status-badge ${statusClass(o.status)}`}>{o.status.replace('_', ' ')}</span></td>
                <td>{new Date(o.created_at).toLocaleDateString()}</td>
                <td><Link to={`/orders/${o.id}`}>View</Link></td>
              </tr>
            ))}
            {orders.length === 0 && (
              <tr><td colSpan={7} style={{ textAlign: 'center', color: '#888' }}>No orders yet. Submit one above.</td></tr>
            )}
          </tbody>
        </table>
      )}
    </div>
  );
};

export default Orders;