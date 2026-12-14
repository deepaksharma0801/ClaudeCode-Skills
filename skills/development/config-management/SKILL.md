---
name: config-management
description: Designs app configuration that is typed, validated at startup, layered by environment, and kept apart from secrets. Use for env vars, config defaults, settings that don't apply, or config files.
---

# Detailed Instructions

Configuration bugs are outages that pass code review. A typo in an env var name silently falls
back to a default. A string `"false"` is truthy. Staging points at the production database because
somebody copied a `.env` file. To prevent this:
- Load all configuration in one place, at startup, into a typed object.
- Validate it, and fail fast with a clear message if anything is missing or wrong.
- Use the same mechanism in every environment, with only the values changing.
- Keep secrets out of config files and out of the repository.

## When to Use

- Adding a new setting, env var, or config file to a service
- "Where should this config live?" / "how do we manage settings across dev, staging, and prod?"
- Incidents caused by a wrong, missing, or mis-typed setting
- Reviewing code that reads `os.environ`, `process.env`, or `System.getenv` in many places

**Don't use when:** the setting changes behavior per user or per rollout stage at runtime (use
`feature-flag-rollout`), or a secret has already been exposed (use `leaked-secret-response`).

## Overview

Common failures:
- `getenv` calls scattered across the codebase, each with its own default.
- Values used as strings, so `"0"` and `"false"` behave as true.
- Missing settings only discovered when a code path first runs, hours after deploy.
- Production defaults that are unsafe (debug on, CORS `*`).
- Secrets committed in YAML.
- No list of which settings exist.

This skill puts all settings in one typed schema, layers the sources in a defined precedence,
validates at startup, uses safe defaults, routes secrets through a secret manager, and documents
every setting.

## Workflow Rules

### 1. One schema

1. Define all settings in one module as a typed object: Pydantic `BaseSettings`, Zod in
   Node, `envconfig`/`koanf` in Go, Spring `@ConfigurationProperties`. Nothing else reads env vars
   directly.
2. Each setting has a name, a type, a default (or is marked required), a description, and an
   allowed range or set of values.

### 2. Layer the sources

3. Use one precedence order and document it: **defaults in code < config file < environment
   variables < command-line flags**. The same code path runs in every environment; only the values
   differ.
4. Name env vars with a service prefix and the nesting: `BILLING_DB__POOL_SIZE`. Use one convention
   everywhere.

### 3. Validate at startup

5. Parse and validate at boot, and refuse to start with a message listing **every** problem:
   "BILLING_DB_URL is required; BILLING_HTTP_TIMEOUT_MS must be 100–60000 (got 0)". A crash at
   deploy is better than a wrong value in production.
6. Parse booleans, durations, and lists strictly, and reject anything that doesn't parse. A plain
   truthiness check on the string `"false"` turns the feature on.

### 4. Safe defaults

7. Defaults must be safe for production. Debug is off, CORS is restrictive, TLS verification is on,
   and timeouts are short. Things that are convenient for development go in a dev config file
   instead of the defaults.
8. Don't give defaults to settings that differ per environment and are dangerous when wrong (database
   URL, payment API base URL). Make them required.

### 5. Secrets

