---
name: property-based-test-writer
description: Writes property-based tests (Hypothesis, fast-check, jqwik) that state invariants and shrink failures. Use for parsers, serializers, math, or edge-case-heavy logic, and when debugging a found failure.
---

# Detailed Instructions

Example-based tests check the cases you thought of. Property-based tests state a rule that must
hold for **every** valid input, and let the framework search for a counterexample. When it finds
one, it shrinks it to the smallest failing case. The hard part is not the library. It's finding
properties that are true, cheap to check, and don't just reimplement the code. Write generators that
produce realistic and edge-case data. Keep every shrunk failure as a regular example test.

## When to Use

- Parsers, serializers, encoders, formatters (anything with a round trip)
- Math, money, dates, sorting, deduplication, merging, diffing
- State machines and data structures (caches, queues, CRDTs)
- "Find edge cases in this function", or code with a history of off-by-one and Unicode bugs

**Don't use when:** the code is mostly glue with no logic of its own (test the integration
instead), the expected output can only be checked by a human (UI layout), or you're turning one
known bug into a test (use `regression-test-from-bug`).

## Overview

Property tests go wrong in a few ways:
- Properties that restate the implementation (`assert f(x) == my_copy_of_f(x)`).
- Generators so narrow they never hit edge cases.
- Generators so broad that 99% of inputs are filtered out.
- Flaky failures because the seed isn't recorded.
- Slow suites with thousands of examples per test.
- Shrunk counterexamples that get fixed but are never kept as tests.

This skill finds properties from a standard list of patterns, builds focused generators, runs
with sensible settings, and turns each failure into a permanent example.

## Workflow Rules

### 1. Find properties

1. Go through these patterns and keep the ones that are true for this code:
   - **Round trip:** `decode(encode(x)) == x` (JSON, URL encoding, serialization, parse/format)
   - **Invariant:** sorted output is ordered and a permutation of the input; a balance never goes
     negative; output length ≤ input length
   - **Idempotence:** `f(f(x)) == f(x)` (normalize, dedupe, format)
   - **Oracle:** compare with a simpler, slower, trusted implementation (brute force, the old
     version, a standard library)
   - **Metamorphic:** a known change to the input gives a predictable change in the output
     (adding a filter never increases the result count; scaling all prices scales the total)
   - **Never crashes:** for any input, the function returns a result or a *documented* error,
     never an unexpected exception
2. Write each property as one sentence before writing code.

### 2. Build generators

3. Generate valid domain data with composed strategies (`st.builds`, `fc.record`), not with
   `filter` over random data. Filtering discards inputs and slows the search.
4. Include edge cases on purpose: empty collections, one element, duplicates, min/max integers,
   zero and negative amounts, Unicode (combining characters, emoji, RTL), leap days, DST
   transitions, very long strings.
5. Generate invalid input in a separate strategy for the "never crashes" property.

### 3. Write and run

6. Python (Hypothesis): `@given(...)`, with `@settings(max_examples=200, deadline=None)` for slow
   code. TypeScript (fast-check): `fc.assert(fc.property(arb, (x) => ...), { numRuns: 200 })`.
   Java (jqwik): `@Property`.
7. Keep the default run small in CI (100–200 examples per property). Run a larger nightly job
   (`max_examples=5000` or `numRuns: 5000`) if the code is critical.
8. Make failures reproducible. Hypothesis keeps a failure database and prints `@reproduce_failure`.
   fast-check prints the `seed` and `path`. Make sure CI logs them.

### 4. Act on failures

9. Read the shrunk counterexample. Decide whether it's a bug in the code or a wrong property, and fix
   whichever it is. Never loosen a property just to make it pass, unless the property really was wrong.
10. Add every real counterexample as an explicit example (`@example(...)` in Hypothesis, or a normal
    unit test), so it's always checked even if the generator changes.

## Checklist

```text
- [ ] Properties chosen from round trip / invariant / idempotence / oracle / metamorphic / no-crash
- [ ] Each property written as a sentence; none restates the implementation
- [ ] Generators build valid domain data (not filter-heavy)
- [ ] Edge cases deliberately included; invalid inputs in a separate strategy
- [ ] CI example count modest; larger nightly run if critical
- [ ] Seeds/failure database visible in CI logs
- [ ] Counterexamples triaged; kept as explicit examples
```

## Red Flags

- The property is a copy of the function body.
- `assume()` or `.filter()` rejecting most generated inputs (Hypothesis warns about this health check).
- A property test that has never failed, even against a deliberately broken implementation.
- Failures nobody can reproduce because the seed wasn't logged.
- `max_examples=100000` in the PR pipeline.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "Our examples cover the edge cases." | Only the ones you thought of; generators find the ones you didn't. |
| "Random tests are flaky." | Shrinking plus recorded seeds make failures deterministic to replay. |
| "I can't think of properties." | Round trip, invariants, and "never crashes" apply to most logic. |
| "It's slow." | 100–200 examples per property usually runs in seconds. |

## Anti-Patterns (What NOT to do)

* **Reimplementing the code as the oracle:** the same bug passes twice.
* **Heavy filtering:** the framework spends its budget throwing inputs away.
* **Overly broad "any string" generators for structured data:** almost nothing valid is ever tested.
* **Ignoring the shrunk example:** it's the most precise bug report you'll get.
* **Not checking the test can fail:** break the code on purpose once and confirm the property catches it.

## Examples

### Example 1: money formatting round trip (Python, Hypothesis)

**User:** "Add property tests for `format_money` and `parse_money`."

**Expected output:**

```python
from decimal import Decimal
from hypothesis import example, given, strategies as st
from money import format_money, parse_money

amounts = st.decimals(min_value=Decimal("-1e12"), max_value=Decimal("1e12"),
                      places=2, allow_nan=False, allow_infinity=False)
locales = st.sampled_from(["en_US", "de_DE", "fr_FR", "ja_JP", "ar_EG"])

@given(amounts, locales)
@example(Decimal("-0.01"), "de_DE")   # counterexample found 2026-12-03: sign dropped
def test_parse_format_round_trip(amount, locale):
    assert parse_money(format_money(amount, "EUR", locale), locale) == amount

@given(st.text(max_size=50), locales)
def test_parse_never_crashes(text, locale):
    try:
        parse_money(text, locale)
    except ValueError:
        pass   # the documented error; anything else fails the test
```

```text
First run: Hypothesis shrank a failure to (Decimal('-0.01'), 'de_DE'): format_money gives
"-0,01 €", but parse_money read the sign only before the currency symbol. Fixed the parser, kept the
case as @example. Checked the test can fail: reintroducing the bug fails within 30 examples.
```

### Example 2: choosing an oracle

**User:** "How do I property-test our fast `dedupe_events` function?"

**Expected output:**

```text
Properties:
1. Oracle: result == a brute-force version (keep the first event per id, in input order). It's
   10 lines and obviously correct.
2. Idempotence: dedupe(dedupe(xs)) == dedupe(xs).
3. Invariant: len(result) == number of distinct ids, and every output event appears in the input.
Generator: lists of events whose ids come from a small pool (st.sampled_from of 5 ids), so
duplicates are common. Random UUIDs would almost never collide.
```

## Quick Reference

| Pattern | Example |
|---|---|
| Round trip | `parse(format(x)) == x` |
| Invariant | Sorted, permutation, non-negative balance |
| Idempotence | `f(f(x)) == f(x)` |
| Oracle | Fast vs brute-force implementation |
| Metamorphic | More filters → never more results |
| No crash | Any input → result or documented error |
| Failures | Shrunk case kept as `@example` / unit test |
