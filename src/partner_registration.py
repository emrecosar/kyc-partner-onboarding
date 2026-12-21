"""
Partner registration and onboarding orchestration.

This module handles the full onboarding flow:
  1. Create partner record
  2. Trigger identity verification
  3. Run sanctions/PEP screening
  4. Calculate initial risk score
  5. Set final partner status
"""

import uuid
from datetime import datetime

from .models import Partner, PartnerStatus, RiskLevel
from .identity_verification import IdentityVerificationService
from .sanctions_screening import SanctionsScreeningService
from .risk_scoring import RiskScoringEngine


class PartnerRegistrationService:
    def __init__(self, db, id_verification: IdentityVerificationService,
                 screening: SanctionsScreeningService,
                 risk_engine: RiskScoringEngine):
        self.db = db
        self.id_verification = id_verification
        self.screening = screening
        self.risk_engine = risk_engine

    def register(self, legal_name: str, registration_country: str,
                 business_type: str, contact_email: str,
                 registration_number: str, documents: list[str]) -> Partner:
        """
        Full onboarding flow. Returns the partner record after all checks complete.
        Raises RegistrationError if any hard-fail check fails.
        """
        partner = Partner(
            id=str(uuid.uuid4()),
            legal_name=legal_name,
            registration_country=registration_country,
            business_type=business_type,
            contact_email=contact_email,
            registration_number=registration_number,
        )
        self.db.save(partner)

        # Step 1: Identity & document verification
        verification = self.id_verification.verify(partner.id, documents)
        if verification.status.value in ("failed",):
            partner.status = PartnerStatus.REJECTED
            self.db.save(partner)
            raise RegistrationError(f"Identity verification failed for {partner.id}")

        # Step 2: Sanctions and PEP screening
        # NOTE: Screening runs ONCE at onboarding. There is no scheduled re-screening
        # and no event-driven re-screening. If a partner is later added to a sanctions
        # list, the system will not detect it until a manual audit or periodic review.
        screening_record = self.screening.screen(partner)
        if screening_record.result.value == "hit":
            partner.status = PartnerStatus.UNDER_REVIEW
            self.db.save(partner)
            # Requires manual review — does not auto-reject
            return partner

        # Step 3: Risk scoring
        risk = self.risk_engine.calculate(partner)
        partner.risk_level = risk.level

        # Step 4: Final approval
        if risk.level == RiskLevel.CRITICAL:
            partner.status = PartnerStatus.UNDER_REVIEW
        else:
            partner.status = PartnerStatus.APPROVED
            partner.onboarded_at = datetime.utcnow()

        self.db.save(partner)
        return partner

    def approve_manual_review(self, partner_id: str, agent_id: str, notes: str = "") -> Partner:
        """
        Manually approve a partner that was flagged for review.
        Called by compliance agents after reviewing sanctions hits or high-risk scores.
        """
        partner = self.db.get(partner_id)
        if partner.status != PartnerStatus.UNDER_REVIEW:
            raise ValueError(f"Partner {partner_id} is not under review")

        partner.status = PartnerStatus.APPROVED
        partner.onboarded_at = datetime.utcnow()
        partner.updated_at = datetime.utcnow()
        self.db.save(partner)

        # NOTE: We save the approval, but we don't record WHY the reviewer approved
        # despite a sanctions hit. The override decision is not auditable in a structured way.
        # This is a regulatory gap — PSD2 Article 85 and AMLD5 require documented audit trails
        # for manual overrides of automated compliance decisions.

        return partner


class RegistrationError(Exception):
    pass
