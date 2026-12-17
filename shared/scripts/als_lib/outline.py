"""`ALS outline <lesson.json>`: a read-only text view of a lesson, one block per slide.

For reviewers and graders: layout, title, src, ids and links (pre / resolves / tests), the position in
the retrieval sequence, the terms a slide introduces, and the text a learner sees at default depth.
"""
from __future__ import annotations

import re

from .lessoncheck import (
    DEPTH_RANK, STRUCTURAL_OR_CHECK, _defined_terms, default_depth_name, level_rank, resolve_lesson_mode, tested_by,
)

# order in which fields are printed; anything else visible follows in file order
ORDER = ["kicker", "subtitle", "lead", "question", "term", "kind", "definition", "formula", "quote", "by", "comment",
         "wrong", "ask", "why", "right", "given", "points", "parts", "steps", "columns", "rows", "events", "nodes",
         "edges", "root", "layers", "grids", "lines", "marks", "caption", "captions", "code", "explain", "about", "body", "example", "result", "answer",
         "intuition", "bridge", "more", "takeaway"]
SKIP = {"layout", "title", "src", "id", "level", "grounded", "style", "shape", "reveal", "pre", "resolves", "tests",
        "notes", "options", "feedback", "svg", "image", "alt", "lang", "x", "y", "dir", "focus", "cell", "max", "grid",
        "legend", "ticks", "highlight", "steps_tokens", "number", "unit", "heat", "rowLabels", "colLabels", "label",
        "op", "scatter", "xlabel", "ylabel", "fn", "labels", "values", "cells", "curves", "calc", "ownCase"}
WIDTH = 4


def _one(v) -> str:
    if isinstance(v, str):
        return " ".join(v.split())
    if isinstance(v, (int, float)):
        return str(v)
    if isinstance(v, list):
        return ", ".join(_one(x) for x in v)
    if isinstance(v, dict):
        return " | ".join(f"{k}: {_one(x)}" for k, x in v.items() if k not in ("id", "style", "at", "shape", "level"))
    return ""


def _lines(key: str, v, s: dict, def_rank: int, show_all: bool) -> list[str]:
    pad = " " * WIDTH
    if key == "steps" and s.get("layout") == "steps":
        out = []
        for k, r in enumerate(v or []):
            if not isinstance(r, dict):
                continue
            hidden = level_rank(r) > def_rank
            if hidden and not show_all:
                out.append(f"{pad}{k + 1}. (hidden at default depth: {r.get('level')})")
                continue
            bits = [f"predict: {_one(r['predict'])}"] if r.get("predict") else []
            bits += [_one(r.get(f)) for f in ("text", "math") if r.get(f)]
            if r.get("why"):
                bits.append(f"why: {_one(r['why'])}")
            tag = f" ({r.get('level')})" if hidden else ""
            out.append(f"{pad}{k + 1}.{tag} " + " | ".join(bits))
        return out
    if key == "steps":
        return []  # reveal tokens of a visual, not text
    if key == "points" and s.get("layout") == "plot":
        return []  # plotted points are listed with the axes
    if key == "points" and isinstance(v, list):
        return [f"{pad}- " + (_one(p.get("text")) + (f" — {_one(p['detail'])}" if p.get("detail") else "") if isinstance(p, dict) else _one(p)) for p in v]
    if key == "columns" and isinstance(v, list) and v and isinstance(v[0], dict):
        out = []
        for col in v:
            out.append(f"{pad}[{_one(col.get('heading'))}] {_one(col.get('text'))}")
            out += _lines("points", col.get("points") or [], s, def_rank, show_all)
        return out
    if key == "columns":
        return [f"{pad}columns: {_one(v)}"]
    if key == "rows" and isinstance(v, list):
        return [f"{pad}| " + " | ".join(_one(c) for c in row) + " |" for row in v if isinstance(row, list)]
    if key in ("captions", "explain") and isinstance(v, list):
        return [f"{pad}{key} {k + 1}: {_one(c)}" for k, c in enumerate(v)]
    if key == "code":
        return [f"{pad}{n + 1:>3}  {line}" for n, line in enumerate(str(v).splitlines())]
    if key == "grids" and isinstance(v, list):
        return [f"{pad}grid {_one(g.get('label') or g.get('id'))}: rows {_one(g.get('rowLabels') or [])}; cols {_one(g.get('colLabels') or [])}; cells {g.get('cells')}" for g in v if isinstance(g, dict)]
    return [f"{pad}{key}: {_one(v)}"]


def _visual_extra(s: dict) -> list[str]:
    pad = " " * WIDTH
    out = []
    lay = s.get("layout")
    if lay == "diagram":
        labels = [re.sub(r"<[^>]+>", "", t) for t in re.findall(r"<text\b[^>]*>(.*?)</text>", str(s.get("svg") or ""), re.S)]
        if labels:
            out.append(f"{pad}drawing labels: {', '.join(labels)}")
    if lay == "plot":
        out.append(f"{pad}axes: x {s.get('x')} {_one(s.get('xlabel') or '')}; y {s.get('y')} {_one(s.get('ylabel') or '')}")
        for c in s.get("curves") or []:
            out.append(f"{pad}curve {_one(c.get('label') or c.get('id'))}: {c.get('fn') or 'data'}")
        for a in s.get("areas") or []:
            if isinstance(a, dict):
                under = a.get("fn") or a.get("curve") or "first curve"
                out.append(f"{pad}area {_one(a.get('label') or a.get('id') or '')}: under {under}"
                           + (f" down to {a['base']}" if a.get("base") else "") + f", x {a.get('from')}..{a.get('to')}")
        for p in s.get("points") or []:
            out.append(f"{pad}point {_one(p.get('label') or '')} at {p.get('at')}")
    if lay == "grid" and not s.get("grids"):
        out.append(f"{pad}grid: rows {_one(s.get('rowLabels') or [])}; cols {_one(s.get('colLabels') or [])}; cells {s.get('cells')}")
    if lay == "bars":
        out.append(f"{pad}bars: " + ", ".join(f"{_one(lab)} {val}{s.get('unit') or ''}" for lab, val in zip(s.get("labels") or [], s.get("values") or [])))
    if lay == "figure" and s.get("alt"):
        out.append(f"{pad}image: {_one(s['alt'])}")
    return out


