---
name: outlier-investigation
description: Finds outliers with robust methods, traces each to a data error or real event, and decides to fix, exclude, cap, or keep it. Use when averages look wrong or when asked to find or remove outliers.
---

# Detailed Instructions

An outlier is a question, not a row to delete. Some are errors: a unit mix-up, a test account, a
duplicated load. Some are the most important rows in the dataset: the whale customer, the fraud
spike, the outage. Detect outliers with methods the outliers can't distort. Trace each one to a
cause before acting on it, and report results with and without them, so the reader can see how
much they matter.

## When to Use

- "These numbers look off", "the average is way higher than expected", "clean the outliers"
- Before computing means, regressions, or A/B test results on skewed data (revenue, latency, sessions)
- A chart with one spike that dwarfs everything
- Setting caps or winsorization rules for a recurring report

**Don't use when:** a metric dropped or rose over time and you need the cause (use
`metric-drop-investigation`), or you're setting automated checks for a pipeline (use
`data-quality-checks`).

## Overview

Common failures:
- Using mean ± 3 standard deviations, where the outliers inflate the standard deviation and hide themselves
- Deleting rows without knowing why they're extreme
- Removing real large customers and under-reporting revenue
- Capping in one analysis and not another, so numbers don't reconcile
- Never saying how much the outliers changed the answer

This skill detects outliers with robust statistics within the right segment, traces the top ones to a cause, picks a treatment by cause, and reports the result both ways.

## Workflow Rules

### 1. Look first

1. Plot the distribution (histogram on a log scale for skewed data) and the series over time.
   Write down the median, p90, p99, and max. A max of 1,000× the p99 tells you where to look.

### 2. Detect robustly

2. Use methods the outliers can't distort:
   - **IQR fences:** below Q1 − 3×IQR or above Q3 + 3×IQR (3× for "extreme"; 1.5× flags too much on skewed data)
   - **Modified z-score with MAD:** |0.6745 × (x − median) / MAD| > 3.5
   - On skewed positive data (revenue, durations), apply these to log(x).
3. Detect within the right group. A $50k order is normal for enterprise and extreme for consumer,
   so segment first (plan, country, product).
4. For time series, compare to the same weekday or hour, or to the rolling median, not to the
   global distribution.

### 3. Trace causes

5. For the top flagged rows (or all of them, if there are few), look at the full record and check, in order:
   - **Units/scale:** cents vs dollars, ms vs s, a value exactly 100× or 1000× typical
   - **Duplicates:** the same id loaded twice, retries, a join fan-out
   - **Test or internal data:** test accounts, internal domains, load-test traffic
   - **Sentinels/defaults:** 0, −1, 9999, `1970-01-01`, a max-int value
   - **Bots/abuse:** one user/IP producing thousands of events
   - **Real events:** a bulk enterprise purchase, a viral day, an outage, a price change
6. Group the flagged rows by cause and count each group.

### 4. Treat by cause

| Cause | Treatment |
|---|---|
| Data error (units, duplicate, sentinel) | Fix at the source; correct or drop in the analysis, with a note |
| Test/internal/bot | Exclude with a documented filter |
| Real but unrepresentative for this question (one whale in an A/B test) | Report with and without; consider winsorizing at p99 or using medians |
| Real and the point (fraud spike, outage) | Keep; it may be the finding |

7. Write every exclusion rule down (the filter and the reason) and apply the same rule everywhere
   the metric is reported.

### 5. Report both ways

8. Show the key number with and without treatment ("mean order value $84 → $71 after removing
   112 duplicated rows"). If the conclusion flips, say so prominently.
9. When asked what to report, open with the answer, not the procedure: report the result both
   ways, and say plainly that a decision should not rest on one customer or one order. Then
   give the steps to produce the numbers.

## Checklist

```text
- [ ] Distribution and time series plotted; median, p90, p99, max noted
- [ ] Robust detection (IQR×3 or MAD), log scale for skewed data
- [ ] Detection done within segments / same-period comparisons
- [ ] Top outliers traced to a cause; counted by cause
- [ ] Treatment chosen per cause; filters documented
- [ ] Data errors reported to the source owner
- [ ] Results shown with and without treatment
```

## Red Flags

- "Drop anything above 3 standard deviations."
- Rows deleted with no record of what or why.
- An A/B test winner decided by one customer's order.
- Different outlier rules in the dashboard and the board deck.
- Real large customers removed from revenue totals.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "They're obviously wrong." | Then the cause is easy to name; write it down. |
| "Removing outliers makes the data cleaner." | It can remove the most important customers or the incident you're looking for. |
| "Standard deviation is the standard method." | Outliers inflate it, so the worst ones go undetected. |
| "Nobody needs the before/after." | If the conclusion depends on the treatment, the reader must know. |

## Anti-Patterns (What NOT to do)

* **Mean ± k·SD on skewed data:** misses outliers and flags normal values in the long tail.
* **Global thresholds across segments:** flags every enterprise customer and misses consumer anomalies.
* **Silent deletion:** nobody can reproduce or audit the numbers.
* **Fixing in the analysis only:** the bad data stays at the source and returns next week.
* **Capping without reporting:** readers think the capped number is the real total.

## Examples

### Example 1: average order value too high

**User:** "AOV jumped to $310 this month from about $85. Find the outliers."

**Expected output:**

```text
Distribution (Nov, 41,200 orders): median $62, p99 $480, max $1,240,000.
Robust check on log(order_value) with MAD: 37 orders flagged.

By cause:
- 29 orders with value exactly 100× the cart total (amount sent in cents to a field expecting
  dollars) from the new iOS build 7.4.0. Data error → fixed the values (÷100) in the analysis;
  reported to Mobile with the order IDs.
- 6 orders from @ourcompany.com test accounts → excluded (is_test filter was missing in this query).
- 2 real enterprise orders ($42k, $58k) from a sales-led deal → kept.

AOV: $310 as reported → $87 after fixing units and excluding tests; $85 if the 2 enterprise
orders are also excluded. Conclusion: no real AOV change; the jump was a unit bug.
```

### Example 2: outliers in an A/B test

**User:** "Variant B has 9% higher revenue per user. Ship?"

**Expected output:**

```text
One user in B spent $18,400 (next highest: $1,150). Without that user, B is +0.6% (CI −3% to +4%).
Their purchases look legitimate (a business account), so this is a real but unrepresentative value.
Report both: +9% raw, +0.6% excluding the one user, +0.8% with revenue winsorized at p99.
Decision: the lift depends on one customer, so don't ship on revenue. Use the pre-registered
metric (conversion), or run longer.
```

## Quick Reference

| Step | Rule |
|---|---|
| Look | Histogram (log), time series, median/p99/max |
| Detect | IQR×3 or MAD > 3.5, on log scale if skewed, within segments |
| Trace | Units → duplicates → test → sentinels → bots → real event |
| Treat | Fix errors at source; exclude test/bots; keep real events |
| Document | Every filter with its reason, applied everywhere |
| Report | With and without; flag if the conclusion flips |
