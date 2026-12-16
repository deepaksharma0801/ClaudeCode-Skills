---
name: retro-facilitator
description: Plans and writes up retrospectives that turn feedback into themes, one to three owned actions, and a check on past actions. Use when running a retro or turning retro notes or actions into a summary.
---

# Detailed Instructions

A retro is worth the hour only if something changes afterward. Start by checking whether last
retro's actions happened, group the raw feedback into a few themes backed by specifics, and leave
with one to three actions that each have an owner, a date, and a way to tell if they worked. A long
list of "we should communicate better" items is how teams learn that retros don't matter.

## When to Use

- "Plan our sprint retro" / "run a project retrospective" / "pick a retro format"
- Turning a board of sticky notes or a doc of comments into a summary
- A project wrap-up or launch retrospective
- Retros that keep producing the same complaints

**Don't use when:** reviewing a production incident (use `incident-postmortem`, which needs a
timeline and root cause), or turning a general meeting transcript into tasks (use
`meeting-notes-to-actions`).

## Overview

Retros fail in predictable ways: last time's actions are never mentioned, the loudest voices set
the agenda, feedback stays vague ("process was messy"), blame lands on people instead of the
system, every item becomes an action so none get done, and the write-up never leaves the meeting.
This skill opens with an action review, gathers input so quiet people contribute, clusters it into
themes with evidence, picks a few actions by impact and effort, and writes a short summary the team
and its manager can act on.

## Workflow Rules

### 1. Prepare

1. Collect facts for the period: what shipped vs planned, cycle time, incidents, carry-over
   tickets, on-call load. Facts anchor the discussion beyond memory.
2. Pull last retro's actions and their status (done, in progress, dropped and why).
3. Pick a format that fits the moment:

| Situation | Format |
|---|---|
| Routine sprint | Went well / Didn't / Try next |
| Team feels stuck or low | Mad / Sad / Glad |
| End of a project | Timeline: plot highs and lows, then discuss turning points |
| Same complaints keep coming back | 5 Whys on the top recurring theme |

### 2. Open with last time's actions

4. Five minutes, first thing: each action, done or not, and did it help? If most weren't done,
   that's the first theme of this retro (too many actions, no time given, wrong owner).

### 3. Gather input fairly

5. Silent writing first (5–10 minutes, anonymous if trust is low), then share. This keeps the
   first or loudest speaker from setting the agenda.
6. Ask for specifics: "the deploy on the 14th took 3 hours because staging was down" beats
   "deploys are slow."
7. Keep it about systems and decisions, not people. Reword "Sam broke the build" to "a merge
   reached main without CI passing."

### 4. Find themes

8. Cluster notes into 3–6 themes, each with a short name and the specific notes as evidence.
   Count how many notes each has.
9. Dot-vote (3 votes each) to pick the 1–2 themes to dig into. Use the remaining time on those.

### 5. Choose few actions

