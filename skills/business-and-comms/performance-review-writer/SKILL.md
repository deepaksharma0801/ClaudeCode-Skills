---
name: performance-review-writer
description: Writes self, peer, and manager reviews from evidence, with specific examples, impact, and concrete growth areas. Use when drafting, strengthening, or editing a review or peer feedback.
---

# Detailed Instructions

A useful review is specific enough that the person could point to the moments it describes. Gather
evidence first (shipped work, docs, incidents, feedback, goals set last cycle), then write each
point as **situation → behavior → impact**, with numbers or named outcomes where they exist. Give
growth areas the same care as strengths: one or two, specific, with what "better" would look like.
Calibrate the tone to the evidence. Don't inflate, and don't hedge.

## When to Use

- "Help me write my self-review", "draft peer feedback for Sam", "write a review for my report"
- Promotion packets and mid-year check-ins
- Turning a pile of notes, PRs, and Slack praise into a structured review
- Rewriting vague feedback ("great team player") into something actionable

**Don't use when:** you're giving real-time feedback in a 1:1 (use `one-on-one-agenda` to plan the
conversation), or writing a status update (use `weekly-status-update`).

## Overview

Weak reviews share failure modes:
- Adjectives with no examples ("strong communicator").
- Recency bias: only the last month.
- Activity instead of impact ("wrote 40 PRs").
- Growth areas so soft they say nothing, or so harsh they're personal.
- Self-reviews that hide the author's own role behind "we".
- Comments on personality or personal life.

This skill collects evidence across the whole period, maps it to the expectations for the role and
level, and writes balanced, specific feedback.

## Workflow Rules

1. **Know the frame**: which review (self, peer, manager, upward), the period, the company's
   questions or rubric, and the person's level expectations. Answer the questions asked.
2. **Gather evidence across the whole period**: goals from last cycle, shipped projects, design
   docs, incidents, metrics moved, mentoring, feedback received. Ask the user for specifics when
   they only have impressions. Never invent accomplishments, numbers, or quotes. When the user
   hands you a number to add ("she grew revenue 30%"), leave the number out of the draft: put a
   `[revenue result: pending source]` slot where it goes, and ask for the source, baseline, and
   period. Strengthen the rest with the evidence you do have.
   Draft in the same reply rather than only asking: write each point in SBI form from what you
   have, put `[metric]`-style slots where a number belongs, and list the questions after the
   draft. A draft with slots gets filled in; a list of questions often doesn't.
3. **Pick 3–5 strengths and 1–2 growth areas**, those with the most impact and the clearest
   evidence. Fewer, deeper points beat a list.
4. **Write each point as SBI + impact**: situation (when and what), behavior (what the person did),
   impact (what changed: metric, decision, time saved, risk avoided, who benefited).
5. **Impact over activity**: "cut p95 checkout latency from 1.8 s to 900 ms" beats "worked on
   performance".
6. **Growth areas are forward-looking**: name the behavior, its effect, and what doing it well
   would look like next cycle. Tie it to their goals or the next level. Never about personality,
   health, family, or other protected characteristics.
7. **Self-reviews use "I"** for your own contributions and credit others by name. State
   impact plainly; it isn't bragging when it's factual.
8. **Peer feedback**: write only on what you observed directly; keep it short and specific;
   one strength and one suggestion is enough.
9. **Calibrate**: does the overall rating match the evidence? Would the person recognize every
   example? Would a calibration committee find the claims checkable?
10. **Read it as the recipient**: no surprises that should have been raised earlier, no vague
    phrasing, no loaded words ("abrasive", "emotional", "aggressive"). Describe the behavior instead.
    If the user asks for loaded feedback ("too emotional", "not a culture fit"), say briefly why
    it won't land, then write the behavior-based version right away: observed behavior with
    a slot for the date and situation, its impact on the work, and what good looks like next.

## Checklist

```text
- [ ] Review type, period, rubric, and level expectations known
- [ ] Evidence gathered across the whole period; nothing invented
- [ ] 3–5 strengths, 1–2 growth areas, each with a concrete example
- [ ] Each point is situation → behavior → impact
- [ ] Impact quantified or named where possible
- [ ] Growth areas say what "better" looks like; no personal or loaded language
- [ ] Self-review uses "I" and credits others; rating matches the evidence
```

## Red Flags

- "Sam is a rockstar and a great culture fit."
- Every example is from the last three weeks.
- A growth area of "could be more confident".
- "Despite her family situation, she delivered…"
- Achievements listed with no outcome.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "Specific examples feel petty." | Specifics are what make feedback usable and fair. |
| "I'll keep growth areas vague to be kind." | Vague feedback can't be acted on and surprises people at rating time. |
| "Self-promotion feels awkward." | Factual impact statements help your manager advocate for you. |
| "I don't remember the first half of the year." | Check the docs, PRs, tickets, and calendar; recency bias distorts ratings. |

## Anti-Patterns (What NOT to do)

* **Adjective soup:** praise without examples.
* **Activity counts:** PR or ticket counts presented as impact.
* **Personality judgments:** "abrasive", "not a culture fit".
* **Feedback sandwich filler:** burying the real growth area between generic praise.
* **Fabrication:** inventing metrics or quotes to make a stronger case.

## Examples

### Example 1: manager review from notes

**User:** "Write Priya's annual review. Notes: led the payments migration, it shipped in Q2, fewer
failures after. Mentored Leo. Sometimes goes quiet when blocked. Senior engineer."

**Expected output:**

```text
Before drafting: how much did payment failures drop after the migration (a number from your
dashboard)? And one specific time she went quiet when blocked: what happened and what did it cost?

Draft (placeholders in [brackets] until confirmed):

Strengths
1. Led the payments provider migration (Q2). Priya wrote the design, sequenced the rollout behind
   a flag, and ran the cutover with zero downtime. Payment failure rate fell from [x]% to [y]%,
   and the old provider contract can now be ended.
2. Mentoring. Priya paired weekly with Leo through his first on-call rotation; he now handles
   payment incidents on his own.

Growth area
When blocked, Priya tends to work around the problem quietly rather than raise it. In [example],
[impact]. At senior level, I'd like her to flag blockers within a day in standup or the project
channel, so we can unblock or re-plan early.
```

### Example 2: rewriting vague peer feedback

**User:** "My peer feedback for Sam says: 'Sam is a great team player and communicates well.' Make it better."

**Expected output:**

```text
What did you see Sam do? For example, a meeting, doc, or incident. Using a typical case:

"During the search outage in March, Sam posted updates in #incidents every 30 minutes and wrote a
plain-language summary for support, which cut duplicate customer tickets. Suggestion: share design
docs earlier. The caching proposal arrived two days before the review meeting, which limited input
from other teams."

Replace the details with what you actually observed; peer feedback should cover only what you saw.
```

## Quick Reference

| Element | Rule |
|---|---|
| Evidence | Whole period; real; nothing invented |
| Shape | 3–5 strengths, 1–2 growth areas |
| Each point | Situation → behavior → impact |
| Impact | Numbers or named outcomes, not activity |
| Growth | Behavior, effect, what better looks like |
| Language | "I" in self-reviews; no personality or loaded words |
