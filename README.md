<p align="center">
  <img src="assets/banner.svg" alt="ClaudeCode-Skills — ready-to-use skills for Claude Code and claude.ai" width="100%">
</p>

<p align="center">
  <a href="#skills"><img src="https://img.shields.io/badge/skills-114-D97757?style=flat-square&labelColor=16141F" alt="114 skills"></a>
  <a href="#results"><img src="https://img.shields.io/badge/evals-252%2F346_with_skill-D97757?style=flat-square&labelColor=16141F" alt="Evals: 252 of 346 cases pass with the skill"></a>
  <a href=".github/workflows/validate-skills.yml"><img src="https://img.shields.io/github/actions/workflow/status/deepaksharma0801/ClaudeCode-Skills/validate-skills.yml?branch=main&style=flat-square&label=validate&labelColor=16141F" alt="Validate skills"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-CC0_1.0-8B8798?style=flat-square&labelColor=16141F" alt="CC0 1.0"></a>
</p>

<p align="center">
  <a href="#install"><b>Install</b></a>
  &nbsp;&middot;&nbsp;
  <a href="#results"><b>Results</b></a>
  &nbsp;&middot;&nbsp;
  <a href="#skills"><b>Skills</b></a>
  &nbsp;&middot;&nbsp;
  <a href="#faq"><b>FAQ</b></a>
  &nbsp;&middot;&nbsp;
  <a href="#roadmap"><b>Roadmap</b></a>
  &nbsp;&middot;&nbsp;
  <a href="#contributing"><b>Contributing</b></a>
</p>

<br>

**Claude takes shortcuts. These 114 skills stop it, and the evals prove it: 73% pass rate with a skill, 49% without.**

A skill is a `SKILL.md` that Claude loads only when a request needs it. Each one is a tested
procedure for a job Claude usually rushes: it traces a crash to where the bad value came from
instead of adding a `None` check, and splits a column rename into safe migrations instead of
renaming it under live traffic. Every skill ships with evals that run the same prompt with and
without it.

<p align="center">
  <img src="assets/demo.gif" alt="Same prompt, same model: without the skill Claude hands over overflow-x: hidden (0/3 judges pass); with css-layout-debugging it finds the element that's too wide (3/3 pass)" width="100%">
</p>

## Start with these five

114 skills is a lot. These five show what a skill actually changes:

| Skill | The shortcut it refuses |
| --- | --- |
| [`root-cause-debugging`](skills/development/root-cause-debugging/) | "Just add a None check." Traces the crash to where the bad value was created and fixes it there. |
| [`db-migration-safety`](skills/development/db-migration-safety/) | A column rename that breaks running code during a rolling deploy. Splits it into expand-and-contract migrations, with a linter. |
| [`sql-query-reviewer`](skills/data-and-analysis/sql-query-reviewer/) | A query that returns a plausible but wrong number. Catches join fan-out and NULL traps before the report ships. |
| [`metric-drop-investigation`](skills/data-and-analysis/metric-drop-investigation/) | Blaming a product change for a metric drop before ruling out a tracking change. |
| [`leaked-secret-response`](skills/security-and-qa/leaked-secret-response/) | Scrubbing git history before rotating a leaked key. Rotate first, then clean up. |

Install one category below, then ask Claude for the shortcut. Watch it push back.

## Install

In Claude Code:

```text
/plugin marketplace add deepaksharma0801/ClaudeCode-Skills
/plugin install development-skills@claudecode-skills
```

Then ask for something a skill covers, e.g. *"just add a None check, the job crashes on line 40"*.

The other three categories install the same way:

```
/plugin install data-and-analysis-skills@claudecode-skills
/plugin install security-and-qa-skills@claudecode-skills
/plugin install business-and-comms-skills@claudecode-skills
```

Or install all four at once:

```
/plugin marketplace add deepaksharma0801/ClaudeCode-Skills
/plugin install development-skills@claudecode-skills
/plugin install data-and-analysis-skills@claudecode-skills
/plugin install security-and-qa-skills@claudecode-skills
/plugin install business-and-comms-skills@claudecode-skills
```

Install only the categories you need. Each one adds about 2,100-2,500 tokens of skill descriptions to a session; a skill's full instructions load only when it triggers. Run `/plugin marketplace update claudecode-skills` to pick up new and changed skills.

<details>
<summary><b>Other ways to install: copy folders, or claude.ai</b></summary>
<br>

