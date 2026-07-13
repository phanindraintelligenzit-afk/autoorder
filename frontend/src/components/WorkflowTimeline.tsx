import React from 'react'
import type { WorkflowLog } from '../services/api'

interface Props {
  logs: WorkflowLog[]
}

export default function WorkflowTimeline({ logs }: Props) {
  if (!logs || logs.length === 0) {
    return <div className="empty">No workflow logs yet.</div>
  }

  return (
    <div className="timeline">
      {logs.map((log) => {
        const isSuccess = log.result?.success !== false
        return (
          <div key={log.id} className={`timeline-item ${isSuccess ? 'success' : 'failure'}`}>
            <div className="agent">{log.agent_name}</div>
            <div className="action">{log.action}</div>
            <div className="time">
              {new Date(log.timestamp).toLocaleString()}
              {log.result?.error && <span style={{ color: '#ef4444', marginLeft: 8 }}>⚠ {log.result.error}</span>}
            </div>
          </div>
        )
      })}
    </div>
  )
}