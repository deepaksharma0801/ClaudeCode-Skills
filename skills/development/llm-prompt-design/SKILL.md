---
name: llm-prompt-design
description: Designs or fixes the prompt behind an LLM feature (system prompt, examples, output format, tool descriptions) and tests it on real cases. Use when a prompt gives wrong, flaky, or malformed output.
---

# Detailed Instructions

A production prompt is code: it needs a spec, test cases, and a change log, not a sequence of
tweaks tried on one input. Write down what a correct output looks like and collect real failing
inputs *before* editing the prompt. Then make one change at a time and re-run every case, because
a wording change that fixes one input often breaks two others. Explain the task and the reasons
behind its rules in plain language. Models follow a well-explained goal better than a list of
capitalized MUSTs.

## When to Use

- "This prompt sometimes returns the wrong thing / ignores an instruction / breaks the JSON"
- Writing a system prompt for a new LLM feature (classifier, extractor, summarizer, agent)
- Writing tool or function descriptions for an agent that picks the wrong tool
- Output format problems: extra prose around JSON, inconsistent fields, wrong length
- A prompt that grew to pages of special cases and nobody knows which ones still matter

**Don't use when:** you need to measure quality across many inputs or compare models (build the
test set with `llm-eval-design` first, then come back), the problem is retrieval returning the
wrong documents (fix retrieval, then measure it with `llm-eval-design`), or the task is a Claude
Code skill's `SKILL.md` (follow this repo's `docs/QUALITY.md`).

## Overview

Prompt work fails in predictable ways. People edit against one example until it looks right,
then ship regressions on inputs they didn't re-check. They pile on "IMPORTANT: NEVER…" lines that
conflict with each other. They ask for JSON in prose instead of using structured output. And they
give examples that are all the same shape, so the model copies the shape instead of learning the
rule. This skill turns the prompt into a spec, builds a small case set from real inputs including
failures, restructures the prompt into clear sections, enforces format with the API's tools
rather than pleading, and iterates one change at a time against the whole set.

## Workflow Rules

### 1. Write the spec and the cases first

1. **State the task in one paragraph**: who the output is for, what it's used for, and what a
   wrong output costs (a misrouted ticket, a bad refund, an unsafe answer). Include this in the
   prompt too; context about purpose improves judgment on unanticipated inputs.
2. **Collect 15–30 real inputs**: typical ones, every reported failure, and edge cases (empty,
   very long, another language, adversarial "ignore previous instructions", ambiguous). Write the
   expected output or a pass/fail rule for each. This is the regression set. For anything larger,
   use `llm-eval-design`.
3. **Run the current prompt on every case and record the pass rate** before changing anything.
   Use the production model and settings (temperature, max tokens), and run flaky cases 3–5 times.

This applies most when the request is "fix this one failing example". Never edit the prompt
for a single input first: write the regression set around it (the reported case plus its
siblings, e.g. other negations, sarcasm, and mixed reviews for a sentiment failure), get the
baseline score, then change the prompt and re-run the whole set. If you can't run the model,
hand over the set and say plainly that the baseline and re-run are the user's next steps.

### 2. Structure the prompt

4. **Order:** role and purpose → context the model needs (definitions, policies, data, clearly
   delimited, e.g. in XML tags such as `<policy>…</policy>`) → the task and decision rules → output
   format → examples. Put long reference documents before the question, not after.
5. **Rules with reasons.** "Mark as `billing` only when the customer mentions a charge, invoice,
   or refund, because the billing team can't act on general account questions" generalizes better
   than "ONLY use billing for billing issues!!!".
