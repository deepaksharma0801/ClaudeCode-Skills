#!/usr/bin/env python3
"""Find skills whose descriptions compete for the same requests, and dangling skill pointers.

Claude picks a skill from its description alone, so two near-identical descriptions make the
choice a coin flip. This script:
  - scores every pair of descriptions (TF-IDF cosine over content words)
  - FAILS a pair above --fail (default 0.6) unless each skill names the other, which is how this
    repo tells Claude which one to use ("Don't use when ... (use `other-skill`)")
  - FAILS any "use `name`" pointer whose target is a hyphenated name that is not a skill
  - prints the --top most similar pairs, with whether each names the other, for review

Usage:
    python3 scripts/check_overlap.py
    python3 scripts/check_overlap.py --top 20 --fail 0.5
Standard library only.
"""
import argparse
import collections
import itertools
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STOP = set("""a an the and or of to for in on with from by is are be as at it its this that use
when user asks asked any into each than then their them they you your one two how what which who
not no before after over under every only also""".split())
# "(use `name`)" or "use `name` first" in the skill text
POINTER_RE = re.compile(r"\buse\s+`([a-z0-9]+(?:-[a-z0-9]+)+)`")


def load():
    skills = {}
    for path in sorted((ROOT / "skills").glob("*/*/SKILL.md")):
        text = path.read_text(encoding="utf-8")
        match = re.search(r"^description:\s*(.+)$", text, re.MULTILINE)
        skills[path.parent.name] = (path, text, match.group(1) if match else "")
    return skills


def tokens(text):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if len(w) > 2 and w not in STOP]


def similarity_pairs(skills):
    docs = {name: tokens(desc) for name, (_, _, desc) in skills.items()}
    df = collections.Counter(w for words in docs.values() for w in set(words))
    n = len(docs)
    vectors = {}
    for name, words in docs.items():
        vec = {w: c * math.log(n / df[w]) for w, c in collections.Counter(words).items()}
        norm = math.sqrt(sum(x * x for x in vec.values())) or 1.0
        vectors[name] = {w: x / norm for w, x in vec.items()}
    pairs = []
    for a, b in itertools.combinations(sorted(vectors), 2):
        va, vb = vectors[a], vectors[b]
        pairs.append((sum(x * vb.get(w, 0.0) for w, x in va.items()), a, b))
    return sorted(pairs, reverse=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--fail", type=float, default=0.6,
                        help="fail pairs at or above this similarity that don't name each other")
    parser.add_argument("--top", type=int, default=10, help="how many of the closest pairs to show")
    args = parser.parse_args()

    skills = load()
    errors = []

    for name, (path, text, _) in skills.items():
        for target in sorted(set(POINTER_RE.findall(text))):
            if target not in skills:
                errors.append(f"{path.relative_to(ROOT)}: points to `{target}`, which is not a skill")

    pairs = similarity_pairs(skills)
    print(f"Closest descriptions (of {len(pairs)} pairs); 'a->b' = a's text names b:")
    for score, a, b in pairs[: args.top]:
        ab = b in skills[a][1]
        ba = a in skills[b][1]
        print(f"  {score:.2f}  {a} -> {b}: {'yes' if ab else 'no '}   {b} -> {a}: {'yes' if ba else 'no'}")
        if score >= args.fail and not (ab and ba):
            errors.append(f"{a} and {b} have near-identical descriptions ({score:.2f}); sharpen "
                          "one, or have each name the other under 'Don't use when'")

    for err in errors:
        print(f"FAIL {err}")
    print(f"\noverlap: {len(skills)} skills, {len(errors)} problem(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
