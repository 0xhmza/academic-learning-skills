"""Validate ALS data files.

A small JSON Schema subset validator (type, const, enum, required, properties, items, minItems,
minLength, minimum, maximum, allOf, anyOf, if/then/else, $ref to #/$defs) plus fail-closed semantic
and pedagogical checks (unique ids, answer indexes in range, cloze markers, SVG ids, standalone
study explanations, banned meta-reporting, unused LaTeX macros, scope cap).
"""
from __future__ import annotations

import re
from pathlib import Path

from . import viz_ids
from .paths import SCHEMAS, read_json

KIND_SCHEMA = {
    "deck": "deck.schema.json",
    "lesson": "lesson.schema.json",
    "quiz": "quiz.schema.json",
    "exam": "exam.schema.json",
    "sheet": "sheet.schema.json",
    "events": "events.schema.json",
}

_TYPES = {
    "string": lambda v: isinstance(v, str),
    "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
    "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
    "boolean": lambda v: isinstance(v, bool),
    "array": lambda v: isinstance(v, list),
    "object": lambda v: isinstance(v, dict),
    "null": lambda v: v is None,
}


def _resolve(ref: str, root: dict) -> dict:
    if not ref.startswith("#/"):
        raise ValueError(f"unsupported $ref {ref}")
    node = root
    for part in ref[2:].split("/"):
        node = node[part]
    return node


def check(value, schema: dict, root: dict, path: str = "$") -> list[str]:
    errs: list[str] = []
    if "$ref" in schema:
        return check(value, _resolve(schema["$ref"], root), root, path)
    t = schema.get("type")
    if t is not None:
        types = t if isinstance(t, list) else [t]
        if not any(_TYPES[x](value) for x in types):
            return [f"{path}: expected {' or '.join(types)}, got {type(value).__name__}"]
    if "const" in schema and value != schema["const"]:
        errs.append(f"{path}: must be {schema['const']!r}")
    if "enum" in schema and value not in schema["enum"]:
        errs.append(f"{path}: must be one of {schema['enum']}, got {value!r}")
    if isinstance(value, str) and len(value) < schema.get("minLength", 0):
        errs.append(f"{path}: must not be empty")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            errs.append(f"{path}: must be >= {schema['minimum']}")
        if "maximum" in schema and value > schema["maximum"]:
            errs.append(f"{path}: must be <= {schema['maximum']}")
    if isinstance(value, dict):
        for req in schema.get("required", []):
            if req not in value:
                errs.append(f"{path}: missing required field '{req}'")
        for key, sub in schema.get("properties", {}).items():
            if key in value:
                errs.extend(check(value[key], sub, root, f"{path}.{key}"))
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            errs.append(f"{path}: needs at least {schema['minItems']} item(s)")
        if "items" in schema:
            for i, item in enumerate(value):
                errs.extend(check(item, schema["items"], root, f"{path}[{i}]"))
    for sub in schema.get("allOf", []):
        errs.extend(check(value, sub, root, path))
    if "anyOf" in schema:
        if all(check(value, sub, root, path) for sub in schema["anyOf"]):
            errs.append(f"{path}: does not match any allowed form")
    if "if" in schema:
        if not check(value, schema["if"], root, path):
            if "then" in schema:
                errs.extend(check(value, schema["then"], root, path))
        elif "else" in schema:
            errs.extend(check(value, schema["else"], root, path))
    return errs


def _dupes(ids) -> list[str]:
    seen, dup = set(), []
    for i in ids:
        if i in seen and i not in dup:
            dup.append(i)
        seen.add(i)
    return dup


CLOZE_MARK = re.compile(r"\{\{c\d+::")
BLANK_MARK = re.compile(r"\{\{(\d+)\}\}")
SVG_ID = re.compile(r"""\bid\s*=\s*["']([^"']+)["']""")


NO_SRC_NEEDED = {"title", "summary", "section"}
STRUCTURAL_OR_CHECK = {"title", "section", "objectives", "summary", "check", "recall"}
VISUAL_LAYOUTS = set(viz_ids.KINDS) | {"diagram", "figure"}
LONG_POINT = 220
MAX_SLIDES = 18
# Minimum explanation word counts enforced as hard build errors per lesson mode
LEARN_MIN_WORDS = 45
LEARN_EXPLAIN_MIN = 15
REVISE_MIN_WORDS = 20
DEPTH_RANK = {"core": 0, "brief": 0, "medium": 1, "standard": 1, "deep": 2}
STEP_NUM_REF = re.compile(r"\b(?:lines?|steps?)\s+(\d+(?:\s*(?:,|and|&|–|-|to)\s*\d+)*)", re.I)
BOLD_TERM = re.compile(r"\*\*([^*\n]{4,48})\*\*")
CAMEL_OR_HYPHEN_TERM = re.compile(r"\b(?:[A-Z][a-z]+[A-Z][A-Za-z0-9]+|[A-Z][a-z]+(?:-[A-Z][a-z]+)+)\b")
GENERIC_BOLD = {"note", "notes", "example", "given", "result", "answer", "step", "common mistake", "why it fails", "correct", "key point", "summary", "warning"}

