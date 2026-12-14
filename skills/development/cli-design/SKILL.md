---
name: cli-design
description: Designs or fixes a CLI's commands, flags, help, exit codes, output, and confirmation prompts so it works for people and scripts. Use when building a CLI or when one hangs or breaks in CI.
---

# Detailed Instructions

A CLI has two users: a person at a terminal and a script in CI. Design for both. Follow the
conventions people already know (`--help`, `-v`, `--`, stdin with `-`). Keep stdout for results and
stderr for everything else. Return exit codes a script can branch on. Ask before destructive actions
only when a human is watching. Flags and output formats become a public API the moment someone
scripts against them, so a bad choice is expensive to undo.

## When to Use

- Building a new CLI or adding subcommands, flags, or output to an existing one
- "Design the commands for this tool" or "review our CLI UX"
- A script that grew arguments and now needs to be a real tool
- Complaints like "it hangs in CI", "can't parse the output", or "deleted the wrong thing"

**Don't use when:** you're designing an HTTP API (use `api-design-review`), or the tool is a
one-off script nobody else will run.

## Overview

CLIs fail in familiar ways:
- Positional arguments whose order nobody remembers
- Progress messages mixed into stdout, which breaks pipes
- Exit code 0 on failure
- Interactive prompts that hang CI
- Colors written into log files
- Destructive commands with no confirmation and no dry run
- Flags renamed between versions

This skill settles the command shape, writes the help text first, separates the output streams,
defines exit codes, adds safe behavior for destructive actions and non-interactive use, and treats
flags and `--json` output as a contract that has to stay stable.

## Workflow Rules

### 1. Shape the commands

1. Write the five most common invocations first, as a user would type them. Design so those
   are short and obvious.
2. Use `tool <noun> <verb>` or `tool <verb>` consistently (`gh pr create`, `git commit`), not a mix.
3. Use at most one or two positional arguments, and only where the meaning is obvious (`cp SRC DST`).
   Everything else becomes a named flag.

### 2. Flags

4. Give each flag a long form (`--output`). Add short forms only for the most frequent flags
   (`-o`, `-v`, `-q`, `-f`, `-n`).
5. Reserve the standard flags: `-h/--help`, `--version`, `-v/--verbose`, `-q/--quiet`,
   `--json`, `--dry-run`, `-y/--yes`, `--no-color`.
6. Set precedence: flags override environment variables, which override the config file, which
   overrides defaults. Document the env vars (`TOOL_TOKEN`) and the config file path.
7. Don't accept secrets as flags, because they end up in shell history and `ps`. Read them from an env var, a file, or stdin.

### 3. Help

8. Write `--help` before writing code. Include a one-line description, the usage line, 2–4 real
   examples, and the flags grouped by purpose. Help goes to stdout and exits 0.
9. When an error is caused by bad usage, print a short error and suggest the likely fix: "Unknown flag `--ouput`. Did you mean
   `--output`?" Exit 2.

### 4. Output

10. **stdout holds results only.** Progress, warnings, and prompts go to stderr, so
    `tool list | jq` works.
11. Offer `--json` (or `--format json`) for machine output, with a stable schema. Keep the human
    format free to change.
12. Turn off color and spinners when stdout isn't a TTY, when `NO_COLOR` is set, or with `--no-color`.
13. Print paths and IDs a user can paste into the next command.

### 5. Exit codes

14. Return 0 on success, 1 on a general failure, and 2 on a usage error. Add specific codes only when callers need
    them (for example 3 = "not found"), and document them in `--help` or the docs.
15. Never print "Error:" and still exit 0.

### 6. Safety and non-interactive use

16. Destructive commands get `--dry-run`. They ask "Delete 14 files? [y/N]" only when stdin is a TTY, and
    accept `--yes` to skip the prompt.
17. Without a TTY and without `--yes`, a command that needs confirmation fails with a clear message. It never
    hangs waiting for input.
18. Accept `-` as stdin/stdout for file arguments. Handle Ctrl-C by cleaning up and exiting 130.

