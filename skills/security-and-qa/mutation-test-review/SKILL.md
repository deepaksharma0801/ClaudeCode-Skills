---
name: mutation-test-review
description: Runs mutation testing on critical code to find tests that run lines without checking results, then adds assertions that kill survivors. Use when coverage is high but bugs slip, or a mutant survived.
---

# Detailed Instructions

Line coverage says a test *ran* the code, not that it would *notice* if the code were wrong.
Mutation testing makes small changes to the code (flips `>` to `>=`, replaces a return value,
deletes a call) and reruns the tests. If no test fails, that "surviving mutant" is a bug your
suite would let through. Run it on the code where bugs cost the most, read the survivors, and add
the missing assertions. Don't chase a 100% score.

## When to Use

- "Coverage is 90% but bugs keep getting through", "are our tests any good?"
- Critical logic: pricing, permissions, billing, parsing, state machines, validation
- Reviewing a test suite written quickly (or generated) that may assert very little
- Before a refactor of important code, to check the tests will catch a mistake

**Don't use when:** there are few or no tests yet (write them first with `test-plan-writer` or
`tdd-workflow`), or tests fail intermittently (use `flaky-test-investigator`; mutation results
are meaningless on a flaky suite).

## Overview

Mutation testing fails in practice when people run it on the whole codebase (it takes hours,
then the report is ignored), chase the score instead of reading survivors, "fix" survivors with
assertions that mirror the implementation, or count equivalent mutants (changes that don't change
behavior) as gaps. This skill scopes the run to critical modules, triages survivors into
real gaps vs equivalent or low-value ones, writes behavior-level assertions for the real gaps,
and sets a scoped threshold in CI.

## Workflow Rules

### 1. Scope it

1. Pick 1–5 critical modules. Mutation runs re-execute tests per mutant, so a whole-repo run can
   take hours. Make sure the tests for those modules pass reliably first.
2. Tools:
   - JS/TS: Stryker (`npx stryker run --mutate "src/pricing/**/*.ts"`)
   - Python: mutmut (`mutmut run --paths-to-mutate src/pricing/`), or cosmic-ray
   - Java/Kotlin: PIT (`mvn org.pitest:pitest-maven:mutationCoverage -DtargetClasses=com.acme.pricing.*`)
   - C#: Stryker.NET; Go: go-mutesting; Rust: cargo-mutants
3. Use incremental or diff mode where the tool supports it (Stryker `--incremental`, PIT
   `withHistory`, cargo-mutants `--in-diff`) so later runs are fast.

### 2. Triage survivors

4. For each surviving mutant, read the diff and decide:
   - **Real gap:** a plausible bug the tests miss (boundary `>`→`>=`, a dropped condition, a
     returned value nobody checks). Fix these.
   - **Equivalent:** the change doesn't alter behavior (e.g. `i < len` → `i != len` in a loop
     that increments by 1). Mark it ignored with a comment.
   - **Low value:** logging, metrics, or messages. Exclude these by config rather than adding assertions.
5. Also look at **no coverage** mutants: code no test runs at all. Decide whether it needs tests or
   should be deleted.

### 3. Kill real survivors properly

6. Add an assertion on **observable behavior** that the mutant would break:
   - A boundary mutant needs tests at the boundary and one past it (exactly 100 and 101).
   - A removed call (`audit.log(...)` deleted) needs an assertion that the side effect happened.
   - A changed return value needs the result checked, not just "doesn't throw".
7. Rerun the tool on that file and confirm the mutant is now killed and the test still passes on
   the real code.

### 4. Keep it running

8. Add a CI job for the scoped modules with a threshold set just under the current score (e.g.
   `break: 75` in Stryker), so it catches regressions without blocking unrelated work. Run it on PRs
   that touch those paths, or nightly.
9. Raise the threshold as gaps are fixed. Never lower it just to get a PR merged.

## Checklist

```text
- [ ] 1–5 critical modules chosen; their tests pass reliably
- [ ] Tool run scoped (and incremental where possible)
- [ ] Each survivor triaged: real gap, equivalent, or low value
- [ ] No-coverage code reviewed: test it or delete it
- [ ] Real gaps killed with behavior assertions (boundaries, side effects, results)
- [ ] Mutants rerun and confirmed killed
- [ ] Scoped CI threshold just under the current score
```

## Red Flags

- "We have 95% coverage, so the tests are fine."
- Tests that call the function and assert nothing (or only `not None`).
- Running mutation testing on the whole monorepo once, then never again.
- Killing a mutant by asserting the exact internal call sequence.
- Lowering the threshold to merge.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "Mutation testing is too slow." | Scoped to a few critical modules and run incrementally, it takes minutes. |
| "100% mutation score is the goal." | Equivalent mutants make 100% impossible and not worth chasing. |
| "That survivor is an edge case nobody hits." | Boundary bugs are exactly the ones that reach production. |
| "Coverage already shows what's tested." | Coverage shows what ran, not what was checked. |

## Anti-Patterns (What NOT to do)

* **Whole-repo runs:** hours of compute and a report too big to act on.
* **Score-chasing:** assertions written to kill mutants rather than to describe behavior.
* **Implementation-mirroring assertions:** they break on every refactor.
* **Ignoring no-coverage mutants:** that code isn't tested at all.
* **Running on a flaky suite:** survivors and kills become random.

## Examples

### Example 1: pricing module

**User:** "Our pricing module has 94% line coverage but we shipped a discount bug. Check the tests."

**Expected output:**

```text
Ran: npx stryker run --mutate "src/pricing/**/*.ts" (212 mutants, 4 min)
Score: 71% — killed 150, survived 48, no coverage 14

Triage of the 48 survivors:
- 31 real gaps, for example:
  · discount.ts:22  `if (qty >= 10)` → `if (qty > 10)` survived. No test at exactly 10 items.
    (This is the shipped bug's boundary.)
  · tax.ts:41  `Math.round(x)` → `x` survived. Tests only use amounts with no fractional cents.
  · coupon.ts:58  `audit.record(coupon)` call removed, survived. Nothing checks the audit entry.
- 9 equivalent (loop conditions) → ignored with comments
- 8 in log messages → excluded via config
14 no-coverage mutants in legacyPromo.ts → unused since 2025; delete it (see dead-code-removal).

Added tests: qty 9/10/11 boundaries; a $10.005 amount rounding check; audit entry asserted.
Rerun: all 31 real gaps killed. With 17 mutants ignored/excluded and legacyPromo.ts deleted,
181 mutants remain and all are killed.
CI: Stryker on PRs touching src/pricing/**, thresholds { high: 95, low: 90, break: 95 }.
```

### Example 2: equivalent mutant

**User:** "Stryker says `for (let i = 0; i < arr.length; i++)` → `i !== arr.length` survived. Write a test?"

**Expected output:**

```text
No test can kill this one: i starts at 0 and increases by 1, so `<` and `!==` stop at the same
point. It's an equivalent mutant. Mark it with a `// Stryker disable next-line EqualityOperator:
equivalent` comment and move on. A test written to kill it would only describe the loop's mechanics.
```

## Quick Reference

| Step | Rule |
|---|---|
| Scope | 1–5 critical modules, stable tests, incremental runs |
| Triage | Real gap / equivalent / low value; review no-coverage |
| Fix | Behavior assertions: boundaries, side effects, results |
| Verify | Rerun; mutant killed, test green on real code |
| CI | Scoped job, threshold just under current, only goes up |
