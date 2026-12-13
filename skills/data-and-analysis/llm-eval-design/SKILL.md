---
name: llm-eval-design
description: Builds an eval set and graders for an LLM or RAG feature, scoring retrieval and answers separately, with sample sizes that can detect a real change. Use before shipping or comparing prompts or models.
---

# Detailed Instructions

An LLM feature without an evaluation set is changed by feel: someone tries five questions,
likes the answers, and ships. Build the evaluation from real traffic, decide what "correct" means
per case before running anything, and grade each part of the pipeline separately. A RAG answer
can be wrong because retrieval missed the document or because generation ignored it, and those
need different fixes. Report scores with their uncertainty. On 50 cases, a 4-point difference
between two prompts is noise.

## When to Use

- "How do we know the new prompt / model / chunking is better?"
- Before launching an LLM, RAG, or agent feature, or switching models
- Quality complaints with no way to measure them ("answers got worse last week")
- Setting up LLM-as-judge grading, or checking whether an existing judge can be trusted
- Choosing between models on cost and quality

**Don't use when:** a single prompt is producing obviously broken output on known inputs (fix it
with `llm-prompt-design`, which uses a small case set), or the question is a classic A/B test of
user behavior with live traffic (use `experiment-design` and `ab-test-readout`).

## Overview

Common failures: test sets written by the developer that look nothing like real questions; one
end-to-end "quality" score that can't say what broke; LLM judges that nobody checked against
human labels; comparisons on 30 cases where the difference is smaller than the noise; and test
cases leaking into the prompt's examples. This skill samples real inputs into a stratified set,
writes per-case expectations, scores retrieval and generation separately with the cheapest
reliable grader for each check, validates any LLM judge against human labels, sizes the set for
the difference you need to detect, and turns it into a regression gate.

## Workflow Rules

### 1. Define what correct means

1. **Write the quality dimensions that matter for this feature**, with the cost of each failure:
   correctness, groundedness (claims supported by retrieved sources), completeness, refusal when
   the answer isn't available, format, tone, safety. Rank them; you won't grade all equally.
2. **Make each dimension checkable.** "Helpful" isn't gradable. "Answers the question asked, cites
   at least one retrieved source, and says 'I don't know' when no source covers it" is.

### 2. Build the set from reality

3. **Sample real inputs** from logs or support tickets (with personal data removed), stratified by
   topic, difficulty, and language, so rare but important slices are represented. Add every
   known production failure and a slice of adversarial inputs (prompt injection in retrieved
   text, out-of-scope questions, questions with no answer in the corpus).
4. **Write the expectation per case**: the reference answer or the key facts it must contain, the
   document IDs that should be retrieved (for RAG), and whether the right behavior is to refuse.
   Have a domain expert review a sample; developer-written answers carry developer blind spots.
5. **Split dev and test.** Iterate on dev; touch test only to confirm. Never copy test cases into
   prompt examples.

### 3. Grade each stage with the cheapest reliable grader

6. **Retrieval** (no LLM needed): recall@k (did any of the expected documents appear in the top
   k?) and MRR. If recall@5 is 60%, no prompt change can fix the other 40%.
7. **Generation, by grader type**, cheapest first:

   | Check | Grader |
   |---|---|
   | Format, schema, length, required fields | Code |
   | Exact facts (numbers, names, dates, labels) | Code: normalized match or regex |
   | Refused when it should / answered when it should | Code on a refusal marker, or LLM judge |
   | Groundedness, completeness, correctness in prose | LLM judge with a rubric |
   | Tone, usefulness | LLM judge pairwise, or humans for high stakes |

8. **LLM judge rules:** one dimension per judge call; a written rubric with pass/fail criteria
   rather than a 1–10 score; the judge sees the question, the retrieved context, and the reference
   answer; ask for its reasoning before the verdict; use a judge model at least as capable as the
   one being graded. For pairwise comparisons, run both orders (A/B and B/A) and count a win only
   if it holds in both, to cancel position bias.
