# OpenSpec for Product Managers: From PRD to Parallel AI Delivery

Read this before you start the demo in `kyc-partner-onboarding`. It takes about 10 minutes.

Source: http://openspec.dev/docs/skills

## What OpenSpec is

OpenSpec is a plan-first workflow for AI agents. Before an agent writes any code, it writes a short plan as plain markdown files: why, what changes, the requirements, and a task checklist. A person reviews the plan, then the agent (or the engineering team) carries it out. When the work is finished, the plan is merged into a growing set of specs that describe how the product works today.

For a PM, this is the PRD workflow with two differences:

1. **The AI reads the codebase while you write the PRD.** Its questions and edge cases come from what actually exists, not from general knowledge. "The current screening only runs at onboarding, so this requirement can't work as written" comes up in the brainstorm, not in sprint three.
2. **The PRD is the input the engineers and agents build from.** Requirements become testable statements and the task list becomes the delivery checklist. There is no separate translation step.

It maps to how you already work:

| PM work you know | OpenSpec equivalent |
|---|---|
| Discovery, stakeholder interviews | Explore |
| PRD / one-pager | `proposal.md` |
| Acceptance criteria | Requirements with scenarios in `specs/` |
| Technical approach from the tech lead | `design.md` |
| Epics and tickets | `tasks.md` |
| Sign-off round | Review |
| Delivery | Apply |
| Release notes, updating product documentation | Archive |

## The 5-phase loop

```
Explore → Propose → Review → Apply → Archive
```

| Phase | Who does it | What happens |
|---|---|---|
| **Explore** | You + AI | You describe the problem. The AI reads the code and asks informed questions. Edge cases surface here. |
| **Propose** | AI | The AI writes the change folder: proposal, specs, design notes, tasks. No code yet. |
| **Review** | You (+ compliance, tech lead) | You correct the plan in plain language. This is the cheapest point to change your mind. |
| **Apply** | AI agents / engineers | The work gets done task by task, ticking `- [ ]` → `- [x]` in `tasks.md`. |
| **Archive** | AI | The change's requirements merge into the main specs. The change folder is stored with a date. Nothing is deleted. |

Your highest-impact work is in Explore and Review.

## The skills

A skill is a reusable instruction pack the AI loads, invoked like a slash command. In Claude Code you type `/openspec-propose`, and in Codex `$openspec-propose`.

**Core skills:**

| Skill | What it does | When a PM uses it |
|---|---|---|
| `openspec-explore` | Thinks the idea through with you. Writes nothing unless you ask. | Discovery: "What are the risks of adding continuous screening?" |
| `openspec-propose` | Creates the full change folder. Makes no code changes. | When you're ready to write the PRD |
| `openspec-update-change` | Revises the plan and checks it stays consistent. | After feedback from compliance or the tech lead |
| `openspec-apply-change` | Implements the tasks and ticks the checklist. | Usually engineers or agents run it, not you |
| `openspec-sync-specs` | Merges a change's requirements into the main specs. | Keeping product documentation current |
| `openspec-archive-change` | Files the finished change under `archive/YYYY-MM-DD-name/`. | When the feature has shipped |

**Optional skills:** `openspec-verify-change` scores the finished work against the plan for completeness, correctness and coherence. It works as a PM acceptance check: did we build what we specified? `openspec-bulk-archive-change` closes several changes at once. The `openspec` router is always installed: ask it "what's next on add-continuous-screening?" and it hands off to the right skill.

**The folder it maintains:**

```
openspec/
├── config.yaml                 product context for the AI
├── specs/                      how the product works today, one folder per capability
│   └── periodic-review/spec.md
└── changes/
    ├── add-continuous-screening/
    │   ├── proposal.md         why and what (for stakeholders)
    │   ├── specs/              requirement changes (for engineers and QA)
    │   ├── design.md           technical decisions (when needed)
    │   └── tasks.md            delivery checklist
    └── archive/
```

Every requirement needs at least one scenario. That's an acceptance criterion written as a test:

```markdown
### Requirement: Re-review on sanctions list update
The system MUST trigger an ad-hoc review when an approved partner matches a newly added sanctions entry.

#### Scenario: New match on an approved partner
- GIVEN an APPROVED partner with no prior hits
- WHEN the screening provider reports a new match
- THEN the partner moves to UNDER_REVIEW within 24 hours
- AND the trigger reason is recorded in the audit log
```

