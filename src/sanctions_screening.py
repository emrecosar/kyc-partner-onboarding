"""
Sanctions and PEP (Politically Exposed Person) screening.

Integrates with a ComplyAdvantage-style provider to screen partners
against global sanctions lists, PEP databases, and adverse media.

Current limitations (known gaps):
- Screening only runs at onboarding time
- No continuous monitoring subscription is set up after onboarding
- No event-driven re-screening when a partner's risk profile changes
- PEP relationship data is returned but not stored against the risk model
"""

from datetime import datetime
from .models import Partner, SanctionsScreeningRecord, ScreeningResult


# Sanctions lists we screen against
SCREENING_LISTS = [
    "UN_CONSOLIDATED",       # UN Security Council sanctions
    "EU_FINANCIAL_SANCTIONS", # EU consolidated list
    "OFAC_SDN",              # US Treasury SDN list
    "PEP_GLOBAL",            # Politically Exposed Persons
    "ADVERSE_MEDIA",         # Negative news screening
]


class SanctionsScreeningService:
    def __init__(self, db, provider_client=None):
        self.db = db
        self.provider = provider_client

    def screen(self, partner: Partner) -> SanctionsScreeningRecord:
        """
        Run sanctions and PEP screening at onboarding time.

        NOTE: This is a one-shot check. The system does not set up ongoing monitoring.
        If the partner or their UBOs are added to a sanctions list after this point,
        the system will not detect it.
        """
        result = self._call_provider(partner)

        record = SanctionsScreeningRecord(
            partner_id=partner.id,
            result=result["status"],
            screened_at=datetime.utcnow(),
            provider="ComplyAdvantage",
            match_details=result.get("matches"),
        )
        self.db.save(record)

        # NOTE: If result includes PEP matches, we surface them here
        # but do NOT feed that into the risk score calculation.
        # The risk engine runs independently and has no PEP input.
        if result.get("pep_matches"):
            # TODO: pass PEP flag to risk scoring — currently not wired up
            pass

        return record

    def override_hit(self, partner_id: str, record_id: str,
                     reviewer_id: str, reason: str) -> SanctionsScreeningRecord:
        """
        Mark a sanctions hit as a false positive after manual review.

        NOTE: We store that it was overridden and by whom, but the `reason`
        field is free text and not structured — it cannot be used for
        audit reporting or regulatory evidence without manual extraction.
        """
        record = self.db.get_screening_record(record_id)
        record.result = ScreeningResult.FALSE_POSITIVE
        record.reviewed_by = reviewer_id
        # reason is not persisted to a structured field — only in notes
        # This is the audit trail gap
        self.db.save(record)
        return record

    def get_screening_history(self, partner_id: str) -> list[SanctionsScreeningRecord]:
        """Return all screening records for a partner, ordered by date."""
        return self.db.query_screening_records(partner_id)

    def _call_provider(self, partner: Partner) -> dict:
        """Mock ComplyAdvantage-style provider."""
        if self.provider:
            return self.provider.screen(
                name=partner.legal_name,
                country=partner.registration_country,
                lists=SCREENING_LISTS,
            )
        # Default mock: clear result
        return {"status": ScreeningResult.CLEAR, "matches": None, "pep_matches": None}
