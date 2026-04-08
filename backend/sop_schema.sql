-- SOP Database Schema
-- Run this to initialize the database

CREATE TABLE IF NOT EXISTS case_files (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    case_id VARCHAR(50) UNIQUE NOT NULL,
    file_name VARCHAR(255) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    file_type VARCHAR(10) NOT NULL,
    language VARCHAR(20) DEFAULT 'hi',
    page_count INTEGER,
    uploaded_by VARCHAR(100) NOT NULL,
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) DEFAULT 'pending'
);

CREATE TABLE IF NOT EXISTS sop_steps (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    step_id VARCHAR(20) UNIQUE NOT NULL,
    case_type VARCHAR(50) DEFAULT 'online_fraud',
    step_description TEXT NOT NULL,
    embedding_phrases JSON NOT NULL,
    done_threshold FLOAT DEFAULT 0.75,
    partial_threshold FLOAT DEFAULT 0.50,
    gap_message TEXT NOT NULL,
    suggestion TEXT,
    flag_triggers JSON DEFAULT '[]',
    priority INTEGER DEFAULT 1,
    is_active BOOLEAN DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS audit_reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    case_id VARCHAR(50) NOT NULL,
    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    generated_by VARCHAR(100) NOT NULL,
    compliance_status VARCHAR(50) NOT NULL,
    step_results JSON NOT NULL,
    source_evidence JSON NOT NULL,
    flags JSON DEFAULT '[]',
    reviewed_by VARCHAR(100),
    reviewed_at TIMESTAMP,
    review_notes TEXT,
    final_status VARCHAR(50),
    is_finalized BOOLEAN DEFAULT 0,
    FOREIGN KEY (case_id) REFERENCES case_files(case_id)
);

CREATE TABLE IF NOT EXISTS audit_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    case_id VARCHAR(50) NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    stage VARCHAR(50) NOT NULL,
    step_id VARCHAR(20),
    input_data JSON,
    output_data JSON,
    decision VARCHAR(50),
    confidence_score FLOAT,
    rule_applied VARCHAR(200),
    source_sentences JSON,
    page_numbers JSON,
    hallucination_check_passed BOOLEAN DEFAULT 1,
    verification_notes TEXT,
    log_hash VARCHAR(64),
    FOREIGN KEY (case_id) REFERENCES case_files(case_id)
);

CREATE INDEX IF NOT EXISTS idx_case_id ON audit_logs(case_id);
CREATE INDEX IF NOT EXISTS idx_timestamp ON audit_logs(timestamp);
