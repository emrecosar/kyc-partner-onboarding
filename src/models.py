"""
Core data models for the KYC Partner Onboarding system.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional


class PartnerStatus(str, Enum):
    PENDING = "pending"
    UNDER_REVIEW = "under_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    SUSPENDED = "suspended"


class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class VerificationStatus(str, Enum):
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    PASSED = "passed"
    FAILED = "failed"
    MANUAL_REVIEW = "manual_review"


class ScreeningResult(str, Enum):
    CLEAR = "clear"
    HIT = "hit"
    FALSE_POSITIVE = "false_positive"
    PENDING = "pending"


@dataclass
class Partner:
    id: str
    legal_name: str
    registration_country: str
    business_type: str
    contact_email: str
    registration_number: str
    status: PartnerStatus = PartnerStatus.PENDING
    risk_level: RiskLevel = RiskLevel.MEDIUM
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    # Onboarding timestamps
    onboarded_at: Optional[datetime] = None
    # NOTE: No field tracking when screening was last run.
    # Screening only happens at onboarding time — there is no mechanism
    # to trigger re-screening based on external events.


@dataclass
class IdentityVerification:
    partner_id: str
    status: VerificationStatus
    documents_submitted: list[str]
    verified_at: Optional[datetime] = None
    verified_by: Optional[str] = None  # "system" or agent ID
    notes: str = ""


@dataclass
class SanctionsScreeningRecord:
    partner_id: str
    result: ScreeningResult
    screened_at: datetime = field(default_factory=datetime.utcnow)
    provider: str = "ComplyAdvantage"
    match_details: Optional[dict] = None
    reviewed_by: Optional[str] = None
    # NOTE: No audit trail for why a HIT was marked as FALSE_POSITIVE.
    # If a reviewer overrides a hit, we lose the reasoning and the reviewer identity
    # in any structured, queryable form.


@dataclass
class RiskScore:
    partner_id: str
    score: int  # 0-100
    level: RiskLevel
    factors: dict  # e.g. {"country_risk": 30, "business_type_risk": 20, ...}
    calculated_at: datetime = field(default_factory=datetime.utcnow)
    # NOTE: factors do not include PEP (Politically Exposed Person) relationship scoring.
    # A partner can be low-risk on paper but have a PEP as UBO — this is not captured.


@dataclass
class ReviewRecord:
    partner_id: str
    review_type: str  # "onboarding", "periodic", "triggered"
    outcome: str  # "approved", "escalated", "rejected"
    reviewed_by: str
    reviewed_at: datetime = field(default_factory=datetime.utcnow)
    notes: str = ""
    # NOTE: review_type "triggered" is defined here as a future concept but
    # there is no logic in the system that creates triggered reviews.
    # All reviews are either onboarding or periodic (scheduled batch).
