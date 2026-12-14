# Development Skills

Skills for writing, debugging, and shipping code.

- **[root-cause-debugging](root-cause-debugging)** — Trace a bug backward to the line that first produced the bad state, and fix it there.
- **[safe-refactor](safe-refactor)** — Pin behavior with tests, then refactor in small steps with the suite green after each.
- **[commit-message-writer](commit-message-writer)** — Write a commit message from the staged diff in the repo's existing style.
- **[pr-description-writer](pr-description-writer)** — Write a PR title and description from the actual diff: summary, changes, risk, testing.
- **[codebase-onboarding](codebase-onboarding)** — Map an unfamiliar repo: entry points, one traced flow, architecture, and how to run it.
- **[dockerfile-optimizer](dockerfile-optimizer)** — Rewrite a Dockerfile for cached builds, multi-stage size savings, and a non-root user.
- **[regex-builder](regex-builder)** — Build a regex from a description and prove it against matching and non-matching cases.
- **[api-design-review](api-design-review)** — Review an API design for naming, status codes, errors, pagination, and breaking changes.
- **[performance-investigation](performance-investigation)** — Measure, profile the hot path, and prove each speedup with before/after numbers.
- **[db-migration-safety](db-migration-safety)** — Lint Postgres migrations for locks and breaking changes, then rewrite them as safe steps.
- **[ci-failure-debugger](ci-failure-debugger)** — Find the first real error in a failing CI run, classify it, and fix the cause.
- **[dependency-upgrade-planner](dependency-upgrade-planner)** — Plan major-version upgrades from changelogs and codemods, one verified step at a time.
- **[observability-instrumentation](observability-instrumentation)** — Add structured logs, RED metrics, and OpenTelemetry traces that answer incident questions.
- **[git-recovery](git-recovery)** — Recover lost commits, branches, and stashes with reflog and non-destructive restores.
- **[implementation-plan-writer](implementation-plan-writer)** — Turn a spec into small, ordered, verifiable tasks built from the real codebase.
- **[readme-writer](readme-writer)** — Write a README from the real code: pitch, a quickstart that runs, usage, and config.
- **[feature-flag-rollout](feature-flag-rollout)** — Ship behind a flag in stages with go/kill criteria, a tested kill switch, and a cleanup date.
- **[tdd-workflow](tdd-workflow)** — Red-green-refactor in small cycles, watching every test fail first; bugs start with a failing test.
- **[error-handling-review](error-handling-review)** — Find swallowed errors, missing timeouts, unsafe retries, partial failures, and leaky messages.
- **[retry-timeout-design](retry-timeout-design)** — Give every outbound call a timeout, bounded jittered retries, idempotency keys, and a breaker.
- **[caching-strategy](caching-strategy)** — Design a cache from a staleness budget: layer, keys, TTL, invalidation, and stampede guards.
- **[cli-design](cli-design)** — Design CLIs for people and scripts: flags, help, stdout vs stderr, exit codes, safe prompts.
- **[dead-code-removal](dead-code-removal)** — Delete unused code safely: check dynamic and production callers, then remove in small steps.
- **[graphql-schema-review](graphql-schema-review)** — Review GraphQL schemas for nullability, pagination, mutation payloads, N+1, cost limits, and breaking changes.
- **[config-management](config-management)** — Load config once into a typed, validated object; safe defaults; secrets from a manager.
- **[background-job-design](background-job-design)** — Design idempotent, retried, dead-lettered, observable background jobs and queue workers.
- **[i18n-implementation](i18n-implementation)** — Externalize strings with ICU plurals, locale-aware formatting, RTL layout, and pseudo-localization.
- **[database-index-tuning](database-index-tuning)** — Fix slow queries from the EXPLAIN plan with composite, covering, or partial indexes built online.
- **[state-machine-design](state-machine-design)** — Model status fields as explicit states and transitions, enforced atomically with history.
- **[frontend-component-review](frontend-component-review)** — Review a React, Vue, or Svelte component for state, effects, keys, and missing UI states.
- **[css-layout-debugging](css-layout-debugging)** — Find the mechanism behind a broken layout from computed styles, and fix it at the culprit.
- **[llm-prompt-design](llm-prompt-design)** — Fix or design an LLM prompt against real test cases, with schema-enforced output.
- **[cloud-cost-review](cloud-cost-review)** — Rank cloud savings by dollars from the real bill, with the arithmetic for each change.

More from the community (web-artifacts-builder, systematic-debugging, test-fixing, ios-simulator-skill)
is listed in the [main README](../../README.md#community-picks).
