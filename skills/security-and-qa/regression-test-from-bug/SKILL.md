---
name: regression-test-from-bug
description: Turns a bug report or production incident into a minimal regression test that fails before the fix and passes after. Use when fixing a bug, closing an incident, or asked to add a test for a bug.
---

# Detailed Instructions

A regression test is proof, and proof only counts if you saw it fail. Reproduce the bug as the
smallest test at the lowest level that still shows it, run it against the unfixed code and watch
it fail for the right reason, then fix and watch it pass. A test written after the fix and never
seen failing may not test the bug at all.

## When to Use

- Fixing any bug: "fix this and add a test"
- Closing an incident or postmortem action item ("add a regression test")
- A bug report with steps, a stack trace, or a bad input from production logs
- Reviewing a bug-fix PR that has no test, or a test that doesn't fail without the fix

**Don't use when:** the test fails only sometimes (use `flaky-test-investigator`), you still don't
know the cause (use `root-cause-debugging` first, then come back), you're building new behavior
test-first (use `tdd-workflow`), or you need a whole test plan for
a feature (use `test-plan-writer`).

## Overview

Bug-fix tests go wrong in a few ways: written after the fix and never seen failing, written at the
end-to-end level when a unit test would show it in 10 ms, asserting on the symptom ("no
exception") rather than the correct behavior, using a cleaned-up input that no longer triggers the
bug, or so tied to the fix's implementation that a refactor breaks them. This skill extracts the
exact failing input, shrinks it, picks the lowest test level, proves red-then-green, and names the
test after the behavior.

## Workflow Rules

### 1. Capture the failing case exactly

1. Collect the real trigger: request payload, input file, record from the DB, timezone, locale,
   feature flags, user role, clock time. Copy it; don't paraphrase it.
2. Write the expected behavior in one sentence: "Orders with a 100% discount total $0.00, not
   −$0.01."

### 2. Pick the lowest level that reproduces it

3. Go down the stack until the bug disappears, then step back up one level:

| Bug lives in | Test level |
|---|---|
| A pure function (math, parsing, formatting) | Unit test |
| Interaction with DB, queue, or another module | Integration test with the real dependency (container) |
| Request validation, auth, serialization | API/handler test |
| Only in the browser (focus, rendering, timing) | E2E (see `e2e-test-writer`) |

### 3. Shrink the input

4. Remove fields and rows one at a time while the test still fails. The final input should show
   *why* it fails (the one field with a trailing space, the date on a DST boundary). Keep a
   comment linking to the original report.

### 4. Prove red, then green

5. Run the new test **on the unfixed code** and confirm it fails with the expected assertion,
   not a setup error, import error, or typo. With the fix already written, `git stash` the fix
   (or check out the parent commit), run, and restore.
6. Apply the fix, run the test → passes. Run the surrounding suite → still passes.
7. In the PR, paste the failing output from step 5. Reviewers can then trust the test.

### 5. Make it last

8. Assert on observable behavior (return value, response body, DB row), not on internal calls the
   fix happened to change.
9. Name it after the behavior: `test_full_discount_totals_zero_not_negative`, not
   `test_bug_4821`. Put the ticket id in a comment.
10. Make it deterministic: fixed clock, fixed timezone, seeded randomness, no network.
11. Check for siblings: the same bug often exists in a nearby path (the other currency, the bulk
    endpoint). Parameterize the test over those cases if they exist.

## Checklist

```text
- [ ] Exact failing input captured (payload, env, time, flags)
- [ ] Expected behavior written in one sentence
- [ ] Lowest test level that reproduces it
- [ ] Input shrunk to the minimal trigger; link to report
- [ ] Test seen failing on unfixed code, for the right reason
- [ ] Test passes with the fix; suite still green
- [ ] Assertions on behavior, not implementation
- [ ] Named after the behavior; deterministic
- [ ] Sibling paths checked and covered
```

## Red Flags

- "The fix is obvious, the test is just a formality."
- The test was written after the fix and nobody ran it without the fix.
- The test asserts `does not raise` and nothing else.
- An E2E test for a rounding bug in one function.
- The test input is "a typical order" rather than the one that failed.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "I already verified the fix manually." | The test is for the next person who reintroduces it. |
| "It passes, so it covers the bug." | A test that also passes without the fix covers nothing. |
| "An E2E test is more realistic." | It's slower, flakier, and points less precisely at the cause. |
| "Stashing the fix to check is a hassle." | It takes a minute and is the only proof the test works. |

## Anti-Patterns (What NOT to do)

* **Never seeing it fail** — the test may not exercise the bug at all.
* **Mocking the thing that was broken** — the test passes against the mock, not the real code.
* **Asserting on the symptom only** — "no crash" can still mean a wrong answer.
* **Tests named after ticket numbers** — nobody knows what behavior they protect.
* **Timezone- or clock-dependent tests** — the regression test becomes the next flaky test.

## Examples

### Example 1: rounding bug

**User:** "Bug #4821: an order with a 100% coupon shows a total of -$0.01. Fix it with a test."

**Expected output:**

```python
# tests/test_pricing.py
# Regression for #4821: 3 items at a unit price of $3.334 with a 100% coupon totaled -$0.01.
from decimal import Decimal
from pricing import order_total

def test_full_discount_totals_zero_not_negative():
    items = [Decimal("3.334")] * 3
    assert order_total(items, discount_pct=Decimal("100")) == Decimal("0.00")
```

```text
Red (fix stashed):
  FAILED test_full_discount_totals_zero_not_negative
  AssertionError: assert Decimal('-0.01') == Decimal('0.00')
Cause: the subtotal sums per-item rounded prices ($3.33 × 3 = $9.99), but the discount is taken
from the unrounded sum ($10.002 → $10.00). Fix: compute the discount from the same rounded subtotal.
Green (fix applied): 1 passed; tests/test_pricing.py 24 passed.
Sibling check: same per-item rounding in refunds.py → parameterized test added for refunds too.
```

### Example 2: test that never failed

**User:** "This PR fixes the timezone bug and adds a test. Look good?"

**Expected output:**

```text
I checked out the parent commit and ran the new test: it passes there too, so it doesn't
reproduce the bug. The test builds the date with datetime.now() in UTC, but the report is about
users in America/Los_Angeles at 11:30 pm local (07:30 next day UTC).
Suggested test: freeze time at 2026-03-08T07:30:00Z, set the user's tz to America/Los_Angeles,
and assert the report date is 2026-03-07. Verified it fails on the parent and passes on this branch.
```

## Quick Reference

| Step | Rule |
|---|---|
| Input | The exact failing case, shrunk to the minimal trigger |
| Level | Lowest level that still reproduces |
| Proof | Red on unfixed code (right reason), green with fix |
| Assertions | Behavior, not implementation |
| Name | The behavior; ticket in a comment |
| Stability | Fixed clock, tz, seeds; no network |
| Scope | Check sibling code paths |