9. **Validate the judge before trusting it.** Label 50–100 outputs by hand, run the judge, and
   compute agreement (and Cohen's kappa). Below about 0.8 agreement, fix the rubric before using
   its scores.

### 4. Size it and report with uncertainty

10. **The set must be big enough for the decision.** A pass rate p on n cases has a 95% margin of
    about ±1.96·√(p(1−p)/n). At p = 0.85: n = 50 → ±9.9 points; n = 200 → ±4.9; n = 800 → ±2.5.
    To detect a 5-point change, you need a few hundred cases.
11. **Compare variants on the same cases** (paired). Count the cases where A passes and B fails,
    and the reverse. That's more sensitive than comparing two overall rates. Run nondeterministic
    configurations 3+ times per case.
12. **Report per slice**, not only the overall score: a new model can gain 3 points overall
    while losing 15 points on non-English questions.
13. **Track cost and latency** (p50/p95, tokens per answer) beside quality. A 2-point gain at 3×
    the cost is a business decision, not an automatic win.

### 5. Make it a gate

14. **Run the eval in CI** on prompt, model, retrieval, or chunking changes. Fail on a drop in the
    top-priority dimension beyond the margin of error, or on any regression in a must-pass slice
    (safety, refusals).
15. **Keep growing the set**: every production failure becomes a test case.

## Checklist

```text
- [ ] Quality dimensions ranked, each with a checkable definition
- [ ] Cases sampled from real traffic, stratified, PII removed
- [ ] Known failures, adversarial, and no-answer cases included
- [ ] Per-case expectations reviewed by a domain expert
- [ ] Dev/test split; no test cases in prompt examples
- [ ] Retrieval scored separately (recall@k, MRR)
- [ ] Cheapest reliable grader per check; LLM judges use rubrics, one dimension each
- [ ] Judge agreement with human labels measured (target ≥ 0.8)
- [ ] Set size gives a margin smaller than the change that matters
- [ ] Paired comparison, per-slice results, cost and latency reported
- [ ] Wired into CI as a regression gate
```

## Red Flags

- "We tried it on ten questions and it looked better."
- One overall score with no breakdown by retrieval vs. generation or by slice.
- An LLM judge giving 1–10 scores that nobody has compared with human labels.
- A 2-point improvement declared on 60 cases.
- The test questions were written by the person who wrote the prompt.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "The judge is GPT-class, it's reliable." | Judges have position, length, and self-preference biases. Measure agreement first. |
| "We don't have labeled data." | Label 100 real cases in an afternoon; that beats any synthetic set. |
| "End-to-end score is what users feel." | It can't tell you whether to fix retrieval or the prompt. Score both. |
| "Bigger eval sets are too expensive." | A few hundred cases on a small judge costs a few dollars; a bad model switch costs more. |
| "Synthetic questions are fine." | Generated questions are cleaner than real ones. Use them only to fill thin slices. |

## Anti-Patterns (What NOT to do)

* **Testing on the developer's own questions** — they match the prompt's assumptions.
* **One blended score** — hides which stage failed and which slice regressed.
* **Unvalidated LLM judges** — a confident grader that disagrees with experts measures nothing.
* **Comparing variants on different case samples** — differences come from the samples, not
  the variants.
* **Declaring wins inside the noise** — report margins and paired counts.

## Examples

### Example 1: should we switch models for the help-center bot?

**User:** "We want to move our RAG help bot from model A to cheaper model B. How do we decide?"

**Expected output:**

```text
Set: 400 questions sampled from 3 months of chat logs (PII scrubbed), stratified:
  billing 120, product how-to 160, troubleshooting 80, non-English 40; plus 30 known
  failures, 25 with no answer in the docs, 15 with injected instructions in a retrieved page.
Expectations: expected doc IDs + 2-4 key facts per answer, reviewed by 2 support leads.

Retrieval is unchanged by the model switch: recall@5 = 88% (measured once).
Graders: key facts by an LLM judge with a rubric (validated: 92% agreement, kappa 0.81 on
100 hand-labeled answers); refusals and citations by code.

Results (each case run 3x, majority vote; paired):
                     A        B
  Correct            84.5%    82.0%   (±3.6 pts at n=400)
  Paired: A pass / B fail 31 cases; B pass / A fail 21 cases -> difference not significant
  Refused correctly  23/25    17/25   <- B answers from nowhere on 6 no-answer questions
  Non-English        80%      65%     <- B much weaker here (n=40, wide margin, but large)
  Cost / answer      $0.012   $0.004
  p95 latency        3.1 s    1.9 s
Recommendation: not a drop-in switch. B is fine on English how-to and billing, but fails
on no-answer refusals and non-English. Options: route non-English to A, and fix B's refusal
behavior with a prompt change, then re-run this set.
```

### Example 2: "answers got worse"

**User:** "Support says bot answers got worse since we re-chunked the docs. Prove it either way."

**Expected output:**

```text
Run the existing 400-case set against both indexes, scoring retrieval separately:
  recall@5 old chunks 88% -> new chunks 71%. Generation given the same context: no change.
So the regression is retrieval: the new 200-token chunks split tables and step lists from
their headings. Fix chunking (keep heading paths in each chunk, ~500 tokens with overlap),
re-run, and add the 17 regressed questions to the must-pass slice.
```

## Quick Reference

| Decision | Default |
|---|---|
| Source of cases | Real traffic, stratified, + failures, adversarial, no-answer |
| Expectations | Key facts / expected doc IDs, expert-reviewed |
| Retrieval metric | recall@k, MRR, scored separately |
| Grader choice | Code first; LLM judge only for prose judgments |
| Judge setup | Rubric, one dimension, reasoning first, validated vs. humans (≥ 0.8) |
| Pairwise | Both orders; win must hold in both |
| Sample size | ±1.96·√(p(1−p)/n); a few hundred cases for 5-point changes |
| Comparison | Same cases, paired counts, per slice, plus cost and latency |
| Gate | CI on any prompt/model/retrieval change |
