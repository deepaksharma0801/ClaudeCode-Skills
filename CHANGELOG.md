# Changelog

Versions apply to the whole collection and to every plugin in
[`.claude-plugin/marketplace.json`](.claude-plugin/marketplace.json). The version lives in
[`VERSION`](VERSION).

- **Minor** (1.x.0): new skills, or a skill whose behavior changes noticeably
- **Patch** (1.0.x): fixes to wording, examples, evals, scripts, or tooling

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
