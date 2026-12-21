# Welcome, Meryem 👋

This is a short introduction before you start the exercise. It covers two things:
1. What OpenSpec is and why it matters for PMs
2. What a "skill" is and which ones you'll use today

---

## What is OpenSpec?

You know how writing a PRD sometimes feels disconnected from the actual engineering work? You write requirements, the team reads them, and somewhere between your document and the first sprint, things get lost — edge cases nobody thought of, assumptions that contradict existing code, scope that quietly expands.

**OpenSpec is a workflow that closes that gap.** It sits between your product thinking and the engineering work, and it uses AI to bridge the two.

Here's the core idea: before anyone writes a single line of code, the AI reads the existing codebase and helps you write a spec that is *technically grounded*. Not just "what should this feature do" — but "what should this feature do, given what already exists, what the constraints are, and what edge cases will come up."

The result is a set of structured documents that the development team (or an AI coding agent) can pick up and implement directly — without the usual back-and-forth of "what did you mean by this?"

### The 5-phase loop

```
Explore → Propose → Review → Apply → Archive
```

| Phase | Who does it | What happens |
|-------|-------------|--------------|
| **Explore** | You + AI | You describe the feature. AI reads the codebase and asks you informed questions. Edge cases surface here, not during sprint. |
| **Propose** | AI | AI writes the formal artifacts: a proposal, specs, and a task list for engineers. |
| **Review** | You | You read and correct the plan in plain language. Cheap to change — no code has been touched yet. |
| **Apply** | AI / Engineers | The plan gets implemented, task by task. Progress is tracked in checkboxes. |
| **Archive** | AI | Completed specs merge into the main spec library. The change is timestamped and stored. |

Today you'll go through **Explore** and **Propose**. That's the PM half of the loop — and the most important one.

---

## What is a "skill"?

In this setup, **a skill is a slash command you type in the terminal** that tells the AI what mode to operate in.

Think of it like selecting a template, except the AI actually follows a structured process rather than just filling in blanks. Each skill has a name, and you invoke it by typing `/skill-name` followed by your input.

You don't need to know what's inside the skill — just what it does and when to use it.

---

## Your skills for this exercise

### `/brainstorm-prd`
**Use this to start.** This is your main skill for today.

It opens a structured conversation where the AI acts as your technical co-pilot. You describe a feature idea, and it will:
- Ask you questions to sharpen the requirements (regulatory driver, user segment, success metrics, edge cases)
- Read the existing codebase to flag what's technically possible, what's not, and what would be affected
- Surface the edge cases you haven't thought of yet — the ones that usually show up mid-sprint

At the end, it produces three documents:
- `proposal.md` — the *why* and *what*, written for stakeholders
- `specs/` — testable requirements, written for engineers
- `tasks.md` — a checklist the development team (or AI) can execute directly

**How to use it:**
```
/brainstorm-prd I want to add automated event-driven partner re-review
```
Or just start with your own feature idea — anything you'd normally write a PRD for.

---

## What you're working with

The codebase in this exercise is a simplified **Partner KYC Onboarding System** — a platform that handles partner registration, identity verification, sanctions screening, and risk scoring. It's a fictional system, but it's built in your domain.

The AI has read this codebase before you start. So when you describe a feature, it won't just respond to your words — it will respond to your words *in the context of what already exists*. That's what makes the edge cases real.

---

## Ready?

Open a terminal, navigate to the project folder, and type:

```
claude
```

Then use `/brainstorm-prd` to begin.

If you get stuck at any point, just describe what you're trying to do in plain English — the AI will guide you.