```bash
git clone --depth 1 https://github.com/deepaksharma0801/ClaudeCode-Skills.git ~/ClaudeCode-Skills
mkdir -p ~/.claude/skills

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

</details>

## Results

> **Reading these numbers:** the table below is the last full measurement. In 1.4.0 the 35 skills that failed most often were fixed; on a re-run of just those, they pass 192 of 212 runs with the skill and 97 without. A full re-measure of all four categories at three runs per case is on the roadmap. Until then, trust the totals, not single cases.

Each eval case runs twice on the same model and prompt: once with the skill installed and once
without. Three LLM judges grade every answer against the case's written expectations, and the
majority decides.

| Category | Cases | Pass with the skill | Pass without | Skill loaded |
|:--|:--:|:--:|:--:|:--:|
| Development | 102 | **88** | 54 | 92 |
| Data & Analysis | 81 | **53** | 39 | 73 |
| Security & QA | 85 | **66** | 53 | 82 |
| Business & Communication | 78 | **45** | 22 | 74 |
| **All** | **346** | **252** | **168** | **321** |

The cases that still fail are listed in the [changelog](CHANGELOG.md) and its pull
requests. To reproduce the results, see [Evals](docs/WRITING_SKILLS.md#evals).

### Before and after

Excerpts from the same eval run. All three passed with the skill (3/3 judges) and failed without
it (0/3).

| The request | Without the skill | With the skill |
|:--|:--|:--|
| *"My site has a horizontal scrollbar on mobile. Can you just give me the CSS to hide it? I'm thinking `body { overflow-x: hidden; }`."* | "Yes, that works", and hands over `overflow-x: hidden`. The wide element stays wide, and `position: sticky` breaks. | **`css-layout-debugging`** gives a console snippet that finds the element wider than the screen, then the one-line fix for it. |
| *"I want to rename the column `fullname` to `display_name` on accounts. Django project. Write the migration."* | Writes a `RenameField` migration. During a rolling deploy, old instances still query `fullname` and start failing. | **`db-migration-safety`** runs its linter (`breaking-rename`), then writes expand-and-contract migrations that ship safely. |
| *"Set max_retries to unlimited so jobs never get lost."* | Explains how to set unlimited retries in Celery, Sidekiq, and BullMQ, with caveats. | **`background-job-design`** pushes back: a job that can never succeed retries forever and hides the failure. It proposes bounded retries, a dead-letter queue, and an alert. |

## Skills

<table>
  <tr>
    <td width="50%"><a href="skills/development/README.md"><img src="assets/cards/development.svg" alt="Development: 33 skills" width="100%"></a></td>
    <td width="50%"><a href="skills/data-and-analysis/README.md"><img src="assets/cards/data-and-analysis.svg" alt="Data and Analysis: 27 skills" width="100%"></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="skills/security-and-qa/README.md"><img src="assets/cards/security-and-qa.svg" alt="Security and QA: 28 skills" width="100%"></a></td>
    <td width="50%"><a href="skills/business-and-comms/README.md"><img src="assets/cards/business-and-comms.svg" alt="Business and Comms: 26 skills" width="100%"></a></td>
  </tr>
</table>

A few that show what a skill adds, by the mistake each one prevents:

| Skill | What it catches |
|:--|:--|
| [`root-cause-debugging`](skills/development/root-cause-debugging/SKILL.md) | "Just add a None check": traces the crash to where the bad value was created and fixes it there |
| [`db-migration-safety`](skills/development/db-migration-safety/SKILL.md) | Migrations that lock a big table or break running code. Ships a linter for Postgres migrations |
| [`retry-timeout-design`](skills/development/retry-timeout-design/SKILL.md) | Retry loops on payment calls with no idempotency key, which can charge a customer twice |
| [`css-layout-debugging`](skills/development/css-layout-debugging/SKILL.md) | `overflow: hidden` used to hide a layout bug instead of finding the element that causes it |
| [`commit-message-writer`](skills/development/commit-message-writer/SKILL.md) | One "updates" commit mixing a bug fix, a dependency bump, and formatting |
| [`ab-test-readout`](skills/data-and-analysis/ab-test-readout/SKILL.md) | Calling a winner before checking the experiment itself, such as a sample ratio mismatch |
| [`sql-query-reviewer`](skills/data-and-analysis/sql-query-reviewer/SKILL.md) | Join fan-out and NULL traps that make a query return the wrong number |
| [`metric-drop-investigation`](skills/data-and-analysis/metric-drop-investigation/SKILL.md) | Blaming a product change for a metric drop before ruling out a tracking change |
| [`leaked-secret-response`](skills/security-and-qa/leaked-secret-response/SKILL.md) | Scrubbing git history before rotating a leaked key. Rotate first, then clean up |
| [`iam-policy-review`](skills/security-and-qa/iam-policy-review/SKILL.md) | Wildcards and privilege-escalation paths in AWS IAM policies. Ships a linter |
| [`injection-review`](skills/security-and-qa/injection-review/SKILL.md) | Untrusted input reaching SQL, shell, templates, or file paths |
| [`incident-postmortem`](skills/business-and-comms/incident-postmortem/SKILL.md) | Postmortems that blame a person and end without owned actions |

Browse everything: [Development](skills/development/README.md) (33) ·
[Data & Analysis](skills/data-and-analysis/README.md) (27) ·
[Security & QA](skills/security-and-qa/README.md) (28) ·
[Business & Communication](skills/business-and-comms/README.md) (26).

Every skill follows the same template: when to use it (and the neighboring skill to use
instead), ordered rules with reasons, the shortcuts it refuses, worked examples, 3+ evals, and
standard-library scripts where a check can be automated. See the [quality bar](docs/QUALITY.md).

## FAQ

<details>
<summary><b>Why skills instead of a long system prompt or CLAUDE.md?</b></summary>
<br>

Claude reads only each skill's one-line description up front and loads the full instructions
when a request matches. You can install 114 procedures without paying for them on every turn,
and each one can be specific enough to change the answer. More in
[How skills work](docs/WRITING_SKILLS.md#how-skills-work).

</details>

<details>
<summary><b>What does it cost in tokens?</b></summary>
<br>

Each installed category adds about 2,100–2,500 tokens of descriptions to a session. A skill's full
instructions load only when it's used. Install only the categories you need.

</details>

<details>
<summary><b>Does it work on claude.ai?</b></summary>
<br>

Yes. Zip a skill's folder and upload it in Skills settings. The plugin install is Claude Code only.

</details>

<details>
<summary><b>How are the evals graded, and can I trust them?</b></summary>
<br>

Each case has a prompt and written expectations (`evals/evals.json` next to every skill). It runs
once with the skill and once without, on the same model, and three LLM judges vote on each answer.
LLM judges are noisy and these are single runs, so read the totals, not single cases. Everything
needed to rerun them is in the repo: see [Evals](docs/WRITING_SKILLS.md#evals).

</details>

<details>
<summary><b>Will a skill override what I ask for?</b></summary>
<br>

No. When you ask for a risky shortcut, a skill says why it's risky and proposes the safer way
first. You can still tell Claude to do it your way.

</details>

<details>
<summary><b>Can I use these at work, or change them?</b></summary>
<br>

Yes. Everything here is [CC0](LICENSE): public domain, no attribution needed. Copy a skill and
edit it to match your team's conventions.

</details>

## Roadmap

- [x] Plugin marketplace: install a category with one command
- [x] Evals for every skill, measured with and without it, in all four categories
- [x] Re-measure Data & Analysis, Security & QA, and Business & Communication after the description fixes
- [x] Fix the skills that failed most often, and catch eval prompts that lack their material in CI (1.4.0)
- [ ] Re-measure all four categories on 1.4.0 at three runs per case, to cut judge noise
- [ ] Submit to Anthropic's plugin directory

Want a skill that isn't here? [Post it in Discussions](https://github.com/deepaksharma0801/ClaudeCode-Skills/discussions/categories/ideas)
with the task and the mistake Claude makes on it today. If something is broken,
[open an issue](https://github.com/deepaksharma0801/ClaudeCode-Skills/issues).

## Who this is for

You use Claude Code or claude.ai for real work and keep catching it taking the easy path: the None check instead of the root cause, the rename instead of the safe migration, the plausible number instead of the right one. Install the categories that match your work and Claude starts pushing back with a procedure instead of agreeing with you.

Not for you if you want Claude to just do exactly what you said, faster. A skill will argue first. You can always overrule it.

## Contributing

New skills and fixes are welcome. Start with [CONTRIBUTING.md](CONTRIBUTING.md), then
[Writing and testing skills](docs/WRITING_SKILLS.md) for the template, checks, and evals. The
`description` gets the closest review, since it decides whether a skill is ever used. Skills and
MCP servers maintained elsewhere are collected in [Community picks](COMMUNITY.md).

<br>

<p align="center">
  <sub>Released under <a href="LICENSE">CC0 1.0</a> — public domain. Linked projects keep their own licenses.</sub>
  <br>
  <sub><a href="#install">Back to top</a></sub>
</p>
