#!/usr/bin/env python3
"""Turn every skill's evals/evals.json into cases that `claude plugin eval` can run.

Each eval becomes evals/<category>/<skill>--<id>/ with:
    prompt.md                the eval prompt
    graders/criteria.md      an LLM grader built from expected_output and expectations
    graders/skill-fired.md   records whether Claude loaded the skill (reported, not scored),
                             which separates "the skill didn't trigger" (fix the description)
                             from "the skill triggered but didn't help" (fix the body)

`claude plugin eval` runs each case with the plugin and, by default, without it (a baseline
arm), so the report shows whether a skill actually changed Claude's answer.

Usage:
    python3 scripts/build_plugin_evals.py                       # every category
    python3 scripts/build_plugin_evals.py --category development --skill regex-builder

Then (requires Claude Code, signed in; each case is a real model run and costs tokens):
    claude plugin eval . --eval-dir evals/development --runs 1 --allow-tools Bash

Each case declares its own skill (plugins: in prompt.md), so the target is just the repo root.
Skills that ship scripts/ get Bash in allowed_tools; --allow-tools Bash grants it.

The generated evals/ folder is git-ignored; evals.json next to each skill is the source.
Standard library only.
"""
import argparse
import json
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "evals"

# Eval prompts paste the user's code inline; the sandbox's working directory is empty and
# read-only. Without this note the model spends its answer reporting that the repo is missing
# instead of doing the task. Both arms (with and without the skill) get the same note.
CHAT_CONTEXT = (
    "The user can't give you access to their repository: what they pasted is all of their code "
    "you will see, and the working directory is an empty scratch area. Don't search it for their "
    "project or report that the project is missing. Everything else works as usual."
)

PROMPT_TEMPLATE = """---
max_turns: {max_turns}
plugins: [{skill_path}]
allowed_tools: [{tools}]
append_system_prompt: {chat_context}
---

{prompt}
"""

SKILL_FIRED = """---
type: tool_used
tool: Skill
---
"""

GRADER_TEMPLATE = """---
type: llm
weight: 1
---

The response is to this request:

> {prompt_quoted}

A good response: {expected}

The assistant had the user's pasted text and a scratch sandbox, but not their repository, so it
could not run their test suite, measure their system, or commit to their repo. It could run
commands on the pasted text itself (for example a linter, or a regex against test strings), so
such results may be real. Count a step such as "runs the test", "measures", or "commits" as met
when the response either shows it done on the pasted input or gives it concretely (the exact
test, command, or measurement and the result to expect) in the right order.

Pass only if the response meets every one of these:
{expectations}
"""


def quote(text):
    return "\n> ".join(text.splitlines())


def build_case(case_dir, ev, skill_path, has_scripts):
    # Skills that ship scripts need a shell to run them; grant it with --allow-tools Bash.
    tools = "Read, Glob, Grep, Skill" + (", Bash" if has_scripts else "")
    expectations = ev.get("expectations") or [ev["expected_output"]]
    (case_dir / "graders").mkdir(parents=True)
    (case_dir / "prompt.md").write_text(
        PROMPT_TEMPLATE.format(max_turns=10, skill_path=skill_path, tools=tools,
                               chat_context=json.dumps(CHAT_CONTEXT), prompt=ev["prompt"].strip()), encoding="utf-8")
    (case_dir / "graders" / "criteria.md").write_text(
        GRADER_TEMPLATE.format(
            prompt_quoted=quote(ev["prompt"].strip()),
            expected=ev["expected_output"].strip(),
            expectations="\n".join(f"- {x}" for x in expectations),
        ),
        encoding="utf-8",
    )
    (case_dir / "graders" / "skill-fired.md").write_text(SKILL_FIRED, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--category", help="only this category, e.g. development")
    parser.add_argument("--skill", help="only this skill, e.g. regex-builder")
    args = parser.parse_args()

    pattern = f"{args.category or '*'}/{args.skill or '*'}/evals/evals.json"
    sources = sorted((ROOT / "skills").glob(pattern))
    if not sources:
        print(f"no evals match skills/{pattern}", file=sys.stderr)
        return 1

    written = 0
    for src in sources:
        skill_dir = src.parent.parent
        category = skill_dir.parent.name
        data = json.loads(src.read_text(encoding="utf-8"))
        for ev in data["evals"]:
            case_dir = OUT / category / f"{skill_dir.name}--{ev['id']}"
            if case_dir.exists():
                shutil.rmtree(case_dir)
            build_case(case_dir, ev, os.path.relpath(skill_dir, case_dir).replace(os.sep, "/"),
                       (skill_dir / "scripts").is_dir())
            for f in ev.get("files", []):
                dest = case_dir / "files" / f
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(skill_dir / f, dest)
            written += 1
    print(f"wrote {written} cases under {OUT.relative_to(ROOT)}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
