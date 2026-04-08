"""Report Generation - Fixed Templates Only"""
from typing import List, Dict, Optional
from datetime import datetime
from jinja2 import Template
from sqlalchemy.orm import Session
from ..models.database import AuditReport
from ..models.schemas import StepAssessment, AuditReportResponse
from ..core.config import ComplianceStatus
import hashlib

class ReportGenerator:
    def __init__(self, db_session: Session):
        self.db = db_session
        self.template = Template("""
POLICE SOP COMPLIANCE AUDIT REPORT
Case ID: {{ case_id }} | Generated: {{ generated_at }}
OVERALL STATUS: {{ compliance_status }}
DISCLAIMER: This audit checks documentation only, not ground reality.
{% for step in steps %}
---
Step {{ step.step_id }}: {{ step.step_description }}
Status: {{ step.status_icon }} {{ step.status.upper() }} | Confidence: {{ "%.2f"|format(step.confidence_score) }}
Rule: {{ step.rule_applied }}
{% if step.source_evidence %}Evidence: {% for e in step.source_evidence %}"{{ e }}" {% endfor %}{% endif %}
{% if step.gap_message %}Gap: {{ step.gap_message }}{% endif %}
{% if step.suggestion %}Suggestion: {{ step.suggestion }}{% endif %}
{% if step.needs_manual_review %}⚠ MANUAL REVIEW REQUIRED{% endif %}
{% endfor %}
---
Summary: {{ done_count }} Done, {{ partial_count }} Partial, {{ not_done_count }} Not Done
""")

    def generate_report(self, case_id: str, assessments: List[StepAssessment], flags: List[str], generated_by: str = "system") -> AuditReport:
        compliance = ComplianceStatus.COMPLIANT if all(a.status == "done" for a in assessments) else (
            ComplianceStatus.NON_COMPLIANT if any(a.status == "not_done" for a in assessments) else ComplianceStatus.PARTIALLY_COMPLIANT)

        report = AuditReport(
            case_id=case_id, generated_at=datetime.utcnow(), generated_by=generated_by,
            compliance_status=compliance, step_results=[a.dict() for a in assessments],
            source_evidence={a.step_id: a.source_evidence for a in assessments}, flags=flags, is_finalized=False)
        self.db.add(report)
        self.db.commit()
        return report

    def render_report(self, report: AuditReport) -> str:
        assessments = [StepAssessment(**s) for s in report.step_results]
        done = sum(1 for a in assessments if a.status == "done")
        partial = sum(1 for a in assessments if a.status == "partial")
        not_done = sum(1 for a in assessments if a.status == "not_done")
        return self.template.render(
            case_id=report.case_id, generated_at=report.generated_at.strftime("%Y-%m-%d %H:%M"),
            compliance_status=report.compliance_status, steps=assessments,
            done_count=done, partial_count=partial, not_done_count=not_done)
