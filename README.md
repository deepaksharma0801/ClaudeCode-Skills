<p align="center">
  <img src="assets/banner.svg" alt="ClaudeCode-Skills — ready-to-use skills for Claude Code and claude.ai" width="100%">
</p>

<p align="center">
  <a href="#skills"><img src="https://img.shields.io/badge/skills-114-D97757?style=flat-square&labelColor=16141F" alt="114 skills"></a>
  <a href=".github/workflows/validate-skills.yml"><img src="https://img.shields.io/github/actions/workflow/status/deepaksharma0801/ClaudeCode-Skills/validate-skills.yml?branch=main&style=flat-square&label=validate&labelColor=16141F" alt="Validate skills"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-CC0_1.0-8B8798?style=flat-square&labelColor=16141F" alt="CC0 1.0"></a>
  <a href="CONTRIBUTING.md"><img src="https://img.shields.io/badge/PRs-welcome-8B8798?style=flat-square&labelColor=16141F" alt="PRs welcome"></a>
</p>

<p align="center">
  <a href="#install"><b>Install</b></a>
  &nbsp;&middot;&nbsp;
  <a href="#skills"><b>Skills</b></a>
  &nbsp;&middot;&nbsp;
  <a href="#how-skills-work"><b>How skills work</b></a>
  &nbsp;&middot;&nbsp;
  <a href="#write-your-own"><b>Write your own</b></a>
  &nbsp;&middot;&nbsp;
  <a href="#community-picks"><b>Community picks</b></a>
</p>

<br>

A **skill** is a folder with a `SKILL.md` file: a focused procedure Claude loads only when a
request needs it. Ask Claude to *"find out why signups dropped"* or *"review this Kubernetes
manifest"*, and the matching skill gives it a tested way of working instead of a guess.

<p align="center">
  <img src="assets/demo.gif" alt="Same prompt, same model: without the skill Claude hands over overflow-x: hidden (0/3 judges pass); with css-layout-debugging it finds the element that's too wide (3/3 pass)" width="100%">
</p>

**Measured, not guessed.** Every skill ships with evals that run Claude on the same prompts with
and without the skill. On the 102 development cases (1 run each, 3-judge vote):

| | With the skill | Without |
|:--|:--:|:--:|
| Answers that pass | **83 / 102** | 47 / 102 |
| Skill loaded when it should | **99 / 102** | – |

**Try it in 30 seconds** (Claude Code):

```text
/plugin marketplace add deepaksharma0801/ClaudeCode-Skills
/plugin install development-skills@claudecode-skills
```

