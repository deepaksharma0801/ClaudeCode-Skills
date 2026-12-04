---
name: ltv-model
description: Estimates customer lifetime value from cohort margin with a capped, discounted horizon and ranges, then compares it to CAC by channel. Use when asked for LTV, CLV, payback, or LTV:CAC.
---

# Detailed Instructions

LTV is a forecast dressed up as a fact. Build it from observed cohort behavior, not from
`ARPU / churn`. Use gross margin, not revenue. Cap it at a horizon the business would bet on.
Report it as a range with the assumptions next to it. When it's compared with acquisition cost,
compare like with like: the same segment, the same margin basis, and payback in months alongside
the ratio.

## When to Use

- "What's our LTV?", "LTV:CAC by channel", "how long is payback?", "how much can we spend to acquire a user?"
- Pricing, plan, or channel decisions that depend on long-term customer value
- Reviewing an LTV number in a deck or a board memo
- Subscription or repeat-purchase businesses with at least a few cohorts of history

**Don't use when:** you need the retention curves themselves (use `cohort-retention-analysis`
first; this skill builds on them), or you're forecasting a top-line total over time (use
`time-series-forecast`).

## Overview

Common LTV mistakes:
- The formula `ARPU / monthly churn` with a recent low churn, which gives a "lifetime" of 8+ years.
- Revenue instead of gross margin.
- No time limit or discounting.
- Blending all customers, so cheap high-churn channels look as good as the best ones.
- Comparing a fully-loaded CAC to a revenue LTV.
- Treating a 12-month-old cohort's extrapolated tail as observed.

This skill builds LTV from cohort margin curves, shows observed versus extrapolated parts, caps and
discounts the horizon, segments by channel or plan, and reports payback plus a range.

## Workflow Rules

### 1. Define the terms

1. Write down the definitions:
   - **Customer:** paying account, or every signup?
   - **Value:** gross margin = revenue − COGS (hosting, payment fees, support, refunds), per customer
     per month.
   - **Horizon:** 24 or 36 months is common. Don't go beyond what the business has observed or would plan for.
   - **Discount rate:** annual, e.g. 10%, converted to monthly.
   - **CAC:** paid acquisition only, or fully loaded with sales and marketing salaries. State which.

### 2. Build cohort margin curves

2. For each monthly acquisition cohort, compute **cumulative gross margin per acquired customer**
   by months since acquisition. Use the original cohort size as the denominator, so churned
   customers count as zero. This includes expansion and contraction naturally.
3. Average across cohorts, weighted by cohort size. Use only cohorts that have actually reached a given
   month (see `cohort-retention-analysis` on incomplete periods).

### 3. Extrapolate the tail carefully

4. Beyond the observed months, extend the curve with the recent **decay of monthly margin per
   acquired customer**, e.g. fit the last 6 observed months' month-over-month retention of margin.
   Mark the extrapolated part clearly.
5. Check sensitivity. Show LTV with the tail decay ±25%, and with no tail at all (observed only).

### 4. Cap and discount

6. LTV = Σ over months 1..H of margin_m / (1 + r_monthly)^m. Stop at the horizon H.
7. Never use `ARPU / churn` as the main answer. If you mention it, show why it differs (it assumes
   constant churn forever).

### 5. Segment

8. Compute LTV per acquisition channel, plan, and region, wherever the decision is made at that
   level. A blended LTV:CAC hides channels that lose money.

### 6. Compare with CAC

9. CAC = acquisition spend for the segment ÷ new paying customers it produced, in the same period
   and on the same definition.
10. Report **payback months**: the first month cumulative margin ≥ CAC. Also report the ratio
    LTV:CAC. A common rule of thumb is a ratio of 3 or more with payback under 12–18 months. Say it's
    a heuristic, not a law.

### 7. Report

11. Give point estimates and ranges, the share of LTV that is observed vs extrapolated, the
    definitions, and what would change the answer (price change, churn shift, margin change).

## Checklist

