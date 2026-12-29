# Writing and testing skills

How skills load, how to write one, how to check it, and how to measure whether it helps.
For the review bar every skill meets, see [QUALITY.md](QUALITY.md); for the PR process, see
[CONTRIBUTING.md](../CONTRIBUTING.md).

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

## Write your own

Copy [`templates/SKILL_TEMPLATE.md`](../templates/SKILL_TEMPLATE.md) to
`skills/<category>/<your-skill>/SKILL.md` and fill in every section. The
[quality bar](QUALITY.md) explains what each one needs:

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

**Draft, then ask.** "Don't invent facts" must not turn into a reply that is only questions or
`[TBD]` slots. When details are missing, the skill should still produce the artifact: concrete
proposals labeled as such ("RPO 15 min, proposed"), an owning role and a date for every action,
and `[metric]`-style slots only where a real number belongs, followed by the questions. Users
fill in a draft; they rarely answer a questionnaire.

**Bundle what can be automated.** Put repeatable checks in `scripts/`, long reference material in
`references/`, and realistic test prompts in `evals/evals.json`, so `SKILL.md` stays under 500
lines. Frontmatter follows the [Agent Skills specification](https://agentskills.io/specification);
see [CONTRIBUTING.md](../CONTRIBUTING.md#frontmatter-rules) for every allowed field.

Check your work before opening a PR (CI runs the same commands):

```bash
python3 scripts/validate_skills.py          # frontmatter, sections, evals.json, bundled files
python3 scripts/check_catalog.py --fix      # README/category indexes, counts, plugin manifests
python3 scripts/check_overlap.py            # competing descriptions, dangling skill pointers
python3 scripts/check_evals.py              # eval prompts include the material they refer to
python3 -m unittest discover -s tests       # bundled and repo script tests
```

## Evals

Each skill's `evals/evals.json` runs against a real model through `claude plugin eval`, once with
the skill and once without, so the report shows what the skill changes. It also records whether
the skill fired: a case that fails because the skill never loaded needs a better `description`,
not more instructions.

**Write prompts that carry their material.** The eval sandbox is empty: a prompt that says
"review this YAML" or "here's the transcript" without the YAML or transcript can only be
answered with a request for it, so both arms fail and the case measures nothing. Paste the
material into the prompt (a fenced block or several lines), keep it realistic and small, and
plant the problem the expectations look for. `check_evals.py` flags prompts that point at
material they don't include; set `"no_material_ok": true` only when the case is about the
approach itself ("can I just add a 5-second sleep?").

```bash
python3 scripts/build_plugin_evals.py --skill your-skill
claude plugin eval . --eval-dir evals/<category> --case 'your-skill--*' --runs 3 --allow-tools Bash
```

These are real model runs and cost tokens (about $0.16 per case per arm in recent
runs, from $0.09 to $0.44; add `--max-cost-usd` to cap a run). The **Skill evals**
workflow runs a category on demand in GitHub Actions with a spending cap.

## Repository layout

```text
ClaudeCode-Skills/
├── skills/
│   ├── development/            33 skills
│   ├── data-and-analysis/      27 skills
│   ├── security-and-qa/        28 skills
│   └── business-and-comms/     26 skills
├── .claude-plugin/
│   └── marketplace.json        one plugin per category (generated, as is each
│                               skills/<category>/.claude-plugin/plugin.json)
├── scripts/
│   ├── validate_skills.py      structure and frontmatter checks
│   ├── check_catalog.py        indexes, counts, marketplace in sync
│   ├── check_overlap.py        competing descriptions, dangling pointers
│   ├── check_evals.py          eval prompts include their material
│   ├── build_marketplace.py    writes marketplace.json and each plugin.json
│   └── build_plugin_evals.py   turns evals.json into `claude plugin eval` cases
├── tests/                      tests for bundled skill scripts and repo scripts
├── docs/                       quality bar and this guide
├── templates/SKILL_TEMPLATE.md
├── mcp-servers/                maintained MCP servers and safe setup
├── claude-code-plugins/        plugin notes and this repo's marketplace
├── assets/                     README artwork and demo GIF
├── COMMUNITY.md                skills and servers maintained elsewhere
├── CHANGELOG.md
└── VERSION                     release version used in the plugin manifests
```
