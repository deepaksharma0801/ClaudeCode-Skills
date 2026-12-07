---
name: kpi-tree-builder
description: Breaks a top-line metric into a tree of exact drivers that reconcile, with one owner per leaf and sensitivity to the root. Use when setting targets or explaining a metric change.
---

# Detailed Instructions

A KPI tree turns "grow revenue 20%" into the specific inputs teams can move. Each level has to add
or multiply back to its parent **exactly**, so the tree is arithmetic, not a mind map. Then you can
check it against real numbers, see which branch has the most room, and give each leaf to a
team that can move it. A tree whose leaves don't reconcile to the top number will send effort
in the wrong direction.

## When to Use

- "Break down our revenue / growth / retention goal", "build a metric tree", "what drives our North Star?"
- Annual or quarterly planning: setting targets for teams that roll up to a company goal
- Explaining to stakeholders which levers matter most
- Choosing which metrics a dashboard or OKR set should track

**Don't use when:** a metric moved and you need to know why (use `metric-drop-investigation`,
which uses the same decomposition on a change), or you're defining one metric precisely (use
`metric-definition-writer`).

## Overview

KPI trees fail when:
- Branches are just related ideas ("brand awareness") that don't add or multiply back up.
- Leaves don't reconcile to the reported top-line number.
- The tree is too deep to read.
- Leaves have no owner, or two teams both own the same thing.
- Targets are set on every leaf without checking they're feasible together.

This skill picks the top metric, splits it into exact identities level by level, fills in real
values that reconcile, sizes the levers with sensitivity, and assigns owners and data sources.

## Workflow Rules

### 1. Pick the root

1. Choose one top metric with a precise definition and period (e.g. "Net revenue, monthly"). If
   it's a North Star like "weekly active teams", that's fine. Use the same rules.

### 2. Decompose with identities

2. Split each node using an **exact identity**:
   - **Multiplicative:** Revenue = Customers × ARPU; Signups = Visitors × Conversion rate
   - **Additive:** Customers = Retained + New + Reactivated; Revenue = Σ by segment/product
   - **Flow:** End customers = Start + New − Churned
3. Prefer splits that match how teams work (acquisition vs retention vs monetization) and where
   the data exists.
4. Stop at 3–4 levels, at leaves a single team can move directly within a quarter.

### 3. Fill in real numbers

5. Put the current value (and last year's) on every node, from one consistent data source and period.
6. **Reconcile.** Each parent must equal the arithmetic of its children within rounding. If it
   doesn't, there's a definition mismatch (gross vs net, timing, currency). Fix it before using the
   tree.

### 4. Size the levers

7. For each leaf, compute the effect on the root of a realistic change (e.g. +10% relative, or
   the best quarter's value): the **sensitivity**. With multiplication, a 10% change in any
   multiplied factor is 10% at the root. With addition, it scales by that branch's share.
8. Add a judgment of feasibility (how far each lever has moved historically). Rank levers by size
   and feasibility together.

### 5. Assign and connect

9. Give each leaf one owning team, a data source and a definition (link to
   `metric-definition-writer` docs), and the refresh frequency.
10. When setting targets, set them on leaves and check they recompose to the root target. Show the
    gap, if any, explicitly instead of padding a leaf.

### 6. Present

11. Draw it top-down (tree diagram or indented table) with the current value, target, owner, and sensitivity
    per node. Keep it to one page.

## Checklist

```text
- [ ] Root metric precisely defined with period
- [ ] Every split is an exact identity (×, +, or flow)
- [ ] 3–4 levels; leaves movable by one team in a quarter
- [ ] Current values from one source and period on every node
- [ ] Parents reconcile to children within rounding
- [ ] Sensitivity per leaf; feasibility noted; levers ranked
- [ ] One owner, data source, definition, refresh per leaf
- [ ] Leaf targets recompose to the root target; gap shown
```

## Red Flags

- A branch labeled "Brand" or "Product quality" with no formula.
- The leaves add up to 112% of the root.
- Seven levels deep.
- "Growth team and Marketing both own conversion."
- Leaf targets that, multiplied out, give 31% growth when the goal is 20%, and nobody noticed.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "It's a conceptual map, exact math isn't needed." | Without exact math you can't size levers or check targets. |
| "Small reconciliation gaps don't matter." | They usually point to a definition mismatch that will cause arguments later. |
| "More detail is more useful." | Past 3–4 levels the tree is unreadable and leaves get trivial. |
| "Every team should have a target on every leaf." | Shared ownership means no one is accountable. |

## Anti-Patterns (What NOT to do)

* **Non-identity branches:** influences drawn as if they were components.
* **Mixed data sources or periods:** nodes don't reconcile.
* **Ratio leaves without volume:** improving conversion while traffic collapses.
* **Targets without recomposition:** the plan doesn't add up to the goal.
* **Unowned leaves:** the lever nobody pulls.

## Examples

### Example 1: subscription revenue tree

**User:** "Build a KPI tree for monthly recurring revenue. We're at $1.20M MRR and want $1.44M (+20%) by year end."

**Expected output:**

```text
MRR (Dec) = Start MRR + New MRR + Expansion MRR − Contraction MRR − Churned MRR

Current monthly averages (last 3 months, billing system):
Start MRR                 $1,200,000
+ New MRR                    $60,000  = New customers 300 × avg new MRR $200
+ Expansion MRR              $24,000  = Expanding accounts 400 × avg expansion $60
− Contraction MRR             $6,000
− Churned MRR                $48,000  = Churned customers 240 × avg MRR $200   (4.0% logo churn of 6,000)
= Net new MRR per month      $30,000  (reconciles: 60 + 24 − 6 − 48 = 30)

Over 8 months at this pace: +$240k → $1.44M. The plan exactly meets the goal with no buffer.
Sensitivity (per month, at +10% on one leaf):
- New customers +10% → +$6.0k/month      (owner: Growth; source: billing)
- Churn −10% (240 → 216) → +$4.8k/month  (owner: Customer Success)
- Avg new MRR +10% → +$6.0k/month       (owner: Pricing/Sales)
- Expansion accounts +10% → +$2.4k/month (owner: Product)
Ranking (size × feasibility): new customers and churn first. Churn has moved more than
pricing historically.
Targets: if Growth commits +10% new customers and CS −10% churn, net new is $40.8k/month → $1.53M,
which gives a buffer of $86k. Show leaf targets and the recomposed total together.
```

### Example 2: a tree that doesn't add up

**User:** "Our tree says Revenue = Web + App + Partners, but they sum to $5.6M and revenue is $5.1M."

**Expected output:**

```text
The $0.5M gap (10%) is a definition mismatch, not a rounding error. Common causes, in order:
1. Gross vs net: channel numbers before refunds/discounts, revenue after. Check refunds ≈ $0.5M.
2. Double counting: app purchases completed on web counted in both.
3. Timing: channel numbers by order date, revenue by recognition date.
Pick one definition (net, recognized) for every node, recompute, and only then set channel targets.
```

## Quick Reference

| Step | Rule |
|---|---|
| Root | One metric, precise definition and period |
| Splits | Exact identities: ×, +, flow |
| Depth | 3–4 levels; leaves one team can move |
| Numbers | One source/period; parents reconcile |
| Levers | Sensitivity × feasibility ranking |
| Ownership | One owner + data source per leaf |
| Targets | Leaves recompose to root; gaps shown |
