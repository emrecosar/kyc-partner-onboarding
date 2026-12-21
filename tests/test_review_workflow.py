"""Tests for the periodic review workflow."""

import pytest
from datetime import datetime, timedelta
from unittest.mock import MagicMock, patch
from src.models import Partner, PartnerStatus, RiskLevel, ScreeningResult, SanctionsScreeningRecord
from src.review_workflow import ReviewWorkflowService


@pytest.fixture
def mock_db():
    db = MagicMock()
    db.save = MagicMock()
    db.list_approved_partners = MagicMock(return_value=[])
    db.list_reviews = MagicMock(return_value=[])
    return db


@pytest.fixture
def mock_screening():
    s = MagicMock()
    clear_record = SanctionsScreeningRecord(
        partner_id="p1", result=ScreeningResult.CLEAR
    )
    s.screen = MagicMock(return_value=clear_record)
    return s


@pytest.fixture
def mock_risk_engine():
    r = MagicMock()
    from src.models import RiskScore
    r.calculate = MagicMock(return_value=RiskScore(
        partner_id="p1", score=15, level=RiskLevel.LOW, factors={}
    ))
    return r


@pytest.fixture
def service(mock_db, mock_screening, mock_risk_engine):
    return ReviewWorkflowService(mock_db, mock_screening, mock_risk_engine)


def make_approved_partner(onboarded_days_ago=400, risk_level=RiskLevel.LOW):
    return Partner(
        id="p1",
        legal_name="Acme BV",
        registration_country="NL",
        business_type="limited_company",
        contact_email="acme@example.com",
        registration_number="KVK99999",
        status=PartnerStatus.APPROVED,
        risk_level=risk_level,
        onboarded_at=datetime.utcnow() - timedelta(days=onboarded_days_ago),
    )


def test_low_risk_partner_due_after_one_year(service, mock_db):
    partner = make_approved_partner(onboarded_days_ago=400, risk_level=RiskLevel.LOW)
    mock_db.list_approved_partners.return_value = [partner]

    due = service.get_partners_due_for_review()
    assert partner in due


def test_low_risk_partner_not_due_before_one_year(service, mock_db):
    partner = make_approved_partner(onboarded_days_ago=200, risk_level=RiskLevel.LOW)
    mock_db.list_approved_partners.return_value = [partner]

    due = service.get_partners_due_for_review()
    assert partner not in due


def test_high_risk_partner_due_after_90_days(service, mock_db):
    partner = make_approved_partner(onboarded_days_ago=95, risk_level=RiskLevel.HIGH)
    mock_db.list_approved_partners.return_value = [partner]

    due = service.get_partners_due_for_review()
    assert partner in due


def test_periodic_review_clear_result_keeps_approved(service, mock_db):
    partner = make_approved_partner()
    record = service.run_periodic_review(partner, reviewer_id="agent-007")
    assert record.outcome == "approved"
    assert record.review_type == "periodic"


def test_periodic_review_sanctions_hit_escalates(service, mock_db, mock_screening):
    from src.models import SanctionsScreeningRecord, ScreeningResult
    hit_record = SanctionsScreeningRecord(partner_id="p1", result=ScreeningResult.HIT)
    mock_screening.screen.return_value = hit_record

    partner = make_approved_partner()
    record = service.run_periodic_review(partner, reviewer_id="agent-007")
    assert record.outcome == "escalated"
    assert partner.status == PartnerStatus.UNDER_REVIEW


def test_trigger_ad_hoc_review_requires_manual_action(service, mock_db):
    """
    Demonstrate that triggered reviews require a human to call the method.
    There is no automated event listener that does this.
    """
    partner = make_approved_partner()
    mock_db.get.return_value = partner

    record = service.trigger_ad_hoc_review(
        partner_id="p1",
        reason="Sanctions list update — possible name match",
        requested_by="compliance-team",
    )
    assert record.review_type == "triggered"
    assert partner.status == PartnerStatus.UNDER_REVIEW
    # But nothing in the codebase calls this automatically
