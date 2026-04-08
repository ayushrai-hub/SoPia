import React, { useState } from 'react'
import { Routes, Route, Link } from 'react-router-dom'
import { Shield, FileText, History, Settings } from 'lucide-react'
import Upload from './components/Upload'
import AuditReport from './components/AuditReport'
import AuditLogViewer from './components/AuditLogViewer'
import './styles/App.css'

function App() {
  const [currentCase, setCurrentCase] = useState(null)

  return (
    <div className="app">
      <header className="app-header">
        <div className="header-content">
          <Shield className="logo-icon" size={32} />
          <div>
            <h1>Police SOP Compliance Audit System</h1>
            <p className="subtitle">Government-grade FIR Case File Audit | Online Fraud Cases</p>
          </div>
        </div>
        <nav className="main-nav">
          <Link to="/" className="nav-link">
            <FileText size={18} /> New Audit
          </Link>
          <Link to="/logs" className="nav-link">
            <History size={18} /> Audit Logs
          </Link>
        </nav>
      </header>

      <main className="main-content">
        <Routes>
          <Route path="/" element={
            <Upload 
              onCaseCreated={setCurrentCase} 
              currentCase={currentCase}
            />
          } />
          <Route path="/report/:caseId" element={<AuditReport />} />
          <Route path="/logs" element={<AuditLogViewer />} />
        </Routes>
      </main>

      <footer className="app-footer">
        <p>🔒 Confidential - Internal Use Only | Zero Hallucination System | v1.0.0</p>
        <p className="disclaimer">
          Disclaimer: This audit checks documentation only, not ground reality. 
          Human review is mandatory before forwarding to command.
        </p>
      </footer>
    </div>
  )
}

export default App