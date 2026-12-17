#!/usr/bin/env python3
"""Check that indirect trigger prompts share no content word with their skill's name or description.

An indirect prompt tests whether a skill fires when the request is phrased in the student's own words.
If it reuses a word from the description, it is really a direct prompt. This script reads
evals/triggers.json and each skill's SKILL.md front matter, reduces words to a crude stem, drops
function words, and prints every indirect prompt that shares a content word (with the shared words).
It also reports direct prompts that share fewer than two content words, since those test less than
their label suggests.

    python tools/trigger_overlap.py                 # every skill with an 'indirect' list
    python tools/trigger_overlap.py visual-lesson   # one skill
    python tools/trigger_overlap.py --verbose       # also list the description's content words

Exit code 1 when an indirect prompt overlaps, 0 otherwise. Standard library only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Function words and fillers that carry no topic or task meaning.
STOP = set("""
a about above after again against all also am an and any are as at be because been before being below
between both but by can could did do does doing down during each even ever every few for from further
get gets got had has have having he her here hers herself him himself his how i if in into is it its
itself just let lets like me more most my myself no nor not now of off on once only or other our ours
ourselves out over own please same she should so some such than that the their theirs them themselves
then there these they this those through to too under until up very was we were what when where which
while who whom why will with without would you your yours yourself yourselves im ive dont doesnt cant
isnt one two three four five six seven eight nine ten first things thing something anything way
""".split())


def stem(word: str) -> str:
    """Crude suffix stripping so 'animated'/'animate', 'slides'/'slide', 'paced'/'pace' collide."""
    w = word.lower().strip("'")
    if w.endswith("'s"):
        w = w[:-2]
    for suf in ("ations", "ation", "ingly", "ings", "ing", "edly", "ed", "ies", "es", "s", "ly", "e"):
        if len(w) - len(suf) >= 3 and w.endswith(suf):
            w = w[: -len(suf)]
            if suf == "ies":
                w += "y"
            break
    return w


def content_words(text: str) -> dict[str, str]:
    """Map stem -> first surface form for every content word in text."""
    out: dict[str, str] = {}
    for raw in re.findall(r"[A-Za-z][A-Za-z'\-]*", text):
        for part in raw.replace("-", " ").split():
            low = part.lower().replace("'", "")
            if low in STOP or len(low) < 2:
                continue
            out.setdefault(stem(low), part.lower())
    return out


def skill_text(name: str) -> str:
    path = ROOT / "skills" / name / "SKILL.md"
    if not path.exists():
        raise SystemExit(f"no SKILL.md for skill {name!r} at {path}")
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        raise SystemExit(f"{path}: no front matter")
    desc = ""
    for line in m.group(1).splitlines():
        if line.startswith("description:"):
            desc = line.split(":", 1)[1].strip().strip('"')
    return name.replace("-", " ") + " " + desc


def check(name: str, entry: dict, verbose: bool) -> int:
    vocab = content_words(skill_text(name))
    if verbose:
        print(f"{name}: {len(vocab)} content words: {', '.join(sorted(vocab.values()))}")
    bad = 0
    for i, prompt in enumerate(entry.get("indirect", []), 1):
        shared = sorted({vocab[s] for s in content_words(prompt) if s in vocab})
        if shared:
            bad += 1
            print(f"{name} indirect #{i} shares {', '.join(shared)}: {prompt}")
    for i, prompt in enumerate(entry.get("direct", []), 1):
        shared = sorted({vocab[s] for s in content_words(prompt) if s in vocab})
        if len(shared) < 2:
            print(f"{name} direct #{i} shares only {len(shared)} content word(s) ({', '.join(shared) or '-'}): {prompt}")
    n = len(entry.get("indirect", []))
    print(f"{name}: {n - bad} of {n} indirect prompts share no content word")
    return bad


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("skills", nargs="*", help="skill names (default: every skill with an 'indirect' list)")
    ap.add_argument("--file", default=str(ROOT / "evals" / "triggers.json"))
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args(argv)
    data = json.loads(Path(args.file).read_text(encoding="utf-8"))["skills"]
    names = args.skills or [k for k, v in data.items() if "indirect" in v]
    if not names:
        print("no skill has an 'indirect' list")
        return 0
    bad = 0
    for name in names:
        if name not in data:
            print(f"{name}: not in {args.file}", file=sys.stderr)
            bad += 1
            continue
        bad += check(name, data[name], args.verbose)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
