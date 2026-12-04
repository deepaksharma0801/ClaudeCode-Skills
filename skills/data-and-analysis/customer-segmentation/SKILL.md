---
name: customer-segmentation
description: Segments customers with RFM rules or clustering into a few stable, sized, named groups tied to actions. Use when asked to segment customers, build data personas, or find high-value groups.
---

# Detailed Instructions

A segmentation is only useful if each group leads to a different action and stays meaningful from
month to month. Start from the decision the segments will drive. Use the simplest method that
separates customers on the dimensions that matter: rules and RFM before clustering. Check that the
groups are large enough to act on and stable over time. Name each group by its behavior, with its
size and the action it gets.

## When to Use

- "Segment our customers", "who are our best customers?", "build personas from usage data"
- Targeting for marketing, lifecycle email, sales prioritization, or pricing tiers
- Reviewing a clustering output that produced 11 unexplained clusters
- Defining at-risk or high-value groups for a dashboard

**Don't use when:** you're comparing groups by signup month over time (use
`cohort-retention-analysis`), or you need a causal answer about what drives behavior (use
`experiment-design`).

## Overview

Segmentations fail in a few ways:
- Clustering is run first, with no decision in mind.
- Raw, skewed features (spend, sessions) let one variable dominate the clusters.
- Too many segments to act on.
- Segments are labeled by cluster number, so nobody remembers what they mean.
- Membership is never checked for stability, so a customer jumps segments every month.
- The segment definition can't be reproduced for new customers.

This skill starts from the decision, chooses rules/RFM or clustering, prepares the features,
picks a small number of segments, profiles and names them, checks stability and size, and writes
assignment logic that can run in production.

## Workflow Rules

### 1. Start from the decision

1. Write down what will differ per segment: the message, the offer, the sales touch, the price, the
   product roadmap. If two segments would get the same treatment, they're one segment.
2. Choose the unit (account or user) and the time window (e.g. the last 12 months of behavior).

### 2. Pick the method

3. Default to **rules or RFM**: they're transparent and easy to run in production.
   - **RFM:** Recency (days since last purchase), Frequency (orders in the window), Monetary
     (margin in the window). Score each 1–5 by quintile, then group the score combinations into
     4–7 named segments.
   - **Business rules:** plan × usage tier × tenure, when the action is defined by those.
4. Use **clustering** (k-means on scaled features, or Gaussian mixtures) only when the useful
   splits aren't known in advance and there are several behavioral features. Even then, translate
   the clusters into rules afterwards if you can.

### 3. Prepare features (for clustering)

5. Choose 4–8 behavioral features tied to the decision (frequency, recency, spend, feature breadth,
   support tickets). Leave out identifiers and leave out features that only restate another one.
6. Log-transform skewed values, then standardize. Cap extreme values at p99 first (see
   `outlier-investigation`), or a few whales become their own cluster.

### 4. Choose the number of segments

7. Try k = 3–8. Use the elbow and silhouette scores as hints, but pick the k whose segments are
   distinct **and** actionable. Usually that's 4–6.
8. Each segment should hold at least about 5% of customers, or a meaningful share of revenue. Merge
   anything smaller unless it's strategically special (top accounts).

### 5. Profile and name

9. For each segment, show the size (customers and % of revenue or margin), the median of each
   feature against the overall median, and key outcomes (retention, LTV, NPS).
10. Name segments by behavior ("Lapsing high-spenders", "New and exploring"), not "Cluster 3".
    Give each one its action and an owner.

### 6. Check it's real

11. **Stability:** rerun on the previous period, and check what share of customers keep their
    segment (more than 70–80% for adjacent months is a reasonable bar), and that the segment profiles
    match.
12. **Outcome difference:** segments should differ on the outcome the decision cares about.
    If retention is the same across all segments, the segmentation doesn't help that decision.

### 7. Make it operational

