---
name: one-on-one-agenda
description: Prepares 1:1 agendas and notes with the report's topics first, specific feedback, career and blocker check-ins, and owned follow-ups. Use when preparing for or writing up a 1:1.
---

# Detailed Instructions

A 1:1 is the report's meeting. Put their topics first. Use the time for what can't happen in a
channel: blockers, feedback, career growth, and how they're doing. Leave status updates out. Bring
feedback as specific observations with their impact, not as judgments. End with written follow-ups
and review them at the start of the next 1:1, so people can see the conversations lead somewhere.

## When to Use

- "Help me prep for my 1:1 with X", "what should I talk about with my manager?"
- Writing up notes and follow-ups after a 1:1
- Delivering difficult feedback or raising a concern in a 1:1
- Starting 1:1s with a new report or a new manager, or skip-levels

**Don't use when:** you're writing a formal performance review or promotion case (those need
evidence across a whole period), or an interview debrief (use `interview-scorecard-writer`).

## Overview

1:1s go wrong in a few ways:
- They turn into status meetings that duplicate standup.
- The manager sets the whole agenda.
- Feedback comes out vague ("be more proactive") or is saved up until review season.
- Career conversations never happen.
- Things promised in the meeting are forgotten by next week.

This skill builds a shared agenda with the report's items first, covers follow-ups from last time, adds feedback and career prompts in the right proportion, and turns the conversation into owned follow-ups.

## Workflow Rules

### 1. Build the agenda

1. Use a running shared doc, newest meeting on top. Ask the report to add topics before the
   meeting. Their items go first.
2. Open with follow-ups from last time: done, in progress, or dropped and why.
3. Add the manager's items after the report's: one or two at most, chosen because they need a
   conversation (anything that only needs reading can go in a message).
4. Leave status out. If you need status, read the tracker before the meeting.

### 2. Choose prompts that get real answers

5. Use open, specific questions instead of "how's it going?":
   - "What's taking more of your time than it should?"
   - "What's one thing I could do differently that would help you?"
   - "What's something you'd like to be working on in six months?"
   - "On a 1–10, how sustainable is your workload right now? What would make it a point higher?"
6. Rotate a deeper topic about every fourth meeting: career goals, skills to grow, how the team
   works together, feedback for the manager.

### 3. Prepare feedback

7. Use **situation → behavior → impact → request** (SBI plus a request):
   "In Tuesday's design review (situation), you presented the migration plan without the rollback
   step (behavior). The DBA team couldn't approve it, which pushed the launch a week (impact). For the
   next review, can you include rollback and get DBA input beforehand (request)?"
8. Give feedback within days of the event, not months later. Give praise with the same specificity.
9. For hard conversations, write your first sentence in advance, then stop talking and listen.

### 4. When you're the report

10. Bring your own agenda: decisions you need, blockers your manager can remove, feedback you want
    ("What should I do differently to be ready for senior?"), and context on your workload.

### 5. Write it up

11. Notes stay short: topics discussed, decisions, and follow-ups as `owner: action — date`.
    Private or sensitive notes (health, personal situations) stay out of the shared doc unless the
    report wants them there.
12. Move unresolved items to the next agenda so they don't drop.

## Checklist

```text
- [ ] Shared running doc; report's topics first
- [ ] Last time's follow-ups reviewed at the start
- [ ] Manager adds ≤ 2 discussion items; no status updates
- [ ] Open, specific prompts; deeper topic every ~4th meeting
- [ ] Feedback in SBI + request form, close to the event
- [ ] Follow-ups written as owner, action, date
- [ ] Sensitive notes kept private; open items carried forward
```

## Red Flags

- The manager talks for most of the meeting.
- The agenda is "status update" every week.
- "You need to be more proactive" with no example.
- Feedback saved up for the review cycle.
- The same blocker raised three weeks in a row with no follow-up.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "We don't have anything to discuss this week." | Use a prompt question or the deeper-topic rotation; shorten the meeting, don't cancel it. |
| "I'll give that feedback in the review." | Feedback months late can't change anything, and it feels like an ambush. |
| "Status is the easiest thing to talk about." | That's why it crowds out what actually matters. |
| "Notes feel too formal." | Without them, the follow-ups disappear by next week. |

## Anti-Patterns (What NOT to do)

* **Manager-only agendas:** the report stops bringing up what matters to them.
* **Status meetings:** they duplicate standup and leave no room for growth or problems.
* **Vague or delayed feedback:** it can't be acted on.
* **Frequent cancellations:** they tell the report they're low priority.
* **Sensitive details in a shared doc:** they break trust.

## Examples

### Example 1: manager prep

**User:** "I have a 1:1 with Jordan tomorrow. They've seemed quiet lately and missed a deadline on
the search project. Help me prep."

**Expected output:**

```markdown
## 1:1 — Jordan (Dec 2)

**Follow-ups from last time**
- Me: ask Platform for staging access for Jordan. Done Nov 27.
- Jordan: draft search ranking doc. Ask how it's going.

**Jordan's topics** (ask them to add any before the meeting)

**Open with**
- "You've seemed a bit quieter the last couple of weeks. How are you doing, honestly?"
  Then listen. Don't move to the deadline until they've answered.

**Search deadline** (only after the above)
- "The ranking change was due on the 26th and slipped. What got in the way?"
- If it was blockers: what can I remove? If it was workload: what should come off their plate?
- Agree on a new date together, and on what to do differently next time (flag risk earlier).

**My one feedback item** (SBI)
- "In last Thursday's sync (S), you caught the index bug in the PR review (B). That saved us a bad
  deploy (I). Thank you. Keep doing that."

**Close:** follow-ups as owner, action, date. Keep anything personal Jordan shares out of the shared doc.
```

### Example 2: preparing as the report

**User:** "I want to ask my manager about promotion but don't know how."

**Expected output:**

```markdown
Add to the 1:1 doc ahead of time so it's not a surprise:
- "I'd like to work toward senior. What are the 2–3 biggest gaps between my work now and that level?"
- Bring 2 examples of recent work at that scope (e.g. led the billing migration across 3 teams).
- Ask: "Is there a project in the next quarter where I could show those skills?"
- Close: agree to check progress monthly; write the gaps and the project as follow-ups.
```

## Quick Reference

| Part | Rule |
|---|---|
| Ownership | Report's topics first; shared running doc |
| Start | Review last follow-ups |
| Content | Blockers, feedback, career, wellbeing; not status |
| Feedback | Situation, behavior, impact, request; soon after the event |
| Depth | Deeper topic every ~4 meetings |
| End | Owner, action, date; carry open items forward |
