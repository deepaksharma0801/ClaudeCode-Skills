---
name: vendor-evaluation
description: Runs a vendor or build-vs-buy evaluation with requirements set up front, weighted scoring, three-year total cost, security and exit checks, and a hands-on trial. Use when choosing a tool or supplier.
---

# Detailed Instructions

Vendor choices go wrong when the team picks the best demo and then writes the criteria to match. Agree
on requirements and weights *before* talking to vendors, separate must-haves from scored criteria,
and compare total cost over three years, not the first-year price. Check security, data ownership, and
how you'd leave. Test the top two with a real trial on your own data, then write a short decision memo
that shows the scores, the costs, and the risks you're accepting.

## When to Use

- "Help us choose between Datadog, New Relic, and Grafana", "should we build or buy?"
- Selecting SaaS tools, agencies, contractors, or infrastructure providers
- Renewals where you're considering switching
- Writing the evaluation summary for leadership or procurement

**Don't use when:** you're responding to a buyer's RFP as the vendor (use
`rfp-response-writer`), or recording a decision that's already made (use `decision-memo`).

## Overview

Evaluations fail through:
- Criteria written after the favorite is picked.
- No difference between deal-breakers and nice-to-haves.
- Comparing list prices instead of three-year cost with implementation and people time.
- Skipping security review until after signing.
- No exit plan for data export.
- Choosing from demos instead of trials.
- Build-vs-buy decisions that ignore maintenance cost.

This skill sets up the criteria first, then gathers evidence, scores, and recommends.

## Workflow Rules

1. **Problem and requirements first**: the problem, users, scale, integrations, and constraints. Split
   into **must-haves** (pass/fail) and **scored criteria** with weights adding to 100, agreed with
   stakeholders before any demo.
2. **Long list → short list**: 5–8 options from peers, analyst reports, and review sites; drop any that
   fail a must-have. Include "build" and "do nothing/keep current" as options when realistic.
3. **Same questions to every vendor**: a written list covering features, roadmap, SLA, support,
   security, pricing. Ask for references from customers of your size.
4. **Three-year total cost**: licenses at expected growth, implementation, migration, training,
   internal people time to run it, and price increases at renewal. For "build", include
   engineering time to build *and* maintain (often 20–30% of build cost per year).
5. **Security and legal**: SOC 2 Type II or ISO 27001 report, data location, encryption, SSO/SCIM,
   subprocessors, DPA, breach notification terms (`privacy-data-review` for personal data).
6. **Exit**: data export format and completeness, contract term and termination, what happens to data
   after cancellation, and how locked-in the integration is.
7. **Trial the top 2**: a time-boxed trial with real use cases and success criteria written in advance,
   by the people who'll use it. Score from the trial, not the demo.
8. **Score** each criterion 1–5 with a one-line justification, by at least two evaluators. Show the
   weighted total and check whether the winner changes under reasonable weight changes.
9. **Recommend** in a one-page memo: recommendation, scores table, three-year cost, key risks and
   mitigations, and negotiation points (term, price caps, SLA credits).

## Checklist

```text
- [ ] Problem, must-haves, weighted criteria agreed before demos
- [ ] Short list includes build/keep-current where realistic
- [ ] Same question set; references at similar scale
- [ ] Three-year TCO incl. implementation and people time
- [ ] Security, data, and legal reviewed
- [ ] Exit: export, term, lock-in
- [ ] Hands-on trial of top 2 with predefined success criteria
- [ ] Scores with justifications; weight sensitivity; one-page recommendation
```

## Red Flags

- The criteria document is dated after the favorite vendor's demo.
- First-year discount compared with another vendor's list price.
- "Security will review after we sign."
- No way to export data in a usable format.
- Build option costed as one engineer for one quarter, with no maintenance.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "Everyone uses vendor X." | Popular doesn't mean right for your scale, budget, or constraints. |
| "The demo showed everything." | Demos are scripted; trials with your data show the gaps. |
| "Building is cheaper, no license." | Maintenance, on-call, and opportunity cost usually exceed the license. |
| "We can switch later if needed." | Without export and short terms, switching costs grow every month. |

## Anti-Patterns (What NOT to do)

* **Criteria after the fact:** scoring justifies a decision already made.
* **Sticker-price comparison:** ignoring implementation, people time, and renewals.
* **Late security review:** deal-breakers found after signing.
* **Demo-based decisions:** no hands-on trial.
* **No exit plan:** data and integrations locked in.

## Examples

### Example 1: observability platform

**User:** "Compare three observability vendors for our 40-engineer team."

**Expected output:**

```text
Must-haves (all three pass): OpenTelemetry ingest, SSO/SCIM, SOC 2 Type II, EU data region.

| Criterion (weight)          | Vendor A | Vendor B | Vendor C |
|-----------------------------|----------|----------|----------|
| Fit to use cases (30)       | 4        | 5        | 3        |
| Security & compliance (20)  | 5        | 3        | 4        |
| 3-year cost (20)            | 3        | 4        | 5        |
| Integration effort (15)     | 4        | 3        | 4        |
| Support & viability (15)    | 4        | 3        | 3        |
| Weighted score (out of 5)   | 4.00     | 3.80     | 3.75     |

3-year TCO (licenses at 30%/yr growth + implementation + 0.25 FTE to run):
A $186k · B $150k · C $120k.
Sensitivity: if cost weight rises to 30 (fit to 20), C leads (3.95 vs A 3.90). The ranking depends on
how much the cost difference matters.
Trial (2 weeks, 3 services): A met 9/10 success criteria, B 8/10.
Recommendation: A, negotiating a 3-year price cap ≤ 5%/yr and a 30-day export guarantee.
Risk: highest cost; mitigate with sampling and retention tiers.
```

### Example 2: build vs buy

**User:** "We could build our own feature flag system in a month instead of paying $24k a year."

**Expected output:**

```text
Compare 3-year cost, not just year one:
Buy: $24k × 3 = $72k (plus ~2 days setup).
Build: 1 engineer-month to build (~$20k loaded) + maintenance (targeting rules, audit log, SDKs for
3 languages, on-call) at ~25% of build per year at minimum, realistically more as needs grow, plus
the features you'd still be missing (experiments, scheduled rollouts).
Build wins only if flags are core to your product or you have constraints no vendor meets.
Trial a vendor for 30 days against your must-haves before deciding.
```

## Quick Reference

| Step | Rule |
|---|---|
| Criteria | Must-haves + weights, agreed before demos |
| Options | Include build and keep-current |
| Cost | Three-year TCO with people time |
| Risk | Security, legal, exit checked before signing |
| Evidence | Trial top 2 with predefined success criteria |
| Decide | Justified scores, sensitivity, one-page memo |
