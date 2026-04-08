"""Rule-Based Scoring Engine - NO AI DECISIONS"""
from typing import List, Dict, Tuple
from ..core.config import SOPStatus, ComplianceStatus
from ..models.schemas import StepAssessment
from ..models.database import SOPStep
from ..utils.audit_logger import AuditLogger

class RuleBasedScoringEngine:
    def apply_scoring_rule(self, similarity_score: float, negation_detected: bool,
                           done_threshold: float, partial_threshold: float) -> Tuple[str, str, bool]:
        if negation_detected and similarity_score >= done_threshold:
            return SOPStatus.PARTIAL, f"NEGATION_OVERRIDE: Score {similarity_score:.2f} but negation detected", True
        if similarity_score >= done_threshold:
            return SOPStatus.DONE, f"THRESHOLD_RULE: Score {similarity_score:.2f} >= {done_threshold}", False
        elif similarity_score >= partial_threshold:
            return SOPStatus.PARTIAL, f"THRESHOLD_RULE: Score {similarity_score:.2f} between thresholds", True
        else:
            return SOPStatus.NOT_DONE, f"THRESHOLD_RULE: Score {similarity_score:.2f} < {partial_threshold}", False

    def score_step(self, case_id: str, match_result, sop_step: SOPStep, audit_logger: AuditLogger) -> StepAssessment:
        status, rule_applied, needs_review = self.apply_scoring_rule(
            match_result.max_similarity, match_result.negation_detected,
            sop_step.done_threshold, sop_step.partial_threshold)

        source_evidence = [c.text for c in match_result.extracted_chunks if c.is_verbatim]
        page_refs = list(set(c.page_number for c in match_result.extracted_chunks))

        gap_message = sop_step.gap_message if status == SOPStatus.NOT_DONE else (
            f"Step partially completed. {sop_step.gap_message}" if status == SOPStatus.PARTIAL else None)
        suggestion = sop_step.suggestion if status == SOPStatus.PARTIAL else None

        audit_logger.log_scoring(case_id, sop_step.step_id, match_result.max_similarity,
                                 {"done": sop_step.done_threshold, "partial": sop_step.partial_threshold},
                                 status, rule_applied)

        return StepAssessment(
            step_id=sop_step.step_id, step_description=sop_step.step_description,
            status=status, status_icon=SOPStatus.ICONS[status], confidence_score=match_result.max_similarity,
            rule_applied=rule_applied, source_evidence=source_evidence, page_references=page_refs,
            gap_message=gap_message, suggestion=suggestion, needs_manual_review=needs_review,
            review_reason="Ambiguous match or negation detected" if needs_review else None,
            negation_warning=match_result.negation_detected)

    def score_all_steps(self, case_id: str, match_results: Dict, sop_steps: List[SOPStep], audit_logger: AuditLogger) -> List[StepAssessment]:
        return [self.score_step(case_id, match_results.get(step.step_id), step, audit_logger) 
                for step in sop_steps if step.step_id in match_results]
