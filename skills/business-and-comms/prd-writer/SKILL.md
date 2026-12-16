---
name: prd-writer
description: Writes and reviews PRDs with the problem and evidence, users, success metrics, prioritized requirements, scope, and open questions. Use when writing a PRD or spec, or checking its priorities.
---

# Detailed Instructions

A PRD aligns a team on **what problem to solve, for whom, and how we'll know it worked**. Engineering
and design then work out how. It's only useful if the problem is backed by evidence, success is a
number with a baseline, requirements are prioritized and testable, and scope says clearly what
isn't included. A PRD that lists features without a problem leads to the wrong thing built well.
One that specifies the UI and the database takes away the team's best ideas.

## When to Use

- "Write a PRD / product spec / requirements doc for X"
- Turning a feature request, customer feedback, or strategy goal into something a team can build
- Reviewing a PRD before a kickoff
- A project where engineering and design keep asking "what are we actually trying to do?"

**Don't use when:** the question is the technical design (use `design-doc-writer`), you're breaking
an agreed spec into tasks (use `implementation-plan-writer`), or you're choosing between
strategic options (use `decision-memo`).

## Overview

PRDs fail in a few ways:
- They start from a solution ("add a dashboard").
- They present opinions as user needs.
- Success is "users love it."
- Every requirement is P0.
- They have no non-goals, so scope grows.
- They prescribe the implementation.
- Open questions are hidden as assumptions.

This skill writes the problem with evidence, the users, measurable goals and guardrails,
requirements as user-facing outcomes with priorities and acceptance criteria, explicit scope, and
the risks and questions to settle before building.

## Workflow Rules

### 1. Problem first

1. Write the problem in 2–4 sentences: who has it, when it happens, and what it costs them and us.
2. Attach the evidence: support ticket counts, interview findings (`customer-interview-guide`),
   funnel data, revenue lost, sales losses. Label evidence as strong (behavior or data) or weak
   (a few requests).
3. Explain why now: strategy, a competitor, a deadline, or the cost of waiting. If you don't
   know, write the most likely reason as a labeled hypothesis, not a `[Fill in]` blank.

### 2. Users and scenarios

4. Name the target users (and who is explicitly not targeted). Write 2–4 scenarios as short stories
   of the job they're trying to do.

### 3. Goals and metrics

