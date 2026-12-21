# CLAUDE.md — Agent Instructions

## What this codebase is

A simplified **Partner KYC Onboarding System** — a backend service that handles partner registration, identity verification, sanctions/PEP screening, and risk scoring.

This is a demo codebase for learning purposes. It is realistic in structure and domain logic but intentionally simplified.

## Domain context

- **KYC** = Know Your Customer — regulatory requirement to verify the identity and risk profile of business partners before onboarding
- **AML** = Anti-Money Laundering — a set of regulations (AMLD5, PSD2, EBA guidelines) that require ongoing monitoring and risk assessment
- **PEP** = Politically Exposed Person — someone who holds or has held a prominent public position; higher risk for corruption/money laundering
- **Sanctions screening** = checking names against international watchlists (UN, EU, OFAC) to identify sanctioned entities
- **UBO** = Ultimate Beneficial Owner — the natural person(s) who ultimately own or control a company

## Codebase structure

```
src/
  models.py              — Data models: Partner, RiskScore, SanctionsScreeningRecord, etc.
  partner_registration.py — Onboarding orchestration (registration → verification → screening → scoring)
  identity_verification.py — Document validation + mock external provider
  sanctions_screening.py  — Sanctions/PEP screening via mock ComplyAdvantage integration
  risk_scoring.py         — Composite risk score engine (country + business type)
  review_workflow.py      — Periodic review scheduling and execution

tests/
  test_risk_scoring.py
  test_review_workflow.py

openspec/
  specs/                 — Current system specs (what the system does today)
  changes/               — Proposed changes (created during OpenSpec workflow)
```

## Known gaps in the current system

These are intentional limitations baked into the codebase — they are real regulatory gaps that a PM or compliance team would want to address:

1. **No continuous screening** — `sanctions_screening.py::screen()` runs once at onboarding. There is no ongoing monitoring subscription, no webhook listener, and no scheduled re-screening between periodic reviews.

2. **No audit trail for manual overrides** — `sanctions_screening.py::override_hit()` stores who overrode a hit but not *why* in a structured way. `partner_registration.py::approve_manual_review()` has the same gap. This is a regulatory compliance issue (AMLD5, PSD2).

3. **PEP not factored into risk score** — `risk_scoring.py::calculate()` has no PEP input. The PEP data returned by screening is surfaced but not wired into the risk engine. A partner with a PEP UBO scores the same as one without.

4. **No event-driven re-review** — `review_workflow.py::trigger_ad_hoc_review()` exists but is never called automatically. All reviews are time-based batches. There is no mechanism to trigger a review when: a sanctions list is updated, a transaction anomaly is detected, or a partner's ownership structure changes.

## How to work with this codebase

When a user describes a feature with `/brainstorm-prd`, read the relevant source files before asking clarifying questions. The gaps listed above are the most likely starting points for new feature work.

Artifacts from the brainstorm process go in `openspec/changes/<feature-name>/`:
- `proposal.md`
- `specs/`
- `tasks.md`
