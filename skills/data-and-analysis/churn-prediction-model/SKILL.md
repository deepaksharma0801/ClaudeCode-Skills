---
name: churn-prediction-model
description: Builds a churn prediction model with a clear churn definition, leak-free features, time-based validation, and lift by decile tied to a retention action. Use when predicting which customers will leave.
---

# Detailed Instructions

A churn model is only worth building if someone will act on its list. Start with the action and its
capacity ("CS can call 500 accounts a month"), then define churn precisely, build features only from
data available *before* the prediction date, and validate on a later time period, not a random split.
Report lift and recall at the capacity the team actually has, not just AUC. Finally, check whether
contacting high-risk customers changes outcomes, with a holdout.

## When to Use

- "Predict which customers will churn", "build a churn score", "who should CS call?"
- Subscription, SaaS, telecom, or marketplace retention work
- Reviewing an existing churn model that "looks great" but doesn't help
- Choosing features and evaluation for any customer-level risk score

**Don't use when:** you only need to describe retention over time (use
`cohort-retention-analysis`), or you want to group customers by behavior (use `customer-segmentation`).

## Overview

Churn models fail because of:
- A vague label (is a paused account churned?).
- Leakage: features like "cancellation page visits" or "days since last login" measured after the cutoff.
- Random train/test splits that mix the future into training.
- Celebrating AUC when the team can only act on the top 2%.
- No plan for what happens to the list.
- Never testing whether outreach actually reduces churn.

This skill frames the decision, builds a leak-free dataset, evaluates at operating capacity, and plans a holdout.

## Workflow Rules

1. **Start from the action**: who acts (CS, lifecycle email, discounts), how many customers they can
   handle per period, and what it costs. This sets the operating point.
2. **Define churn exactly**: event (cancellation, non-renewal, no purchase in 90 days for
   non-contract businesses), prediction window (e.g. churn in the next 30 days), and who's
   eligible (exclude already-cancelled, trials if handled separately). Write it down with the SQL.
3. **Pick a prediction date (snapshot) and build features from data before it only**: tenure,
   plan, usage trends (last 30 days vs prior 30), seats used vs paid, support tickets, payment
   failures, NPS. Build multiple snapshots over time to get enough examples.
4. **Hunt leakage**: any feature that changes because the customer decided to leave (cancel page
   visits after the snapshot, "account_status") or that's filled in later is out. Suspiciously high
   AUC (> 0.95) is a leakage alarm.
5. **Baseline first**: churn rate, and a simple rule (e.g. "usage down 50%") or logistic regression.
   Then gradient boosting. Keep the simplest model that performs within noise of the best.
6. **Validate out of time**: train on earlier snapshots, test on the latest. Report AUC, but mainly
   **lift and recall at the team's capacity** (precision in the top N vs base rate) and calibration.
7. **Explain**: top drivers overall (SHAP or permutation importance) and reason codes per customer, so
   CS knows what to talk about. Drivers are correlations, not causes.
8. **Prove value with a holdout**: randomly hold out part of the high-risk list from outreach and
   compare churn. A model that predicts well but whose action doesn't change churn adds no value.
9. **Operate it**: scoring schedule, monitoring of base rate, feature drift, and precision over time;
   retrain on a schedule.

## Checklist

```text
- [ ] Action, owner, and capacity defined
- [ ] Churn event, window, and eligibility written with SQL
- [ ] Features only from before the snapshot; leakage reviewed
- [ ] Baseline rule and simple model compared
- [ ] Out-of-time validation; lift/recall at capacity; calibration
- [ ] Drivers and per-customer reason codes
- [ ] Holdout planned to measure the action's effect
- [ ] Scoring schedule, drift monitoring, retraining
```

## Red Flags

- Test AUC 0.98.
- "days_since_last_login" computed today for customers who churned in March.
- A random 80/20 split across all months.
- A model shipped as a dashboard nobody owns.
- "Churn dropped after launch" with no holdout.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "AUC is the standard metric." | The team acts on the top N; lift and recall there decide value. |
| "Random split is fine, the data is big." | Churn drivers shift over time; only out-of-time tests show real performance. |
| "More features always help." | Features measured after the snapshot leak the answer. |
| "We don't need a holdout, the model is accurate." | Accurate prediction doesn't mean the outreach works. |

## Anti-Patterns (What NOT to do)

* **Label ambiguity:** churn defined differently in training and reporting.
* **Leaky features:** information from after the prediction date.
* **Random splits:** future data in training.
* **Score without action:** a list no one uses.
* **No causal check:** assuming outreach reduces churn.

## Examples

### Example 1: SaaS churn model

**User:** "Build a churn model for our 50,000 monthly-billed accounts. CS can contact 5,000 a month."

**Expected output:**

```text
Label: cancels or fails to renew within 30 days of the snapshot; eligible = active paid accounts
on the snapshot date. Base rate 4% (≈2,000 churners/month).
Features (as of snapshot): tenure, plan, seats used/paid, logins last 30 vs prior 30 days,
key feature usage trend, tickets last 60 days, failed payments, NPS response.
Excluded as leaky: cancel-page visits after the snapshot, "downgrade_requested" flag.

Train on Jan–Aug snapshots, test on Sep–Oct.
Logistic regression AUC 0.74; gradient boosting AUC 0.78 (kept).
At capacity (top 5,000 = top decile): 1,400 churners → precision 28% vs 4% base (7× lift),
recall 70% of the month's churners.
Top drivers: seat utilization drop, failed payment, no admin login in 21 days.

Next: give CS the list with reason codes; hold out a random 20% of the top decile for 2 months
and compare churn to measure the outreach effect.
```

### Example 2: suspicious model

**User:** "Our churn model has 0.97 AUC. Can we ship it?"

**Expected output:**

```text
Not yet. That's high enough to suspect leakage. Check:
1. Feature timestamps: are any computed after the snapshot (last login, current plan, status)?
2. The split: was it random across time? Retest on the most recent months only.
3. Features that directly encode cancellation (cancel flow events, "pending_cancel").
Re-run after removing leaks; a realistic churn model is often 0.70–0.85 AUC. Then report lift at
the number of customers your team can actually contact.
```

## Quick Reference

| Step | Rule |
|---|---|
| Frame | Action, owner, capacity first |
| Label | Exact event, window, eligibility |
| Features | Before snapshot only; hunt leakage |
| Model | Baseline → simple → boosted |
| Evaluate | Out of time; lift and recall at capacity |
| Value | Holdout to measure the action's effect |
