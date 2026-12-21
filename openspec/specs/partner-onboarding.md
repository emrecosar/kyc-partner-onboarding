# Spec: Partner Onboarding Flow

**Status:** Active  
**Version:** 1.2  
**Last updated:** 2024-09-01  

## Purpose

Define the requirements for the partner KYC onboarding process, covering registration, identity verification, sanctions screening, and risk scoring.

## Scope

Applies to all new partner registrations. Does not cover ongoing monitoring or periodic review (see `periodic-review.md`).

## Requirements

### REQ-001: Document collection
- System must collect all documents required for the partner's business type before proceeding.
- Required documents are defined in `identity_verification.py::REQUIRED_DOCUMENTS`.

### REQ-002: Identity verification
- All submitted documents must be verified against an external provider before onboarding completes.
- If verification fails, the partner is rejected.
- If verification requires manual review, the partner is placed in `UNDER_REVIEW` status.

### REQ-003: Sanctions and PEP screening
- Every partner must be screened against: UN Consolidated, EU Financial Sanctions, OFAC SDN, PEP Global, Adverse Media.
- Screening runs once at onboarding.
- A `HIT` result places the partner in `UNDER_REVIEW` status for manual assessment.
- A `CLEAR` result allows onboarding to continue.

### REQ-004: Risk scoring
- A composite risk score (0–100) must be calculated based on country risk and business type risk.
- Score determines initial risk level: LOW / MEDIUM / HIGH / CRITICAL.
- CRITICAL risk level requires manual review before final approval.

### REQ-005: Approval
- Partners with score < 75 and no screening hits are auto-approved.
- All others require manual approval by a compliance agent.

## Out of scope (current version)

- Re-screening after onboarding
- Event-driven review triggers
- PEP relationship weighting in risk score
- Audit trail for manual override decisions