## Fan-out: running several workstreams in parallel

OpenSpec doesn't have several agents edit the same change at once. To fan out, you **split the initiative into several independent changes**, each with its own folder and checklist, and **run one agent session per change in parallel**. The shared `specs/` folder keeps all the agents consistent. When they finish, `openspec-verify-change` checks each one and `openspec-bulk-archive-change` merges them back.

As a PM, the splitting is your call. It's the same skill as slicing an epic: each change should be shippable and testable on its own, with as little overlap as possible.

## Worked example: the KYC demo repo

The `kyc-partner-onboarding` repo is a small fictional partner KYC system with four regulatory gaps built in:

1. Sanctions screening runs only at onboarding, with no continuous monitoring.
2. Manual overrides record who made them but not a structured reason, so there's no proper audit trail.
3. PEP data isn't used in the risk score.
4. Reviews are only time-based. Events such as a sanctions list update don't trigger anything.

### Step 1: Explore and Propose (today's exercise)

In the demo you use `/brainstorm-prd`. It's a PM-focused version of Explore + Propose that asks about the regulatory driver, partner segment, success metrics and edge cases before writing anything.

```bash
cd kyc-partner-onboarding
claude
```
```
/brainstorm-prd I want to add automated event-driven partner re-review
```

Answer its questions as you would in a real discovery session. Notice when it points at existing code and challenges an assumption. At the end it writes `openspec/changes/<feature>/` with `proposal.md`, `specs/` and `tasks.md`.

> The demo follows OpenSpec's folder layout but uses a simpler requirements format (`REQ-...` items) and doesn't need the OpenSpec CLI. The real tool works the same way, with the skills described above.

### Step 2: Review

Read `proposal.md` first, then `specs/`, then `tasks.md`. Check these questions:

- Is the regulatory driver stated correctly?
- Is anything in scope that should be out of scope?
- Can every requirement be tested? Does every one have a clear pass/fail?
- Would compliance sign off on this?

Edit the files directly or tell the AI what to change. With real OpenSpec, that's `openspec-update-change`.

### Step 3: Fan out (how this scales in real work)

Suppose the brainstorm shows that "event-driven re-review" depends on the other gaps. Instead of one large PRD, you slice it into four changes:

| Change | Scope | Depends on |
|---|---|---|
| `add-override-audit-trail` | Structured reason, reviewer, and timestamp for every manual decision | — |
| `add-pep-to-risk-score` | PEP status of UBOs feeds the risk engine | — |
| `add-continuous-screening` | Subscribe to provider alerts and listen for list updates | — |
| `add-event-driven-re-review` | Alerts and ownership changes trigger an ad-hoc review | Continuous screening, audit trail |

The first three are independent, so three agent sessions (or three engineers with agents) run `apply` on them **in parallel**. The fourth starts when its dependencies are done. Your role during delivery:

- **Unblock decisions:** the agents' open questions come back as edits to the spec, not as Slack threads.
- **Accept the work:** run `openspec-verify-change` on each change and read its scorecard. "Requirement 3 has no test" is a reason not to accept.
- **Close the loop:** once everything is verified, run `openspec-bulk-archive-change`. `openspec/specs/` now describes the new behavior, and that becomes your product documentation.

### Step 4: Next iteration

When an auditor or stakeholder asks for a change, start a new change such as `extend-audit-retention-to-10-years`. The archive becomes your decision log: what changed, when and why, linked to the code that implemented it.

## Why this matters for a PM

- **Fewer surprises mid-sprint:** edge cases come up in Explore because the AI has read the code.
- **One source of truth:** the PRD, acceptance criteria and delivery checklist sit in one place and stay in sync.
- **Parallel delivery without losing control:** agents can work in parallel, but every one of them builds from the spec you approved.
- **Audit-ready by default:** in a regulated domain, a dated record of every requirement change and its rationale is valuable in itself.

## Ready?

Open the demo repo, start `claude`, and type:

```
/brainstorm-prd I want to add automated event-driven partner re-review
```

If you get stuck, describe what you're trying to do in plain English and the AI will guide you.
