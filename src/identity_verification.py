"""
Identity and document verification for partner onboarding.

Handles:
- Business registration document validation
- UBO (Ultimate Beneficial Owner) identity checks
- Legal entity verification via mock external provider
"""

from datetime import datetime
from .models import IdentityVerification, VerificationStatus


# Documents required depending on business type
REQUIRED_DOCUMENTS = {
    "sole_trader": ["national_id", "proof_of_address"],
    "limited_company": ["certificate_of_incorporation", "ubo_declaration", "proof_of_address"],
    "partnership": ["partnership_agreement", "ubo_declaration", "proof_of_address"],
    "ngo": ["ngo_registration", "ubo_declaration", "proof_of_address"],
}


class IdentityVerificationService:
    def __init__(self, db, provider_client=None):
        self.db = db
        self.provider = provider_client  # Mocked external provider (e.g. Onfido, Sumsub)

    def verify(self, partner_id: str, documents: list[str],
               business_type: str = "limited_company") -> IdentityVerification:
        """
        Validate that all required documents are present and pass basic format checks.
        In production this would call an external provider for document authenticity.
        """
        required = REQUIRED_DOCUMENTS.get(business_type, [])
        missing = [doc for doc in required if doc not in documents]

        if missing:
            record = IdentityVerification(
                partner_id=partner_id,
                status=VerificationStatus.FAILED,
                documents_submitted=documents,
                notes=f"Missing required documents: {', '.join(missing)}",
            )
            self.db.save(record)
            return record

        # Mock external provider call
        provider_result = self._call_provider(partner_id, documents)

        if provider_result["status"] == "passed":
            record = IdentityVerification(
                partner_id=partner_id,
                status=VerificationStatus.PASSED,
                documents_submitted=documents,
                verified_at=datetime.utcnow(),
                verified_by="system",
            )
        elif provider_result["status"] == "manual_review":
            record = IdentityVerification(
                partner_id=partner_id,
                status=VerificationStatus.MANUAL_REVIEW,
                documents_submitted=documents,
                notes=provider_result.get("reason", ""),
            )
        else:
            record = IdentityVerification(
                partner_id=partner_id,
                status=VerificationStatus.FAILED,
                documents_submitted=documents,
                notes=provider_result.get("reason", "Provider rejected documents"),
            )

        self.db.save(record)
        return record

    def _call_provider(self, partner_id: str, documents: list[str]) -> dict:
        """Mock external verification provider."""
        if self.provider:
            return self.provider.verify(partner_id, documents)
        # Default mock: always pass
        return {"status": "passed"}