9. Secrets come from a secret manager (AWS Secrets Manager, GCP Secret Manager, Vault, or the
   platform's secret store) and are injected as env vars or mounted files at runtime. Never put them
   in config files, images, or the repository. Commit `.env.example` with placeholder values. Add
   `.env` to `.gitignore`.
10. Mark secret fields so they are redacted in logs and in `/debug/config` output (Pydantic
    `SecretStr`, a custom `String()` method).

### 6. Make it visible

11. Log the effective config at startup, with secrets redacted, and report where each value came from.
12. Generate or keep a settings table in the README: name, type, default, required, description.
    Check in CI that it matches the schema.

### 7. Changing config

13. Treat config changes like code changes: review them, version them, and roll them out per
    environment. To rename a setting, read both names for one release and warn on the old one.

## Checklist

```text
- [ ] One typed settings module; no direct env reads elsewhere
- [ ] Each setting: type, default or required, description, range
- [ ] Precedence defaults < file < env < flags, documented
- [ ] Startup validation listing every error; strict parsing
- [ ] Production-safe defaults; dangerous per-env values required
- [ ] Secrets from a secret manager; redacted in logs; .env ignored
- [ ] Effective config logged (redacted) with sources
- [ ] Settings documented and checked in CI
```

## Red Flags

- `os.getenv("TIMEOUT", "30")` in five different files with three different defaults.
- `if os.environ.get("DEBUG"):` where `DEBUG=false` turns debug on.
- A missing setting discovered by a 500 error, not at boot.
- `config/production.yml` containing an API key.
- `DATABASE_URL` defaulting to a real host.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "It's just one env var." | Scattered reads are how defaults drift and typos go unnoticed. |
| "Failing at startup is harsh." | The alternative is running in production with the wrong value. |
| "The default is fine for most environments." | The environment where it isn't fine is production. |
| "The repo is private, so committed secrets are OK." | Private repos get cloned, forked, and leaked; rotate and move them. |

## Anti-Patterns (What NOT to do)

* **Reading env vars throughout the code:** no single list of settings, and inconsistent defaults.
* **Stringly-typed config:** `"false"` is truthy, and `"30"` might mean seconds or milliseconds.
* **Lazy validation:** misconfiguration surfaces hours later, in one code path.
* **Per-environment code branches (`if env == "prod"`):** environments behave differently in ways nobody tested.
* **Secrets in config files or images:** they leak through git history and image layers.

## Examples

### Example 1: Python service settings

**User:** "Our billing service reads env vars all over the place. Clean it up."

**Expected output:**

```python
# billing/settings.py
from pydantic import AnyUrl, Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="BILLING_", env_nested_delimiter="__")
    db_url: AnyUrl                                   # required: no default
    db_pool_size: int = Field(10, ge=1, le=100)
    http_timeout_ms: int = Field(3000, ge=100, le=60_000)
    debug: bool = False                              # rejects values like 'maybe'
    stripe_api_key: SecretStr                        # injected from Secrets Manager
    allowed_origins: list[str] = []                  # restrictive by default

settings = Settings()   # import-time validation: the app won't start if anything is invalid
```

```text
Replaced 23 os.getenv calls in 11 files with `from billing.settings import settings`.
Found 2 conflicting defaults (timeout 30 vs 3000) and 1 typo in a deploy manifest
(BILLING_DB_POOLSIZE, so the pool silently used its default); both fixed. README table generated from Settings.model_fields; CI fails if it is stale.
Startup log: settings with stripe_api_key shown as '**********'.
```

### Example 2: staging hit the production database

**User:** "Staging wrote to the prod DB yesterday. How do we stop that?"

**Expected output:**

```text
Cause: DATABASE_URL had a default pointing to prod in config/default.yml, and the staging deploy
didn't set the variable. Fix:
1. Remove the default. DATABASE_URL is required, so a missing value stops the app at boot.
2. Add a check that APP_ENV=staging refuses any DB host not matching *.staging.internal.
3. Use separate credentials per environment, so staging credentials can't authenticate to prod even
   with the wrong URL.
4. Add the incident to the postmortem; check other services for prod defaults.
```

## Quick Reference

| Rule | Why |
|---|---|
| One typed settings module | Single list, single default |
| defaults < file < env < flags | Predictable overrides |
| Validate all at startup | Fail at deploy, not at 3 a.m. |
| Strict bool/duration parsing | `"false"` means false |
| Safe defaults; required for dangerous values | No accidental prod |
| Secrets from a manager, redacted | No leaks through repos or logs |
| Log effective config with sources | Fast debugging |
