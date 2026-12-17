"""Countable design measures of a generated lesson, for the grader's measured rubric rows (M1-M6).

    python evals/lesson-bench/design_metrics.py <lesson.json> [<lesson-part2.json> ...] [-o design-metrics.json]

Several files are read as one lesson in the given order: later parts' slides are numbered on from the earlier
ones and carry their `part`. The counts reuse the validator's own helpers (als_lib.lessoncheck: face words, title
words, the teaching-slide set, tested-by; als_lib.viz_ids: drawing steps), so a number here matches what
`als.py validate` and `als.py outline` report. Lessons written by older skill versions (no `pre`, `tests` or
`predict`) are measured the same way: a missing field counts as absent.

Slide roles: `teaching` (the slides the slide budget counts: visible at default depth and not title, section,
objectives, summary, check or recall), `item` (check, recall, opening `pre` question), `signpost` (title,
section, objectives, summary). A slide hidden at default depth keeps its layout's role, is marked `hidden`, and is
left out of every row, as it is out of the budget.

Standard library only, Python 3.9+.
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "shared" / "scripts"))

from als_lib import lessoncheck as lc  # noqa: E402
from als_lib import viz_ids  # noqa: E402

ITEMS = {"check", "recall"}
SIGNPOSTS = lc.STRUCTURAL_OR_CHECK - ITEMS
PROSE = {"points": "bullets", "text": "prose"}  # every other layout is a structured main element
DRAWINGS = {"diagram", "figure", *viz_ids.KINDS}
DENSE_MEDIAN = 250  # M1 is capped at 7 points when the median face is above this many words


# ---------------------------------------------------------------- per slide

def reveal_steps(s: dict, def_rank: int) -> int:
    """Presses the lesson page needs to show the whole slide (lesson.html baseStepCount, Read view, default depth;
    the Guided view's extra synthesis step is not counted). A slide shown in one piece has 1."""
    lay = s.get("layout")
    lst = lambda k: [x for x in (s.get(k) or [])] if isinstance(s.get(k), list) else []  # noqa: E731
    if lay == "points":
        pts = [p if isinstance(p, dict) else {"text": str(p)} for p in lst("points")]
        grouped = len(pts) <= 4 and all(not p.get("detail") and lc._words(p.get("text")) <= 12 for p in pts)
        return 1 if grouped else max(1, len(pts))
    if lay in ("summary", "objectives", "check", "recall") or lay in SIGNPOSTS:
        return 2 if lay in ITEMS else 1
    if lay == "steps":
        rows = [r for r in lst("steps") if isinstance(r, dict) and lc.level_rank(r) <= def_rank]
        return max(1, (1 if s.get("given") else 0) + sum(2 if r.get("predict") else 1 for r in rows)
                   + (1 if s.get("result") else 0))
    if lay == "code":
        ex = s.get("explain_steps") or (s.get("explain") if isinstance(s.get("explain"), list) else [])
        return max(1, len(lst("highlight")), len(ex or []))
    if lay == "compare":
        return max(1, len(lst("columns")))
    if lay == "timeline":
        return max(1, len(lst("events")))
    if lay == "definition":
        return 2 if s.get("example") else 1
    if lay == "formula":
        return 1 + len(lst("parts"))
    if lay == "table":
        return 1 if s.get("reveal") == "all" else max(1, len(lst("rows")))
    if lay == "pitfall":
        return 2 + (1 if s.get("why") else 0) + (1 if s.get("ask") else 0)
    if lay == "figure":
        return 1 + len(lst("marks"))
    if lay == "diagram" or lay in viz_ids.KINDS:
        if lst("steps"):
            return len(lst("steps"))
        if lay == "grid":  # viz.js: one step per grid, else one per row of a single grid
            grids = viz_ids.grid_list(s)
            rows = (grids[0].get("cells") or []) if len(grids) == 1 else []
            return len(grids) if len(grids) > 1 else max(1, len(rows))
        n = viz_ids.auto_step_count(s) if lay in viz_ids.KINDS else 1
        if lay == "plot" and not lst("captions"):  # without captions the page shows marks and notes one at a time
            late = len(lst("lines")) + len(lst("points")) + len(lst("notes"))
            n += late - (1 if late else 0)
        return max(1, n)
    return 1


def learner_turn(s: dict, def_rank: int) -> bool:
    lay = s.get("layout")
    if lay in ITEMS:
        return True
    if lay == "steps":
        return any(isinstance(r, dict) and lc.level_rank(r) <= def_rank and str(r.get("predict") or "").strip()
                   for r in s.get("steps") or [])
    return lay == "pitfall" and bool(str(s.get("ask") or "").strip())


def load(paths: list[str]) -> tuple[list[dict], list[tuple[int, int]]]:
    """All slides in order, and (part, default depth rank) per slide."""
    slides, meta = [], []
    for part, p in enumerate(paths, 1):
        data = json.loads(Path(p).read_text(encoding="utf-8"))
        rank = lc.DEPTH_RANK.get(lc.default_depth_name(data), 1)
        for s in data.get("slides") or []:
            slides.append(s if isinstance(s, dict) else {})
            meta.append((part, rank))
    return slides, meta


# ---------------------------------------------------------------- rows

def _r(x: float, k: int = 1) -> float:
    return round(x, k)


def _share(hits: int, total: int) -> float:
    return _r(hits / total, 2) if total else 0.0


def measure(paths: list[str]) -> dict:
    slides, meta = load(paths)
    tested = lc.tested_by(slides)
    has_tests = any(isinstance(s.get("tests"), list) and s.get("tests") for s in slides)
    per = []
    for i, s in enumerate(slides):
        part, rank = meta[i]
        lay = s.get("layout")
        role = "item" if lay in ITEMS else "signpost" if lay in SIGNPOSTS else "teaching"
        teach = role == "teaching"
        row = {"n": i + 1, "part": part, "layout": lay, "role": role,
               "title_words": len(lc.MATH_SEG.sub(" ", str(s.get("title") or "")).split()),
               "face_words": lc.face_words(s, rank), "steps": reveal_steps(s, rank),
               "main": (PROSE.get(lay, lay) if teach else None), "structured": (lay not in PROSE if teach else None),
               "tested": (i in tested if teach else None), "learner_turn": learner_turn(s, rank)}
        if lc.level_rank(s) > rank:
            row["hidden"] = True
        per.append(row)

    shown = [r for r in per if not r.get("hidden")]
    teach = [r for r in shown if r["role"] == "teaching"]
    nt = len(teach)

    words = [r["face_words"] for r in teach]
    median = statistics.median(words) if words else 0
    dense = [r["n"] for r in teach if r["face_words"] > lc.DENSE_SLIDE]
    s1 = _share(nt - len(dense), nt)
    p1 = _r(10 * s1)
    if median > DENSE_MEDIAN:
        p1 = min(p1, 7.0)

    long_titles = [r["n"] for r in teach if r["title_words"] > lc.MAX_TITLE_WORDS]
    s2 = _share(nt - len(long_titles), nt)

    prose = [r["n"] for r in teach if not r["structured"]]
    s3 = _share(nt - len(prose), nt)

    single = [r["n"] for r in teach if r["steps"] < 2]
    s4 = _share(nt - len(single), nt)

    best, run = [], []
    for r in shown:
        if r["learner_turn"]:
            run = []
        elif r["role"] == "teaching":
            run.append(r["n"])
            if len(run) > len(best):
                best = list(run)
    longest = len(best)
    p5 = 7 if longest <= 3 else 5 if longest == 4 else 3 if longest == 5 else 0

    untested = [r["n"] for r in teach if not r["tested"]]
    s6 = _share(nt - len(untested), nt) if has_tests else 0.0

    rows = {
        "M1_density": {"points": p1, "max": 10, f"share_at_or_under_{lc.DENSE_SLIDE}": s1,
                       "median": median, "max_words": max(words, default=0), "over": dense},
        "M2_titles": {"points": _r(5 * s2), "max": 5, f"share_at_or_under_{lc.MAX_TITLE_WORDS}_words": s2,
                      "over": long_titles},
        "M3_structure": {"points": _r(8 * min(1.0, s3 / 0.6)), "max": 8, "share_structured": s3, "prose_only": prose},
        "M4_stepwise": {"points": _r(5 * min(1.0, s4 / 0.7)), "max": 5, "share_with_2_or_more_steps": s4,
                        "single_step": single},
        "M5_cadence": {"points": p5, "max": 7, "longest_run_without_learner_turn": longest, "run_slides": best},
        "M6_tested": {"points": _r(5 * s6), "max": 5, "share_tested": s6, "untested": untested},
    }
    if not has_tests:
        rows["M6_tested"]["no_tests_field"] = True
    densest = sorted(teach, key=lambda r: (-r["face_words"], r["n"]))[:5]
    return {
        "slides_total": len(per), "teaching": nt, "items": sum(1 for r in shown if r["role"] == "item"),
        "per_slide": per,
        "rows": rows,
        "measured_points": _r(sum(r["points"] for r in rows.values())),
        "measured_max": sum(r["max"] for r in rows.values()),
        "sample": {"densest": sorted(r["n"] for r in densest),
                   "drawings": [r["n"] for r in per if r["layout"] in DRAWINGS]},
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("lessons", nargs="+", help="lesson JSON files, in order (parts of one lesson)")
    ap.add_argument("-o", "--out", help="write the JSON here instead of printing it")
    a = ap.parse_args(argv)
    text = json.dumps(measure(a.lessons), ensure_ascii=False, indent=1)
    if a.out:
        Path(a.out).write_text(text + "\n", encoding="utf-8")
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