13. Write the assignment as SQL or code with fixed thresholds (or saved cluster centers and
    scaler), run it on a schedule, and store `segment` with an `as_of` date. Recheck the
    definitions quarterly.

## Checklist

```text
- [ ] Decision and per-segment actions written first; unit and window set
- [ ] Rules/RFM by default; clustering only if needed
- [ ] Features: few, behavioral, logged, capped, standardized
- [ ] k chosen for distinctness and actionability (usually 4–6)
- [ ] Each segment ≥ ~5% or strategically special
- [ ] Profiles with size, feature medians, outcomes; behavior names; actions and owners
- [ ] Stability across periods checked; outcomes differ
- [ ] Reproducible assignment logic, scheduled, with as_of date
```

## Red Flags

- "Run k-means and see what comes out."
- 12 segments for a team that runs 3 campaigns.
- One cluster containing 3 customers.
- Segment names like "Cluster 0–7".
- No one can assign a new customer to a segment.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "Clustering is more sophisticated." | RFM is easier to explain, use, and keep stable, and usually just as useful. |
| "More segments means more personalization." | Only if each one gets different treatment; otherwise it's noise. |
| "The silhouette score picked k=9." | Scores are hints; actionability picks k. |
| "We'll rerun it next quarter." | If membership churns heavily, last quarter's targeting was already wrong. |

## Anti-Patterns (What NOT to do)

* **Unscaled, skewed features:** spend dominates and the other features don't matter.
* **Segments without actions:** a nice chart that changes nothing.
* **Including outcomes as features:** segments that predict churn "perfectly" because churn was an input.
* **Non-reproducible assignment:** you can't segment next month's customers.
* **Demographic personas without behavior:** stereotypes that don't predict what people do.

## Examples

### Example 1: e-commerce RFM

**User:** "Segment our 48,000 customers for lifecycle email."

**Expected output:**

```text
Decision: which email program each customer gets. Unit: customer; window: last 12 months.
RFM scored by quintile (recency in days, orders, margin).

| Segment | Rule (R,F,M scores) | Customers | % of margin | Action |
|---|---|---|---|---|
| Champions | R≥4, F≥4, M≥4 | 4,300 (9%) | 41% | Early access, no discounts |
| Loyal regulars | R≥3, F≥3, not Champions | 9,600 (20%) | 28% | Cross-sell new categories |
| Lapsing high-spenders | R≤2, M≥4 | 3,800 (8%) | 14% | Win-back with a personal offer |
| New and exploring | first order < 60 days | 7,200 (15%) | 6% | Onboarding series |
| Occasional | everyone else, R≥3 | 11,500 (24%) | 8% | Monthly digest |
| Dormant | R=1, not above | 11,600 (24%) | 3% | Low-frequency re-engagement, then suppress |
Totals: 48,000 customers; 100% margin.

Stability: 81% of customers kept their segment between Sep and Oct runs.
12-month retention differs (Champions 88% vs Dormant 9%), so segments separate the outcome.
Assignment: dbt model `customer_segments` with fixed quintile cut-offs, refreshed weekly with `as_of`.
```

### Example 2: clustering gone wrong

**User:** "Our k-means gave 8 clusters and one has 14 customers. What do I do?"

**Expected output:**

```text
The 14-customer cluster is the top spenders. Raw `annual_spend` (max $2.1M vs median $340) dominates the
distance. Fix: log-transform and standardize features, cap at p99, and re-run with k=3..8.
With those changes, k=5 gives segments of 9–31% each, and the whales fall into "Enterprise heavy
users" (6%). Handle the top 14 as a named-account list outside the segmentation instead.
```

## Quick Reference

| Step | Rule |
|---|---|
| Start | Decision and per-segment action |
| Method | Rules/RFM first; clustering if needed |
| Features | Few, behavioral, log + cap + scale |
| Count | 4–6, each ≥ ~5% |
| Names | Behavior + size + action + owner |
| Validity | Stable across periods; outcomes differ |
| Production | Fixed rules/centers, scheduled, `as_of` |