MATH_SEG = re.compile(r"\$\$.*?\$\$|\$[^$\n]+\$|\\\(.*?\\\)|\\\[.*?\\\]|\\begin\{.*?\\end\{[^}]*\}|`[^`\n]+`", re.S)
TEX_CMD = re.compile(r"\\[a-zA-Z]{2,}")
RAW_KEYS = {"math", "formula", "sym", "svg", "code", "image", "fn", "src", "id", "layout", "file", "lang", "macros", "url", "from", "to"}
META_SKIP_KEYS = RAW_KEYS | {"alt", "notes", "level", "grounded", "style", "shape", "kind", "reveal"}

# Meta-reporting phrases that describe the PDF/deck instead of teaching the subject
META_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"\bthe\s+(?:source\s+|lecture\s+|motivation\s+|original\s+|course\s+)?slides?\b", re.I),
    re.compile(r"\bthe\s+(?:lecture|script|handout|pdf|deck|course\s+notes?)(?:'s|\s+(?:mentions?|names?|states?|shows?|lists?|notes?|gives?|introduces?|defines?|covers?|omits?|ends?|does\s+not|doesn't|do\s+not|don't))\b", re.I),
    re.compile(r"\b(?:quoted|shown|listed|mentioned|stated|given|referenced)\s+(?:on|in)\s+the\s+(?:slide|slides|lecture|script|pdf|handout|source)\b", re.I),
    re.compile(r"\bsource\s+(?:example|slide|slides|text|page|figure|material)\b", re.I),
    re.compile(r"\b(?:slides?|lecture|script|handout|pdf)\s+(?:do|does)\s+not\s+(?:specify|define|explain|give|show|provide|include|state)\b", re.I),
    re.compile(r"\bfrom\s+the\s+(?:slide|slides|lecture\s+slides|pdf|handout)\b", re.I),
    re.compile(r"\bon\s+page\s+\d+\b", re.I),
    re.compile(r"\bnext\s+lecture\b", re.I),
    re.compile(r"\bthey\s+do\s+not\s+specify\b", re.I),
]


def _words(x) -> int:
    if isinstance(x, str):
        return len(re.sub(r"[$*`{}\\]", " ", x).split())
    if isinstance(x, list):
        return sum(_words(y) for y in x)
    return 0


def explanation_words(s: dict) -> int:
    """Words on a slide that explain rather than state: lead, explain, bridge, point details, step reasons, captions…"""
    n = sum(
        _words(s.get(k))
        for k in (
            "lead", "explain", "bridge", "intuition", "takeaway", "about",
            "captions", "caption", "comment", "note", "body", "example", "given", "result",
        )
    )
    if s.get("layout") == "pitfall":
        n += sum(_words(s.get(k)) for k in ("wrong", "why", "right"))
    for key, fields in (("points", ("detail",)), ("steps", ("why", "text")), ("parts", ("means",)), ("events", ("detail",)), ("marks", ("text",))):
        for item in s.get(key) or []:
            if isinstance(item, dict):
                n += sum(_words(item.get(f)) for f in fields)
    for col in s.get("columns") or []:
        if isinstance(col, dict):
            n += _words(col.get("text")) + sum(_words(p.get("detail")) for p in col.get("points") or [] if isinstance(p, dict))
    return n


def resolve_lesson_mode(data: dict) -> str:
    """Resolve effective lesson mode ('learn', 'revise', or 'present') from envelope fields."""
    m = data.get("mode")
    if m in ("learn", "revise", "present"):
        return m
    if data.get("explain") == "off" or data.get("view") == "present":
        return "present"
    if data.get("explain") == "short":
        return "revise"
    return "learn"


def default_depth_name(data: dict) -> str:
    d = str(data.get("depth") or "medium").lower()
    return "medium" if d == "standard" else (d if d in DEPTH_RANK else "medium")


def level_rank(item: dict | None) -> int:
    if not isinstance(item, dict):
        return 0
    return DEPTH_RANK.get(str(item.get("level") or "").lower(), 0)


def _extract_hidden_terms(slide: dict) -> list[str]:
    """Extract distinctive terms defined on a slide hidden at default depth (bold terms, definition term, CamelCase, Capitalized-Hyphen)."""
    buf: list[str] = []
    _collect_strings({k: v for k, v in slide.items() if k not in META_SKIP_KEYS}, buf)
    blob = "\n".join(buf)
    terms: list[str] = []
    seen: set[str] = set()

    def add(raw: str) -> None:
        t = re.sub(r"[`*_]", "", str(raw or "")).strip(" .,:;()[]{}\"'")
        low = t.lower()
        if len(t) < 4 or low in GENERIC_BOLD or low in seen or "$" in t or "\\" in t:
            return
        if not any(ch.isalpha() for ch in t):
            return
        seen.add(low)
        terms.append(t)

    if slide.get("layout") == "definition" and slide.get("term"):
        add(slide["term"])
    for m in BOLD_TERM.finditer(blob):
        add(m.group(1))
    for m in CAMEL_OR_HYPHEN_TERM.finditer(blob):
        add(m.group(0))
    return terms


