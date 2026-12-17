"""Validate ALS data files.

A small JSON Schema subset validator (type, const, enum, required, properties, items, minItems,
minLength, pattern, minimum, maximum, allOf, anyOf, if/then/else, $ref to #/$defs) plus semantic checks
per kind. Lesson checks live in lessoncheck.py; every message is a Finding with a stable rule id
(findings.RULES).

Public API:
  check_data(data, ctx) / check_file(path, partial=, text_dirs=)  -> (errors, warnings) as Finding lists
  validate_data(data) / validate_file(path)                       -> (errors, warnings) as one-line strings
"""
from __future__ import annotations

import re
from pathlib import Path

from . import lessoncheck
from .findings import Finding, from_schema, split
from .lessoncheck import (  # noqa: F401  (re-exported for tools/audit_lesson.py and older callers)
    DEPTH_RANK, LONG_POINT, MAX_TEACHING, NO_SRC_NEEDED, STRUCTURAL_OR_CHECK, VISUAL_LAYOUTS, Ctx,
    _collect_strings, _extract_hidden_terms, _has_term, _words, default_depth_name, explanation_words,
    find_meta_phrases, level_rank, resolve_lesson_mode,
)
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
    if isinstance(value, str) and "pattern" in schema and not re.search(schema["pattern"], value):
        errs.append(f"{path}: {value!r} must match {schema['pattern']}")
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


def _dupes(ids) -> list:
    seen, dup = set(), []
    for i in ids:
        if i in seen and i not in dup:
            dup.append(i)
        seen.add(i)
    return dup


CLOZE_MARK = re.compile(r"\{\{c\d+::")
BLANK_MARK = re.compile(r"\{\{(\d+)\}\}")


def _other_kinds(data: dict) -> list[Finding]:
    out: list[Finding] = []
    kind = data.get("kind")

    def add(rule, why, field="", found="", fix=""):
        out.append(Finding(rule, why, field=field, found=found, fix=fix))

    if kind == "deck":
        cards = data.get("cards", [])
        for d in _dupes([c.get("id") for c in cards]):
            add("D-1", "ids key the review schedule and must be unique", "cards", str(d), "give each card its own id")
        for i, c in enumerate(cards):
            if c.get("type") == "cloze" and not CLOZE_MARK.search(c.get("text", "")):
                add("D-2", "cloze text needs at least one {{c1::answer}} marker", f"cards[{i}].text", str(c.get("text", ""))[:80],
                    "Mitosis has {{c1::four}} phases")
            if c.get("type") != "cloze" and len(str(c.get("front", ""))) > 400:
                add("D-3", f"front is long ({len(c['front'])} chars); atomic cards are recalled better", f"cards[{i}].front",
                    fix="split the card")
    elif kind == "quiz":
        qs = data.get("questions", [])
        for d in _dupes([q.get("id") for q in qs]):
            add("Q-1", "duplicate question id", "questions", str(d), "give each question its own id")
        for i, q in enumerate(qs):
            p = f"questions[{i}]"
            n = len(q.get("options", []) or [])
            if q.get("type") == "mcq" and isinstance(q.get("answer"), int) and q["answer"] >= n:
                add("Q-2", f"answer index {q['answer']} is out of range for {n} options", p + ".answer", fix=f'"answer": {max(0, n - 1)}')
            if q.get("type") == "multi" and isinstance(q.get("answer"), list):
                bad = [a for a in q["answer"] if not isinstance(a, int) or a >= n]
                if bad:
                    add("Q-2", f"answer indexes {bad} out of range for {n} options", p + ".answer")
            if q.get("type") == "cloze":
                marks = sorted({int(m) for m in BLANK_MARK.findall(q.get("text", ""))})
                want = list(range(1, len(q.get("blanks", [])) + 1))
                if marks != want:
                    add("Q-3", f"cloze text has blanks {marks} but 'blanks' defines {want}", p + ".text", fix="use {{1}}, {{2}}, ...")
            if q.get("type") == "numeric" and "tolerance" not in q:
                add("Q-4", "numeric question without tolerance; only near-exact answers count as correct", p, fix='"tolerance": 0.01')
            if q.get("type") != "text" and not q.get("explain") and not q.get("solution"):
                add("Q-5", "no explanation or worked solution", p, fix='"explain": "…"')
    elif kind == "exam":
        ids = [q.get("id") for sec in data.get("sections", []) for q in sec.get("questions", [])]
        for d in _dupes(ids):
            add("X-1", "duplicate question id", "sections", str(d))
    elif kind == "events":
        for i, e in enumerate(data.get("events", [])):
            if not re.match(r"^\d{4}-\d{2}-\d{2}", str(e.get("start", ""))):
                add("EV-1", "use ISO format YYYY-MM-DD or YYYY-MM-DDTHH:MM", f"events[{i}].start", str(e.get("start", "")))
    if kind not in ("events", "lesson"):
        _math_other(data, out)
    return out


