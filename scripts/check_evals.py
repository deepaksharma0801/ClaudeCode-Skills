"""Find eval prompts that refer to material they don't include.

An eval prompt like "Review this Deployment YAML" with no YAML in it can't test the skill: with or
without the skill, Claude can only ask for the file, and both arms fail. This script flags any
prompt that points at material ("this file", "these logs", "here's the transcript", "the attached
...") but contains no such material: no fenced block, no indented or multi-line pasted content,
and no `files` entry.

It also checks each evals.json for the basics: unique ids, a non-empty prompt and
expected_output, and at least one expectation.

Usage:
    python3 scripts/check_evals.py            # report problems, exit 1 if any
    python3 scripts/check_evals.py --list     # also print every flagged prompt in full
Standard library only.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Nouns for things a user would paste or attach.
MATERIAL = (
    r"file|csv|tsv|export|spreadsheet|sheet|thread|transcript|notes?|yaml|manifest|config|"
    r"terraform|module|code|function|class|script|query|queries|sql|schema|table|model|logs?|"
    r"stack ?trace|traceback|output|diff|pr|pull request|patch|draft|doc|document|spec|memo|"
    r"chart|plot|dashboard|screenshot|commits?|messages?|tickets?|issues?|survey|responses|"
    r"answers|data ?set|data|results|report|policy|contract|rfp|questionnaire|resume|cv|"
    r"post|article|email|reply|feedback|readme|page|component|html|dockerfile|workflow|"
    r"pipeline|test suite|tests?|endpoint|api|openapi|graph|runbook|postmortem|plan|backlog|"
    r"list|jd|job description|deck|slides|outline|review|scorecard|agenda|okrs?|request|"
    r"form|template|changelog|release|migration|dag|notebook|repo|codebase|project"
)
POINTER = re.compile(
    r"\b(?:this|these|those|attached|the following|below|here'?s|here is|here are)\s+"
    r"(?:[\w.\\+-]+\s+){0,3}?(?:" + MATERIAL + r")\b",
    re.I,
)
# Phrases that only sound like pointers.
FALSE_POINTERS = re.compile(r"\b(?:this week|this month|this sprint|this quarter|this year|"
                            r"this time|this way|this one thing)\b", re.I)


# A single-quoted passage must start and end at a word boundary, so the apostrophes in
# "isn't ... I'll" don't read as a quote.
QUOTED = re.compile(r"(?<!\w)'[^']{15,}'(?!\w)|\"[^\"]{15,}\"|\u201c[^\u201d]{15,}\u201d")
AFTER_COLON = re.compile(r":\s+\S.{40,}")


def has_material(prompt: str) -> bool:
    """True if the prompt itself carries the content: a fenced or pasted block, a quoted
    passage, or a long run of content after a colon ("Here are my notes: cold start 40ms ...")."""
    if "```" in prompt or QUOTED.search(prompt) or AFTER_COLON.search(prompt):
        return True
    lines = prompt.strip().splitlines()
    body = [ln for ln in lines[1:] if ln.strip()]
    # A pasted block: several non-empty lines after the request line.
    return len(body) >= 3


def check_file(path: Path):
    problems, flagged = [], []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        return [f"{path}: invalid JSON ({e})"], []
    seen = set()
    for ev in data.get("evals", []):
        eid = ev.get("id")
        where = f"{path.relative_to(ROOT)} id={eid}"
        if eid in seen:
            problems.append(f"{where}: duplicate id")
        seen.add(eid)
        prompt = (ev.get("prompt") or "").strip()
        if not prompt:
            problems.append(f"{where}: empty prompt")
            continue
        if not (ev.get("expected_output") or "").strip():
            problems.append(f"{where}: empty expected_output")
        if not ev.get("expectations"):
            problems.append(f"{where}: no expectations")
        if ev.get("files") or has_material(prompt):
            continue
        text = FALSE_POINTERS.sub("", prompt)
        m = POINTER.search(text)
        if m and not ev.get("no_material_ok"):
            flagged.append((where, m.group(0), prompt))
    return problems, flagged


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--list", action="store_true", help="print flagged prompts in full")
    args = parser.parse_args()

    files = sorted((ROOT / "skills").glob("*/*/evals/evals.json"))
    problems, flagged = [], []
    for f in files:
        p, fl = check_file(f)
        problems += p
        flagged += fl
    for p in problems:
        print(f"ERROR {p}")
    for where, hit, prompt in flagged:
        print(f"MISSING {where}: refers to \"{hit}\" but includes none of it")
        if args.list:
            print(f"    {prompt}")
    total = len(problems) + len(flagged)
    print(f"\nevals: {len(files)} files, {total} problem(s)")
    if flagged:
        print("Fix: paste the material into the prompt (a fenced block or several lines), add it\n"
              "under `files`, or, if the case is about asking for it, set \"no_material_ok\": true.")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