def _has_term(blob: str, term: str) -> bool:
    return bool(re.search(r"(?<![A-Za-z0-9])" + re.escape(term) + r"(?![A-Za-z0-9])", blob, re.I))


def _collect_strings(obj, out: list[str]) -> None:
    if isinstance(obj, str):
        out.append(obj)
    elif isinstance(obj, list):
        for y in obj:
            _collect_strings(y, out)
    elif isinstance(obj, dict):
        for v in obj.values():
            _collect_strings(v, out)


def find_meta_phrases(slide: dict) -> list[tuple[str, str]]:
    """Return [(field_path, matched_phrase)] for banned PDF/slide meta-reporting inside a slide."""
    hits: list[tuple[str, str]] = []

    def walk(x, path: str, key: str | None = None) -> None:
        if key in META_SKIP_KEYS:
            return
        if isinstance(x, str):
            for pat in META_PATTERNS:
                m = pat.search(x)
                if m:
                    hits.append((path, m.group(0)))
                    break
        elif isinstance(x, list):
            for i, y in enumerate(x):
                walk(y, f"{path}[{i}]", key)
        elif isinstance(x, dict):
            for k, v in x.items():
                if not k.startswith("_"):
                    walk(v, f"{path}.{k}" if path else k, k)

    walk(slide, "")
    return hits


def math_lint(data, target: list[str]) -> None:
    """LaTeX that is not inside $…$ cannot be typeset; an unpaired $ swallows the text after it."""
    hits: list[str] = []

    def walk(x, path: str, key: str | None = None) -> None:
        if key in RAW_KEYS:
            return
        if isinstance(x, str):
            rest = MATH_SEG.sub(" ", x)
            m = TEX_CMD.search(rest)
            if m:
                hits.append(f"{path}: LaTeX outside $…$ ({m.group(0)}…); wrap the expression in $…$")
            elif len(re.findall(r"(?<![\\\d])\$(?!\d)", rest)) % 2 == 1:
                hits.append(f"{path}: unpaired $; maths needs an opening and a closing $")
        elif isinstance(x, list):
            for i, y in enumerate(x):
                walk(y, f"{path}[{i}]", key)
        elif isinstance(x, dict):
            for k, v in x.items():
                if not k.startswith("_"):
                    walk(v, f"{path}.{k}", k)

    walk(data, "$")
    target.extend(hits[:10])
    if len(hits) > 10:
        target.append(f"… and {len(hits) - 10} more maths problems")


# Simple width estimates mirroring constants in shared/templates/viz.js
# (Python cannot run the JS layout directly).
VIZ_MAX_W = 800
VIZ_MAX_FLOW_ROWS = 3
VIZ_MAX_H = 540  # the page limits a figure to 56% of the screen height


def _plain_len(s) -> int:
    t = "" if s is None else str(s)
    if "$" not in t and "\\" not in t:
        return len(t)
    t = re.sub(r"\\[a-zA-Z]+", "x", t)
    return len(re.sub(r"[${}^_\\]", "", t))


def _text_w(s, px: float = 7.6) -> float:
    return _plain_len(s) * px


def _node_w(n: dict) -> float:
    lw = _text_w(n.get("label"), 7.6)
    sw = _text_w(n.get("sub"), 6.4)
    if n.get("shape") == "circle":
        return max(24.0, max(lw, sw) / 2.0 + 12.0) * 2.0
    return max(92.0, max(lw, sw) + 34.0)


def _flow_has_labels(raw_edges) -> bool:
    for e in raw_edges or []:
        if isinstance(e, str) and ":" in e and e.partition(":")[2].strip():
            return True
        if isinstance(e, list) and len(e) >= 3 and str(e[2] or "").strip():
            return True
        if isinstance(e, dict) and str(e.get("label") or "").strip():
            return True
    return False


def _tree_metrics(root, shape: str | None) -> tuple[int, float]:
    leaves = 0
    max_w = 0.0

    def walk(t) -> None:
        nonlocal leaves, max_w
        if isinstance(t, str):
            node, kids = {"label": t, "shape": shape}, []
        elif isinstance(t, list) and t:
            node, kids = {"label": str(t[0]), "shape": shape}, t[1:]
        elif isinstance(t, dict):
            node, kids = {"label": t.get("label"), "sub": t.get("sub"), "shape": shape}, t.get("children") or []
        else:
            return
        max_w = max(max_w, _node_w(node))
        if not kids:
            leaves += 1
        else:
            for k in kids:
                walk(k)

    walk(root)
    return leaves, max_w


