# API Specification

## Base URL
```
http://localhost:8000/api/v1
```

## Endpoints

### 1. Upload Case File
```http
POST /cases/upload
Content-Type: multipart/form-data
```

**Request**:
- `file`: PDF or TXT file (max 50MB)

**Response**:
```json
{
  "case_id": "FIR-20240120-A1B2C3D4",
  "file_name": "case_123.pdf",
  "status": "pending",
  "uploaded_at": "2024-01-20T10:30:00",
  "page_count": 12
}
```

### 2. Process Case
```http
POST /cases/{case_id}/process
```

**Response**:
```json
{
  "id": 1,
  "case_id": "FIR-20240120-A1B2C3D4",
  "generated_at": "2024-01-20T10:31:00",
  "compliance_status": "Partially Compliant",
  "step_results": [
    {
      "step_id": "OF-01",
      "step_description": "FIR registered and copy provided",
      "status": "done",
      "status_icon": "✅",
      "confidence_score": 0.89,
      "rule_applied": "THRESHOLD_RULE: Score 0.89 >= done_threshold (0.75)",
      "source_evidence": ["FIR registered on 15/01/2024"],
      "page_references": [1],
      "gap_message": null,
      "suggestion": null,
      "needs_manual_review": false,
      "negation_warning": false
    }
  ],
  "source_evidence": {
    "OF-01": ["FIR registered on 15/01/2024"]
  },
  "flags": [],
  "reviewed_by": null,
  "final_status": null
}
```

### 3. Get Report
```http
GET /cases/{case_id}/report
```

Same response as Process Case.

### 4. Get Audit Log
```http
GET /cases/{case_id}/audit-log
```

**Response**:
```json
{
  "case_id": "FIR-20240120-A1B2C3D4",
  "entries": [
    {
      "timestamp": "2024-01-20T10:31:00",
      "stage": "extraction",
      "step_id": "OF-01",
      "decision": null,
      "confidence_score": null,
      "rule_applied": null,
      "source_sentences": ["FIR registered on 15/01/2024"],
      "page_numbers": [1],
      "hallucination_check_passed": true
    },
    {
      "timestamp": "2024-01-20T10:31:05",
      "stage": "matching",
      "step_id": "OF-01",
      "decision": null,
      "confidence_score": 0.89,
      "rule_applied": null,
      "source_sentences": ["FIR registered on 15/01/2024"],
      "page_numbers": [1],
      "hallucination_check_passed": true
    },
    {
      "timestamp": "2024-01-20T10:31:10",
      "stage": "scoring",
      "step_id": "OF-01",
      "decision": "done",
      "confidence_score": 0.89,
      "rule_applied": "THRESHOLD_RULE: Score 0.89 >= done_threshold (0.75)",
      "source_sentences": [],
      "page_numbers": [],
      "hallucination_check_passed": true
    }
  ],
  "total_entries": 3
}
```

### 5. List SOP Steps
```http
GET /sop-steps
```

**Response**:
```json
[
  {
    "step_id": "OF-01",
    "description": "FIR registered and copy provided to complainant",
    "thresholds": {
      "done": 0.75,
      "partial": 0.50
    }
  }
]
```

### 6. Health Check
```http
GET /health
```

**Response**:
```json
{
  "status": "healthy",
  "version": "1.0.0"
}
```

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Invalid file type. Only PDF and TXT allowed."
}
```

### 404 Not Found
```json
{
  "detail": "Case not found"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Processing failed: [error details]"
}
```

## Status Codes

| Status | Description |
|--------|-------------|
| done | Step completed (✅) |
| partial | Step partially completed (⚠) |
| not_done | Step not completed (❌) |

## Compliance Status

| Status | Criteria |
|--------|----------|
| Compliant | All steps = done |
| Partially Compliant | No not_done, but some partial |
| Non-Compliant | Any step = not_done |
