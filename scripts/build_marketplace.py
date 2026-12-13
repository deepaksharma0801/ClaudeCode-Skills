#!/usr/bin/env python3
"""Generate .claude-plugin/marketplace.json from the skill folders, one plugin per category.

Usage:
    python3 scripts/build_marketplace.py          # write the file
    python3 scripts/build_marketplace.py --check  # exit 1 if the file is out of date (CI)

The marketplace lets people install with:
    /plugin marketplace add deepaksharma0801/ClaudeCode-Skills
    /plugin install development-skills@claudecode-skills

Standard library only.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / ".claude-plugin" / "marketplace.json"
VERSION_FILE = ROOT / "VERSION"

CATEGORIES = {
    "development": "Debugging, refactoring, code review, builds, migrations, and shipping code.",
    "data-and-analysis": "Data profiling, SQL, experiments, metrics, forecasting, and analysis write-ups.",
    "security-and-qa": "Security reviews, threat modeling, secrets, test strategy, and QA workflows.",
    "business-and-comms": "Design docs, PRDs, postmortems, status updates, and team communication.",
}


def build():
    version = VERSION_FILE.read_text(encoding="utf-8").strip()
    plugins = []
    for category, blurb in CATEGORIES.items():
        skills = sorted(p.parent.name for p in (ROOT / "skills" / category).glob("*/SKILL.md"))
        plugins.append({
            "name": f"{category}-skills",
            "description": f"{len(skills)} skills: {blurb}",
            "version": version,
            "source": "./",
            "strict": False,
            "category": category,
            "skills": [f"./skills/{category}/{name}" for name in skills],
        })
    marketplace = {
        "name": "claudecode-skills",
        "owner": {"name": "deepaksharma0801"},
        "metadata": {
            "description": "Ready-to-use, CI-validated skills for Claude Code and claude.ai.",
            "version": version,
        },
        "plugins": plugins,
    }
    return json.dumps(marketplace, indent=2) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="fail if the file is out of date")
    args = parser.parse_args()
    content = build()
    if args.check:
        current = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
        if current != content:
            print(f"{OUT.relative_to(ROOT)} is out of date; run: python3 scripts/build_marketplace.py")
            return 1
        print(f"{OUT.relative_to(ROOT)} is up to date")
        return 0
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(content, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