```text
- [ ] Customer, margin, horizon, discount rate, CAC definition written down
- [ ] Cohort cumulative margin per acquired customer (churned = 0)
- [ ] Only matured cohorts used at each month
- [ ] Tail extrapolation marked; sensitivity ±25% and observed-only
- [ ] Capped at the horizon and discounted
- [ ] Segmented by channel/plan where decisions are made
- [ ] CAC on the same basis; payback months and LTV:CAC
- [ ] Range, observed share, and assumptions reported
```

## Red Flags

- LTV = ARPU / churn, with churn from the best recent month.
- LTV computed on revenue.
- A "lifetime" longer than the company has existed.
- One blended LTV:CAC for every channel.
- No statement of how much of the number is observed.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "ARPU/churn is the standard formula." | It assumes constant churn forever and usually overstates LTV badly. |
| "Margin is hard to get; revenue is close enough." | With 25% COGS, revenue overstates LTV by a third. |
| "Blended numbers are simpler." | They hide the channel you should stop paying for. |
| "We'll be around for 10 years." | Then show the 10-year number as an upside scenario, not the base. |

## Anti-Patterns (What NOT to do)

* **Uncapped horizons:** most of the value sits in years nobody has observed.
* **Including unmatured cohorts at late months:** survivors bias the curve upward.
* **Mismatched CAC:** a paid-only CAC against an all-signups LTV.
* **Single-point answers:** decision makers can't tell a solid number from a guess.
* **Ignoring refunds and support costs:** margin looks better than it is.

## Examples

### Example 1: subscription SaaS by channel

**User:** "What's our LTV and LTV:CAC by channel? We have 30 months of cohorts."

**Expected output:**

```text
Definitions: paying accounts; gross margin = revenue − hosting − payment fees − support (78% of
revenue on average); horizon 36 months; 10%/yr discount (0.80%/month); CAC = paid media + agency
fees ÷ new paying accounts, Jan–Jun 2026.

Cumulative discounted margin per acquired customer (cohorts weighted by size):
| Channel | Observed to m24 | 36-mo LTV | Range (tail ±25%) | CAC | LTV:CAC | Payback |
|---|---|---|---|---|---|---|
| Organic | $1,020 | $1,340 | $1,260–1,410 | $90 | 14.9 | 2 mo |
| Paid search | $610 | $760 | $720–800 | $310 | 2.5 | 9 mo |
| Paid social | $240 | $280 | $270–290 | $260 | 1.1 | 26 mo |
| Blended | $690 | $880 | $830–925 | $215 | 4.1 | 6 mo |

Months 25–36 are extrapolated from the last 6 months' margin retention (97.1%/month). About 25% of
the organic LTV comes from those extrapolated months.
Takeaway: the blended 4.1 looks healthy, but paid social pays back only after month 26, past what
we've observed. Cut it or fix activation. The naive ARPU/churn formula gives $2,950 blended,
because it assumes 1.9% churn forever.
```

### Example 2: a too-good LTV in a deck

**User:** "Our deck says LTV is $12,000 and CAC is $400, so 30:1. Sanity check?"

**Expected output:**

```text
$12,000 came from $150 ARPU ÷ 1.25% monthly churn, which is 80 months on revenue.
- Gross margin is 70%: $105/month, not $150.
- Churn is 1.25% only for the last quarter. The first-year cohort average is 4%/month.
- Cohort data only covers 22 months.
Rebuilt from cohorts (36-month cap, 10% discount, margin): ~$2,600 (range $2,300–2,900), so
LTV:CAC ≈ 6.5 with payback in ~5 months. Still good, but the deck should use this figure and say
how it was built.
```

## Quick Reference

| Item | Default |
|---|---|
| Value | Gross margin, not revenue |
| Method | Cohort cumulative margin per acquired customer |
| Horizon | Capped (24–36 months), discounted |
| Tail | Extrapolated, marked, sensitivity-tested |
| Segments | Per channel/plan where decisions happen |
| Comparison | Same-basis CAC; payback months + ratio |
| Output | Range + observed share + assumptions |
