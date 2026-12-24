# Changelog

Versions apply to the whole collection and to every plugin in
[`.claude-plugin/marketplace.json`](.claude-plugin/marketplace.json). The version lives in
[`VERSION`](VERSION).

- **Minor** (1.x.0): new skills, or a skill whose behavior changes noticeably
- **Patch** (1.0.x): fixes to wording, examples, evals, scripts, or tooling

## [Unreleased]

### Changed
- `time-series-forecast`: forecasts per-period values instead of running totals, drops the
  incomplete current period, adds drivers only when their future values are known, and gives the
  probability of reaching a target. New eval case on cumulative revenue.
- `rate-limiting-design`: avoids hard account lockouts and account enumeration, normalizes email
  and phone keys, and tests the limiter at limit + 1, across instances, and against bypasses. New
  eval case on permanent lockouts.

Both new eval cases pass with and without the skill (one run each), so for now they only guard
against regressions.

## [1.4.0] - 2026-12-16

Fixes for the skills that failed most often in the 1.3.2 re-measure, released in batches
(#91, #92, #93, and this release). Numbers below are re-runs of the touched skills only
(2 runs per case, 3-judge vote); the category tables in the README are from 1.3.2.

### Fixed
- `weekly-status-update` (failed 3/3): each theme now opens with a bold label, slips are
  reported with cause, new date, and what would help, and team summaries for leadership lead
  with decisions and risks instead of per-person lists. Two eval cases now include the notes
  they refer to. Re-run (2 runs per case): 5/6 pass with the skill, 2/6 without.
- `incident-postmortem` (failed 3/3): rewritten action items always get an owning role and a
  due date. All three eval cases now include the Slack export, context, or thread they refer
  to. Re-run: 5/6 pass with the skill, 3/6 without.
- Business & Communication batch: `customer-support-reply`, `explain-for-stakeholders`,
  `performance-review-writer`, `prd-writer`, and `retro-facilitator` now draft with concrete,
  labeled proposals (owner, date, metric, next-update time) instead of `[TBD]` slots or a list
  of questions. `technical-blog-post` now covers feature announcements. Fourteen eval prompts
  now include the diff, memo, RFP, or list they refer to. Re-run of all 33 cases of the 11
  touched skills (2 runs per case): 59/66 runs pass with the skill, 23/66 without.
- Data & Analysis batch: eight skills now follow their workflow on quick asks (whole-file
  profiling, freshness and volume checks, k ≥ 10 for sensitive data, a range even for "one
  number", the answer first when asked what to report). `profile_csv.py` reads pasted data
  from stdin. Fifteen eval prompts now include the CSV, query, schema, or series they refer
  to. Re-run of all 39 cases of the 13 touched skills: 68/78 runs pass with the skill, 31/78
  without. `data-dictionary-writer` case 1 still fails in both arms.
- Security & QA and Development batch: `backup-restore-drill`, `injection-review`,
  `performance-investigation`, `codebase-onboarding`, and `error-handling-review` give concrete
  answers when there is no live system to inspect (proposed RPO/RTO, measurement commands with
  predicted numbers, a component map from a layout). Eight eval prompts now include the
  manifest, fixture, diff, test, or HCL they refer to. Re-run of all 28 cases of the 9 touched
  skills: 55/56 runs pass with the skill, 38/56 without.
- The eval cases of six skills (`cloud-cost-review`, `css-layout-debugging`,
  `frontend-component-review`, `llm-prompt-design`, `llm-eval-design`, `mobile-release-check`)
  were never committed: the `.gitignore` rule for the built suite folder also matched
  `skills/*/evals/`. They are now tracked, and `validate_skills.py` requires
  `evals/evals.json` for every skill.

### Added
- `scripts/check_evals.py`, run in CI: flags eval prompts that point at material ("this diff",
  "the attached CSV") without including it, plus duplicate ids and empty fields.
- `docs/WRITING_SKILLS.md`: "draft, then ask" and "write prompts that carry their material".

## [1.3.2] - 2026-12-15

Re-measured Data & Analysis, Security & QA, and Business & Communication after the 1.3.0 and
1.3.1 description and eval fixes (1 run per case, 3-judge vote; Development unchanged):

| Category | Cases | Pass with skill | Pass without | Skill loaded |
|---|---|---|---|---|
| Data & Analysis | 81 | 53 (was 49) | 39 (was 32) | 73 (was 60) |
| Security & QA | 85 | 66 (was 64) | 53 (was 47) | 82 (was 50) |
| Business & Communication | 78 | 45 (was 40) | 22 (was 21) | 74 (was 58) |

Across all four categories: 252 of 346 pass with the skill, 168 without, and the skill loads in
321. Part of the rise in "pass without" comes from the 11 prompts that now include their files.

### Changed
- README results table and note updated to the new numbers.

## [1.3.1] - 2026-12-15

### Fixed
- The last 19 eval cases where the skill didn't load now load it (re-runs of those cases only).
  - 10 prompts referred to a file, transcript, or draft that was never included, so Claude just
    asked for it. They now include it: CSV exports, a Deployment YAML, meeting notes, commits,
    a survey sample, a function, a design doc, and a spec. `dbt-model-review` case 2 got its SQL.
  - `sql-from-question` case 3 asked to debug a query, which is `sql-query-reviewer`'s job. It now
    asks for a query, with the same NOT IN trap.
  - 6 descriptions name the quick questions they missed: `accessibility-audit`,
    `chart-critique`, `dbt-model-review`, `injection-review`, `property-based-test-writer`,
    `interview-scorecard-writer`; `sql-from-question` names the NULL check.
- `weekly-status-update` kept updates over its 150-word limit. It now caps each theme at one
  short line, drops chores, says each blocker once, and keeps notes to the user to one line.

## [1.3.0] - 2026-12-15

First eval results for every category (1 run per case, 3-judge vote):

| Category | Cases | Pass with skill | Pass without | Skill loaded |
|---|---|---|---|---|
| Development | 102 | 88 | 54 | 92 |
| Data & Analysis | 81 | 49 | 32 | 60 |
| Security & QA | 85 | 64 | 47 | 50 |
| Business & Communication | 78 | 40 | 21 | 58 |

### Changed
- README rewritten for first-time visitors: pitch, demo, install, results, before/after examples
  from the eval runs, 12 highlighted skills, FAQ, and roadmap. Full skill lists live in each
  category's README.
- 56 descriptions in Data & Analysis, Security & QA, and Business & Communication now name the
  short questions ("Is this safe?") and shortcuts ("just add a wait") they were missing, and
  cover reviewing an existing draft. In the 76 cases where the skill hadn't loaded, it now loads
  in 57 (re-run of those cases only; full re-measure pending).
- Community links moved to `COMMUNITY.md`; the template, checks, evals, and repo layout moved to
  `docs/WRITING_SKILLS.md`.
- `check_catalog.py` checks that skills linked from the README exist; category READMEs remain
  the complete index.

## [1.2.0] - 2026-12-14

Development skills: 88/102 eval cases pass with the skill, 54/102 without; the skill loaded in
92/102. (These numbers use the new eval setup below, so they aren't directly comparable with
1.1.0's 83/102 vs 47/102.)

### Changed
- Eight skills hold their rule when the user asks for the shortcut:
  - `commit-message-writer`: proposes the split, with commands, before committing a mixed set.
  - `readme-writer`: pitch and quickstart stay first; no vanity badges.
  - `implementation-plan-writer`: end-to-end slices even when asked for backend/frontend/tests.
  - `pr-description-writer`: uses exactly the repo template's headings.
  - `ci-failure-debugger`: checks same-commit history before anyone adds retries.
  - `root-cause-debugging`: puts the failing test in the answer.
  - `caching-strategy`: hit-rate counters go in the code it hands over.
  - `dependency-upgrade-planner`: names the check in every step of the plan.

### Fixed
- Eval setup: Claude is told the user can't share their repo (so it stops reporting an empty
  working directory), and the judge is told what the sandbox can and can't run. Both arms get
  the same instructions.
- `safe-refactor` and `dead-code-removal` evals now include the search output they refer to.

## [1.1.0] - 2026-12-14

Development skills: with-skill eval pass rate 55/102 → 83/102; the skill fired in 99/102 cases
(was 86/102). Without the skill: 47/102.

### Changed
- 14 development skill descriptions rewritten to trigger on direct instructions ("just add a
  None check", "commit it all as updates"): ci-failure-debugger, cli-design, codebase-onboarding,
  commit-message-writer, config-management, database-index-tuning, dockerfile-optimizer,
  error-handling-review, feature-flag-rollout, git-recovery, i18n-implementation,
  implementation-plan-writer, root-cause-debugging, tdd-workflow.
- Six skill bodies tightened where the skill-loaded answer fell short:
  - `cloud-cost-review`: findings are grouped by phase (waste, rightsizing, commitments)
    before being sorted by saving.
  - `css-layout-debugging`: always gives widths to verify at; no `overflow` stopgaps on body.
  - `database-index-tuning`: gives the `EXPLAIN` to run before and after when the database
    can't be reached.
  - `db-migration-safety`: runs the linter on pasted SQL too.
  - `frontend-component-review`: profiling comes first for "it's slow"; every finding names
    what the user would see.
  - `llm-prompt-design`: builds the regression set and baseline before fixing one example.

### Fixed
- 40 development eval prompts referred to a repo, diff, or log that the eval sandbox doesn't
  have. They now include that context inline.

## [1.0.0] - 2026-12-13

First versioned release: 114 skills.

### Added
- Plugin marketplace: install a category with
  `/plugin install <category>-skills@claudecode-skills`.
- Six skills: `frontend-component-review`, `css-layout-debugging`, `llm-prompt-design`,
  `cloud-cost-review`, `llm-eval-design`, `mobile-release-check`.
- Runnable evals: `scripts/build_plugin_evals.py` turns each `evals.json` into
  `claude plugin eval` cases that run with and without the skill and record whether it fired.
  Manual **Skill evals** workflow with a cost cap.
- CI checks for index and count drift (`check_catalog.py`), competing descriptions and dangling
  skill pointers (`check_overlap.py`), and tests for all bundled scripts (`tests/`).
- Reference files: `injection-review` (sinks by language), `accessibility-audit` (WCAG 2.2
  map), `kubernetes-manifest-review` (Pod Security Standards).

### Changed
- `regex-builder`: tells Claude to recommend a parser for HTML, JSON, and similar input. Its
  evals went from 0/3 to 3/3 with the skill.
- Cross-references added between neighboring skills so Claude picks the right one.
- MCP docs: replaced the archived `server-postgres` and `server-github` with maintained servers
  and database-enforced read-only access.

### Fixed
- `lint_migration.py` and `iam_lint.py` crashed on `--help`.
- `iam_lint.py` exited 1 (the "HIGH finding" code) on unreadable or invalid input; it now
  exits 2.