10. For each chosen theme, ask what change would help, then pick **one to three actions total**.
    When the notes name no owners, propose one per action as a role ("tech lead", "this
    sprint's on-call", "QA lead"), marked "proposed", never "the team" or "whoever raised it",
    and a due date (the next retro by default). An action with no owner is the one that
    doesn't happen. Asked to format a long list owned by "the team", format it, then give the
    1–3 shortlist with those proposed owners and dates filled in.
    Each action: a specific change, an owner (one person), a due date or sprint, and a success
    signal ("staging uptime ≥ 99% next sprint", "no PR waits > 1 day for review").
11. Prefer experiments ("for two sprints, we'll try …") over permanent rules; they're easier to
    agree to and to undo.
12. If an action needs someone outside the team, name the ask and who takes it to them.

### 6. Write it up

13. Within a day, share a short summary: facts for the period, last actions' status, themes with
    note counts, the actions table, and what was raised but not acted on. Put the actions in the
    team's tracker, not only in the doc.

## Checklist

```text
- [ ] Period facts gathered (shipped vs planned, incidents, carry-over)
- [ ] Last retro's actions reviewed first
- [ ] Format chosen for the situation
- [ ] Silent writing before discussion; specifics asked for
- [ ] Blameless wording
- [ ] Notes clustered into themes with counts; votes to pick focus
- [ ] 1–3 actions, each with owner, date, and success signal
- [ ] Summary shared within a day; actions in the tracker
```

## Red Flags

- Nobody can say what last retro's actions were.
- Ten action items, half of them owned by "the team."
- "Communicate better" as an action.
- The same theme in three retros in a row with no action that worked.
- The retro ends without a written summary.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "We're too busy for a retro this sprint." | Busy sprints are the ones with the most to fix. |
| "More actions means we take it seriously." | More actions means none get done. |
| "Everyone already knows what went wrong." | Then the silent-writing step takes five minutes and proves it. |
| "It was one person's mistake." | The process let one mistake reach production; fix that. |

## Anti-Patterns (What NOT to do)

* **Skipping the action review** — the team stops believing retros change anything.
* **Open discussion first** — the first speaker frames everything and quiet people don't contribute.
* **Vague actions** — "improve testing" can't be done or checked.
* **Team-owned actions** — owned by everyone means owned by no one.
* **Blame** — people stop raising problems, and the next retro is just the good news.

## Examples

### Example 1: summarizing a sprint retro

**User:** "Summarize our retro board. Notes: 'staging down again x3', 'PR reviews slow', 'waited 2
days for review', 'standups too long', 'great pairing on search', 'staging broke Tuesday',
'reviews pile up Friday', 'loved the demo', 'unclear priorities mid-sprint'. Last time's action:
'Alex to add staging health alert' — not done."

**Expected output:**

```markdown
## Sprint retro — summary

**Last retro's action:** staging health alert (Alex) — not done. The notes don't say why; ask
Alex before carrying it over.

**Themes** (9 notes)
| Theme | Notes | Evidence |
|---|---|---|
| Slow code review | 3 | waited 2 days; pile-up on Fridays |
| Staging reliability | 2 | down 3 times this sprint; broke Tuesday |
| Mid-sprint priority changes | 1 | unclear priorities |
| Meetings | 1 | standups too long |
| Went well | 2 | pairing on search; demo |

No votes were recorded. Suggested focus: the two themes with the most notes, review and staging.

**Proposed actions** (the team confirms owners and dates)
| Action | Owner | Due | Success signal |
|---|---|---|---|
| Staging health check + Slack alert | TBD (was Alex) | TBD | Alert fires in a test outage |
| Try a review rotation: one reviewer on duty per day, for 2 sprints | TBD | TBD | No PR waits > 1 business day |

**Raised, not acted on:** standup length, mid-sprint priority changes (take to planning).
```

Counts are notes on the board (3 + 2 + 1 + 1 + 2 = 9), not how often a topic came up aloud.
Owners and dates not in the notes are proposed roles and labeled as such; votes and reasons
that aren't in the notes stay open; never invent them.

### Example 2: the same complaint every retro

**User:** "Every retro someone says 'too many interruptions.' We've tried 'protect focus time'
twice. What now?"

**Expected output:**

```text
Run a 5 Whys on it this time, with data first: have everyone log interruptions for one week
(source, minutes), then rank the sources by total minutes.
Pick one experiment aimed at the biggest source. If it's questions from other teams, e.g. "an interrupt-handler role that rotates
weekly; everyone else routes questions to them" — owner, two sprints, success = median
uninterrupted blocks per person per day goes from ~1 to ≥ 2 in the same log.
"Protect focus time" failed because it had no owner, no mechanism, and no measure.
```

## Quick Reference

| Step | Rule |
|---|---|
| Open | Review last retro's actions first |
| Input | Silent writing, then share; ask for specifics |
| Tone | Systems and decisions, not people |
| Themes | 3–6 clusters with counts and evidence; vote on focus |
| Actions | 1–3 total; owner, date, success signal |
| After | Summary within a day; actions in the tracker |
