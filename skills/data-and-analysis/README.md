# Data & Analysis Skills

Skills for profiling data, checking queries, and reading experiment results.

- **[csv-data-summarizer](csv-data-summarizer)** — Profile a CSV for columns, distributions, missing data, and correlations in one pass.
- **[sql-query-reviewer](sql-query-reviewer)** — Catch join fan-out, NULL traps, and date-filter bugs, then flag slow patterns.
- **[ab-test-readout](ab-test-readout)** — Sanity-check an experiment, compute lift with confidence intervals, and make a ship call.
- **[metric-definition-writer](metric-definition-writer)** — Turn a vague KPI into a precise definition card with edge cases and reference SQL.
- **[log-triage](log-triage)** — Group log lines into patterns, rank by count and onset, and point to the likely cause.
- **[data-quality-checks](data-quality-checks)** — Design freshness, volume, uniqueness, and integrity tests for a table or pipeline.
- **[chart-critique](chart-critique)** — Catch misleading scales and wrong chart types, then propose a clearer redesign.
- **[cohort-retention-analysis](cohort-retention-analysis)** — Build cohort retention tables without fake drop-off from incomplete periods.
- **[funnel-analysis](funnel-analysis)** — Ordered funnels with conversion windows, the biggest leak, and the segment where it's worst.
- **[dataset-anonymizer](dataset-anonymizer)** — Hash, generalize, and redact a dataset before sharing, then check k-anonymity.
- **[survey-analysis](survey-analysis)** — Report survey results with margins of error, honest comparisons, and coded free text.
- **[metric-drop-investigation](metric-drop-investigation)** — Explain a metric move: verify the data, size it, decompose by segment, match to events.
- **[experiment-design](experiment-design)** — Design an A/B test up front: one metric, guardrails, sample size, and a decision rule.
- **[sql-from-question](sql-from-question)** — Turn a question into correct SQL: confirm grain and keys, build in CTEs, cross-check the number.
- **[dashboard-spec-writer](dashboard-spec-writer)** — Spec a dashboard from the decisions it supports: defined metrics, comparisons, layout, alerts.
- **[dbt-model-review](dbt-model-review)** — Review dbt models for grain, fan-out, incremental logic, layering, and tests.
- **[time-series-forecast](time-series-forecast)** — Forecast with a seasonal baseline, rolling backtests, and prediction intervals.
- **[data-backfill-planner](data-backfill-planner)** — Run backfills that are idempotent, batched, resumable, and reconciled against counts.
- **[data-dictionary-writer](data-dictionary-writer)** — Document tables from real data: grain, keys, units, null meaning, quirks, and open questions.
- **[outlier-investigation](outlier-investigation)** — Detect outliers robustly, trace each to a cause, treat by cause, and report both ways.
- **[ltv-model](ltv-model)** — Estimate LTV from cohort margin with a capped, discounted horizon and compare it to CAC by channel.
- **[customer-segmentation](customer-segmentation)** — Segment customers with RFM or clustering into a few stable, named groups tied to actions.
- **[attribution-analysis](attribution-analysis)** — Compare attribution models, state their biases, and confirm with holdout or incrementality tests.
- **[kpi-tree-builder](kpi-tree-builder)** — Decompose a top metric into an exact, reconciling driver tree with one owner per leaf.
- **[churn-prediction-model](churn-prediction-model)** — Predict churn with a precise label, leak-free features, out-of-time tests, and lift at capacity.
- **[data-contract-writer](data-contract-writer)** — Write producer-owned data contracts with schema, meaning, SLAs, checks, and versioned changes.
- **[llm-eval-design](llm-eval-design)** — Build an LLM or RAG eval set with validated graders and enough cases to detect a change.
