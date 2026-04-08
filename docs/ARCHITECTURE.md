# Police SOP Compliance Audit System - Architecture

## System Overview

Government-grade SOP compliance audit system for police FIR case files. 
Designed for zero hallucination, full traceability, and deterministic rule-based scoring.

## Core Principles

1. **Zero Hallucination**: No AI-generated content in output
2. **Full Traceability**: Every decision logged with source evidence
3. **Rule-Based Scoring**: No AI judgment - only configurable thresholds
4. **Immutable Audit Trail**: Tamper-evident logging
5. **Verbatim Extraction**: Exact text only, no paraphrasing

## Pipeline Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  Document       │────▶│  Constrained     │────▶│  Semantic       │────▶│  Rule-Based     │
│  Ingestion      │     │  Extraction      │     │  Matching       │     │  Scoring        │
│  (PDF/TXT)      │     │  (LLM - Verbatim)│     │  (Embeddings)   │     │  (Thresholds)   │
└─────────────────┘     └──────────────────┘     └─────────────────┘     └─────────────────┘
                                                                                │
                                                                                ▼
                                                                       ┌─────────────────┐
                                                                       │  Report Gen     │
                                                                       │  (Template)     │
                                                                       └─────────────────┘
                                                                                │
                                                                                ▼
                                                                       ┌─────────────────┐
                                                                       │  Immutable      │
                                                                       │  Audit Log      │
                                                                       └─────────────────┘
```

## Stage 1: Document Ingestion

**Input**: PDF or TXT files (Hindi/Hinglish/English)
**Output**: Structured pages with text content

- PyMuPDF for PDF parsing
- Page-level text extraction
- Language detection (Devanagari script detection)
- File validation and virus scanning (placeholder)

## Stage 2: Constrained Extraction

**Input**: Document pages, SOP step definitions
**Output**: Verbatim text chunks with page references

**Constraints**:
- LLM temperature = 0.0 (zero creativity)
- Prompt explicitly forbids paraphrasing
- Output must be exact substring of input
- Hallucination check: verify every extraction exists in source

**Technology**: GPT-4o/Claude with constrained JSON output

## Stage 3: Semantic Matching

**Input**: Extracted chunks, SOP embedding phrases
**Output**: Similarity scores per step

**Features**:
- paraphrase-multilingual-MiniLM-L12-v2 embeddings
- Cosine similarity computation
- Negation detection (Hindi + English patterns)
- Handles linguistic variation in Hindi

**No AI Decision**: Only similarity scores, no judgments

## Stage 4: Rule-Based Scoring

**Input**: Similarity scores, SOP thresholds
**Output**: Step status (done/partial/not_done)

**Rules**:
```
IF score >= done_threshold AND no_negation → ✅ Done
IF score >= partial_threshold AND score < done_threshold → ⚠ Partial  
IF score < partial_threshold → ❌ Not Done
IF negation_detected AND score >= done_threshold → ⚠ Partial (override)
```

**Configurable per SOP step**:
- done_threshold (default: 0.75)
- partial_threshold (default: 0.50)

## Stage 5: Report Generation

**Input**: Step assessments, source evidence
**Output**: Structured audit report

**Template-based**:
- Jinja2 templates only
- No AI text generation
- Canned messages from SOP database
- Source evidence: exact text only

## Data Schema

### Case File
- case_id (unique)
- file_name, file_path
- language (hi/en/mixed)
- page_count
- status (pending/processing/completed/failed)

### SOP Step
- step_id (e.g., OF-01)
- step_description
- embedding_phrases (list)
- done_threshold, partial_threshold
- gap_message (canned)
- suggestion (canned)
- flag_triggers (list)

### Audit Report
- case_id
- compliance_status
- step_results (JSON)
- source_evidence (JSON)
- flags (list)
- reviewed_by, final_status

### Audit Log (Immutable)
- case_id, timestamp
- stage (extraction/matching/scoring)
- step_id
- input_data, output_data
- decision, confidence_score
- rule_applied
- source_sentences
- page_numbers
- hallucination_check_passed
- log_hash (SHA-256)

## Security & Compliance

1. **No External APIs for Sensitive Data**: Local processing preferred
2. **Role-Based Access**: reviewing_officer, admin, command
3. **Encryption**: At-rest and in-transit
4. **Audit Log Integrity**: SHA-256 hashes for tamper detection
5. **Retention**: 7 years for legal compliance

## Technology Stack

- **Backend**: FastAPI (Python)
- **Database**: SQLite (prototype) / PostgreSQL (production)
- **NLP**: sentence-transformers (multilingual)
- **LLM**: GPT-4o/Claude (extraction only)
- **Frontend**: React + Vite
- **PDF**: PyMuPDF
- **Templates**: Jinja2

## Deployment

### Local Development
```bash
cd backend
pip install -r requirements.txt
python main.py

cd frontend
npm install
npm run dev
```

### Production Considerations
- PostgreSQL instead of SQLite
- Redis for caching
- Celery for async processing
- Docker containerization
- Government cloud deployment
