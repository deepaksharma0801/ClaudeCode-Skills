---
name: bug-bash-planner
description: Plans and runs bug bashes with charters, test accounts and data, a bug template, live triage, and a ship call. Use when organizing pre-release team testing or summarizing a bug bash's results.
---

# Detailed Instructions

A bug bash is a timed, focused hunt by many people. It finds the bugs that automated tests and the
team's own habits miss. It pays off only with preparation: a build that works, accounts and data
ready, a charter for each person so everyone isn't testing the same happy path, one place to file
bugs in one format, and triage during the session. Without that, the hour produces a pile of
duplicates and nobody can say whether to ship.

## When to Use

- "Plan a bug bash for the new checkout", "organize pre-launch testing with the team"
- A major release, redesign, or new platform (mobile app, new region, new payment method)
- Before a beta or GA, when you want broad manual coverage in a short time
- After a bug bash that produced chaos, to run the next one better

**Don't use when:** you need the systematic test cases for a feature (use `test-plan-writer`),
or an automated regression suite (use `e2e-test-writer`).

## Overview

Bug bashes go wrong in familiar ways:
- The build is broken for the first 20 minutes.
- Everyone tests the same signup flow.
- Bugs are filed as "checkout is weird" with no steps.
- Duplicates pile up.
- Severity is argued afterwards.
- There's no decision at the end.

This skill sets scope and exit criteria, prepares the build and test data, assigns charters across
risk areas and devices, provides a bug template and severity scale, staffs live triage, and closes
with a summary that drives the ship decision.

## Workflow Rules

### 1. Scope and goal (one week before)

1. Write down what's in scope (features, platforms, locales) and what's out, the release date, and
   the **exit criteria**, e.g. "no open S1/S2 bugs; S3s triaged with owners".
2. Pick 60–90 minutes and invite 8–20 people, including some from outside the team (support,
   sales, design), who use the product differently.

### 2. Prepare (one to two days before)

3. Deploy the build to a stable environment and freeze it during the bash. Run a smoke test an hour
   before.
4. Prepare test accounts for each role and plan, seed data (including edge cases: long names,
   empty states, many items), test payment cards, feature flags turned on, and device or browser
   access. Put everything on one page.
5. Set up the bug destination: a dedicated tracker label or board, or a spreadsheet with columns that
   match the template.

### 3. Charters

6. Split the scope into **charters**: one area, one risk, and one persona or device per person or pair.
   For example, "Checkout on Android Chrome with a saved card and a coupon; try to pay twice."
7. Cover the risk list: payments, permissions, data loss, upgrades from the old version,
   slow networks, accessibility (keyboard, screen reader), localization, and error states.
   Assign the riskiest charters to the most experienced testers.

### 4. Bug template and severity

