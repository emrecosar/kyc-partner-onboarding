"""Tests for the risk scoring engine."""

import pytest
from unittest.mock import MagicMock
from src.models import Partner, RiskLevel
from src.risk_scoring import RiskScoringEngine


@pytest.fixture
def mock_db():
    db = MagicMock()
    db.save = MagicMock()
    return db


@pytest.fixture
def engine(mock_db):
    return RiskScoringEngine(db=mock_db)


def make_partner(country="NL", business_type="limited_company"):
    return Partner(
        id="test-partner-1",
        legal_name="Test BV",
        registration_country=country,
        business_type=business_type,
        contact_email="test@example.com",
        registration_number="KVK12345678",
    )


def test_low_risk_dutch_company(engine):
    partner = make_partner(country="NL", business_type="limited_company")
    result = engine.calculate(partner)
    assert result.level == RiskLevel.LOW
    assert result.score < 25


def test_high_risk_country_elevates_score(engine):
    partner = make_partner(country="IR")  # Iran — FATF blacklist
    result = engine.calculate(partner)
    assert result.level in (RiskLevel.HIGH, RiskLevel.CRITICAL)
    assert result.score >= 50


def test_ngo_has_higher_base_risk_than_limited_company(engine):
    ngo = make_partner(country="NL", business_type="ngo")
    ltd = make_partner(country="NL", business_type="limited_company")
    ngo_result = engine.calculate(ngo)
    ltd_result = engine.calculate(ltd)
    assert ngo_result.score > ltd_result.score


def test_risk_factors_are_stored(engine):
    partner = make_partner()
    result = engine.calculate(partner)
    assert "country_risk" in result.factors
    assert "business_type_risk" in result.factors


def test_score_capped_at_100(engine):
    # Blacklisted country + highest-risk business type
    partner = make_partner(country="KP", business_type="money_services")
    result = engine.calculate(partner)
    assert result.score <= 100


def test_pep_factor_not_present(engine):
    """
    Demonstrate known gap: PEP relationship is not factored into scoring.
    A PEP UBO should raise the score but currently doesn't.
    """
    partner = make_partner(country="NL", business_type="limited_company")
    result_without_pep = engine.calculate(partner)

    # Even if we try to pass pep data, the engine doesn't use it
    result_with_pep_note = engine.calculate(partner, additional_factors={"pep_flag": 40})
    # If PEP were properly wired, scores should differ significantly
    # This test documents the gap — not a failure, a known limitation
    assert "pep_risk" not in result_without_pep.factors
