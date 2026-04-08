import React, { useState, useEffect } from 'react'
import { Search, Filter, Download, Shield } from 'lucide-react'

const AuditLogViewer = () => {
  const [logs, setLogs] = useState([])
  const [filter, setFilter] = useState('')

  return (
    <div className="audit-log-viewer">
      <div className="viewer-header">
        <h2><Shield size={24} /> System Audit Logs</h2>
        <div className="viewer-controls">
          <div className="search-box">
            <Search size={18} />
            <input 
              type="text" 
              placeholder="Search by Case ID..."
              value={filter}
              onChange={(e) => setFilter(e.target.value)}
            />
          </div>
          <button className="btn-secondary">
            <Filter size={18} /> Filter
          </button>
          <button className="btn-secondary">
            <Download size={18} /> Export
          </button>
        </div>
      </div>

      <div className="logs-table-container">
        <table className="logs-table">
          <thead>
            <tr>
              <th>Timestamp</th>
              <th>Case ID</th>
              <th>Stage</th>
              <th>Step</th>
              <th>Decision</th>
              <th>Confidence</th>
              <th>Integrity</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td colSpan="7" className="empty-state">
                Select a case from the main view to see detailed audit logs
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div className="log-stats">
        <div className="stat">
          <h4>Total Cases Processed</h4>
          <p>0</p>
        </div>
        <div className="stat">
          <h4>Hallucination Checks Passed</h4>
          <p>100%</p>
        </div>
        <div className="stat">
          <h4>Integrity Violations</h4>
          <p>0</p>
        </div>
      </div>
    </div>
  )
}

export default AuditLogViewer