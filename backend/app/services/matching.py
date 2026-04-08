"""Semantic Matching Engine"""
from typing import List, Dict
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import re
from ..core.config import settings
from ..models.schemas import MatchResult, ExtractedChunk
from ..utils.audit_logger import AuditLogger

class SemanticMatchingEngine:
    def __init__(self):
        self.model = SentenceTransformer(settings.EMBEDDING_MODEL)
        self.negation_patterns = [r'नहीं', r'\bnot\b', r'\bno\b', r'\bnever\b', r'\bfailed\b', r'\bdid not\b']

    def detect_negation(self, text: str) -> bool:
        text_lower = text.lower()
        return any(re.search(p, text_lower) for p in self.negation_patterns)

    def compute_embedding(self, text: str) -> np.ndarray:
        return self.model.encode(text, convert_to_numpy=True)

    def match_step(self, case_id: str, step_id: str, step_description: str,
                   embedding_phrases: List[str], extracted_chunks: List[ExtractedChunk],
                   audit_logger: AuditLogger) -> MatchResult:
        if not extracted_chunks:
            return MatchResult(step_id=step_id, extracted_chunks=[], similarity_scores=[],
                               max_similarity=0.0, matched_phrase=None, negation_detected=False)

        sop_embeddings = [self.compute_embedding(phrase) for phrase in embedding_phrases]
        similarities = []
        best_match = None
        best_score = -1
        negation_found = any(self.detect_negation(c.text) for c in extracted_chunks)

        for chunk in extracted_chunks:
            chunk_emb = self.compute_embedding(chunk.text).reshape(1, -1)
            chunk_scores = [cosine_similarity(chunk_emb, e.reshape(1, -1))[0][0] for e in sop_embeddings]
            max_chunk_score = max(chunk_scores) if chunk_scores else 0
            similarities.append(float(max_chunk_score))
            if max_chunk_score > best_score:
                best_score = max_chunk_score
                best_match = chunk

        audit_logger.log_matching(case_id, step_id, best_match.text if best_match else "",
                                  best_score if best_score > 0 else 0.0, step_description, negation_found)

        return MatchResult(step_id=step_id, extracted_chunks=extracted_chunks, similarity_scores=similarities,
                           max_similarity=float(best_score) if best_score > 0 else 0.0,
                           matched_phrase=step_description if best_match else None, negation_detected=negation_found)

    def match_all_steps(self, case_id: str, extracted_results: Dict[str, List[ExtractedChunk]],
                        sop_steps: List[Dict], audit_logger: AuditLogger) -> Dict[str, MatchResult]:
        return {step['step_id']: self.match_step(case_id, step['step_id'], step['step_description'],
                                                  step['embedding_phrases'], extracted_results.get(step['step_id'], []), audit_logger)
                for step in sop_steps}
