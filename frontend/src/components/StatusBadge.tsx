import React from 'react'

interface Props {
  status: string
}

const STATUS_MAP: Record<string, string> = {
  pending: 'Pending',
  validating: 'Validating',
  inventory_check: 'Inventory Check',
  pricing: 'Pricing',
  awaiting_approval: 'Awaiting Approval',
  approved: 'Approved',
  rejected: 'Rejected',
  fulfilling: 'Fulfilling',
  completed: 'Completed',
  cancelled: 'Cancelled',
  failed: 'Failed',
}

export default function StatusBadge({ status }: Props) {
  const label = STATUS_MAP[status] || status
  return (
    <span className={`status-badge status-${status}`}>
      {label}
    </span>
  )
}