"""
Risk scoring engine for partner onboarding and periodic review.

Calculates a composite risk score (0-100) based on:
- Country risk (FATF lists, EU high-risk third countries)
- Business type risk
- Transaction volume and type
- Adverse screening results

Known gaps:
- PEP (Politically Exposed Person) relationship is NOT factored in
- Score is calculated once at onboarding; no recalculation on profile changes
- No event-based triggers to recalculate when external risk signals change
"""

from .models import Partner, RiskScore, RiskLevel


# Country risk weights based on FATF grey/black list status
COUNTRY_RISK_SCORES = {
    "NL": 5, "DE": 5, "FR": 8, "GB": 8,
    "TR": 25,  # FATF grey list
    "PK": 30,  # FATF grey list
    "IR": 90,  # FATF black list (call to action)
    "KP": 95,  # FATF black list
    "RU": 50,  # High geopolitical risk
    # Default for unknown countries
    "_DEFAULT": 30,
}

BUSINESS_TYPE_RISK_SCORES = {
    "sole_trader": 15,
    "limited_company": 10,
    "partnership": 20,
    "ngo": 25,         # Higher due to potential for fund misuse
    "money_services": 40,  # Highest — inherently high-risk business
    "_DEFAULT": 20,
}


class RiskScoringEngine:
    def __init__(self, db):
        self.db = db

    def calculate(self, partner: Partner, additional_factors: dict = None) -> RiskScore:
        """
        Calculate composite risk score for a partner.

        NOTE: Does not accept or use PEP data. Even if a UBO is a Politically
        Exposed Person, this engine will not adjust the score. The PEP flag
        from sanctions screening is not wired into this calculation.
        """
        factors = {}

        # Country risk
        country_score = COUNTRY_RISK_SCORES.get(
            partner.registration_country,
            COUNTRY_RISK_SCORES["_DEFAULT"]
        )
        factors["country_risk"] = country_score

        # Business type risk
        biz_score = BUSINESS_TYPE_RISK_SCORES.get(
            partner.business_type,
            BUSINESS_TYPE_RISK_SCORES["_DEFAULT"]
        )
        factors["business_type_risk"] = biz_score

        # Additional factors passed in (e.g. from manual review notes)
        if additional_factors:
            factors.update(additional_factors)

        # NOTE: PEP relationship factor is intentionally absent here.
        # A partner with a PEP UBO scores the same as one without.
        # This is a gap — PEP relationships should add 20-40 points.

        composite = self._weighted_composite(factors)
        level = self._score_to_level(composite)

        risk = RiskScore(
            partner_id=partner.id,
            score=composite,
            level=level,
            factors=factors,
        )
        self.db.save(risk)
        return risk

    def _weighted_composite(self, factors: dict) -> int:
        """Simple weighted average. Weights sum to 1.0."""
        weights = {
            "country_risk": 0.45,
            "business_type_risk": 0.35,
            # Other factors share remaining 0.20
        }
        total = 0.0
        remaining_weight = 1.0 - sum(weights.get(k, 0) for k in factors)
        other_keys = [k for k in factors if k not in weights]
        per_other = (remaining_weight / len(other_keys)) if other_keys else 0

        for key, value in factors.items():
            weight = weights.get(key, per_other)
            total += value * weight

        return min(100, int(total))

    def _score_to_level(self, score: int) -> RiskLevel:
        if score < 25:
            return RiskLevel.LOW
        elif score < 50:
            return RiskLevel.MEDIUM
        elif score < 75:
            return RiskLevel.HIGH
        else:
            return RiskLevel.CRITICAL
