#!/usr/bin/env python3
"""Generate the plugin marketplace from the skill folders, one plugin per category.

Writes .claude-plugin/marketplace.json and skills/<category>/.claude-plugin/plugin.json.

Usage:
    python3 scripts/build_marketplace.py          # write the files
    python3 scripts/build_marketplace.py --check  # exit 1 if a file is out of date (CI)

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
REPO_URL = "https://github.com/deepaksharma0801/ClaudeCode-Skills"
VERSION_FILE = ROOT / "VERSION"

CATEGORIES = {
    "development": "Debugging, refactoring, code review, builds, migrations, and shipping code.",
    "data-and-analysis": "Data profiling, SQL, experiments, metrics, forecasting, and analysis write-ups.",
    "security-and-qa": "Security reviews, threat modeling, secrets, test strategy, and QA workflows.",
    "business-and-comms": "Design docs, PRDs, postmortems, status updates, and team communication.",
}


def build():
    """Return {path: content} for the marketplace and each category's plugin manifest."""
    version = VERSION_FILE.read_text(encoding="utf-8").strip()
    owner = {"name": "deepaksharma0801"}
    plugins = []
    files = {}
    for category, blurb in CATEGORIES.items():
        folder = ROOT / "skills" / category
        shared = {
            "name": f"{category}-skills",
            "description": f"{len(list(folder.glob('*/SKILL.md')))} skills: {blurb}",
            "version": version,
        }
        plugins.append({**shared, "source": f"./skills/{category}", "category": category})
        files[folder / ".claude-plugin" / "plugin.json"] = {
            **shared,
            "author": owner,
            "homepage": REPO_URL,
            "repository": REPO_URL,
            "license": "CC0-1.0",
            "skills": ["."],  # the skill folders sit directly in the plugin root
        }
    files[OUT] = {
        "name": "claudecode-skills",
        "owner": owner,
        "metadata": {
            "description": "Ready-to-use, CI-validated skills for Claude Code and claude.ai.",
            "version": version,
        },
        "plugins": plugins,
    }
    return {path: json.dumps(data, indent=2) + "\n" for path, data in files.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="fail if a file is out of date")
    args = parser.parse_args()
    stale = 0
    for path, content in build().items():
        rel = path.relative_to(ROOT)
        if args.check:
            current = path.read_text(encoding="utf-8") if path.exists() else ""
            if current != content:
                print(f"{rel} is out of date; run: python3 scripts/build_marketplace.py")
                stale = 1
            else:
                print(f"{rel} is up to date")
        else:
            path.parent.mkdir(exist_ok=True)
            path.write_text(content, encoding="utf-8")
            print(f"wrote {rel}")
    return stale


if __name__ == "__main__":
    sys.exit(main())
