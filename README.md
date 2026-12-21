# KYC Partner Onboarding System

A simplified partner KYC onboarding service used as a demo for AI-assisted spec-driven development.

**Domain:** Partner registration, identity verification, sanctions/PEP screening, risk scoring, periodic review.

---

## For Meryem

Before you start, read [`intro-for-meryem.md`](intro-for-meryem.md) — it explains what you're about to do and how to use the AI skill.

Then come back here and follow the steps below.

---

## Getting started

You need [Claude Code](https://claude.ai/code) installed. Then:

```bash
# 1. Open this folder in your terminal
cd kyc-partner-onboarding

# 2. Start Claude Code
claude

# 3. Use the brainstorm skill
/brainstorm-prd I want to add automated event-driven partner re-review
```

The AI will read the codebase, ask you a few questions, and produce a full spec.

---

## What's in this repo

```
src/                    — The KYC backend service (Python)
  models.py             — Data models
  partner_registration.py
  identity_verification.py
  sanctions_screening.py
  risk_scoring.py
  review_workflow.py

tests/                  — Unit tests

openspec/
  specs/                — Current system specs (what exists today)
  changes/              — New specs produced during brainstorming sessions

.claude/commands/
  brainstorm-prd.md     — The AI skill you'll use

CLAUDE.md               — Instructions for the AI (read this for context on known gaps)
```

---

## Codebase overview

The system handles:

1. **Partner registration** — collect documents, verify identity, screen for sanctions
2. **Risk scoring** — composite score based on country and business type
3. **Periodic review** — scheduled re-screening and re-scoring for active partners

It is intentionally incomplete in a few places — those gaps are what the demo is designed to surface.
