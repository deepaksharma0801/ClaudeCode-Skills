---
name: customer-interview-guide
description: Writes customer interview guides about past behavior, not opinions, and turns notes into evidence-backed findings. Use when planning or summarizing interviews, or judging what feedback proves.
---

# Detailed Instructions

People are poor at predicting what they'll do and polite about your idea. They're good at describing
what they actually did. A useful interview asks about specific past events: the last time the
problem happened, what they tried, what it cost, what they use today. It avoids pitching, leading
questions, and "would you use…?". Synthesis keeps quotes and counts tied to each finding, so the
team can tell a pattern from one memorable story.

## When to Use

- "Write an interview script", "help me plan customer discovery", "what should I ask users?"
- Validating a problem before building, or understanding why customers churn or switch
- Recruiting and scheduling a round of 5–12 interviews
- Turning interview notes or transcripts into findings

**Don't use when:** you need numbers from many people (use a survey and `survey-analysis`),
or you're measuring whether a change improves behavior (use `experiment-design`).

## Overview

Interviews produce false confidence when:
- They ask hypotheticals ("Would you pay for…?").
- They lead the witness ("Don't you find X frustrating?").
- They pitch the solution in the first five minutes.
- They talk to the wrong people.
- One vivid quote becomes the roadmap.

This skill sets the learning goal and the recruiting criteria, builds a guide around past
behavior with neutral follow-ups, keeps the pitch out, and synthesizes notes into findings with
counts and quotes.

## Workflow Rules

### 1. Set the goal and who to talk to

1. Write 2–3 learning goals as questions ("How do finance teams close the month today, and where
   does it break?"). Don't write them as features to validate.
2. Define screening criteria: role, company size, how recently they had the problem (the last 3
   months), and whether they use a competitor. Recruit 5–8 per segment; patterns usually show by
   then.

### 2. Build the guide

3. Structure for 30–45 minutes:
   - **Intro (2 min):** purpose, no right answers, permission to record, "I'm not selling anything."
   - **Context (5 min):** their role, team, and tools.
   - **Last time (15–20 min):** "Tell me about the last time you [had the problem]." Walk through it
     step by step: what triggered it, what they did, who was involved, what tools they used, how long it took, and what
     happened after.
   - **Workarounds and cost (5–10 min):** what they've tried, what they pay (money or time), what
     they'd lose if the problem went away. Spending effort on it already is the strongest signal.
   - **Wrap (3 min):** "What should I have asked?" and "Who else should I talk to?"
4. Phrase questions about the past, specific and open: "How did you…?", "What happened next?",
   "Can you show me?". Avoid "Would you…?", "Do you like…?", "Isn't it annoying when…?".
5. Prepare neutral follow-ups: "Tell me more", "Why was that?", "What did you do then?",
   "Can you give an example?". Then stay quiet and let them talk.

### 3. Run it

6. Two people if possible: one asks, one takes verbatim notes. Record with consent.
7. Don't show or describe your solution until the end, if at all. If they ask, say "Happy to show you after.
   First I want to understand how you do it today."
8. Write the top 3 takeaways within 15 minutes of the call, while they're fresh.

### 4. Synthesize

9. Turn notes into atomic observations (one fact, one quote, one participant), then cluster them
   into themes. Count how many participants each theme came from (e.g. "6 of 8").
10. For each finding, give the theme, the count, 1–2 verbatim quotes, the evidence strength (behavior
    seen vs opinion), and what it means for the decision.
11. List surprises and contradictions explicitly. Note who was **not** represented.

## Checklist

```text
- [ ] 2–3 learning goals written as questions
- [ ] Screener with recency of the problem; 5–8 per segment
- [ ] Guide built around the last specific occurrence
- [ ] Past-tense, open, neutral questions; no hypotheticals or leading
- [ ] Workarounds and costs explored
- [ ] No pitch before the end; consent and notes in place
- [ ] Takeaways written right after each call
- [ ] Findings with counts, quotes, evidence strength, and gaps
```

## Red Flags

- "Would you use a tool that…?"
- The interviewer talks more than the participant.
- A demo in minute five.
- "Everyone loved it" from 3 friendly customers.
- One quote from a single CEO driving the roadmap.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "Asking if they'd pay is the most direct question." | People say yes to be nice; past spending is the real signal. |
| "We need to show the prototype to get reactions." | Reactions to a demo are opinions; behavior first, demo at the end. |
| "Five interviews isn't statistically significant." | It's not meant to be; it finds the problems and language for a survey to size. |
| "The notes are in my head." | Memory keeps the vivid quote and drops the counter-evidence. |

## Anti-Patterns (What NOT to do)

* **Hypothetical questions:** they collect predictions people won't live up to.
* **Leading questions:** you hear your hypothesis repeated back.
* **Pitching:** the conversation turns into polite feedback on your idea.
* **Recruiting only fans:** a biased sample confirms whatever you already believe.
* **Synthesis without counts:** one story can't be told apart from a pattern.

## Examples

### Example 1: guide for an expense tool

**User:** "We're thinking of building automated receipt matching for small businesses. Write the
interview guide."

**Expected output:**

```markdown
**Goals:** (1) How do small-business owners or bookkeepers handle receipts today? (2) Where does it
cost them time or money? (3) What have they tried?
**Screener:** owns or does the books for a 2–50 person business; reconciled expenses in the last
month; uses QuickBooks, Xero, or a spreadsheet. 8 participants: 4 owners, 4 bookkeepers.

**Guide (40 min)**
1. Intro: "We're learning how businesses handle expenses. No right answers, and I'm not selling
   anything today. OK to record?"
2. "What's your role, and who else touches the books?"
3. "Tell me about the last time you closed out a month's expenses." → "Where did you start?
   What happened with receipts? How long did that take? What happened when one was missing?"
4. "Can you show me where the receipts live right now?"
5. "What have you tried to make this easier? What happened with that?"
6. "What does this cost you: hours per month, fees, penalties?"
7. "If this part disappeared tomorrow, what would you do with that time?"
8. "What should I have asked? Who else should I talk to?"
Avoid: "Would you use automatic matching?", "How much would you pay?"
```

### Example 2: synthesis

**User:** "Here are notes from 8 interviews. Summarize the findings."

**Expected output:**

```markdown
| Finding | Count | Evidence | Quote |
|---|---|---|---|
| Missing receipts, not matching, is the main time sink | 6/8 | Behavior: chased staff by text; 2–5 h/month | "I spend the last Friday of every month texting people for photos." (P3) |
| Matching is mostly done by the accounting tool already | 5/8 | Behavior: showed bank-feed rules | "Xero gets most of it; I fix maybe ten." (P6) |
| Would pay for automatic matching | 3/8 | Opinion only | — |
Implication: the bigger problem is collecting receipts from employees, not matching them. Test a
"receipt chaser" concept next.
Gaps: no businesses over 30 people; no one using paper-only books.
```

## Quick Reference

| Do | Don't |
|---|---|
| "Tell me about the last time…" | "Would you…?" |
| "What did you do then?" | "Don't you find X annoying?" |
| Ask about workarounds and costs | Pitch the solution early |
| Recruit by recent behavior | Interview only fans |
| Count and quote each finding | Let one story set the roadmap |