Then ask for something it covers, e.g. *"just add a None check, the job crashes on line 40"*: the
`root-cause-debugging` skill traces where the `None` came from instead. Re-run the numbers yourself
with [`claude plugin eval`](#evals).

<table>
  <tr>
    <td width="50%"><a href="#development"><img src="assets/cards/development.svg" alt="Development: 33 skills" width="100%"></a></td>
    <td width="50%"><a href="#data--analysis"><img src="assets/cards/data-and-analysis.svg" alt="Data and Analysis: 27 skills" width="100%"></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="#security--qa"><img src="assets/cards/security-and-qa.svg" alt="Security and QA: 28 skills" width="100%"></a></td>
    <td width="50%"><a href="#business--communication"><img src="assets/cards/business-and-comms.svg" alt="Business and Comms: 26 skills" width="100%"></a></td>
  </tr>
</table>

### What's in every skill

| | |
|:--|:--|
| **When to use, and when not** | Clear triggers plus the neighboring skill to use instead |
| **Workflow rules with reasons** | Ordered steps, exact commands where they matter, and *why* each step exists |
| **Red flags and rationalizations** | The shortcuts Claude is tempted to take, named and closed |
| **Worked examples** | A realistic request and the full expected output, with numbers checked |
| **Evals** | 3+ test prompts per skill in `evals/evals.json`, including one that tempts the main failure, runnable with and without the skill |
| **Scripts, where useful** | Standard-library Python for the deterministic parts (linters, scanners, calculators) |

Every skill follows the [quality bar](docs/QUALITY.md). CI checks structure, indexes, competing
descriptions, and the bundled scripts on every PR; the [evals](#evals) measure whether a skill
actually changes Claude's answer.

<br>

## Install

### As a plugin (Claude Code)

```text
/plugin marketplace add deepaksharma0801/ClaudeCode-Skills
/plugin install development-skills@claudecode-skills
/plugin install data-and-analysis-skills@claudecode-skills
/plugin install security-and-qa-skills@claudecode-skills
/plugin install business-and-comms-skills@claudecode-skills
```

Install only the categories you want. `/plugin marketplace update claudecode-skills` picks up new
and changed skills. Each category adds about 2,100-2,500 tokens of skill descriptions to a session; a
skill's full instructions load only when a request matches it.

### By copying folders (Claude Code, any version)

```bash
git clone --depth 1 https://github.com/deepaksharma0801/ClaudeCode-Skills.git ~/ClaudeCode-Skills
mkdir -p ~/.claude/skills
```

```bash
# one skill
cp -R ~/ClaudeCode-Skills/skills/development/root-cause-debugging ~/.claude/skills/

# every skill
for d in ~/ClaudeCode-Skills/skills/*/*/; do cp -R "${d%/}" ~/.claude/skills/; done
```

| Location | Path | Available in |
|:--|:--|:--|
| Personal | `~/.claude/skills/<name>/SKILL.md` | Every project on your machine |
| Project | `.claude/skills/<name>/SKILL.md` | Anyone who clones that repo |
| claude.ai | Zip the skill folder and upload it in Skills settings | Your claude.ai account |

No build step. Claude picks the skill up on the next session.

<br>

## Skills

### Development

| Skill | What it does |
|:--|:--|
| [`root-cause-debugging`](skills/development/root-cause-debugging/SKILL.md) | Traces a bug backward to the line that first created the bad state, and fixes it there |
| [`safe-refactor`](skills/development/safe-refactor/SKILL.md) | Pins behavior with tests, then refactors in small steps with the suite green after each |
| [`codebase-onboarding`](skills/development/codebase-onboarding/SKILL.md) | Maps a new repo: entry points, one traced request, architecture, and how to run it |
| [`commit-message-writer`](skills/development/commit-message-writer/SKILL.md) | Writes a commit message from the staged diff in the repo's existing style |
| [`pr-description-writer`](skills/development/pr-description-writer/SKILL.md) | Writes a PR title and description — summary, changes, risk, testing — from the real diff |
| [`dockerfile-optimizer`](skills/development/dockerfile-optimizer/SKILL.md) | Rewrites a Dockerfile for cached builds, multi-stage size savings, and a non-root user |
| [`regex-builder`](skills/development/regex-builder/SKILL.md) | Builds a regex from a description and proves it against passing and failing cases |
| [`api-design-review`](skills/development/api-design-review/SKILL.md) | Reviews an API design for naming, status codes, errors, pagination, and breaking changes |
| [`performance-investigation`](skills/development/performance-investigation/SKILL.md) | Measures first, profiles the hot path, and proves each speedup with before/after numbers |
| [`db-migration-safety`](skills/development/db-migration-safety/SKILL.md) | Lints Postgres migrations for locks and breaking changes and rewrites them as safe steps. Ships `scripts/lint_migration.py` |
| [`ci-failure-debugger`](skills/development/ci-failure-debugger/SKILL.md) | Finds the first real error in a failing CI run, classifies it, and fixes the cause |
| [`dependency-upgrade-planner`](skills/development/dependency-upgrade-planner/SKILL.md) | Plans major-version upgrades from changelogs and codemods, one verified step at a time |
| [`observability-instrumentation`](skills/development/observability-instrumentation/SKILL.md) | Adds structured logs, RED metrics, and OpenTelemetry traces that answer incident questions |
| [`git-recovery`](skills/development/git-recovery/SKILL.md) | Recovers lost commits, branches, and stashes from the reflog without overwriting more work |
| [`implementation-plan-writer`](skills/development/implementation-plan-writer/SKILL.md) | Turns a spec into small, ordered, verifiable tasks built from the real codebase |
| [`readme-writer`](skills/development/readme-writer/SKILL.md) | Writes a README from the real code: a one-line pitch, a quickstart that runs, usage, and config |
| [`feature-flag-rollout`](skills/development/feature-flag-rollout/SKILL.md) | Ships behind a flag in stages with go/kill criteria, a tested kill switch, and a cleanup date |
| [`tdd-workflow`](skills/development/tdd-workflow/SKILL.md) | Builds test-first in red-green-refactor cycles, watching every test fail before writing code |
| [`error-handling-review`](skills/development/error-handling-review/SKILL.md) | Finds swallowed errors, missing timeouts, unsafe retries, partial failures, and leaky messages |
| [`retry-timeout-design`](skills/development/retry-timeout-design/SKILL.md) | Adds timeouts, bounded retries with jitter, idempotency keys, and circuit breakers to outbound calls |
| [`caching-strategy`](skills/development/caching-strategy/SKILL.md) | Designs a cache from an agreed staleness budget: layer, keys, TTL, invalidation, and stampede protection |
| [`cli-design`](skills/development/cli-design/SKILL.md) | Designs CLIs for people and scripts: consistent commands, stdout for results, exit codes, safe prompts |
| [`dead-code-removal`](skills/development/dead-code-removal/SKILL.md) | Deletes unused code after checking dynamic and production callers, in small revertible commits |
| [`graphql-schema-review`](skills/development/graphql-schema-review/SKILL.md) | Reviews GraphQL schemas for nullability, pagination, mutation payloads, N+1 resolvers, cost limits, and breaking changes |
| [`config-management`](skills/development/config-management/SKILL.md) | Puts settings in one typed module, validated at startup, with safe defaults and secrets kept out of config |
| [`background-job-design`](skills/development/background-job-design/SKILL.md) | Designs background jobs and queue workers that are idempotent, retried with backoff and limits, dead-lettered, and observable |
| [`i18n-implementation`](skills/development/i18n-implementation/SKILL.md) | Externalizes UI strings with ICU plurals and placeholders, locale-aware dates and numbers, RTL-safe layout, and pseudo-localization checks |
| [`database-index-tuning`](skills/development/database-index-tuning/SKILL.md) | Fixes slow queries from EXPLAIN plans with composite, covering, and partial indexes, created online and measured before and after |
| [`state-machine-design`](skills/development/state-machine-design/SKILL.md) | Models orders, payments, or tickets as explicit states and transitions with guards, atomic updates, outbox side effects, and history |
| [`frontend-component-review`](skills/development/frontend-component-review/SKILL.md) | Reviews UI components for state ownership, effect bugs, fetch races, list keys, and missing loading/error/empty states |
| [`css-layout-debugging`](skills/development/css-layout-debugging/SKILL.md) | Finds the CSS mechanism behind a broken layout (min-width, stacking context, sticky) and fixes it at the culprit |
| [`llm-prompt-design`](skills/development/llm-prompt-design/SKILL.md) | Turns an LLM prompt into a spec with real test cases, schema-enforced output, and one-change-at-a-time iteration |
| [`cloud-cost-review`](skills/development/cloud-cost-review/SKILL.md) | Ranks cloud savings by dollars from the actual bill: waste, rightsizing on p95, data transfer, then commitments |

### Data & Analysis

| Skill | What it does |
|:--|:--|
| [`csv-data-summarizer`](skills/data-and-analysis/csv-data-summarizer/SKILL.md) | Profiles a CSV for types, distributions, nulls, and correlations in one pass |
| [`sql-query-reviewer`](skills/data-and-analysis/sql-query-reviewer/SKILL.md) | Catches join fan-out, NULL traps, and date-filter bugs, then flags slow patterns |
| [`metric-definition-writer`](skills/data-and-analysis/metric-definition-writer/SKILL.md) | Turns a vague KPI into a precise definition with edge cases and reference SQL |
| [`ab-test-readout`](skills/data-and-analysis/ab-test-readout/SKILL.md) | Checks the experiment, computes lift with confidence intervals, and makes a ship call |
| [`log-triage`](skills/data-and-analysis/log-triage/SKILL.md) | Groups log lines into patterns, ranks them by count and onset, and finds the likely cause |
| [`data-quality-checks`](skills/data-and-analysis/data-quality-checks/SKILL.md) | Designs freshness, volume, uniqueness, and integrity tests for a table or pipeline |
| [`chart-critique`](skills/data-and-analysis/chart-critique/SKILL.md) | Catches misleading scales and wrong chart types, then proposes a clearer redesign |
| [`cohort-retention-analysis`](skills/data-and-analysis/cohort-retention-analysis/SKILL.md) | Builds cohort retention tables without fake drop-off from unfinished periods. Ships `scripts/retention.py` |
| [`funnel-analysis`](skills/data-and-analysis/funnel-analysis/SKILL.md) | Ordered funnels with conversion windows, the biggest leak, and the segment where it is worst |
| [`dataset-anonymizer`](skills/data-and-analysis/dataset-anonymizer/SKILL.md) | Hashes, generalizes, and redacts a dataset before sharing, then checks k-anonymity. Ships `scripts/anonymize.py` |
| [`survey-analysis`](skills/data-and-analysis/survey-analysis/SKILL.md) | Reports survey results with margins of error, honest comparisons, and coded free text |
| [`metric-drop-investigation`](skills/data-and-analysis/metric-drop-investigation/SKILL.md) | Explains a metric move: checks the data, sizes the change, decomposes by segment, and matches it to events |
| [`experiment-design`](skills/data-and-analysis/experiment-design/SKILL.md) | Designs an A/B test before launch: one metric, guardrails, sample size, duration, and a decision rule |
| [`sql-from-question`](skills/data-and-analysis/sql-from-question/SKILL.md) | Turns a question into correct SQL by confirming grain and join keys, then cross-checks the number |
| [`dashboard-spec-writer`](skills/data-and-analysis/dashboard-spec-writer/SKILL.md) | Specs a dashboard from the decisions it supports: defined metrics, comparisons, layout, and alerts |
| [`dbt-model-review`](skills/data-and-analysis/dbt-model-review/SKILL.md) | Reviews dbt models for grain, join fan-out, incremental logic, layering, and tests |
| [`time-series-forecast`](skills/data-and-analysis/time-series-forecast/SKILL.md) | Forecasts with a seasonal baseline, rolling backtests, and prediction intervals |
| [`data-backfill-planner`](skills/data-and-analysis/data-backfill-planner/SKILL.md) | Plans backfills that are idempotent, batched, resumable, and reconciled before anyone is told |
| [`data-dictionary-writer`](skills/data-and-analysis/data-dictionary-writer/SKILL.md) | Documents a table from its real data: verified grain, keys, units, null meaning, and quirks |
| [`outlier-investigation`](skills/data-and-analysis/outlier-investigation/SKILL.md) | Finds outliers with robust methods, traces each to a cause, and reports results with and without them |
| [`ltv-model`](skills/data-and-analysis/ltv-model/SKILL.md) | Builds LTV from cohort margin with a capped, discounted horizon, then compares it to CAC and payback by channel |
| [`customer-segmentation`](skills/data-and-analysis/customer-segmentation/SKILL.md) | Segments customers with RFM or clustering into a few stable, sized, named groups that each get an action |
| [`attribution-analysis`](skills/data-and-analysis/attribution-analysis/SKILL.md) | Compares last-touch, first-touch, position-based, and data-driven attribution, states each model's bias, and validates with incrementality tests |
| [`kpi-tree-builder`](skills/data-and-analysis/kpi-tree-builder/SKILL.md) | Breaks a top-line metric into exact additive and multiplicative drivers that reconcile, with sensitivity per leaf and one owner per leaf |
| [`churn-prediction-model`](skills/data-and-analysis/churn-prediction-model/SKILL.md) | Builds churn models from a precise label and leak-free features, validated out of time and judged by lift at the team's capacity |
| [`data-contract-writer`](skills/data-and-analysis/data-contract-writer/SKILL.md) | Writes data contracts between producers and consumers with schema, semantics, freshness SLAs, quality checks, and versioned changes |
| [`llm-eval-design`](skills/data-and-analysis/llm-eval-design/SKILL.md) | Builds an LLM/RAG eval from real traffic, grades retrieval and answers separately, and sizes it to detect real changes |

### Security & QA

| Skill | What it does |
|:--|:--|
| [`secrets-precommit-check`](skills/security-and-qa/secrets-precommit-check/SKILL.md) | Blocks commits that contain keys, tokens, private keys, or `.env` files |
| [`auth-code-review`](skills/security-and-qa/auth-code-review/SKILL.md) | Reviews login, sessions, tokens, and permission checks for broken access control |
| [`threat-model-lite`](skills/security-and-qa/threat-model-lite/SKILL.md) | One-page STRIDE model with trust boundaries, ranked threats, and concrete mitigations |
| [`dependency-audit`](skills/security-and-qa/dependency-audit/SKILL.md) | Runs the right audit tool per ecosystem and ranks fixes with exact upgrade commands |
| [`test-plan-writer`](skills/security-and-qa/test-plan-writer/SKILL.md) | Risk-based test plan with level and priority per case, then writes the must-haves |
| [`accessibility-audit`](skills/security-and-qa/accessibility-audit/SKILL.md) | Audits a page against WCAG 2.2 AA with located issues and code fixes |
| [`flaky-test-investigator`](skills/security-and-qa/flaky-test-investigator/SKILL.md) | Reproduces an intermittent test failure, classifies the cause, and makes it deterministic |
| [`privacy-data-review`](skills/security-and-qa/privacy-data-review/SKILL.md) | Traces personal data through a change and flags leaks, over-collection, and missing deletion |
| [`security-headers-check`](skills/security-and-qa/security-headers-check/SKILL.md) | Grades security headers and cookies, then writes the config that fixes them. Ships `scripts/check_headers.py` |
| [`security-finding-triage`](skills/security-and-qa/security-finding-triage/SKILL.md) | Traces scanner findings from source to sink to separate real bugs from false positives |
| [`iam-policy-review`](skills/security-and-qa/iam-policy-review/SKILL.md) | Finds wildcards and escalation paths in AWS IAM policies and rewrites them least-privilege. Ships `scripts/iam_lint.py` |
| [`leaked-secret-response`](skills/security-and-qa/leaked-secret-response/SKILL.md) | Responds to an exposed key in the right order: rotate, check for abuse, clean up, prevent |
| [`injection-review`](skills/security-and-qa/injection-review/SKILL.md) | Traces untrusted input to SQL, shell, template, HTML, URL, and file sinks and fixes them structurally |
| [`e2e-test-writer`](skills/security-and-qa/e2e-test-writer/SKILL.md) | Writes stable Playwright tests for critical flows with role locators and per-test data |
| [`file-upload-review`](skills/security-and-qa/file-upload-review/SKILL.md) | Reviews uploads end to end: type by content, server-side names, private storage, safe serving |
| [`load-test-planner`](skills/security-and-qa/load-test-planner/SKILL.md) | Plans k6 load tests from real traffic with SLO thresholds, then names the bottleneck |
| [`kubernetes-manifest-review`](skills/security-and-qa/kubernetes-manifest-review/SKILL.md) | Reviews k8s YAML and Helm for security context, RBAC, secrets, probes, and limits |
| [`rate-limiting-design`](skills/security-and-qa/rate-limiting-design/SKILL.md) | Designs rate limits with the right key, algorithm, traffic-based limits, and abuse controls |
| [`regression-test-from-bug`](skills/security-and-qa/regression-test-from-bug/SKILL.md) | Turns a bug into a minimal test that is seen failing before the fix and passing after |
| [`contract-test-writer`](skills/security-and-qa/contract-test-writer/SKILL.md) | Writes consumer-driven contract tests that the provider verifies in CI and that gate deploys |
| [`mutation-test-review`](skills/security-and-qa/mutation-test-review/SKILL.md) | Uses mutation testing on critical code to find weak tests and adds assertions that catch real bugs |
| [`property-based-test-writer`](skills/security-and-qa/property-based-test-writer/SKILL.md) | Writes property-based tests from round-trip, invariant, oracle, and no-crash properties, keeping shrunk failures |
| [`bug-bash-planner`](skills/security-and-qa/bug-bash-planner/SKILL.md) | Plans bug bashes with charters, prepared accounts and data, a bug template, live triage, and a ship call |
| [`webhook-security-review`](skills/security-and-qa/webhook-security-review/SKILL.md) | Reviews webhook receivers and senders for raw-body HMAC checks, replay windows, event-ID dedupe, fast acks, and SSRF-safe delivery |
| [`backup-restore-drill`](skills/security-and-qa/backup-restore-drill/SKILL.md) | Runs timed restore drills into an isolated environment, verifies the restored data, and measures actual RPO and RTO against targets |
| [`cors-policy-review`](skills/security-and-qa/cors-policy-review/SKILL.md) | Reviews CORS for reflected origins, wildcards with credentials, null origins, and loose regexes, and writes an exact allowlist |
| [`terraform-security-review`](skills/security-and-qa/terraform-security-review/SKILL.md) | Reviews Terraform plans for open security groups, public buckets and databases, missing encryption, secrets in state, and unsafe replaces |
| [`mobile-release-check`](skills/security-and-qa/mobile-release-check/SKILL.md) | Go/no-go for an iOS or Android release: release-build testing, privacy declarations, old-version compatibility, staged rollout |

### Business & Communication

| Skill | What it does |
|:--|:--|
| [`weekly-status-update`](skills/business-and-comms/weekly-status-update/SKILL.md) | Turns git history or notes into an outcome-first update with blockers |
| [`meeting-notes-to-actions`](skills/business-and-comms/meeting-notes-to-actions/SKILL.md) | Pulls decisions, owned and dated action items, and open questions from a transcript |
| [`incident-postmortem`](skills/business-and-comms/incident-postmortem/SKILL.md) | Writes a blameless postmortem with impact, timeline, root cause, and owned actions |
| [`release-notes-writer`](skills/business-and-comms/release-notes-writer/SKILL.md) | Turns commits and PRs into user-facing release notes, breaking changes first |
| [`design-doc-writer`](skills/business-and-comms/design-doc-writer/SKILL.md) | Writes a design doc with goals, non-goals, alternatives, risks, and a rollout plan |
| [`decision-memo`](skills/business-and-comms/decision-memo/SKILL.md) | Frames a choice, compares options on agreed criteria, and leads with a recommendation |
| [`explain-for-stakeholders`](skills/business-and-comms/explain-for-stakeholders/SKILL.md) | Rewrites technical updates for non-engineers, with the bottom line first and a clear ask |
| [`code-review-comments`](skills/business-and-comms/code-review-comments/SKILL.md) | Writes labeled, kind, actionable review comments so authors know what blocks the merge |
| [`customer-support-reply`](skills/business-and-comms/customer-support-reply/SKILL.md) | Drafts support replies that answer first, give clear steps, and never overpromise |
| [`technical-blog-post`](skills/business-and-comms/technical-blog-post/SKILL.md) | Writes engineering posts built on a real problem, real numbers, runnable code, and trade-offs |
| [`runbook-writer`](skills/business-and-comms/runbook-writer/SKILL.md) | Writes on-call runbooks with branching triage, exact commands, rollback, and escalation |
| [`job-description-writer`](skills/business-and-comms/job-description-writer/SKILL.md) | Writes job postings with the real work, few must-haves, the pay range, and the hiring process |
| [`interview-scorecard-writer`](skills/business-and-comms/interview-scorecard-writer/SKILL.md) | Builds structured interview kits with behavioral anchors and writes evidence-based feedback |
| [`okr-writer`](skills/business-and-comms/okr-writer/SKILL.md) | Writes OKRs with outcome objectives, baseline-to-target key results, and separate initiatives |
| [`onboarding-plan-writer`](skills/business-and-comms/onboarding-plan-writer/SKILL.md) | Writes 30/60/90 onboarding plans with a first win in week one and named contacts |
| [`talk-outline-writer`](skills/business-and-comms/talk-outline-writer/SKILL.md) | Outlines a talk around one message: hook, three points, timed sections, slide plan |
| [`deprecation-notice-writer`](skills/business-and-comms/deprecation-notice-writer/SKILL.md) | Writes sunset notices that lead with what, when, who's affected, and how to migrate, plus reminders |
| [`retro-facilitator`](skills/business-and-comms/retro-facilitator/SKILL.md) | Runs retros that review last actions, cluster feedback into themes, and leave 1–3 owned actions |
| [`one-on-one-agenda`](skills/business-and-comms/one-on-one-agenda/SKILL.md) | Preps 1:1s with the report's topics first, specific SBI feedback, and owned follow-ups |
| [`blocker-escalation`](skills/business-and-comms/blocker-escalation/SKILL.md) | Writes escalations that lead with one dated decision, quantified impact, attempts, and options |
| [`prd-writer`](skills/business-and-comms/prd-writer/SKILL.md) | Writes PRDs from the problem and evidence: metrics with guardrails, prioritized outcome requirements, non-goals |
| [`customer-interview-guide`](skills/business-and-comms/customer-interview-guide/SKILL.md) | Writes interview guides about past behavior instead of opinions and synthesizes findings with counts and quotes |
| [`performance-review-writer`](skills/business-and-comms/performance-review-writer/SKILL.md) | Writes self, peer, and manager reviews from evidence across the whole period, as situation, behavior, and impact with concrete growth areas |
| [`rfp-response-writer`](skills/business-and-comms/rfp-response-writer/SKILL.md) | Writes RFP and questionnaire responses with a compliance matrix, direct Yes/Partial/No answers, win themes, and no overclaiming |
| [`vendor-evaluation`](skills/business-and-comms/vendor-evaluation/SKILL.md) | Runs vendor and build-vs-buy evaluations with criteria set first, weighted scoring, three-year cost, security and exit checks, and trials |
| [`help-center-article`](skills/business-and-comms/help-center-article/SKILL.md) | Writes one-task help center articles with customer-worded titles, requirements up front, exact UI steps, and troubleshooting |

<br>

## How skills work

Claude does not read every skill on every turn. It scans each skill's `name` and `description`,
and loads the full `SKILL.md` only for the one that matches.

```mermaid
flowchart LR
    A["Request"] --> B["Scan name +<br/>description of<br/>every skill"]
    B --> C{"Match?"}
    C -->|no| D["Answer normally"]
    C -->|yes| E["Load full SKILL.md"]
    E --> F["Follow the procedure"]

    classDef base fill:#16141F,stroke:#2E2A3B,color:#F4F1EA
    classDef accent fill:#D97757,stroke:#B85F42,color:#FFFFFF
    class A,B,D,F base
    class C,E accent
```

So the `description` decides whether a skill ever runs. A great procedure behind a vague
description is dead weight.

<details>
<summary><b>Skills, MCP servers, and plugins — which one do you need?</b></summary>
<br>

| | Skills | MCP servers | Plugins |
|:--|:--|:--|:--|
| **Answers** | *How* should Claude do this? | *What* can Claude reach? | *Where* does Claude run? |
| **Format** | `SKILL.md` + frontmatter | A running process (stdio / HTTP) | CLI package |
| **Gives you** | Procedure, standards, judgment | Data, APIs, side effects | Commands, hooks, bundled tools |
| **Loads** | On demand | At session start | At install |

Reach for a **skill** when Claude *can* do the task but does it inconsistently. Reach for an
**MCP server** when Claude cannot see the thing you are talking about.

</details>

<br>

## Write your own

Copy [`templates/SKILL_TEMPLATE.md`](templates/SKILL_TEMPLATE.md) to
`skills/<category>/<your-skill>/SKILL.md` and fill in every section. The
[quality bar](docs/QUALITY.md) explains what each one needs:

```markdown
---
name: your-skill                # lowercase + hyphens, same as the folder
description: What it does, and exactly when Claude should use it. Max 200 characters.
compatibility: Requires Python 3.8+.   # optional
---

# Detailed Instructions          # the core rule, and why it matters
## When to Use                    # triggers, and when NOT to (with the alternative)
## Overview                       # the failure this skill prevents
## Workflow Rules                 # ordered steps with reasons and exact commands
## Checklist                      # copyable - [ ] list
## Red Flags                      # thoughts that precede a bad shortcut
## Common Rationalizations        # excuse → reality table
## Anti-Patterns (What NOT to do)
## Examples                       # 2+: a full worked example and an edge case
## Quick Reference                # a table to scan
```

**The description is the trigger.** Say what the skill does *and* when to use it:

| | Description |
|:--|:--|
| **Weak** | `A powerful skill for working with data.` |
| **Weak** | `Data analysis helper.` |
| **Strong** | `Profiles a CSV for column types, distributions, missing data, and correlations. Use when a user shares a tabular file or asks for a data profile.` |

**Anti-patterns are load-bearing.** Listing the mistakes Claude makes without the skill changes
behavior more than adding more instructions.

**Bundle what can be automated.** Put repeatable checks in `scripts/`, long reference material in
`references/`, and realistic test prompts in `evals/evals.json`, so `SKILL.md` stays under 500
lines. Frontmatter follows the [Agent Skills specification](https://agentskills.io/specification);
see [CONTRIBUTING.md](CONTRIBUTING.md#frontmatter-rules) for every allowed field.

Check your work before opening a PR (CI runs the same commands):

```bash
python3 scripts/validate_skills.py          # frontmatter, sections, evals.json, bundled files
python3 scripts/check_catalog.py --fix      # README/category indexes, counts, marketplace.json
python3 scripts/check_overlap.py            # competing descriptions, dangling skill pointers
python3 -m unittest discover -s tests       # bundled script tests
```

### Evals

Each skill's `evals/evals.json` runs against a real model through `claude plugin eval`, once with
the skill and once without, so the report shows what the skill changes. It also records whether
the skill fired: a case that fails because the skill never loaded needs a better `description`,
not more instructions.

```bash
python3 scripts/build_plugin_evals.py --skill your-skill
claude plugin eval . --eval-dir evals/<category> --case 'your-skill--*' --runs 3 --allow-tools Bash
```

These are real model runs and cost tokens (roughly $0.10 per case per arm). The **Skill evals**
workflow runs a category on demand in GitHub Actions with a spending cap.

<br>

## Community picks

Skills and collections maintained elsewhere, each under its own license.

<details>
<summary><b>Skills</b></summary>
<br>

| Skill | Source | What it does |
|:--|:--|:--|
| [web-artifacts-builder](https://github.com/anthropics/skills/tree/main/skills/web-artifacts-builder) | anthropics/skills | Multi-component claude.ai artifacts with React, Tailwind, and shadcn/ui |
| [mcp-builder](https://github.com/anthropics/skills/tree/main/skills/mcp-builder) | anthropics/skills | Guided workflow for building MCP servers around external APIs |
| [brand-guidelines](https://github.com/anthropics/skills/tree/main/skills/brand-guidelines) | anthropics/skills | Applies brand colors, fonts, and typography to artifacts |
| [internal-comms](https://github.com/anthropics/skills/tree/main/skills/internal-comms) | anthropics/skills | Newsletters, status reports, and FAQs in a house format |
| [systematic-debugging](https://github.com/obra/superpowers/tree/main/skills/systematic-debugging) | obra/superpowers | Four-phase debugging, including backward root-cause tracing |
| [test-fixing](https://github.com/mhattingpete/claude-skills-marketplace/tree/main/engineering-workflow-plugin/skills/test-fixing) | mhattingpete | Finds failing tests and proposes fixes |
| [ios-simulator-skill](https://github.com/conorluddy/ios-simulator-skill) | conorluddy | Drives the iOS Simulator through accessibility APIs |

</details>

<details>
<summary><b>Collections</b></summary>
<br>

| Repository | Worth a look for |
|:--|:--|
| [anthropics/skills](https://github.com/anthropics/skills) | The official spec, document skills (`docx`, `pdf`, `pptx`, `xlsx`), and reference examples |
| [ComposioHQ/awesome-claude-skills](https://github.com/ComposioHQ/awesome-claude-skills) | A large directory of practical skills and app integrations |
| [travisvn/awesome-claude-skills](https://github.com/travisvn/awesome-claude-skills) | Clear notes on progressive disclosure and vetting skills before use |
| [GetBindu/awesome-claude-code-and-skills](https://github.com/GetBindu/awesome-claude-code-and-skills) | Hundreds of skills, persona skills, and expert agents |
| [ai-for-developers/awesome-claude](https://github.com/ai-for-developers/awesome-claude) | SDKs, agent frameworks, and prompt architecture beyond skills |

</details>

<details>
<summary><b>MCP servers</b></summary>
<br>

| Server | Capability | Notes |
|:--|:--|:--|
| [GitHub MCP Server](https://github.com/github/github-mcp-server) | Repos, issues, pull requests, Actions | GitHub's official server; replaces the archived `server-github` |
| [`server-memory`](https://github.com/modelcontextprotocol/servers/tree/main/src/memory) | Knowledge-graph memory | State that survives across sessions |
| [`server-fetch`](https://github.com/modelcontextprotocol/servers/tree/main/src/fetch) | URL to Markdown | Reference server |
| [`exa-mcp-server`](https://github.com/exa-labs/exa-mcp-server) | Web search | Needs `EXA_API_KEY` |
| Databases | Read-only SQL | Use your vendor's maintained server with a database role that can't write. The old `server-postgres` is archived and its read-only mode can be bypassed. See [`mcp-servers/databases`](mcp-servers/databases) |

An MCP server runs with whatever credentials you give it: scope database users, prefer read-only,
and keep keys in environment variables, never in a committed config. More in
[`mcp-servers/`](mcp-servers) and [win4r/Awesome-Claude-MCP-Servers](https://github.com/win4r/Awesome-Claude-MCP-Servers).

</details>

<br>

## Repository layout

```text
ClaudeCode-Skills/
├── skills/
│   ├── development/            33 skills
│   ├── data-and-analysis/      27 skills
│   ├── security-and-qa/        28 skills
│   └── business-and-comms/     26 skills
├── .claude-plugin/
│   └── marketplace.json        one plugin per category (generated)
├── scripts/
│   ├── validate_skills.py      structure and frontmatter checks
│   ├── check_catalog.py        indexes, counts, marketplace in sync
│   ├── check_overlap.py        competing descriptions, dangling pointers
│   ├── build_marketplace.py    writes .claude-plugin/marketplace.json
│   └── build_plugin_evals.py   turns evals.json into `claude plugin eval` cases
├── tests/                      tests for every bundled skill script
├── docs/QUALITY.md             the quality bar every skill meets
├── templates/SKILL_TEMPLATE.md
├── mcp-servers/                maintained MCP servers and safe setup
├── claude-code-plugins/        plugin notes and this repo's marketplace
├── assets/                     README artwork
├── CHANGELOG.md
└── VERSION                     release version used in marketplace.json
```

## Contributing

Pull requests are welcome — either **a new skill** under `skills/<category>/` or **a link** for the
community lists. The `description` gets the closest review, since it decides whether a skill is ever
used. See [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md).

<br>

<p align="center">
  <sub>Released under <a href="LICENSE">CC0 1.0</a> — public domain. Linked projects keep their own licenses.</sub>
  <br>
  <sub><a href="#install">Back to top</a></sub>
</p>