def _math_other(data, out: list[Finding]) -> None:
    hits: list[Finding] = []

    def walk(x, path: str, key: str | None = None) -> None:
        if key in lessoncheck.RAW_KEYS:
            return
        if isinstance(x, str):
            rest = lessoncheck.MATH_SEG.sub(" ", x)
            m = lessoncheck.TEX_CMD.search(rest)
            if m:
                hits.append(Finding("TEX-1", "LaTeX outside $…$; wrap the expression in $…$", field=path, found=m.group(0)))
            elif len(re.findall(r"(?<![\\\d])\$(?!\d)", rest)) % 2 == 1:
                hits.append(Finding("TEX-2", "unpaired $; maths needs an opening and a closing $", field=path))
            else:
                hits.extend(Finding("TEX-3", "a space just inside $…$ keeps the maths from rendering; remove the space inside the dollars",
                                    field=path, found=span) for span in lessoncheck.spaced_math(x))
        elif isinstance(x, list):
            for i, y in enumerate(x):
                walk(y, f"{path}[{i}]", key)
        elif isinstance(x, dict):
            for k, v in x.items():
                if not str(k).startswith("_"):
                    walk(v, f"{path}.{k}" if path else k, k)

    walk(data, "")
    out.extend(hits[:10])


def check_data(data, ctx: Ctx | None = None) -> tuple[list[Finding], list[Finding]]:
    """(errors, warnings) as Finding objects."""
    if not isinstance(data, dict):
        return [Finding("SCHEMA", "top level must be a JSON object")], []
    kind = data.get("kind")
    if kind not in KIND_SCHEMA:
        if kind == "dashboard":
            return [], []
        return [Finding("SCHEMA", f"unknown kind {kind!r}; expected one of {sorted(KIND_SCHEMA)}", field="kind")], []
    schema = read_json(SCHEMAS / KIND_SCHEMA[kind])
    schema_errs = [from_schema(e, data) for e in check(data, schema, schema)]
    if not schema_errs:
        findings = lessoncheck.check_lesson(data, ctx) if kind == "lesson" else _other_kinds(data)
        return split(findings)
    # Report everything in one run: semantic rules still run on the slides the schema accepts.
    bad = {f.slide for f in schema_errs if f.slide is not None}
    errs, warns = split(_semantic_despite(data, kind, ctx, bad))
    return schema_errs + errs, warns


def _semantic_despite(data: dict, kind: str, ctx, bad: set) -> list[Finding]:
    """Semantic findings for data with schema errors. If the rules trip over a malformed slide, they run
    again with each such slide stood in for by a section, and the stand-ins' findings are dropped."""
    broken = (TypeError, AttributeError, KeyError, ValueError, IndexError)
    if kind != "lesson":
        try:
            return _other_kinds(data)
        except broken:
            return []
    try:
        return lessoncheck.check_lesson(data, ctx)
    except broken:
        pass
    if not bad or not isinstance(data.get("slides"), list):
        return []
    safe = dict(data)
    safe["slides"] = [{"layout": "section", "title": "(slide with schema errors)"} if k + 1 in bad else sl
                      for k, sl in enumerate(data["slides"])]
    try:
        return [f for f in lessoncheck.check_lesson(safe, ctx) if f.slide is None or f.slide not in bad]
    except broken:
        return []


def check_file(path: Path, partial: bool = False, text_dirs=()) -> tuple[list[Finding], list[Finding]]:
    try:
        data = read_json(path)
    except ValueError as exc:
        return [Finding("JSON", f"invalid JSON: {exc}")], []
    return check_data(data, Ctx(Path(path).resolve().parent, text_dirs, partial))


def validate_data(data, partial: bool = False) -> tuple[list[str], list[str]]:
    """(errors, warnings) as one-line strings. No file context: source-text checks are skipped."""
    errs, warns = check_data(data, Ctx(partial=partial))
    return [str(e) for e in errs], [str(w) for w in warns]


def validate_file(path: Path) -> tuple[list[str], list[str]]:
    errs, warns = check_file(path)
    return [str(e) for e in errs], [str(w) for w in warns]
