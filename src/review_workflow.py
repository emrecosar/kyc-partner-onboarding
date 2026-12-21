"""
Partner review workflow — periodic review scheduling and execution.

This module handles:
- Scheduling periodic reviews (annual by default, quarterly for high-risk)
- Running the review checklist
- Updating partner status based on review outcome

What is NOT here (known gaps):
- Event-driven re-review: there is no mechanism to trigger a review when
  an external event occurs (e.g. new sanctions list publication, partner
  transaction anomaly, PEP status change, ownership structure change).
- All reviews are scheduled in advance as a batch job. If something changes
  between scheduled reviews, it won't be caught until the next cycle.
- PSD2 Article 13 and EBA guidelines require re-assessment when risk indicators
  change — the current system only does time-based, not event-based review.
"""

from datetime import datetime, timedelta
from .models import Partner, ReviewRecord, RiskLevel, PartnerStatus


# How often to review partners, by risk level
REVIEW_INTERVALS_DAYS = {
    RiskLevel.LOW: 365,       # Annual
    RiskLevel.MEDIUM: 365,    # Annual
    RiskLevel.HIGH: 90,       # Quarterly
    RiskLevel.CRITICAL: 30,   # Monthly
}


class ReviewWorkflowService:
    def __init__(self, db, screening_service, risk_engine):
        self.db = db
        self.screening = screening_service
        self.risk_engine = risk_engine

    def get_partners_due_for_review(self, as_of: datetime = None) -> list[Partner]:
        """
        Return all approved partners whose next scheduled review is due.

        NOTE: This is purely time-based. It does not account for event signals
        like sanctions list updates, transaction monitoring alerts, or
        changes to partner ownership structure.
        """
        as_of = as_of or datetime.utcnow()
        all_partners = self.db.list_approved_partners()
        due = []

        for partner in all_partners:
            last_review = self._get_last_review_date(partner.id)
            interval = REVIEW_INTERVALS_DAYS[partner.risk_level]
            next_review_date = last_review + timedelta(days=interval)

            if as_of >= next_review_date:
                due.append(partner)

        return due

    def run_periodic_review(self, partner: Partner, reviewer_id: str) -> ReviewRecord:
        """
        Execute a full periodic review:
        1. Re-run sanctions screening
        2. Recalculate risk score
        3. Update partner status
        """
        # Re-run screening
        screening_result = self.screening.screen(partner)

        if screening_result.result.value == "hit":
            partner.status = PartnerStatus.UNDER_REVIEW
            self.db.save(partner)
            outcome = "escalated"
        else:
            # Recalculate risk
            new_risk = self.risk_engine.calculate(partner)
            partner.risk_level = new_risk.level

            if new_risk.level == RiskLevel.CRITICAL:
                partner.status = PartnerStatus.UNDER_REVIEW
                outcome = "escalated"
            else:
                partner.status = PartnerStatus.APPROVED
                outcome = "approved"

            self.db.save(partner)

        record = ReviewRecord(
            partner_id=partner.id,
            review_type="periodic",
            outcome=outcome,
            reviewed_by=reviewer_id,
        )
        self.db.save(record)
        return record

    def trigger_ad_hoc_review(self, partner_id: str, reason: str,
                               requested_by: str) -> ReviewRecord:
        """
        Manually trigger an out-of-cycle review.

        NOTE: This exists as a manual escape hatch but is NOT called automatically
        by any part of the system. There are no event listeners or webhooks that
        would call this. It requires a human to notice something and act.

        A proper event-driven implementation would have this called by:
        - A sanctions list change webhook from ComplyAdvantage
        - A transaction monitoring alert from the payments system
        - A PEP status change notification
        - An ownership structure change submitted via the partner portal
        """
        partner = self.db.get(partner_id)
        partner.status = PartnerStatus.UNDER_REVIEW
        self.db.save(partner)

        record = ReviewRecord(
            partner_id=partner_id,
            review_type="triggered",
            outcome="pending",
            reviewed_by=requested_by,
            notes=f"Ad hoc review triggered: {reason}",
        )
        self.db.save(record)
        return record

    def _get_last_review_date(self, partner_id: str) -> datetime:
        """Return date of last review, or onboarding date if no reviews yet."""
        reviews = self.db.list_reviews(partner_id)
        if reviews:
            return max(r.reviewed_at for r in reviews)
        partner = self.db.get(partner_id)
        return partner.onboarded_at or partner.created_at