### 7. Stability

19. Treat flag names, exit codes, and the `--json` schema as a public API. Deprecate first: keep the old flag
    working, print a warning to stderr, and remove it in the next major version.

## Checklist

```text
- [ ] Top 5 invocations written first; consistent noun/verb shape
- [ ] ≤ 2 positionals; long flags for everything; standard flags reserved
- [ ] Precedence: flags > env > config > defaults; no secrets as flags
- [ ] --help with examples; usage errors suggest a fix and exit 2
- [ ] Results on stdout, everything else on stderr
- [ ] --json with a stable schema; no color/spinners when not a TTY
- [ ] Exit codes documented; never exit 0 on error
- [ ] --dry-run and --yes for destructive commands; no hangs without a TTY
- [ ] Deprecation path for renamed flags
```

## Red Flags

- `tool run prod us-east-1 true 3`, where positional arguments carry the meaning.
- "Fetching…" printed to stdout.
- A CI job that times out because the tool is waiting at a `[y/N]` prompt.
- `--password` as a flag.
- Renaming `--out` to `--output` in a minor release.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "Only humans use it." | Someone will script it within a month. |
| "Exit codes don't matter, the message says it failed." | Scripts read exit codes, not messages. |
| "--json is extra work." | Without it, people parse your table with `awk` and break when it changes. |
| "Confirmations are annoying." | Add `--yes` for automation and keep the prompt for humans. |

## Anti-Patterns (What NOT to do)

* **Logs on stdout:** they corrupt piped output.
* **Interactive prompts without a TTY check:** they hang CI forever.
* **Secrets as flags:** they leak through shell history and the process list.
* **Silent flag renames:** they break every script that used the old name.
* **ANSI colors in non-TTY output:** log files fill with escape codes.

## Examples

### Example 1: designing a deploy CLI

**User:** "Design the CLI for our deploy tool. People deploy services to environments, check
status, and roll back."

**Expected output:**

```text
Top invocations
  deployctl deploy api --env staging
  deployctl status api --env prod
  deployctl rollback api --env prod --to v142
  deployctl history api --env prod --json
  deployctl deploy api --env prod --dry-run

Shape: deployctl <verb> <service> [flags]   (one positional: the service)

Flags
  -e, --env ENV        required for deploy/rollback (no default, so nobody deploys to prod by accident)
      --version REF    default: current git SHA
      --to VERSION     rollback target (default: previous)
  -n, --dry-run        print the plan, change nothing
  -y, --yes            skip confirmation (required without a TTY for prod)
      --json           machine output on stdout
  -q / -v              quieter / more logs (stderr)
Env: DEPLOYCTL_TOKEN; config: ~/.config/deployctl/config.toml (flags > env > config)

Exit codes: 0 ok · 1 failed · 2 usage · 3 service not found · 4 deploy rejected by health check
Prod confirmation: "Deploy api a1b2c3d to prod (currently v142)? [y/N]" on stderr. Without a TTY and without --yes,
it exits 2 with "refusing to deploy to prod non-interactively; pass --yes".
```

### Example 2: review of an existing CLI

**User:** "Our `export` command breaks when piped to jq."

**Expected output:**

```text
Cause: "Exporting 1,204 rows..." and the progress bar are printed to stdout before the JSON.
Fix: send progress to stderr; print only the JSON to stdout; disable the bar when
stdout is not a TTY. Also: the command exits 0 when the API returns 403. Exit 1 instead, and print
the error to stderr. Add a test: `export --json | python -m json.tool` must succeed.
```

## Quick Reference

| Topic | Rule |
|---|---|
| Shape | Consistent noun/verb; ≤ 2 positionals |
| Flags | Long forms; standard names; flags > env > config |
| Help | Examples first; usage errors exit 2 with a hint |
| Streams | stdout = results; stderr = everything else |
| Machine use | `--json`, no color without TTY, documented exit codes |
| Danger | `--dry-run`, TTY-only prompts, `--yes` |
| Stability | Deprecate before removing flags |
