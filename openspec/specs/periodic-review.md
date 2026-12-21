# Spec: Periodic Partner Review

**Status:** Active  
**Version:** 1.0  
**Last updated:** 2024-09-01  

## Purpose

Define requirements for recurring partner reviews after initial onboarding.

## Scope

Applies to all partners in `APPROVED` status.

## Requirements

### REQ-PR-001: Review frequency
- LOW and MEDIUM risk partners: annual review (every 365 days).
- HIGH risk partners: quarterly review (every 90 days).
- CRITICAL risk partners: monthly review (every 30 days).

### REQ-PR-002: Review content
- Each periodic review must include:
  - Re-run of sanctions and PEP screening
  - Recalculation of risk score
  - Update of partner status if score or screening result has changed

### REQ-PR-003: Scheduling
- Reviews are scheduled as a batch job. The system identifies partners due for review based on last review date and risk level.
- No real-time or event-based scheduling exists.

### REQ-PR-004: Outcomes
- If new screening hit: partner placed in `UNDER_REVIEW` for manual assessment.
- If risk level escalates to CRITICAL: partner placed in `UNDER_REVIEW`.
- Otherwise: partner remains `APPROVED` with updated review record.

## Known limitations

- **No event-driven triggers**: Reviews are entirely time-based. External events (sanctions list updates, transaction anomalies, PEP status changes) do not automatically trigger a review.
- **No continuous monitoring**: Unlike providers offering monitoring subscriptions, this system does not subscribe to real-time alerts from the screening provider.
- **PSD2/EBA compliance gap**: EBA guidelines on ML/TF risk management require re-assessment when risk indicators change materially. The current implementation does not meet this requirement for event-based changes.

## Regulatory references

- PSD2 Article 13: Ongoing monitoring requirements
- AMLD5 Article 18: Enhanced due diligence for high-risk third countries
- EBA/GL/2021/02: Guidelines on internal governance and risk management
