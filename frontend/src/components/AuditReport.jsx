import React, { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { 
  CheckCircle, AlertTriangle, XCircle, 
  FileText, ChevronLeft, Printer, Download,
  Shield, AlertOctagon
} from 'lucide-react'
import { getReport, getAuditLog } from './services/api'

const StatusIcon = ({ status }) => {
  switch (status) {
    case 'done': return <CheckCircle className="status-icon done" size={24} />
    case 'partial': return <AlertTriangle className="status-icon partial" size={24} />
    case 'not_done': return <XCircle className="status-icon not-done" size={24} />
    default: return null
  }
}

const AuditReport = () => {
  const { caseId } = useParams()
  const navigate = useNavigate()
  const [report, setReport] = useState(null)
  const [auditLog, setAuditLog] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [activeTab, setActiveTab] = useState('summary')

  useEffect(() => {
    fetchReport()
  }, [caseId])

  const fetchReport = async () => {
    try {
      const [reportRes, logRes] = await Promise.all([
        getReport(caseId),
        getAuditLog(caseId)
      ])
      setReport(reportRes.data)
      setAuditLog(logRes.data)
    } catch (err) {
      setError('Failed to load report')
    } finally {
      setLoading(false)
    }
  }

  if (loading) return <div className="loading">Loading audit report...</div>
  if (error) return <div className="error">{error}</div>
  if (!report) return <div className="error">Report not found</div>

  const doneCount = report.step_results.filter(s => s.status === 'done').length
  const partialCount = report.step_results.filter(s => s.status === 'partial').length
  const notDoneCount = report.step_results.filter(s => s.status === 'not_done').length
  const reviewCount = report.step_results.filter(s => s.needs_manual_review).length

  return (
    <div className="audit-report-container">
      <div className="report-header">
        <button className="btn-back" onClick={() => navigate('/')}>
          <ChevronLeft size={20} /> Back to Upload
        </button>
        <div className="report-actions">
          <button className="btn-secondary" onClick={() => window.print()}>
            <Printer size={18} /> Print
          </button>
          <button className="btn-secondary">
            <Download size={18} /> Export PDF
          </button>
        </div>
      </div>

      <div className="report-card">
        <div className="report-title-section">
          <Shield className="report-logo" size={48} />
          <div>
            <h1>SOP Compliance Audit Report</h1>
            <p className="report-meta">
              Case ID: <strong>{report.case_id}</strong> | 
              Generated: {new Date(report.generated_at).toLocaleString()} |
              Status: <span className={`compliance-badge ${report.compliance_status.toLowerCase().replace(' ', '-')}`}>
                {report.compliance_status}
              </span>
            </p>
          </div>
        </div>

        <div className="disclaimer-banner">
          <AlertOctagon size={20} />
          <p>
            <strong>Important:</strong> This audit checks documentation only, not ground reality. 
            Human review is mandatory before forwarding to command. 
            All decisions are rule-based with full audit trail.
          </p>
        </div>

        <div className="tabs">
          <button 
            className={activeTab === 'summary' ? 'active' : ''}
            onClick={() => setActiveTab('summary')}
          >
            Summary
          </button>
          <button 
            className={activeTab === 'details' ? 'active' : ''}
            onClick={() => setActiveTab('details')}
          >
            Detailed Checklist
          </button>
          <button 
            className={activeTab === 'evidence' ? 'active' : ''}
            onClick={() => setActiveTab('evidence')}
          >
            Source Evidence
          </button>
          <button 
            className={activeTab === 'audit' ? 'active' : ''}
            onClick={() => setActiveTab('audit')}
          >
            Audit Trail
          </button>
        </div>

        {activeTab === 'summary' && (
          <div className="tab-content summary-tab">
            <div className="stats-grid">
              <div className="stat-card done">
                <CheckCircle size={32} />
                <h3>{doneCount}</h3>
                <p>Steps Completed</p>
              </div>
              <div className="stat-card partial">
                <AlertTriangle size={32} />
                <h3>{partialCount}</h3>
                <p>Steps Partial</p>
              </div>
              <div className="stat-card not-done">
                <XCircle size={32} />
                <h3>{notDoneCount}</h3>
                <p>Steps Not Done</p>
              </div>
              <div className="stat-card review">
                <AlertOctagon size={32} />
                <h3>{reviewCount}</h3>
                <p>Need Manual Review</p>
              </div>
            </div>

            {report.flags.length > 0 && (
              <div className="flags-section">
                <h3>⚠️ Flags Detected</h3>
                <ul>
                  {report.flags.map((flag, idx) => (
                    <li key={idx} className="flag-item">{flag}</li>
                  ))}
                </ul>
              </div>
            )}

            <div className="compliance-summary">
              <h3>Compliance Determination</h3>
              <div className={`compliance-box ${report.compliance_status.toLowerCase().replace(' ', '-')}`}>
                <h2>{report.compliance_status}</h2>
                <p>
                  {report.compliance_status === 'Compliant' 
                    ? 'All required SOP steps are documented as completed.'
                    : report.compliance_status === 'Partially Compliant'
                    ? 'Some SOP steps are partially completed or require review.'
                    : 'Critical SOP steps are not documented as completed.'}
                </p>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'details' && (
          <div className="tab-content details-tab">
            <h3>SOP Compliance Checklist</h3>
            <div className="checklist">
              {report.step_results.map((step, idx) => (
                <div key={step.step_id} className={`checklist-item ${step.status}`}>
                  <div className="item-header">
                    <StatusIcon status={step.status} />
                    <div className="item-title">
                      <h4>Step {step.step_id}: {step.step_description}</h4>
                      <span className="confidence">Confidence: {(step.confidence_score * 100).toFixed(1)}%</span>
                    </div>
                  </div>

                  <div className="item-details">
                    <p><strong>Rule Applied:</strong> {step.rule_applied}</p>

                    {step.gap_message && (
                      <div className="gap-message">
                        <strong>Gap:</strong> {step.gap_message}
                      </div>
                    )}

                    {step.suggestion && (
                      <div className="suggestion">
                        <strong>Suggestion:</strong> {step.suggestion}
                      </div>
                    )}

                    {step.needs_manual_review && (
                      <div className="review-warning">
                        <AlertTriangle size={16} />
                        <strong>Manual Review Required:</strong> {step.review_reason}
                      </div>
                    )}

                    {step.negation_warning && (
                      <div className="negation-warning">
                        <AlertOctagon size={16} />
                        <strong>Negation Detected:</strong> Text indicates action was NOT performed
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {activeTab === 'evidence' && (
          <div className="tab-content evidence-tab">
            <h3>Source Evidence (Verbatim Text)</h3>
            <p className="evidence-note">
              All evidence shown below is exact text extracted from the case file. 
              No paraphrasing or generation was performed.
            </p>

            {report.step_results.map(step => (
              step.source_evidence.length > 0 && (
                <div key={step.step_id} className="evidence-block">
                  <h4>Step {step.step_id}: {step.step_description}</h4>
                  {step.source_evidence.map((evidence, idx) => (
                    <blockquote key={idx} className="evidence-quote">
                      <p>"{evidence}"</p>
                      <footer>Page {step.page_references[idx] || 'Unknown'}</footer>
                    </blockquote>
                  ))}
                </div>
              )
            ))}
          </div>
        )}

        {activeTab === 'audit' && auditLog && (
          <div className="tab-content audit-tab">
            <h3>Immutable Audit Trail</h3>
            <p className="audit-note">
              Complete trace of all system decisions. Each entry is hashed for integrity verification.
            </p>

            <div className="audit-timeline">
              {auditLog.entries.map((entry, idx) => (
                <div key={idx} className="audit-entry">
                  <div className="audit-time">
                    {new Date(entry.timestamp).toLocaleTimeString()}
                  </div>
                  <div className="audit-content">
                    <span className={`stage-badge ${entry.stage}`}>{entry.stage}</span>
                    {entry.step_id && <span className="step-badge">{entry.step_id}</span>}

                    {entry.decision && (
                      <span className={`decision-badge ${entry.decision}`}>
                        {entry.decision}
                      </span>
                    )}

                    {entry.confidence_score !== null && (
                      <span className="score-badge">
                        Score: {(entry.confidence_score * 100).toFixed(1)}%
                      </span>
                    )}

                    <p className="rule-applied">{entry.rule_applied}</p>

                    {entry.hallucination_check_passed ? (
                      <span className="integrity-check passed">✓ Integrity Verified</span>
                    ) : (
                      <span className="integrity-check failed">✗ Integrity Failed</span>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

export default AuditReport