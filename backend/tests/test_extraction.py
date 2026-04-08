"""Tests for Constrained Extraction Engine"""
import pytest
from app.services.extraction import ConstrainedExtractionEngine
from app.utils.audit_logger import AuditLogger
from unittest.mock import Mock

def test_verbatim_check():
    engine = ConstrainedExtractionEngine()
    source = "This is a test sentence from the document."
    extracted = "This is a test sentence"
    assert engine._verify_verbatim(extracted, source) == True

    extracted_fake = "This sentence does not exist"
    assert engine._verify_verbatim(extracted_fake, source) == False

def test_extraction_prompt_constrained():
    engine = ConstrainedExtractionEngine()
    prompt = engine._build_extraction_prompt(
        "Document text here",
        {"step_id": "OF-01", "step_description": "Test step", "embedding_phrases": ["test"]},
        "1"
    )
    assert "STRICT RULES" in prompt
    assert "NO PARAPHRASING" in prompt
    assert "NO GENERATION" in prompt
