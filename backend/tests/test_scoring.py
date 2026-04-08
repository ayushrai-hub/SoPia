"""Tests for Rule-Based Scoring Engine"""
import pytest
from app.services.scoring import RuleBasedScoringEngine
from app.core.config import SOPStatus

def test_scoring_rules():
    engine = RuleBasedScoringEngine()

    # Test done threshold
    status, rule, review = engine.apply_scoring_rule(0.80, False, 0.75, 0.50)
    assert status == SOPStatus.DONE
    assert review == False

    # Test partial threshold
    status, rule, review = engine.apply_scoring_rule(0.60, False, 0.75, 0.50)
    assert status == SOPStatus.PARTIAL
    assert review == True

    # Test not done
    status, rule, review = engine.apply_scoring_rule(0.40, False, 0.75, 0.50)
    assert status == SOPStatus.NOT_DONE

    # Test negation override
    status, rule, review = engine.apply_scoring_rule(0.80, True, 0.75, 0.50)
    assert status == SOPStatus.PARTIAL
    assert "NEGATION" in rule