def _warn_wide_figure(p: str, s: dict, warns: list[str]) -> None:
    layout = s.get("layout")
    if layout == "flow":
        nodes = [viz_ids.parse_node(n) for n in s.get("nodes") or []]
        if not nodes:
            return
        by_id = {str(n.get("id") or ""): n for n in nodes}
        edges = [(a, b) for a, b in viz_ids.parse_edges(s.get("edges")) if a in by_id and b in by_id]
        outs: dict[str, list[tuple[int, str]]] = {nid: [] for nid in by_id}
        for idx, (a, b) in enumerate(edges):
            outs[a].append((idx, b))
        state: dict[str, int] = {}
        back: set[int] = set()

        def visit(nid: str) -> None:
            state[nid] = 1
            for idx, nxt in outs[nid]:
                if state.get(nxt) == 1:
                    back.add(idx)
                elif not state.get(nxt):
                    visit(nxt)
            state[nid] = 2

        for n in nodes:
            nid = str(n.get("id") or "")
            if nid and not state.get(nid):
                visit(nid)
        layer: dict[str, int] = {str(n.get("id") or ""): 0 for n in nodes}
        for _ in range(len(nodes)):
            moved = False
            for idx, (a, b) in enumerate(edges):
                if idx not in back and a != b and layer[b] < layer[a] + 1:
                    layer[b] = layer[a] + 1
                    moved = True
            if not moved:
                break
        col_map: dict[int, list[dict]] = {}
        has_manual = False
        for n in nodes:
            at = n.get("at")
            if isinstance(at, list) and at and isinstance(at[0], (int, float)):
                has_manual = True
                c = int(at[0])
            else:
                c = layer[str(n.get("id") or "")]
            col_map.setdefault(c, []).append(n)
        max_c = max(col_map) if col_map else -1
        cols = [col_map.get(c, []) for c in range(max_c + 1)]
        if s.get("dir") == "down":
            max_w = max((_node_w(n) for n in nodes), default=92.0)
            max_n = max((len(col) for col in cols), default=0)
            est_w = max_n * (max_w + 28.0) - 28.0 + 36.0
            if est_w > VIZ_MAX_W:
                warns.append(
                    f"{p}: flow is ~{int(round(est_w))}px wide (max ~{VIZ_MAX_W}px); "
                    "split the figure over two slides or shorten labels"
                )
            est_h = len(cols) * 90.0 - 46.0 + 36.0
            if est_h > VIZ_MAX_H:
                warns.append(
                    f"{p}: flow has {len(cols)} stages top to bottom (~{int(round(est_h))}px tall, max ~{VIZ_MAX_H}px); "
                    "split the figure over two slides"
                )
            return
        gap = 78.0 if _flow_has_labels(s.get("edges")) else 56.0
        pad = 18.0
        col_w = [max([92.0] + [_node_w(n) for n in col]) for col in cols]
        if not col_w:
            return
        if has_manual:
            est_w = pad * 2 + sum(col_w) + max(0, len(col_w) - 1) * gap
            if est_w > VIZ_MAX_W:
                warns.append(
                    f"{p}: flow with manual 'at' positions is ~{int(round(est_w))}px wide (max ~{VIZ_MAX_W}px); "
                    "split the figure over two slides, shorten labels, or use dir='down'"
                )
            return
        rows = 1
        cur = pad * 2 + col_w[0]
        for w in col_w[1:]:
            if cur + gap + w <= VIZ_MAX_W:
                cur += gap + w
            else:
                rows += 1
                cur = pad * 2 + w
        if rows > VIZ_MAX_FLOW_ROWS:
            warns.append(
                f"{p}: flow would wrap onto {rows} rows (max {VIZ_MAX_FLOW_ROWS}); "
                "split the figure over two slides or shorten labels"
            )
    elif layout == "tree":
        leaves, max_w = _tree_metrics(s.get("root"), s.get("shape"))
        est_w = max(1, leaves) * (max_w + 18.0) + 32.0
        if est_w > VIZ_MAX_W:
            warns.append(
                f"{p}: tree has {leaves} leaves (~{int(round(est_w))}px wide, max ~{VIZ_MAX_W}px); "
                "split the figure over two slides or shorten labels"
            )
    elif layout == "grid":
        grids = s.get("grids") or [{
            "cells": s.get("cells") or [],
            "label": s.get("label"),
            "op": s.get("op"),
            "rowLabels": s.get("rowLabels"),
            "colLabels": s.get("colLabels"),
        }]
        g0_rows = grids[0].get("cells") or []
        g0_cols = max([len(grids[0].get("colLabels") or [])] + [len(r) for r in g0_rows], default=0)
        size = float(s.get("cell") or (56 if len(grids) == 1 and len(g0_rows) <= 3 and g0_cols <= 3 else 40))
        total_cols = 0
        est_w = 32.0
        for idx, g in enumerate(grids):
            rows = g.get("cells") or []
            r_labs = g.get("rowLabels") or []
            c_labs = g.get("colLabels") or []
            cols = max([len(c_labs)] + [len(r) for r in rows], default=0)
            total_cols += cols
            wide = size
            for r in rows:
                for v in r:
                    wide = max(wide, _text_w("" if v is None else v, 7.6) + 14.0)
            for lbl in c_labs:
                wide = max(wide, _text_w("" if lbl is None else lbl, 6.8) + 12.0)
            rlw = (max((_text_w("" if lbl is None else lbl, 6.8) for lbl in r_labs), default=0.0) + 12.0) if r_labs else 0.0
            op = g.get("op")
            if op:
                op_s = str(op)
                est_w += max(34.0, _text_w(op_s, 7.6) + 18.0) if "$" in op_s else 34.0
            lbl_w = _text_w(g.get("label"), 7.6) if g.get("label") else 0.0
            est_w += max(rlw + cols * wide, lbl_w)
            if idx > 0:
                est_w += 18.0
        if est_w > VIZ_MAX_W:
            warns.append(
                f"{p}: grid has {total_cols} total columns (~{int(round(est_w))}px wide, max ~{VIZ_MAX_W}px); "
                "split the figure over two slides or shorten labels"
            )


