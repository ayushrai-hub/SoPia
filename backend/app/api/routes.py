"""FastAPI Routes"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, BackgroundTasks
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import List
import os
import uuid
import shutil
from datetime import datetime

from ..models.database import init_db, get_session, CaseFile, SOPStep, AuditReport
from ..models.schemas import CaseFileResponse, ProcessingStatusResponse, AuditReportResponse, AuditLogResponse, AuditLogEntry
from ..core.config import settings
from ..utils.pdf_parser import extract_text_from_pdf, extract_text_from_txt, detect_language
from ..utils.audit_logger import AuditLogger
from ..services.extraction import ConstrainedExtractionEngine
from ..services.matching import SemanticMatchingEngine
from ..services.scoring import RuleBasedScoringEngine
from ..services.reporting import ReportGenerator

router = APIRouter()
engine = init_db(settings.DATABASE_URL)

def get_db():
    db = get_session(engine)
    try:
        yield db
    finally:
        db.close()

@router.post("/cases/upload", response_model=CaseFileResponse)
async def upload_case(file: UploadFile = File(...), db: Session = Depends(get_db)):
    case_id = f"FIR-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:8].upper()}"
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in settings.ALLOWED_EXTENSIONS:
        raise HTTPException(400, "Invalid file type. Only PDF and TXT allowed.")

    upload_path = os.path.join(settings.UPLOAD_DIR, f"{case_id}{file_ext}")
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

    with open(upload_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Detect page count and language
    if file_ext == ".pdf":
        pages = extract_text_from_pdf(upload_path)
    else:
        pages = extract_text_from_txt(upload_path)

    all_text = " ".join([p["text"] for p in pages])
    language = detect_language(all_text)

    case = CaseFile(
        case_id=case_id, file_name=file.filename, file_path=upload_path,
        file_type=file_ext[1:], language=language, page_count=len(pages),
        uploaded_by="system", status="pending"
    )
    db.add(case)
    db.commit()

    return CaseFileResponse(case_id=case_id, file_name=file.filename, status="pending",
                            uploaded_at=case.uploaded_at, page_count=len(pages))

@router.post("/cases/{case_id}/process", response_model=AuditReportResponse)
async def process_case(case_id: str, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    case = db.query(CaseFile).filter(CaseFile.case_id == case_id).first()
    if not case:
        raise HTTPException(404, "Case not found")

    case.status = "processing"
    db.commit()

    try:
        # 1. Parse document
        if case.file_type == "pdf":
            pages = extract_text_from_pdf(case.file_path)
        else:
            pages = extract_text_from_txt(case.file_path)

        # 2. Get SOP steps
        sop_steps = db.query(SOPStep).filter(SOPStep.case_type == "online_fraud", SOPStep.is_active == True).all()

        # 3. Initialize components
        audit_logger = AuditLogger(db)
        extractor = ConstrainedExtractionEngine()
        matcher = SemanticMatchingEngine()
        scorer = RuleBasedScoringEngine()
        reporter = ReportGenerator(db)

        # 4. Run pipeline
        extracted = extractor.extract_all_steps(case_id, pages, [s.__dict__ for s in sop_steps], audit_logger)
        matched = matcher.match_all_steps(case_id, extracted, [s.__dict__ for s in sop_steps], audit_logger)
        assessed = scorer.score_all_steps(case_id, matched, sop_steps, audit_logger)

        # 5. Generate report
        flags = []
        for step in sop_steps:
            for trigger in step.flag_triggers or []:
                for chunk in extracted.get(step.step_id, []):
                    if trigger.lower() in chunk.text.lower():
                        flags.append(f"Flag triggered: {trigger}")

        report = reporter.generate_report(case_id, assessed, flags)

        case.status = "completed"
        db.commit()

        return AuditReportResponse(
            id=report.id, case_id=report.case_id, generated_at=report.generated_at,
            compliance_status=report.compliance_status, step_results=assessed,
            source_evidence=report.source_evidence, flags=flags,
            reviewed_by=None, final_status=None
        )

    except Exception as e:
        case.status = "failed"
        db.commit()
        raise HTTPException(500, f"Processing failed: {str(e)}")

@router.get("/cases/{case_id}/report", response_model=AuditReportResponse)
async def get_report(case_id: str, db: Session = Depends(get_db)):
    report = db.query(AuditReport).filter(AuditReport.case_id == case_id).first()
    if not report:
        raise HTTPException(404, "Report not found")

    assessments = [StepAssessment(**s) for s in report.step_results]
    return AuditReportResponse(
        id=report.id, case_id=report.case_id, generated_at=report.generated_at,
        compliance_status=report.compliance_status, step_results=assessments,
        source_evidence=report.source_evidence, flags=report.flags,
        reviewed_by=report.reviewed_by, final_status=report.final_status
    )

@router.get("/cases/{case_id}/audit-log", response_model=AuditLogResponse)
async def get_audit_log(case_id: str, db: Session = Depends(get_db)):
    logger = AuditLogger(db)
    logs = logger.get_audit_trail(case_id)
    entries = [AuditLogEntry(
        timestamp=log.timestamp, stage=log.stage, step_id=log.step_id,
        decision=log.decision, confidence_score=log.confidence_score,
        rule_applied=log.rule_applied, source_sentences=log.source_sentences or [],
        page_numbers=log.page_numbers or [], hallucination_check_passed=log.hallucination_check_passed
    ) for log in logs]
    return AuditLogResponse(case_id=case_id, entries=entries, total_entries=len(entries))

@router.get("/sop-steps", response_model=List[dict])
async def get_sop_steps(db: Session = Depends(get_db)):
    steps = db.query(SOPStep).filter(SOPStep.is_active == True).all()
    return [{"step_id": s.step_id, "description": s.step_description, "thresholds": {"done": s.done_threshold, "partial": s.partial_threshold}} for s in steps]
