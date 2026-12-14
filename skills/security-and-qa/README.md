# Security & QA Skills

Skills for keeping secrets out of repos, finding risky dependencies, and testing what matters.

- **[secrets-precommit-check](secrets-precommit-check)** — Scan staged changes for keys, tokens, and `.env` files before they leave the machine.
- **[dependency-audit](dependency-audit)** — Run the right audit tool per ecosystem and triage findings into a prioritized fix list.
- **[threat-model-lite](threat-model-lite)** — One-page STRIDE threat model with ranked risks and concrete mitigations.
- **[test-plan-writer](test-plan-writer)** — Risk-based test plan for a change, then write the must-have tests.
- **[auth-code-review](auth-code-review)** — Review login, sessions, tokens, and permission checks for broken access control.
- **[accessibility-audit](accessibility-audit)** — Audit a page or component against WCAG 2.2 AA with located issues and code fixes.
- **[flaky-test-investigator](flaky-test-investigator)** — Reproduce an intermittent test failure, classify the cause, and make it deterministic.
- **[privacy-data-review](privacy-data-review)** — Trace personal data through a change and flag leaks, over-collection, and missing deletion.
- **[security-headers-check](security-headers-check)** — Grade security headers and cookies, then write the server config that fixes them.
- **[security-finding-triage](security-finding-triage)** — Trace scanner findings from source to sink to separate real bugs from false positives.
- **[iam-policy-review](iam-policy-review)** — Lint AWS IAM policies for wildcards and escalation paths, then rewrite them least-privilege.
- **[leaked-secret-response](leaked-secret-response)** — Respond to an exposed key: rotate first, check for abuse, then clean up and prevent.
- **[injection-review](injection-review)** — Trace untrusted input to SQL, shell, template, HTML, URL, and file sinks, and fix structurally.
- **[e2e-test-writer](e2e-test-writer)** — Write stable Playwright tests for critical flows with role locators and per-test data.
- **[file-upload-review](file-upload-review)** — Review uploads end to end: type by content, server-side names, private storage, safe serving.
- **[load-test-planner](load-test-planner)** — Plan k6 load tests from real traffic with SLO thresholds, then find the bottleneck.
- **[kubernetes-manifest-review](kubernetes-manifest-review)** — Review k8s YAML and Helm for security context, RBAC, secrets, probes, and limits.
- **[rate-limiting-design](rate-limiting-design)** — Design rate limits with the right key, algorithm, traffic-based limits, and abuse controls.
- **[regression-test-from-bug](regression-test-from-bug)** — Turn a bug into the smallest test that fails before the fix and passes after.
- **[contract-test-writer](contract-test-writer)** — Consumer-driven contract tests verified in provider CI and gating deploys.
- **[mutation-test-review](mutation-test-review)** — Mutation-test critical code, triage survivors, and add assertions that catch real bugs.
- **[property-based-test-writer](property-based-test-writer)** — Write property-based tests from invariants and keep every shrunk counterexample as a test.
- **[bug-bash-planner](bug-bash-planner)** — Plan bug bashes with charters, prepared data, a bug template, live triage, and a ship call.
- **[webhook-security-review](webhook-security-review)** — Verify webhook signatures on the raw body, block replays, dedupe events, ack fast, and send SSRF-safe.
- **[backup-restore-drill](backup-restore-drill)** — Run timed restore drills into isolation, verify the data, and compare actual RPO/RTO to targets.
- **[cors-policy-review](cors-policy-review)** — Replace reflected or wildcard CORS with an exact origin allowlist, Vary: Origin, and tests.
- **[terraform-security-review](terraform-security-review)** — Review Terraform plans for public exposure, missing encryption, secrets in state, and unsafe replaces.
- **[mobile-release-check](mobile-release-check)** — Check a mobile release before store submission, from release-build testing to staged rollout.