def _step_tokens(p: str, s: dict, known: set[str], errs: list[str], warns: list[str], strict_captions: bool) -> None:
    """Check a diagram-like slide's steps: 'id' reveals, '-id' hides, '!id' emphasises for one step."""
    for g in s.get("steps") or []:
        for tok in g:
            name = tok[1:] if tok[:1] in "-!" else tok
            if s.get("layout") == "grid":
                cells = viz_ids.grid_expand(s, name)
                if not cells or any(c not in known for c in cells):
                    errs.append(f"{p}: step references {tok!r}, which matches no grid or cell")
            elif name not in known:
                where = "the SVG" if s.get("layout") == "diagram" else f"this {s.get('layout')} (ids: {', '.join(sorted(known)) or 'none'})"
                errs.append(f"{p}: step references id {name!r} which is not in {where}")
    caps = s.get("captions")
    step_count = len(s["steps"]) if s.get("steps") else (viz_ids.auto_step_count(s) if s.get("layout") in viz_ids.KINDS else 1)
    if caps is not None and step_count and len(caps) != step_count:
        msg = f"{p}: {len(caps)} captions for {step_count} steps; provide one substantive caption per step"
        (errs if strict_captions else warns).append(msg)
    elif strict_captions and caps is not None and any(not str(c or "").strip() for c in caps):
        errs.append(f"{p}: visual 'captions' contains an empty entry; every step needs a caption")
    elif strict_captions and step_count > 1 and not caps and not str(s.get("caption") or "").strip():
        errs.append(f"{p}: visual slide with {step_count} steps needs per-step 'captions' directly beneath the graphic")