6. **Resolve conflicts explicitly.** When two rules can both apply, say which wins ("If a message
   is both a bug report and a cancellation request, label `cancellation`").
7. **Say what to do when unsure.** Give an explicit escape (`"label": "unclear"`, or ask a
   clarifying question). Without one, the model guesses confidently.

### 3. Make the output machine-safe

8. **Enforce format with the API, not with words**: structured outputs / JSON schema mode, tool
   calls with a schema, or a response prefill where supported. Validate every response in code and
   retry once on failure, logging failures.
9. **Ask for reasoning before the answer** when the task needs judgment (a `reasoning` field
   before `label`, or the model's extended thinking if available), and keep it out of the user's
   view if it's not meant for them.
10. **Tool descriptions are prompts.** For each tool, say what it does, when to use it, when *not*
    to use it (name the alternative tool), and what each parameter means with an example value.

### 4. Examples

11. **3–5 diverse examples** covering different labels and difficulty, including one hard or
    borderline case with the correct handling. Identical-looking examples get copied: the model
    starts matching their length and phrasing.
12. **Never put the test cases in the prompt as examples.** That only memorizes the test set.

### 5. Iterate and record

13. **One change per iteration, re-run the whole set**, and keep the change only if the pass rate
    goes up without new failures. Record each change and its before/after score in a changelog
    next to the prompt.
14. **Delete rules that no case needs.** Remove a rule, re-run; if nothing fails, it was dead
    weight that cost tokens and attention.
15. **Ship with the case set in CI** so the next model upgrade or edit is checked against it.

## Checklist

```text
- [ ] Task, audience, and cost of a wrong output written down
- [ ] 15–30 real cases incl. every reported failure and edge cases, with expected outputs
- [ ] Baseline pass rate on the production model and settings
- [ ] Prompt sections: purpose, delimited context, rules with reasons, format, examples
- [ ] Rule conflicts resolved; explicit "unsure" path
- [ ] Format enforced by schema/tool/prefill and validated in code
- [ ] 3–5 diverse examples, none from the test set
- [ ] One change per iteration; whole set re-run; changelog with scores
- [ ] Case set wired into CI
```

## Red Flags

- "It works now" after checking the one input from the bug report.
- A fourth "IMPORTANT" or "NEVER" line in capitals.
- "Please respond with ONLY valid JSON" and a regex to strip the prose around it.
- All examples are the same label or the same length.
- No one can say what pass rate the current prompt has.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "I tested it on the failing example." | Prompt changes have side effects. Re-run every case. |
| "Capital letters make it follow the rule." | Explaining why works better and doesn't make the model over-apply the rule elsewhere. |
| "The model knows what we mean." | It knows what you wrote. Ambiguity becomes inconsistency across runs. |
| "We'll switch to a bigger model." | Often the spec is ambiguous; a bigger model guesses differently, not correctly. Measure both. |
| "Building test cases takes too long." | 20 cases take an hour; one regression in production takes longer. |

## Anti-Patterns (What NOT to do)

* **Tuning on one example** — fixes it and silently breaks others.
* **Stacking exceptions** — each new "except when…" interacts with every older one; restructure
  into a decision rule instead.
* **Format by pleading** — use the API's structured output or tools and validate in code.
* **Examples copied from the test set** — inflates the score and hides real failures.
* **Changing prompt and model in the same step** — you can't tell which one helped.

## Examples

### Example 1: support ticket router mislabels refunds

**User:** "Our ticket classifier labels refund requests as `account` about 20% of the time. Here's
the prompt: 'You are a helpful assistant. Classify the ticket into billing, account, technical,
or other. ONLY respond with the label.'"

**Expected output:**

```text
Baseline: built 24 cases from last week's tickets (8 refunds incl. the 5 reported misroutes,
6 account, 6 technical, 4 ambiguous). Current prompt: 17/24 (71%). All 5 misroutes mention
"my account was charged". The word "account" pulls them to the account label.

Revised prompt (changes 1-3 applied one at a time):
  You route customer support tickets to the team that can act on them. A wrong route delays
  the customer by about a day, so when a ticket fits two teams, follow the rules below.

  <teams>
  billing: charges, invoices, refunds, payment methods. Wins over account whenever money moved
    or should move, even if the customer says "account".
  account: login, profile, plan changes with no charge dispute, data export.
  technical: errors, outages, bugs, integrations.
  other: none of the above, or too unclear to route (a human will triage).
  </teams>

  Return JSON matching the schema: {"reasoning": string, "team": enum}.
Format: enforced with the API's JSON-schema output, not wording; validated in code.
Examples: 4 (one per team) incl. "My account was charged twice" -> billing.

Results: 1) team definitions with reasons 19/24; 2) billing-wins rule 22/24; 3) reasoning
field first 23/24. Remaining miss is truly ambiguous ("cancel and refund?"), now routed to
billing, which the team agreed is fine. Changelog and cases saved; cases added to CI.
```

### Example 2: agent picks the wrong tool

**User:** "Our agent keeps calling `search_docs` when users ask about their own orders."

**Expected output:**

```text
Tool descriptions are the prompt here. Current: search_docs "Searches documents",
get_order "Gets order". Rewritten:
  search_docs: Searches public help-center articles about how the product works. Use for
    "how do I…" questions. Do not use for a specific customer's orders, payments, or account
    data; use get_order or get_account for those.
  get_order: Looks up one of the signed-in customer's orders by order ID or recent date.
    Use whenever the user refers to "my order", a delivery, or an order number. order_id: e.g.
    "ORD-48213"; omit to list the 5 most recent orders.
Re-ran 15 routing cases: 9/15 -> 15/15.
```

## Quick Reference

| Step | Default |
|---|---|
| Before editing | Spec + 15–30 real cases + baseline score |
| Prompt order | Purpose → delimited context → rules with reasons → format → examples |
| Unsure inputs | Explicit escape label or clarifying question |
| Output format | Schema/tool/prefill + validate in code |
| Judgment tasks | Reasoning field before the answer |
| Examples | 3–5, diverse, never from the test set |
| Iteration | One change, whole set, keep only net gains, log it |
| Tool descriptions | What, when, when not (name the alternative), params with examples |