8. Every bug report has a title (what's broken, where), environment (build, device, account), steps,
   expected vs actual, a screenshot or recording, and a suggested severity.
9. Use a shared severity scale:
   - **S1:** data loss, security, payments wrong, or a blocker for a core flow with no workaround
   - **S2:** core flow broken with a workaround, or many users affected
   - **S3:** minor function or visual issue
   - **S4:** cosmetic or polish

### 5. Run it

10. Kickoff (5 minutes): goal, charters, where to file, and where to ask questions. Then test.
11. Run **live triage** with 1–2 people (an engineer and a PM): merge duplicates, confirm severity,
    and ask reporters for missing steps while they're still there.
12. In the last 10 minutes, call for any unfiled findings. A short show-and-tell of the best bugs
    keeps energy up.

### 6. Close out (same day)

13. Send a summary: participants, charters covered or not covered, bugs by severity, the S1/S2
    list with owners, themes, and a **ship / ship with fixes / don't ship** call against the exit
    criteria.
14. Add the S1/S2 bugs to the regression suite after they're fixed (`regression-test-from-bug`).

## Checklist

```text
- [ ] Scope, date, and exit criteria written
- [ ] 8–20 people incl. outside the team; 60–90 min booked
- [ ] Build frozen on a stable env; smoke-tested an hour before
- [ ] Accounts, seed data, cards, flags, devices on one page
- [ ] Charters cover risks, roles, devices, locales
- [ ] Bug template and severity scale shared
- [ ] Live triage staffed; duplicates merged during the session
- [ ] Same-day summary with S1/S2 owners and a ship call
```

## Red Flags

- The build URL is shared at the start of the session for the first time.
- No charters, just "go break things".
- Half the bugs are "doesn't work" with no steps.
- Severity decided by whoever shouts loudest, afterwards.
- No ship decision written down.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "Free-form testing finds more." | Without charters, everyone tests the same happy path. |
| "We'll triage tomorrow." | Tomorrow the reporters have forgotten the steps. |
| "Only engineers know the product well enough." | Support and sales find the bugs customers hit. |
| "Test data can be made on the fly." | Then half the session is spent creating accounts. |

## Anti-Patterns (What NOT to do)

* **Testing a moving build:** bugs can't be reproduced and fixes collide.
* **Everyone on one device and browser:** whole platforms go untested.
* **No severity scale:** every bug is "critical" and nothing is.
* **Bug bash as a substitute for automated tests:** the same bugs come back next release.
* **No summary:** the time spent doesn't lead to a decision.

## Examples

### Example 1: mobile checkout redesign

**User:** "Plan a bug bash for our new checkout, launching Dec 15 on iOS, Android, and web."

**Expected output:**

```markdown
**Bug bash: Checkout v2**: Wed Dec 9, 14:00–15:30, 14 people (6 eng, 2 PM, 2 design, 2 support, 2 sales)
Build: 4.12.0-rc2 on staging, frozen from Dec 8 18:00. Smoke test at 13:00.
Exit criteria: 0 open S1/S2; every S3 has an owner and a target release.

Setup page: test accounts (new user, returning with saved card, business account), Stripe test cards
(success, decline, 3-D Secure), 5 coupon codes, seeded carts with 1 and 50 items, flags on.

| # | Charter | Who | Device |
|---|---|---|---|
| 1 | Pay twice / double-tap / back button during payment | Senior eng | iOS |
| 2 | 3-D Secure challenge, decline, retry | Eng | Android |
| 3 | Coupons: expired, stacked, 100% off | PM | Web Chrome |
| 4 | Guest checkout → account creation | Support | Web Safari |
| 5 | Slow 3G, airplane mode mid-payment | Eng | Android |
| 6 | Screen reader + keyboard only | Design | Web + iOS VoiceOver |
| 7 | Upgrade from 4.11 with a cart in progress | Eng | iOS |
| 8 | German and Japanese locales, long addresses | Sales | Web Firefox |
… (pairs for 9–14 on tax, shipping, receipts, refunds, business invoices, error states)

File in Linear, label `bugbash-checkout-v2`, with the template. Triage: Priya (eng) + Sam (PM), live.
```

### Example 2: the summary

**User:** "Bug bash done, 41 bugs filed. Write the summary."

**Expected output:**

```text
Checkout v2 bug bash: 14 people, 14 of 14 charters covered, 41 reports → 33 unique (8 duplicates).
S1: 2 · S2: 5 · S3: 17 · S4: 9  (2 + 5 + 17 + 9 = 33)
S1s: (1) double charge on double-tap Pay on iOS; (2) 3-DS failure leaves the order "paid". Owners assigned, fix by Dec 11.
Themes: offline handling (6 bugs), German address layout (4).
Call: don't ship until both S1s and the 5 S2s are fixed and verified; re-check on Dec 12. Launch date
holds if fixes land by Dec 11. All S1/S2 get regression tests.
```

## Quick Reference

| Phase | Key items |
|---|---|
| Scope | In/out, date, exit criteria |
| Prep | Frozen build, accounts, data, cards, devices, one setup page |
| Charters | Area × risk × persona × device, riskiest to seniors |
| During | Template, severity scale, live triage, dedupe |
| After | Same-day summary, owners, ship call, regression tests |