def _lesson(data: dict, errs: list[str], warns: list[str]) -> None:
    # Reject contradictory legacy configuration (depth=deep + explain=short)
    if data.get("mode") is None and data.get("depth") == "deep" and data.get("explain") == "short":
        errs.append("$.explain: contradictory settings (depth='deep' with explain='short'); use mode='learn' for full teaching or mode='revise' for compact review")

    mode = resolve_lesson_mode(data)
    slides = data.get("slides", [])
    def_depth = default_depth_name(data)
    def_rank = DEPTH_RANK.get(def_depth, 1)

    # Scope cap: one core concept per lesson file
    if len(slides) > MAX_SLIDES:
        errs.append(f"$.slides: lesson has {len(slides)} slides (max {MAX_SLIDES}); split multi-concept chapters into separate 10-15 slide lessons")

    # Unused LaTeX macros
    macros = data.get("macros") or {}
    if isinstance(macros, dict) and macros:
        buf: list[str] = []
        _collect_strings(slides, buf)
        blob = "\n".join(buf)
        for name in macros:
            if not re.search(re.escape(str(name)) + r"(?![A-Za-z])", blob):
                errs.append(f"$.macros: macro {name!r} is defined but never used in any slide; remove unused macros")

    grounding = data.get("grounding")
    strict = grounding == "strict"
    bridged = grounding == "bridged"
    sources = data.get("sources") or []
    source_ids = [str(x.get("id")) for x in sources if isinstance(x, dict) and x.get("id")]
    if (strict or bridged) and not sources:
        errs.append("$.sources: a grounded lesson lists the material it is built from, e.g. [{\"id\": \"L3\", \"title\": \"Lecture 3\", \"file\": \"sources/L03.pdf\"}]")

    for i, s in enumerate(slides):
        p = f"$.slides[{i}]"
        layout = s.get("layout")
        src = str(s.get("src") or "").strip()

        # Grounding & provenance checks
        if strict:
            if s.get("grounded") is False:
                errs.append(f"{p}: 'grounded: false' is not allowed when strict_only is on (grounding='strict'); omit the added content or disable strict_only")
            if str(s.get("bridge") or "").strip():
                errs.append(f"{p}: 'bridge' is not allowed when strict_only is on (grounding='strict'); omit the undefined term and flag it in handover, or disable strict_only")
            if layout not in NO_SRC_NEEDED and not src:
                errs.append(f"{p}: strict grounding needs 'src' (where in the material this slide comes from)")
            if layout == "steps" and any(isinstance(r, dict) and r.get("grounded") is False for r in s.get("steps", [])):
                errs.append(f"{p}: a step is marked 'grounded: false' in a strict lesson")
        elif bridged:
            if layout not in NO_SRC_NEEDED and s.get("grounded") is not False and not src:
                errs.append(f"{p}: grounded slide needs 'src' (or mark 'grounded: false' if the entire slide is added background)")

        if src and source_ids and not any(part.strip().split(" ")[0] in source_ids for part in src.split(";")):
            warns.append(f"{p}: src {src!r} does not start with a listed source id ({', '.join(source_ids)})")

        # Structural / layout checks
        if layout == "check":
            opts = s.get("options", [])
            n = len(opts)
            ans = s.get("answer")
            if isinstance(ans, int) and ans >= n:
                errs.append(f"{p}: answer index {ans} out of range for {n} options")
            elif mode != "present" and isinstance(ans, int) and 0 <= ans < n and n >= 3:
                ans_w = _words(opts[ans])
                dist_ws = [_words(o) for k, o in enumerate(opts) if k != ans]
                max_dist = max(dist_ws)
                if ans_w >= 14 and ans_w >= max_dist * 1.6 and ans_w - max_dist >= 8:
                    warns.append(
                        f"{p}: correct option is much longer ({ans_w} words) than every distractor (max {max_dist} words); "
                        "balance option lengths so learners cannot guess by length"
                    )
            if mode != "present" and not str(s.get("explain") or "").strip():
                errs.append(f"{p}: check slide needs 'explain' feedback explaining why the right answer holds and why distractors fail")

        known: set[str] | None = None
        if layout == "diagram":
            svg = s.get("svg", "")
            if not svg.lstrip().startswith("<svg"):
                errs.append(f"{p}: 'svg' must start with <svg")
            if re.search(r"<script|\bon\w+\s*=", svg, re.I):
                warns.append(f"{p}: scripts and event handlers are stripped from diagrams")
            known = set(SVG_ID.findall(svg))
        elif layout in viz_ids.KINDS:
            known, problems = viz_ids.ids(s)
            errs.extend(f"{p}: {msg}" for msg in problems)
            if layout == "flow":
                nodes = [viz_ids.parse_node(n) for n in s.get("nodes") or []]
                edges = viz_ids.parse_edges(s.get("edges"))
                if len(nodes) >= 2 and edges:
                    connected = {a for a, b in edges} | {b for a, b in edges}
                    for n in nodes:
                        nid = str(n.get("id") or "")
                        if nid and nid not in connected:
                            warns.append(f"{p}: flow node {nid!r} has no connecting edges; connect it into the pipeline or remove it")
            _warn_wide_figure(p, s, warns)
        if known is not None:
            _step_tokens(p, s, known, errs, warns, strict_captions=(mode == "learn"))

        if layout == "code":
            lines = len(str(s.get("code", "")).splitlines())
            for g in s.get("highlight", []):
                for ln in g:
                    if ln < 1 or ln > lines:
                        errs.append(f"{p}: highlight line {ln} outside 1..{lines}")
            if isinstance(s.get("explain"), str):
                errs.append(f"{p}: on a code slide 'explain' is the list of per-step comments; put the overall explanation in 'about'")

        if layout == "table":
            width = len(s.get("columns") or (s.get("rows") or [[]])[0])
            for k, row in enumerate(s.get("rows", [])):
                if len(row) != width:
                    errs.append(f"{p}: row {k + 1} has {len(row)} cells, expected {width}")

        if layout == "figure":
            marks = s.get("marks", [])
            for k, m in enumerate(marks):
                if m.get("x", 0) + m.get("w", 0) > 100.5 or m.get("y", 0) + m.get("h", 0) > 100.5:
                    errs.append(f"{p}: mark {k + 1} leaves the image (x + w and y + h are percentages and must stay within 100)")
                if mode == "learn" and not str(m.get("text") or "").strip():
                    errs.append(f"{p}: mark {k + 1} needs a 'text' callout explaining the spotlighted region")
            if mode == "learn" and not marks and not str(s.get("caption") or "").strip():
                errs.append(f"{p}: figure slide needs 'caption' or 'marks' with explanatory text")

        if layout in ("points", "summary", "objectives"):
            pts = s.get("points", [])
            if layout == "points" and len(pts) > 6:
                warns.append(f"{p}: {len(pts)} points on one slide; consider splitting (max ~6)")
            if any(len(str(x.get("text", "")) if isinstance(x, dict) else str(x)) > LONG_POINT for x in pts):
                warns.append(f"{p}: a point is longer than {LONG_POINT} characters; keep the claim short and put its explanation in the point's 'detail' or the slide's 'explain'")
            if layout == "points" and mode == "learn":
                missing_detail = [
                    str(k + 1)
                    for k, item in enumerate(pts)
                    if not (isinstance(item, dict) and str(item.get("detail") or "").strip())
                ]
                if missing_detail:
                    errs.append(f"{p}: points item(s) {', '.join(missing_detail)} lack 'detail'; in learn mode every bullet must be {{\"text\": \"...\", \"detail\": \"...\"}}")

        if layout == "steps":
            rows = s.get("steps") or []
            if mode == "learn":
                missing_why = [
                    str(k + 1)
                    for k, row in enumerate(rows)
                    if isinstance(row, dict) and str(row.get("math") or "").strip() and not str(row.get("why") or "").strip()
                ]
                if missing_why:
                    errs.append(f"{p}: derivation step(s) {', '.join(missing_why)} have 'math' without 'why'; justify each mathematical step")
            # Fail closed if a hidden step row shifts or breaks explicit "line N" / "step N" references at default depth
            if level_rank(s) <= def_rank:
                hidden_rows = [(k + 1, row.get("level")) for k, row in enumerate(rows) if isinstance(row, dict) and level_rank(row) > def_rank]
                if hidden_rows:
                    first_hidden, hidden_lvl = hidden_rows[0]
                    prose_parts = [str(s.get(k) or "") for k in ("lead", "explain", "bridge", "intuition", "takeaway", "result")]
                    for row in rows:
                        if isinstance(row, dict) and level_rank(row) <= def_rank:
                            prose_parts.extend([str(row.get("text") or ""), str(row.get("why") or "")])
                    prose_blob = "\n".join(prose_parts)
                    bad_refs: list[int] = []
                    for m in STEP_NUM_REF.finditer(prose_blob):
                        for raw_num in re.findall(r"\d+", m.group(1)):
                            num = int(raw_num)
                            if num >= first_hidden and num not in bad_refs:
                                bad_refs.append(num)
                    if bad_refs:
                        refs_s = ", ".join(str(x) for x in bad_refs)
                        errs.append(
                            f"{p}: prose references line/step {refs_s}, which vanishes or renumbers at default depth '{def_depth}' "
                            f"because step {first_hidden} is tagged level='{hidden_lvl}'; remove 'level' from core derivation steps or avoid hardcoded line numbers"
                        )

        # Meta-reporting ban (learn & revise modes)
        if mode != "present":
            for field_path, phrase in find_meta_phrases(s):
                errs.append(
                    f"{p}.{field_path}: banned meta-reporting phrase {phrase!r}; teach directly in second person ('you') "
                    "instead of narrating what the PDF/slides say (use badged 'bridge'/'intuition' for undefined handout terms)"
                )

        # Standalone teaching gates for content slides
        if layout not in STRUCTURAL_OR_CHECK and mode != "present":
            # Warn on bare single-word topic labels (encourage Assertion-Evidence claim headlines)
            title = str(s.get("title") or "").strip()
            if layout not in ("definition", "quote") and title and "$" not in title and len(title.split()) == 1:
                warns.append(f"{p}.title: {title!r} looks like a bare topic label; prefer a full-sentence claim headline (Assertion-Evidence)")

            if mode == "learn":
                if not str(s.get("lead") or "").strip():
                    errs.append(f"{p}: teaching slide ({layout}) lacks 'lead' (1-2 sentences bridging from the previous slide)")
                body_field = "body" if layout == "text" else ("about" if layout == "code" else "explain")
                body_text = str(s.get(body_field) or "").strip()
                if not body_text:
                    errs.append(f"{p}: teaching slide ({layout}) lacks '{body_field}' (what a lecturer would say aloud here)")
                elif _words(body_text) < LEARN_EXPLAIN_MIN:
                    errs.append(f"{p}.{body_field}: explanation is too brief ({_words(body_text)} words, min {LEARN_EXPLAIN_MIN}); unpack the meaning, mechanism, and labels in full sentences")
                total_words = explanation_words(s)
                if total_words < LEARN_MIN_WORDS:
                    errs.append(f"{p}: thin teaching slide ({total_words} explanation words, min {LEARN_MIN_WORDS}); expand 'lead', '{body_field}', details, or captions so the slide teaches without a lecturer")
            elif mode == "revise":
                body_field = "body" if layout == "text" else ("about" if layout == "code" else "explain")
                if not str(s.get(body_field) or "").strip():
                    errs.append(f"{p}: slide ({layout}) lacks '{body_field}'")
                total_words = explanation_words(s)
                if total_words < REVISE_MIN_WORDS:
                    errs.append(f"{p}: thin revision slide ({total_words} explanation words, min {REVISE_MIN_WORDS})")

    # Default-depth closure check: visible objectives/summary/check/recall must not depend on terms introduced only on hidden deeper slides
    hidden_slides = [(i, s) for i, s in enumerate(slides) if level_rank(s) > def_rank]
    if hidden_slides and mode != "present":
        vis_teach_buf: list[str] = []
        for s in slides:
            if level_rank(s) <= def_rank and s.get("layout") not in STRUCTURAL_OR_CHECK:
                _collect_strings({k: v for k, v in s.items() if k not in META_SKIP_KEYS}, vis_teach_buf)
        vis_teach_blob = "\n".join(vis_teach_buf)
        hidden_only: list[tuple[str, int]] = []
        seen_terms: set[str] = set()
        for hs_idx, hs in hidden_slides:
            for term in _extract_hidden_terms(hs):
                low = term.lower()
                if low not in seen_terms and not _has_term(vis_teach_blob, term):
                    seen_terms.add(low)
                    hidden_only.append((term, hs_idx))
        if hidden_only:
            for i, s in enumerate(slides):
                lay = s.get("layout")
                if level_rank(s) > def_rank or lay not in ("objectives", "summary", "check", "recall"):
                    continue
                s_buf: list[str] = []
                _collect_strings({k: v for k, v in s.items() if k not in META_SKIP_KEYS}, s_buf)
                s_blob = "\n".join(s_buf)
                for term, hs_idx in hidden_only:
                    if _has_term(s_blob, term):
                        errs.append(
                            f"$.slides[{i}]: visible {lay} slide references {term!r}, which is only introduced on slide {hs_idx + 1} "
                            f"(hidden at default depth '{def_depth}'); promote slide {hs_idx + 1} to core or remove the hidden-slide dependency"
                        )


