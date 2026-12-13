#!/usr/bin/env python3
"""Check that every index of skills agrees with the skill folders.

Checks:
  - README.md links every skill exactly once, under its own category's heading
  - each skills/<category>/README.md lists every skill in that category, and nothing else
  - skill counts in README.md (badge, card alt text, layout tree) and in assets/ SVGs
  - .claude-plugin/marketplace.json is up to date (scripts/build_marketplace.py)

Usage:
    python3 scripts/check_catalog.py         # exit 1 on any mismatch (CI)
    python3 scripts/check_catalog.py --fix   # rewrite counts and marketplace.json; listings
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


def readme_sections(text):
    """Map '### Heading' -> the text until the next ### or ## heading."""
    sections = {}
    for match in re.finditer(r"^### (.+)$", text, re.MULTILINE):
        rest = text[match.end():]
        end = re.search(r"^##+ ", rest, re.MULTILINE)
        sections[match.group(1).strip()] = rest[: end.start() if end else len(rest)]
    return sections


def check_listings(skills):
    errors = []
    text = README.read_text(encoding="utf-8")
    sections = readme_sections(text)
    linked = re.findall(r"\(skills/([\w-]+)/([\w-]+)/SKILL\.md\)", text)
    for cat, names in skills.items():
        heading = CATEGORIES[cat][0]
        section = sections.get(heading)
        if section is None:
            errors.append(f"README.md: missing '### {heading}' section")
            continue
        in_section = re.findall(rf"\(skills/{cat}/([\w-]+)/SKILL\.md\)", section)
        for name in names:
            count = sum(1 for c, n in linked if (c, n) == (cat, name))
            if count == 0:
                errors.append(f"README.md: {cat}/{name} is not listed")
            elif count > 1:
                errors.append(f"README.md: {cat}/{name} is listed {count} times")
            elif name not in in_section:
                errors.append(f"README.md: {cat}/{name} is listed outside '### {heading}'")
    for cat, name in linked:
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
    ]
    for cat, (_, label) in CATEGORIES.items():
        n = len(skills[cat])
        card = ROOT / "assets" / "cards" / f"{cat}.svg"
        rules += [
            (README, rf'alt="{re.escape(label)}: (\d+) skills"', n),
            (README, rf"{re.escape(cat)}/ +(\d+) skills", n),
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
                        help="rewrite counts and marketplace.json instead of failing on them")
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