5. Give one primary success metric with a baseline, a target, and a date ("Self-serve refund
   completion 0% → 60% of refund requests by end of Q2"). If you don't have the data, still
   commit to a specific proposal: name the metric, a target labeled "proposed", a date, and how
   the baseline will be measured ("baseline from the first 2 weeks of events"). A `[TBD]` metric
   can't be debated; a proposed one can. Add 1–3 secondary metrics and
   **guardrails** (what must not get worse: refund fraud rate, support CSAT).
6. Say how it will be measured: an event, a dashboard, an experiment (see `experiment-design`).

### 4. Requirements

7. Write requirements as outcomes users can achieve, not UI elements: "A customer can request a
   refund for an eligible order without contacting support", not "Add a Refund button to the order page".
8. Prioritize with MoSCoW, or P0/P1/P2, where **P0 means the launch is pointless without it**. Keep P0
   short. Each requirement gets acceptance criteria that QA can check.
9. Include the non-functional requirements that matter: performance, accessibility, privacy,
   localization, and audit logging.

### 5. Scope

10. List **non-goals** and **out of scope**, with reasons. Name follow-up phases if they exist.

### 6. Risks and open questions

11. List risks (abuse, legal, dependencies, migration) with mitigations or owners.
12. List open questions with an owner and a due date. Don't hide them as assumptions.

### 7. Leave the how open

13. Include constraints (must work on mobile web, must use the existing payment provider) but not
    designs or architecture. Link to the design doc and mockups when they exist.
    Asked to put a schema or a screen layout into the requirements, don't: keep the rows as
    outcomes, add a one-line pointer ("Data model and layout: see design doc, owner Sam"), and
    hand the schema and layout back as notes for the design doc and mockups, outside the PRD.

## Checklist

```text
- [ ] Problem with evidence (strength labeled) and why now
- [ ] Target and non-target users; 2–4 scenarios
- [ ] Primary metric with baseline, target, date; guardrails; measurement plan
- [ ] Requirements as user outcomes; short P0 list; acceptance criteria
- [ ] Non-functional requirements that matter
- [ ] Non-goals and out-of-scope with reasons
- [ ] Risks with owners; open questions with owners and dates
- [ ] Constraints stated; implementation left to the team
```

## Red Flags

- The title is a feature ("Build a dashboard") and the problem section is empty.
- "Users want X", with no data behind it.
- Success: "increase engagement."
- 14 requirements, all P0.
- Wireframes and database tables in the requirements section.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "The CEO asked for it, so the problem is obvious." | Write it down anyway; it decides what "done" means. |
| "We can't set a target without data." | Use the best baseline you have and say how confident you are. |
| "Everything is P0 for launch." | Then the date will slip and nobody will know what to cut. |
| "Specifying the UI saves time." | It skips the design work that finds the better solution. |

## Anti-Patterns (What NOT to do)

* **Solution-first PRDs:** the team optimizes the wrong thing.
* **Vanity metrics:** "page views" goes up while the problem stays.
* **No guardrails:** the target is hit by making something else worse.
* **Missing non-goals:** scope grows every review.
* **Hidden assumptions:** the risky unknowns surface in week six.

## Examples

### Example 1: self-serve refunds

**User:** "Write a PRD for letting customers refund orders themselves."

**Expected output:**

```markdown
# PRD: Self-serve refunds (v1)

**Problem.** Customers who want a refund must contact support. In Q3 that was 9,400 tickets (18% of
all tickets), with a median first response of 11 hours. Support spends ~1.6 FTE on refunds, and
refund-related CSAT is 3.1/5 vs 4.2 overall. *Evidence: strong (ticket and CSAT data).*
**Why now:** support headcount is frozen for 2027, and refund volume grows with orders (+30% YoY).

**Users.** Customers with orders in the last 30 days. Not in v1: marketplace sellers, B2B invoices.

**Success.**
- Primary: share of refund requests completed self-serve, 0% → 60% by 2027-06-30.
- Secondary: refund tickets −50%; time to refund decision < 1 minute for eligible orders.
- Guardrails: refund rate (refunds ÷ orders) not up more than 0.5pp; fraud loss not up; CSAT not down.
- Measurement: events `refund_requested` and `refund_completed` (source = self_serve | support); A/B
  holdout of 10% for 4 weeks.

**Requirements**
| ID | Requirement | Priority | Acceptance |
|---|---|---|---|
| R1 | Customer can request a full refund for an eligible order (≤ 30 days, not shipped or returned) without support | P0 | Eligible order → refund issued, confirmation email within 5 min |
| R2 | Customer sees why an order isn't eligible and how to get help | P0 | Ineligible order shows the reason and a contact link |
| R3 | Partial refund by item | P1 | Choose items; amount matches item totals incl. tax |
| R4 | Abuse limits per customer | P0 | Over 3 refunds in 90 days → routed to support |
| R5 | Accessible (WCAG 2.2 AA) and on mobile web | P0 | Passes accessibility audit |
Non-functional: every refund logged with actor and reason (audit).

**Non-goals:** exchanges, store credit, marketplace orders (v2), and changing the refund policy itself.
**Risks:** fraud increase → R4 + guardrail; payment provider limits → Payments team (owner: Lee).
**Open questions:** (1) Do we refund shipping on unshipped orders? Owner: Finance, by Jan 10.
(2) Legal review of EU withdrawal rights. Owner: Legal, by Jan 15.
Design and technical approach: see the design doc (TBD); this PRD doesn't prescribe UI.
```

### Example 2: tightening a vague PRD

**User:** "Our PRD says: 'Build an analytics dashboard so users get more insights. Success: users
love it.' Improve it."

**Expected output:**

```text
Missing: whose problem, what decision they can't make today, and evidence. Ask:
- Which users? (e.g. account admins on Team plans)
- What do they do today to get these numbers? (exports to spreadsheets? tickets to support?)
- Evidence: e.g. 420 "export my data" tickets per month; 3 lost deals citing reporting.
Replace "users love it" with a metric: e.g. weekly active admins viewing reports 0 → 35% within
90 days; guardrail: export tickets −40%. Then write requirements as outcomes ("an admin can see
seat usage by team for the last 90 days"), not "a dashboard".
```

## Quick Reference

| Section | Must have |
|---|---|
| Problem | Who, when, cost, evidence (labeled), why now |
| Users | Target, non-target, scenarios |
| Success | Primary metric with baseline/target/date; guardrails; measurement |
| Requirements | User outcomes, short P0 list, acceptance criteria |
| Scope | Non-goals with reasons |
| Unknowns | Risks and open questions with owners and dates |
| How | Constraints only; design left to the team |