def semantic(data: dict) -> tuple[list[str], list[str]]:
    """Return (errors, warnings) the schema cannot express."""
    errs: list[str] = []
    warns: list[str] = []
    kind = data.get("kind")
    if kind == "deck":
        cards = data.get("cards", [])
        for d in _dupes([c.get("id") for c in cards]):
            errs.append(f"duplicate card id {d!r}")
        for i, c in enumerate(cards):
            if c.get("type") == "cloze" and not CLOZE_MARK.search(c.get("text", "")):
                errs.append(f"$.cards[{i}]: cloze text needs at least one {{{{c1::answer}}}} marker")
            if c.get("type") != "cloze" and len(str(c.get("front", ""))) > 400:
                warns.append(f"$.cards[{i}]: front is long ({len(c['front'])} chars); atomic cards are recalled better")
    elif kind == "quiz":
        qs = data.get("questions", [])
        for d in _dupes([q.get("id") for q in qs]):
            errs.append(f"duplicate question id {d!r}")
        for i, q in enumerate(qs):
            p = f"$.questions[{i}]"
            n = len(q.get("options", []) or [])
            if q.get("type") == "mcq" and isinstance(q.get("answer"), int) and q["answer"] >= n:
                errs.append(f"{p}: answer index {q['answer']} is out of range for {n} options")
            if q.get("type") == "multi" and isinstance(q.get("answer"), list):
                bad = [a for a in q["answer"] if not isinstance(a, int) or a >= n]
                if bad:
                    errs.append(f"{p}: answer indexes {bad} out of range for {n} options")
            if q.get("type") == "cloze":
                marks = sorted({int(m) for m in BLANK_MARK.findall(q.get("text", ""))})
                want = list(range(1, len(q.get("blanks", [])) + 1))
                if marks != want:
                    errs.append(f"{p}: cloze text has blanks {marks} but 'blanks' defines {want}; use {{{{1}}}}, {{{{2}}}}, ...")
            if q.get("type") == "numeric" and "tolerance" not in q:
                warns.append(f"{p}: numeric question without tolerance; only near-exact answers count as correct")
            if q.get("type") != "text" and not q.get("explain") and not q.get("solution"):
                warns.append(f"{p}: no explanation or worked solution")
    elif kind == "lesson":
        _lesson(data, errs, warns)
    elif kind == "exam":
        ids = [q.get("id") for sec in data.get("sections", []) for q in sec.get("questions", [])]
        for d in _dupes(ids):
            errs.append(f"duplicate question id {d!r}")
    elif kind == "events":
        for i, e in enumerate(data.get("events", [])):
            if not re.match(r"^\d{4}-\d{2}-\d{2}", str(e.get("start", ""))):
                errs.append(f"$.events[{i}].start: use ISO format YYYY-MM-DD or YYYY-MM-DDTHH:MM")
    return errs, warns


def validate_data(data) -> tuple[list[str], list[str]]:
    if not isinstance(data, dict):
        return ["top level must be a JSON object"], []
    kind = data.get("kind")
    if kind not in KIND_SCHEMA:
        if kind == "dashboard":
            return [], []
        return [f"$.kind: unknown kind {kind!r}; expected one of {sorted(KIND_SCHEMA)}"], []
    schema = read_json(SCHEMAS / KIND_SCHEMA[kind])
    errs = check(data, schema, schema)
    if errs:
        return errs, []
    e2, warns = semantic(data)
    if kind == "lesson":
        math_lint(data, e2)
    elif kind != "events":
        math_lint(data, warns)
    return e2, warns


def validate_file(path: Path) -> tuple[list[str], list[str]]:
    try:
        data = read_json(path)
    except ValueError as exc:
        return [f"invalid JSON: {exc}"], []
    return validate_data(data)
