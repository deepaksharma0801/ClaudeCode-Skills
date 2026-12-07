---
name: attribution-analysis
description: Compares marketing attribution models, states their biases, and checks results with holdout or incrementality tests before budget moves. Use when asked which channel drives conversions.
---

# Detailed Instructions

Attribution splits up credit for conversions that happened. It does not show which conversions a
channel *caused*. Every rule-based model is an assumption about credit. They disagree, and each one
favors some channels: last-touch favors brand search and retargeting, first-touch favors awareness.
Show several models side by side, be clear about what tracking misses, and treat incrementality tests
(holdouts, geo experiments) as the evidence for moving budget. Attribution alone isn't enough.

## When to Use

- "Which channels drive conversions?", "what's our ROAS by channel?", "where should we move budget?"
- Comparing ad-platform numbers that add up to more than total conversions
- Building or reviewing a multi-touch attribution report
- Deciding whether to cut a channel (retargeting, brand search, affiliates)

**Don't use when:** you need the experiment design itself (use `experiment-design` for a holdout
or geo test), or you're calculating customer value per channel (use `ltv-model`; attribution
decides which channel the customer counts under).

## Overview

Attribution work goes wrong when:
- Ad platforms' self-reported conversions are summed. Each claims the same sale, so the total
  can be 150% of real conversions.
- One last-click number is treated as truth.
- Dark traffic is ignored: direct, word of mouth, and consent-blocked tracking.
- Channels that capture demand (brand search) are credited with creating it.
- Budget is moved on attribution alone.

This skill builds journeys from first-party data, runs several models, shows where they disagree,
measures tracking coverage, and checks the big decisions with incrementality tests.

## Workflow Rules

### 1. Define the conversion and window

1. Pick one conversion (first purchase, paid signup, qualified lead), a lookback window (e.g. 30
   days for clicks, 1 day for views, or none for views), and the unit (user or account).
2. Use **first-party data**: your own touchpoint log (UTMs, click IDs, referrers) joined to your
   own conversion table. Use platform dashboards only for cross-checks, never summed.

### 2. Build journeys

3. For each converting user, list touchpoints in time order within the window: channel, campaign,
   timestamp. Normalize channel names (one taxonomy: paid search brand/non-brand, paid social,
   email, organic search, referral, direct, affiliate).
4. Measure coverage: the share of conversions with at least one known touch, and the share that is direct/unknown.
   Note consent and tracking losses (ad blockers, iOS ATT), because they shift credit toward channels you can still see.

### 3. Run several models

5. Compute credit by channel under:
   - **Last non-direct touch**
   - **First touch**
   - **Linear** (equal split)
   - **Position-based** (40% first, 40% last, 20% middle)
   - **Data-driven** (Markov removal effect or Shapley), if the volume supports it
6. Present them side by side with conversions and cost per conversion. A channel whose share is very
   different between models depends on the assumption, so flag it.

### 4. Interpret carefully

7. Brand search, retargeting, and email usually show up **late** in journeys. They tend to capture
   demand that other channels or word of mouth created. High last-touch credit isn't proof they cause conversions.
8. Awareness channels (video, podcasts, display) usually show up early or not at all. Low
   last-touch credit isn't proof they don't work.

### 5. Test incrementality before big moves

9. For any channel where a budget decision is large or the models disagree, run a test:
   - **Holdout / conversion lift:** platform lift studies or a randomized audience holdout
   - **Geo experiment:** turn spend off or up in matched regions (see `experiment-design`)
   - **Brand search pause test:** pause in some regions and measure total conversions, not just paid
10. Report incremental CPA (spend ÷ incremental conversions) next to attributed CPA.

### 6. Report

11. Show the model comparison, coverage, the channels that are sensitive to the model, the test results or
    proposals, and the recommendation with its confidence level.

## Checklist

```text
- [ ] Conversion, windows, unit defined
- [ ] First-party journeys; platform numbers not summed
- [ ] Channel taxonomy normalized; coverage and dark traffic measured
- [ ] 4+ models side by side (incl. data-driven if volume allows)
- [ ] Model-sensitive channels flagged
- [ ] Late-funnel vs early-funnel bias explained
- [ ] Incrementality tests for big or contested decisions
- [ ] Recommendation with confidence and incremental CPA where known
```

## Red Flags

- Platform-reported conversions summed across Google, Meta, and TikTok.
- "Retargeting has the best ROAS, so double it."
- "Podcasts drive zero conversions" based on last-click.
- 40% of conversions labeled "direct" and ignored.
- Budget moved without any holdout or geo test.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "Last-click is what everyone uses." | It systematically over-credits channels that catch existing demand. |
| "Data-driven attribution is causal." | It's still built on observational paths. It doesn't replace an experiment. |
| "Each platform's numbers are accurate for that platform." | Each one counts conversions other channels also claim. |
| "Tests take too long." | A 4-week geo test is cheap compared with moving a quarter's budget the wrong way. |

## Anti-Patterns (What NOT to do)

* **Summing platform conversions:** double counting makes every channel look better.
* **Single-model answers:** the assumption becomes the conclusion.
* **Ignoring coverage:** missing data looks like zero contribution.
* **Cutting awareness on last-click:** the pipeline dries up a quarter later.
* **Treating attribution as causation:** budget follows correlation.

## Examples

### Example 1: channel comparison

**User:** "Which channels drive our signups? Q3 data attached."

**Expected output:**

```text
Conversion: paid signup; click lookback 30 days; views excluded. 12,000 signups.
Coverage: 74% have a known touch; 26% direct/unknown (iOS and consent losses are likely part of it).

Share of credit by model (known-touch signups = 8,880):
| Channel | Last non-direct | First touch | Linear | Position | Markov |
|---|---|---|---|---|---|
| Brand search | 34% | 9% | 21% | 22% | 18% |
| Non-brand search | 18% | 22% | 20% | 20% | 21% |
| Paid social | 12% | 31% | 22% | 22% | 24% |
| Email | 20% | 3% | 13% | 12% | 10% |
| Organic/referral | 16% | 35% | 24% | 24% | 27% |
(each column sums to 100%)

Model-sensitive: brand search (9–34%), paid social (12–31%), email (3–20%).
Brand search and email are late-touch channels; paid social and organic start most journeys.
Recommendation: don't cut paid social on last-click (12%). Run a 4-week geo holdout on paid social
and a brand-search pause test in 3 matched regions before shifting budget. Confidence today: low
for both.
```

### Example 2: the platform totals don't match

**User:** "Google says 5,200 conversions, Meta says 4,100, TikTok 1,300. We only had 7,000. Which is right?"

**Expected output:**

```text
They're all "right" by their own rules and all overlapping: 10,600 claimed vs 7,000 real (151%).
Each platform counts a conversion if its ad was clicked or viewed in its window, so one customer who
saw a Meta ad and clicked a Google ad counts for both.
Use your own conversion table with a single model for reporting. Use the platform numbers only as
inputs for in-platform optimization. For a real answer on Meta's contribution, run a conversion lift study.
```

## Quick Reference

| Step | Rule |
|---|---|
| Data | First-party journeys; never sum platform conversions |
| Coverage | Measure known-touch share; name what's dark |
| Models | Last, first, linear, position, data-driven side by side |
| Bias | Late touches capture demand; early touches create it |
| Decisions | Incrementality tests (holdout, geo, pause) before big moves |
| Report | Range across models + incremental CPA + confidence |
