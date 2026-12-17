"""Build a grading packet for one generated lesson.

    python evals/lesson-bench/prepare_packet.py <lesson.json> <fixture> <packet-dir> [--text <extracted.txt>]

The packet separates what each grader may see:

    reader/outline.txt     the lesson as text (ALS outline --all); no source, no key
    reader/checks.txt      every check's stem and options, without the key or feedback
    reader/questions.txt   the fixture's ten questions, without answers
    grader/lesson.json     the lesson data
    grader/outline.txt     same outline
    grader/validate.json   the current validator's findings on the lesson
    grader/design-metrics.json  the measured rubric rows M1-M6 (design_metrics.py)
    grader/source.txt      the extracted lecture text
    grader/key.json        the fixture's hidden key

Standard library only. The packet name should not reveal which skill version produced the lesson.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ALS = ROOT / "shared" / "scripts" / "als.py"
FIXTURES = Path(__file__).resolve().parent / "fixtures"
METRICS = Path(__file__).resolve().parent / "design_metrics.py"


def run(args: list[str]) -> str:
    res = subprocess.run([sys.executable, str(ALS), *args], capture_output=True)
    return res.stdout.decode("utf-8", "replace")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("lesson")
    ap.add_argument("fixture")
    ap.add_argument("packet")
    ap.add_argument("--text", help="extracted lecture text; default: the only .txt in ../sources/text")
    a = ap.parse_args()

    lesson = Path(a.lesson).resolve()
    fixture = FIXTURES / a.fixture
    packet = Path(a.packet).resolve()
    reader, grader = packet / "reader", packet / "grader"
    reader.mkdir(parents=True, exist_ok=True)
    grader.mkdir(parents=True, exist_ok=True)

    text = Path(a.text).resolve() if a.text else None
    if text is None:
        found = sorted((lesson.parent.parent / "sources" / "text").glob("*.txt"))
        text = found[0] if found else None

    data = json.loads(lesson.read_text(encoding="utf-8"))
    key = json.loads((fixture / "key.json").read_text(encoding="utf-8"))

    outline = run(["outline", str(lesson), "--all"])
    (reader / "outline.txt").write_text(outline, encoding="utf-8")
    (grader / "outline.txt").write_text(outline, encoding="utf-8")

    lines = []
    for i, s in enumerate(data.get("slides", []), 1):
        if s.get("layout") != "check":
            continue
        lines.append(f"Item on slide {i}" + (" (opening question)" if s.get("pre") else ""))
        lines.append(f"  {s.get('question', '')}")
        for j, opt in enumerate(s.get("options", [])):
            lines.append(f"    {chr(65 + j)}. {opt}")
        lines.append("")
    (reader / "checks.txt").write_text("\n".join(lines), encoding="utf-8")

    qs = [f"Q{n}. {q['q']}" for n, q in enumerate(key.get("questions", []), 1)]
    (reader / "questions.txt").write_text("\n".join(qs) + "\n", encoding="utf-8")

    shutil.copyfile(lesson, grader / "lesson.json")
    shutil.copyfile(fixture / "key.json", grader / "key.json")
    if text and text.exists():
        shutil.copyfile(text, grader / "source.txt")
    vargs = ["validate", str(lesson), "--json"]
    if text:
        vargs += ["--text-dir", str(text.parent)]
    (grader / "validate.json").write_text(run(vargs), encoding="utf-8")
    subprocess.run([sys.executable, str(METRICS), str(lesson), "-o", str(grader / "design-metrics.json")], check=True)

    print(packet)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
