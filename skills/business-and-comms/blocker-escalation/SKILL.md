---
name: blocker-escalation
description: Writes or tightens escalations for a stalled blocker, leading with one dated decision, the impact, what was tried, and options. Use when another team or a senior must unblock work, or to fix a draft.
---

# Detailed Instructions

An escalation is a request for a decision, not a complaint. Write it so a busy person can act in two
minutes: what is blocked, what it costs, and by when. Say what you already tried. Give the options
with your recommendation, and ask for exactly one decision from exactly one person. Escalating
early and calmly is part of the job. An escalation that arrives the day before a deadline, or reads
like blame, gets the decision late or gets you defended against.

## When to Use

- Work is stuck on another team, a vendor, an approval, or a decision nobody is making
- "How do I escalate this?", "write a message to my director about X", "this is blocking launch"
- Conflicting priorities between teams that peers can't resolve
- A risk to a date or commitment that leadership needs to know about now

**Don't use when:** it's a production incident in progress (follow the incident process and
`runbook-writer`), the issue is a routine status update (use `weekly-status-update`), or you're
choosing between options yourself (use `decision-memo` for a longer analysis).

## Overview

Escalations fail in a few ways:
- They go out too late.
- They tell the story chronologically and bury the ask.
- They don't quantify the impact.
- They blame another team, which then defends itself instead of fixing the problem.
- They offer no options, so the reader has to do the thinking.
- They ask for help from several people, and nobody owns it.

This skill checks that the escalation is warranted and the peer route was tried, then writes a bottom-line-first message with impact, attempts, options, a recommendation, and a dated ask. It also covers how to copy the other side and follow up.

## Workflow Rules

### 1. Check it's time to escalate

1. Escalate when any of these is true: a committed date or customer is at risk; the blocker has lasted
   longer than you can absorb (often 2–3 days for active work); two teams disagree and neither can
   decide; or a decision is above your authority.
2. Try the direct route first: talk to the blocking person or team, and say plainly that you'll
   escalate if it isn't resolved by a date. Escalating without telling them damages trust.

### 2. Pick the right person

3. Escalate to the **lowest level that can decide**: usually your manager, or the manager over both
   teams. Name one decision-maker. Copy the counterpart team's lead so they aren't surprised.

### 3. Write it bottom line first

4. Use this structure, in this order:
   - **Subject or first line:** "Decision needed by Thu: <short topic>"
   - **Ask:** the one decision and the date it's needed by
   - **Impact:** what slips, for whom, and the cost (date, revenue, customers, people idle)
   - **Background:** two or three sentences, facts only
   - **What we've tried:** the attempts and their results, with dates
   - **Options:** two or three, each with its trade-off, and your recommendation marked
5. Keep it under about 200 words. Put details in a linked doc.
6. Describe the situation, not the people: "The schema change has been waiting on review since Nov 18,"
   not "Team X is ignoring us."

### 4. Deliver and follow up

7. Send it where the decision-maker actually reads, plus a short heads-up in person or on chat for
   anything urgent.
8. If there's no response by half the time to the deadline, follow up once with the impact restated.
9. Once it's decided, reply in the same thread with the decision and next steps, and thank the
   people who unblocked it.

## Checklist

```text
- [ ] Escalation criteria met; direct route tried and counterpart told
- [ ] One decision-maker at the lowest level that can decide
- [ ] First line states the decision needed and the date
- [ ] Impact quantified (date, money, customers, idle people)
- [ ] Attempts listed with dates
- [ ] 2–3 options with trade-offs; recommendation marked
- [ ] Neutral, factual wording; counterpart copied
- [ ] Follow-up planned; decision closed out in the thread
```

## Red Flags

- The ask is in the last paragraph.
- "Just FYI" about something that needs a decision.
- The message is addressed to four leaders with "can someone help?".
- Escalating the day before the deadline when the blocker started two weeks ago.
- Words like "ignoring", "refusing", or "as usual".

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "Escalating looks like I can't handle it." | Escalating early with options shows judgment; a missed date with no warning doesn't. |
| "They'll sort it out eventually." | If eventually is after your deadline, that's your risk to raise. |
| "I'll explain the whole history so they get it." | Busy readers act on the first three lines and skip the rest. |
| "I don't want to get the other team in trouble." | Neutral facts and copying their lead is how you avoid that. |

## Anti-Patterns (What NOT to do)

* **Burying the ask:** the reader replies "what do you need from me?" and a day is lost.
* **No options:** you pass the thinking up instead of the decision.
* **Blame language:** the other team defends itself instead of fixing the problem.
* **Escalating around someone without telling them:** it damages the working relationship.
* **Escalating to everyone:** with no single owner, nobody decides.

## Examples

### Example 1: blocked on another team

**User:** "We need the Payments team to add a webhook for refunds. We asked on Nov 12 and keep
getting 'next sprint'. Our launch is Dec 15. Write an escalation to my director, Sam."

**Expected output:**

```text
Subject: Decision needed by Thu Dec 3: refund webhook for the Dec 15 launch

Sam — I need a call on whether Payments can build the refund webhook by Dec 10, or whether we
launch without automated refunds.

Impact: without it, the Dec 15 launch either slips about 3 weeks, or support handles refunds
manually (est. 40/day, about 1 FTE of support time).

Tried: asked Payments on Nov 12, Nov 19, and Nov 26; each time it was scheduled for "next sprint"
because of their PCI audit work. I spoke with Lee (Payments lead) on Nov 28 and said I'd raise it
with you this week. They agree it's about 3 days of work.

Options:
1. Payments takes it in the sprint starting Dec 1 (delays their audit prep ~3 days). ← recommend
2. Our team builds it in their repo with their review (5 days; needs Lee's approval).
3. Launch Dec 15 with manual refunds; webhook in January.

Lee is copied. Details: [refund webhook doc]
```

### Example 2: stuck decision, not a team

**User:** "Product and Design disagree on whether to ship the new nav to everyone or behind a flag.
We start building Monday."

**Expected output:**

```text
To: Morgan (Head of Product, owns both) — cc Product and Design leads
"Decision needed by Fri: full rollout vs flag for the new nav.
Impact: build starts Mon; the flag adds ~4 days of work, and choosing late means rework.
Options: (1) flag at 10% → 100% over two weeks; safer, +4 days. ← recommend
(2) ship to all; faster, but no easy rollback if engagement drops.
Product prefers 2, Design prefers 1; both have reviewed this note."
```

## Quick Reference

| Part | Rule |
|---|---|
| When | Date/customer at risk, blocker beyond tolerance, or a decision above you |
| First | Try the direct route; tell them you'll escalate |
| Who | One decision-maker at the lowest level that can decide; copy the counterpart |
| Order | Ask + date → impact → background → tried → options + recommendation |
| Tone | Facts about the situation, not people |
| After | Follow up once at half-time; close out the thread |