def outline(data: dict, show_all: bool = False) -> str:
    slides = [s if isinstance(s, dict) else {} for s in data.get("slides") or []]
    def_depth = default_depth_name(data)
    def_rank = DEPTH_RANK.get(def_depth, 1)
    ids = {s.get("id"): i for i, s in enumerate(slides) if s.get("id")}
    resolver = {s.get("resolves"): i for i, s in enumerate(slides) if s.get("resolves")}
    out = [f"# {data.get('title', '')}  (mode {resolve_lesson_mode(data)}, grounding {data.get('grounding', '-')}, "
           f"default depth {def_depth}, {len(slides)} slides, lang {data.get('lang') or 'en'})"]
    for src in data.get("sources") or []:
        if isinstance(src, dict):
            out.append(f"source {src.get('id')}: {_one(src.get('title') or '')} {('(' + str(src['file']) + ')') if src.get('file') else ''}".rstrip())
    for c in data.get("coverage") or []:
        if isinstance(c, dict):
            sk = "; ".join(f"{_one(x.get('pages'))} ({_one(x.get('why'))})" for x in c.get("skipped") or [] if isinstance(x, dict))
            out.append(f"coverage {c.get('source')}: pages {c.get('pages')}" + (f", skipped {sk}" if sk else ""))
    since, k_ret = 0, 0
    tested = tested_by(slides)
    seen_terms: set[str] = set()
    for i, s in enumerate(slides):
        lay = s.get("layout")
        hidden = level_rank(s) > def_rank
        head = [f"[{i + 1}] {lay}"]
        if s.get("title"):
            head.append(_one(s["title"]))
        if s.get("id"):
            head.append(f"id {s['id']}")
        if s.get("src"):
            head.append(f"src {s['src']}")
        if s.get("grounded") is False:
            head.append("added (grounded: false)")
        if hidden:
            head.append(f"HIDDEN at default depth ({s.get('level')})")
        if lay in ("check", "recall"):
            if s.get("pre") is True:
                r = resolver.get(s.get("id"))
                head.append("PRE (opening guess, not retrieval)" + (f", answered on [{r + 1}]" if r is not None else ", never answered"))
            elif not hidden:
                k_ret += 1
                head.append(f"retrieval {k_ret} after {since} teaching slide(s)")
                since = 0
        elif lay not in STRUCTURAL_OR_CHECK and not hidden:
            since += 1
            head.append(f"{since} since last retrieval")
        if lay not in STRUCTURAL_OR_CHECK:
            head.append("tested: " + (", ".join(tested.get(i, [])) or "none"))
        if s.get("resolves"):
            r = ids.get(s["resolves"])
            head.append(f"answers pre {s['resolves']}" + (f" from [{r + 1}]" if r is not None else ""))
        if s.get("tests"):
            head.append("tests " + ", ".join(f"{t}" + (f" [{ids[t] + 1}]" if t in ids else " [?]") for t in s["tests"]))
        new = [t for t in _defined_terms(s) if t.lower() not in seen_terms]
        seen_terms.update(t.lower() for t in new)
        if new and not hidden:
            head.append("new terms: " + ", ".join(new))
        out.append("")
        out.append(" · ".join(head))
        if hidden and not show_all:
            continue
        if lay == "check":
            opts = s.get("options") or []
            out.append(" " * WIDTH + "question: " + _one(s.get("question")))
            for k, o in enumerate(opts):
                mark = "*" if k == s.get("answer") else " "
                fb = s.get("feedback") or []
                tail = f"  — {_one(fb[k])}" if k < len(fb) and s.get("pre") is not True else ""
                out.append(" " * WIDTH + f"{mark}{chr(65 + k)}) {_one(o)}{tail}")
            keys = [k for k in ORDER if k in s and k not in ("question", "answer")]
            if s.get("pre") is True:
                keys = [k for k in keys if k == "lead"]  # the page shows no feedback on an opening guess
        else:
            keys = [k for k in ORDER if k in s] + [k for k in s if k not in ORDER and k not in SKIP and not str(k).startswith("_")]
            if lay == "recall" and s.get("pre") is True:
                keys = [k for k in keys if k != "answer"]
        for key in keys:
            if key in SKIP:
                continue
            out += _lines(key, s[key], s, def_rank, show_all)
        out += _visual_extra(s)
        if s.get("ownCase"):
            out.append(" " * WIDTH + f"own case (author's note, not shown): {_one(s['ownCase'])}")
        for line in s.get("calc") or []:
            out.append(" " * WIDTH + f"calc (author's check, not shown): {_one(line)}")
    return "\n".join(out) + "\n"
