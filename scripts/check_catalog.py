#!/usr/bin/env python3
"""Check that every index of skills agrees with the skill folders.

Checks:
  - each skills/<category>/README.md lists every skill in that category, and nothing else
    (these are the full catalogs)
  - every skill README.md links to (its highlights) exists
  - skill counts in README.md (badge, card alt text, category links), the layout tree in
    docs/WRITING_SKILLS.md, and assets/ SVGs
  - .claude-plugin/marketplace.json and each category's .claude-plugin/plugin.json are up to
    date (scripts/build_marketplace.py)

Usage:
    python3 scripts/check_catalog.py         # exit 1 on any mismatch (CI)
    python3 scripts/check_catalog.py --fix   # rewrite counts and plugin manifests; listings
                                             # still need a human-written line, so they are
                                             # only reported
Standard library only.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
GUIDE = ROOT / "docs" / "WRITING_SKILLS.md"
SOCIAL = ROOT / "assets" / "social-preview.svg"  # re-export social-preview.png when it changes

# category folder -> (README heading, card alt-text label)
CATEGORIES = {
    "development": ("Development", "Development"),
    "data-and-analysis": ("Data & Analysis", "Data and Analysis"),
    "security-and-qa": ("Security & QA", "Security and QA"),
    "business-and-comms": ("Business & Communication", "Business and Comms"),
}


def skills_by_category():
    return {
        cat: sorted(p.parent.name for p in (ROOT / "skills" / cat).glob("*/SKILL.md"))
        for cat in CATEGORIES
    }


def check_listings(skills):
    errors = []
    # README.md shows highlights, not every skill: each link must point at a real skill.
    text = README.read_text(encoding="utf-8")
    for cat, name in re.findall(r"\(skills/([\w-]+)/([\w-]+)/SKILL\.md\)", text):
        if cat not in skills or name not in skills[cat]:
            errors.append(f"README.md: links skills/{cat}/{name}, which does not exist")

    # Category README: "- **[name](name)** — ..."
    for cat, names in skills.items():
        path = ROOT / "skills" / cat / "README.md"
        listed = re.findall(r"^- \*\*\[([\w-]+)\]\(([\w-]+)\)\*\*", path.read_text(encoding="utf-8"),
                            re.MULTILINE)
        listed_names = [a for a, _ in listed]
        for a, b in listed:
            if a != b:
                errors.append(f"{path.relative_to(ROOT)}: '{a}' links to '{b}'")
        for name in names:
            if listed_names.count(name) != 1:
                errors.append(f"{path.relative_to(ROOT)}: {name} listed "
                              f"{listed_names.count(name)} times (expected 1)")
        for name in set(listed_names) - set(names):
            errors.append(f"{path.relative_to(ROOT)}: lists {name}, which does not exist")
    return errors


def count_rules(skills):
    """(file, regex with one count group, expected count) for every hard-coded number."""
    total = sum(len(v) for v in skills.values())
    rules = [
        (README, r"badge/skills-(\d+)-", total),
        (README, r'alt="(\d+) skills"', total),
        (ROOT / "assets" / "banner.svg", r"<desc id=\"desc\">(\d+) ready-to-use", total),
        (ROOT / "assets" / "banner.svg", r'font-weight="700" fill="#F4F1EA">(\d+)</text>', total),
        (SOCIAL, r"<desc id=\"desc\">[^<]*These (\d+) skills", total),
        (SOCIAL, r"<text[^>]*>[^<]*These (\d+) skills", total),
    ]
    for cat, (_, label) in CATEGORIES.items():
        n = len(skills[cat])
        card = ROOT / "assets" / "cards" / f"{cat}.svg"
        rules += [
            (README, rf'alt="{re.escape(label)}: (\d+) skills"', n),
            (GUIDE, rf"{re.escape(cat)}/ +(\d+) skills", n),
            (README, rf"\(skills/{re.escape(cat)}/README\.md\) \((\d+)\)", n),
            (card, r'aria-label="[^"]*: (\d+) skills"', n),
            (card, r'text-anchor="end">(\d+)</text>', n),
        ]
    return rules


def check_counts(skills, fix):
    errors = []
    for path, pattern, expected in count_rules(skills):
        text = path.read_text(encoding="utf-8")
        match = re.search(pattern, text)
        rel = path.relative_to(ROOT)
        if not match:
            errors.append(f"{rel}: no count matching {pattern!r}")
            continue
        if int(match.group(1)) == expected:
            continue
        if fix:
            text = text[: match.start(1)] + str(expected) + text[match.end(1):]
            path.write_text(text, encoding="utf-8")
            print(f"fixed {rel}: {match.group(1)} -> {expected}")
        else:
            errors.append(f"{rel}: count is {match.group(1)}, expected {expected} ({pattern!r})")
    return errors


def check_marketplace(fix):
    cmd = [sys.executable, str(ROOT / "scripts" / "build_marketplace.py")]
    result = subprocess.run(cmd + ([] if fix else ["--check"]), capture_output=True, text=True)
    if result.returncode != 0:
        return [result.stdout.strip() or result.stderr.strip()]
    if fix:
        print(result.stdout.strip())
    return []


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--fix", action="store_true",
                        help="rewrite counts and plugin manifests instead of failing on them")
    args = parser.parse_args()

    skills = skills_by_category()
    errors = check_listings(skills) + check_counts(skills, args.fix) + check_marketplace(args.fix)
    for err in errors:
        print(f"FAIL {err}")
    total = sum(len(v) for v in skills.values())
    print(f"\ncatalog: {total} skills, {len(errors)} problem(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
