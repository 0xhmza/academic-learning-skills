"""Validator findings: one message per problem, with a stable rule id, where it is, what was found,
why it is a problem and a one-line valid example.

Every rule id the validator can emit is registered in RULES with its default severity and a one-line
meaning. `shared/references/cli.md` lists the same table (a test keeps the two in step).
"""
from __future__ import annotations

import re

ERROR = "error"
WARNING = "warning"
INFO = "info"  # nothing to fix, but a person should confirm it (values read off a figure); never counted as a warning

# id: (default severity, one-line meaning). Lesson rules start with L-; other kinds use their own prefix.
RULES: dict[str, tuple[str, str]] = {
    # any kind
    "JSON": (ERROR, "the file is not valid JSON"),
    "SCHEMA": (ERROR, "the data does not match the JSON Schema for its kind"),
    "TEX-1": (WARNING, "LaTeX command outside $…$ (an error in lessons)"),
    "TEX-2": (WARNING, "unpaired $ swallows the text after it (an error in lessons)"),
    "TEX-3": (WARNING, "a space just inside $…$ keeps the maths from rendering (an error in lessons)"),
    "D-1": (ERROR, "deck: two cards share an id"),
    "D-2": (ERROR, "deck: cloze card without a {{c1::…}} marker"),
    "D-3": (WARNING, "deck: card front longer than 400 characters"),
    "Q-1": (ERROR, "quiz: two questions share an id"),
    "Q-2": (ERROR, "quiz: answer index out of range"),
    "Q-3": (ERROR, "quiz: cloze blanks and markers do not match"),
    "Q-4": (WARNING, "quiz: numeric question without tolerance"),
    "Q-5": (WARNING, "quiz: question without explanation or worked solution"),
    "X-1": (ERROR, "exam: two questions share an id"),
    "EV-1": (ERROR, "events: start is not an ISO date"),
    # lesson: envelope and scope
    "L-ENV-1": (ERROR, "contradictory legacy settings (depth deep with explain short)"),
    "L-ENV-2": (WARNING, "autoplaySec is only honoured in present mode"),
    "L-SCOPE-1": (ERROR, "more than 18 teaching slides at default depth; questions, title, section, objectives and summary do not count and have no limit (whole-lesson)"),
    "L-SCOPE-2": (WARNING, "more than 14 teaching slides at default depth in learn mode; questions, title, section, objectives and summary do not count and have no limit (whole-lesson)"),
    "L-MAC-1": (ERROR, "a LaTeX macro is defined but never used (whole-lesson)"),
    # lesson: grounding contract
    "L-GND-1": (ERROR, "grounded lesson without a sources list"),
    "L-GND-2": (ERROR, "grounded: false in a strict lesson"),
    "L-GND-3": (ERROR, "bridge in a strict lesson"),
    "L-GND-4": (ERROR, "grounded slide without src"),
    "L-GND-5": (WARNING, "src does not start with a listed source id"),
    # lesson: checks against the extracted source text
    "L-SRC-0": (WARNING, "no extracted text found, so grounding cannot be verified (once per lesson)"),
    "L-SRC-1": (ERROR, "src cites a page that is not in the extracted text (a warning when the text file was guessed)"),
    "L-SRC-2": (WARNING, "quote not found on the cited pages (nearest match shown)"),
    "L-SRC-4": (WARNING, "numbers appear nowhere on the cited pages, no shown computation (steps, calc) produces them, and they are not the inputs of a marked own case (its marking sentence, given, ownCase)"),
    "L-SRC-5": (WARNING, "the only extracted text in reach was used for the lesson's one source; name it in sources[].text"),
    "L-SRC-6": (INFO, "values the slide says it reads off a figure (or a figure slide showing the cited page) are not machine-checked; they are listed under unchecked for a reviewer. A warning when a cited figure page's numbers are used without saying so"),
    "L-CALC-1": (ERROR, "a calc line is not valid arithmetic, or its left side does not give its right side"),
    # lesson: coverage ledger
    "L-COV-1": (ERROR, "a declared page is neither cited by any slide nor listed as skipped (whole-lesson)"),
    "L-COV-2": (WARNING, "source-based learn/revise lesson without a coverage ledger (whole-lesson)"),
    "L-COV-3": (WARNING, "cited pages cluster at the end of the declared range (whole-lesson)"),
    "L-COV-4": (ERROR, "coverage entry names an unknown source or an unreadable or out-of-range page list"),
    # lesson: ids, opening questions and tested slides
    "L-ID-1": (ERROR, "two slides share an id"),
    "L-PRE-1": (ERROR, "pre question needs an id and exactly one later slide that resolves it"),
    "L-PRE-2": (ERROR, "resolves names no earlier pre question"),
    "L-PRE-3": (ERROR, "the slide that resolves a pre question is hidden at default depth"),
    "L-PRE-4": (ERROR, "pre is only allowed on check and recall slides"),
    "L-PRE-5": (WARNING, "the slide that answers an opening question shares no content word with one of its wrong options"),
    "L-TST-1": (ERROR, "tests names a slide that is unknown, later, or hidden at default depth"),
    "L-TST-2": (WARNING, "a pitfall or worked example (steps with a result) is never practised: no later item lists it in tests and no row has predict (whole-lesson; only when the lesson has checks or tests)"),
    # lesson: check and recall items
    "L-QZ-1": (ERROR, "answer index out of range"),
    "L-QZ-2": (ERROR, "two options are identical"),
    "L-QZ-3": (ERROR, "'all of the above' as an option"),
    "L-QZ-4": (ERROR, "'none of the above' as the key"),
    "L-QZ-5": (ERROR, "feedback needs one entry per option"),
    "L-QZ-6": (ERROR, "check without explain (learn and revise)"),
    "L-QZ-7": (WARNING, "the key is the longest option and the next longest is under 80 % of it"),
    "L-QZ-8": (WARNING, "negative stem without emphasis"),
    "L-QZ-9": (WARNING, "absolute term (always, never) in an option"),
    "L-QZ-10": (WARNING, "numeric options are not in order"),
    "L-QZ-11": (WARNING, "the key sits in the same position in every check (whole-lesson)"),
    "L-QZ-12": (WARNING, "check or recall without a short title (the outline then shows the whole question)"),
    # lesson: pitfall
    "L-PIT-1": (WARNING, "pitfall comes before any slide that teaches the correct case"),
    "L-PIT-2": (WARNING, "more than two pitfalls; keep each to one belief (whole-lesson)"),
    "L-PIT-3": (WARNING, "pitfall ask without why (nothing to reveal after the guess)"),
    # lesson: steps
    "L-STP-1": (WARNING, "a steps slide has rows with maths but no why on any of them (learn)"),
    "L-STP-2": (ERROR, "prose names a step number that is hidden or renumbered at default depth"),
    "L-STP-3": (WARNING, "a steps row with predict has neither math nor why, so the press after the prompt reveals nothing (learn, revise)"),
    # lesson: teaching text
    "L-TCH-1": (ERROR, "teaching slide without lead (learn)"),
    "L-TCH-2": (ERROR, "teaching slide without explain / body / about (learn and revise)"),
    "L-TCH-3": (ERROR, "points item without detail (learn)"),
    "L-TCH-4": (WARNING, "near-empty slide: almost no explanation"),
    "L-TCH-5": (WARNING, "one-word title; a claim headline says more"),
    "L-TCH-6": (WARNING, "more than 6 points, or a point longer than 220 characters"),
    "L-TCH-7": (ERROR, "code slide: explain must be the list of per-step comments; prose goes in about"),
    "L-TCH-8": (WARNING, "more than 336 words visible on a teaching slide's face at default depth without a click: bridge, intuition, given and takeaway count; more, notes, calc, alt, feedback and hidden answers do not (learn, revise)"),
    "L-TCH-9": (WARNING, "a teaching slide title longer than 14 words outside maths"),
    # lesson: function gates
    "L-FN-1": (WARNING, "explain names fewer than two labels that are in the visual"),
    "L-FN-2": (WARNING, "a step's why repeats its text or math"),
    "L-FN-3": (WARNING, "lead repeats the previous takeaway or this slide's title"),
    "L-FN-4": (WARNING, "takeaway repeats the title: a near-copy, or 80 % of its content words in the title, or at most two new while more are shared (learn, revise)"),
    # lesson: retrieval structure (pre questions never count)
    "L-RET-1": (WARNING, "more than 6 teaching slides in a row without check or recall (whole-lesson)"),
    "L-RET-2": (WARNING, "no check or recall before the summary (whole-lesson)"),
    "L-RET-3": (WARNING, "a computed worked example (steps with math) is followed by a new idea before any learner turn (whole-lesson)"),
    # lesson: terms
    "L-TERM-1": (WARNING, "a term is used two or more slides before the slide that defines it"),
    "L-TERM-2": (WARNING, "an acronym is used without its expansion"),
    "L-TERM-3": (ERROR, "a visible objectives/summary/check uses a term introduced only on a hidden slide"),
    "L-TERM-4": (WARNING, "the subtitle, objectives or opening question use a term that a later slide defines (learn, revise)"),
    # lesson: meta-reporting
    "L-META-1": (ERROR, "narrates the source with a reporting verb ('the lecture mentions…')"),
    "L-META-2": (WARNING, "refers to the source document instead of teaching ('the slide', 'on page 3'); a sentence stating a conflict or error in the material is allowed"),
    # lesson: visuals
    "L-VIS-1": (ERROR, "a step names an id that is not in the visual"),
    "L-VIS-2": (ERROR, "captions do not match the steps (an error in learn, else a warning)"),
    "L-VIS-3": (ERROR, "component data problem (ids, labels, expressions)"),
    "L-VIS-4": (WARNING, "flow node without any edge"),
    "L-VIS-5": (WARNING, "figure likely too wide or tall for the frame"),
    "L-VIS-6": (WARNING, "flow edges cross after layout"),
    "L-VIS-7": (ERROR, "plotted point, note or guide line outside the declared axes"),
    "L-VIS-8": (ERROR, "highlight index or line out of range"),
    "L-VIS-9": (WARNING, "a sentence says the rows (or columns) of a heat grid sum to 1, but one does not (the sentence names the grid, or the slide has one grid and the sentence names no other matrix)"),
    "L-VIS-10": (ERROR, "diagram svg must start with <svg"),
    "L-VIS-11": (WARNING, "scripts and event handlers are stripped from diagrams"),
    "L-VIS-12": (ERROR, "figure mark leaves the image, or a learn-mode figure lacks explanatory text"),
    "L-VIS-13": (WARNING, "a '-id' step token does nothing: steps accumulate, so a part cannot be removed"),
    "L-VIS-14": (WARNING, "figure captions are neither one per mark nor one for the figure plus one per mark"),
    "L-TAB-1": (ERROR, "table row has the wrong number of cells"),
    "L-IMG-1": (ERROR, "figure image file missing or of an unsupported type (build), or it did not load in the browser (render check)"),
    "L-IMG-2": (WARNING, "figure image larger than 1.5 MB (build only)"),
    # rendered page (als.py measure, and build when a browser is found): measured at a 1280x800 window
    "R-OVF-1": (WARNING, "a table or code box scrolls sideways (an error when a display formula is cut off); a slide taller than the window is info only"),
    "R-OVL-1": (ERROR, "two labels in a drawing overlap, a label lies over a node's box or spills out of its own node, or an edge passes through a box that is not one of its ends"),
    "R-CLIP-1": (ERROR, "a drawing's label or mark reaches outside its viewBox"),
    "R-CON-1": (ERROR, "text below 4.5:1 (3:1 large) or a meaningful stroke below 3:1 against its real background, past steps included"),
    "R-FNT-1": (WARNING, "rendered text below the minimum: body 18 px, other content 16 px, diagram labels 14 px"),
    "R-MATH-1": (ERROR, "a maths expression failed to render, or raw TeX is left in visible text or a drawing label (a $…$ pair, half a formula, or a command outside dollars)"),
}

FOUND_WORDS = 15  # contract: quote the offending 10-15 words, no more


def excerpt(text, words: int = FOUND_WORDS) -> str:
    """The first `words` words of a value, on one line."""
    if text is None:
        return ""
    if not isinstance(text, str):
        import json
        text = json.dumps(text, ensure_ascii=False)
    parts = text.split()
    out = " ".join(parts[:words])
    return out + (" …" if len(parts) > words else "")


def around(text: str, start: int, end: int, words: int = FOUND_WORDS) -> str:
    """About `words` words of `text` centred on the span start:end."""
    toks = [(m.start(), m.end()) for m in re.finditer(r"\S+", text)]
    if not toks:
        return ""
    first = next((k for k, (a, b) in enumerate(toks) if b > start), len(toks) - 1)
    last = next((k for k, (a, b) in enumerate(toks) if b >= end), len(toks) - 1)
    room = max(0, words - (last - first + 1))
    lo = max(0, first - room // 2)
    hi = min(len(toks) - 1, last + (room - (first - lo)))
    s = " ".join(text[toks[lo][0]:toks[hi][1]].split())
    return ("… " if lo > 0 else "") + s + (" …" if hi < len(toks) - 1 else "")


class Finding:
    __slots__ = ("rule", "severity", "slide", "title", "field", "found", "why", "fix", "data")

    def __init__(self, rule: str, why: str, *, slide: int | None = None, title: str = "", field: str = "",
                 found: str = "", fix: str = "", severity: str | None = None, data=None):
        if rule not in RULES:
            raise KeyError(f"unregistered rule id {rule}")
        self.rule = rule
        self.severity = severity or RULES[rule][0]
        self.slide = slide
        self.title = title
        self.field = field
        self.found = found
        self.why = why
        self.fix = fix
        self.data = data  # structured detail for --json (L-SRC-6: the unchecked values)

    @property
    def is_error(self) -> bool:
        return self.severity == ERROR

    @property
    def is_info(self) -> bool:
        return self.severity == INFO

    def as_dict(self) -> dict:
        return {"rule": self.rule, "slide": self.slide, "title": self.title, "field": self.field,
                "found": self.found, "why": self.why, "fix": self.fix}

    def line(self) -> str:
        """The message without its slide header, for grouped output."""
        mark = "E" if self.is_error else "i" if self.is_info else "W"
        head = f"{mark} {self.rule}"
        if self.field:
            head += f" {self.field}"
        if self.found:
            head += f' "{self.found}"'
        msg = f"{head}: {self.why}"
        if self.fix:
            msg += f". Fix: {self.fix}"
        return msg

    def where(self) -> str:
        if self.slide is None:
            return "lesson" if self.rule.startswith("L-") else "file"
        t = f' "{excerpt(self.title, 8)}"' if self.title else ""
        return f"slide {self.slide}{t}"

    def __str__(self) -> str:  # one self-contained line (legacy callers, tests)
        return f"{self.where()} {self.line()[2:]}"

    def __repr__(self) -> str:
        return f"Finding({self})"


def split(findings: list[Finding]) -> tuple[list[Finding], list[Finding]]:
    """(errors, the rest). Info findings stay with the warnings; `infos` separates them for output."""
    return [f for f in findings if f.is_error], [f for f in findings if not f.is_error]


def infos(findings: list) -> tuple[list, list]:
    """(warnings, info findings) of a warnings list; plain strings count as warnings."""
    return [f for f in findings if not getattr(f, "is_info", False)], [f for f in findings if getattr(f, "is_info", False)]


def unchecked(findings: list) -> list[dict]:
    """The values a reviewer must confirm by eye: slide, value, page, sentence (from L-SRC-6 info findings)."""
    return [{k: u[k] for k in ("slide", "value", "page", "sentence")} for f in findings
            if getattr(f, "is_info", False) for u in (f.data or [])]


def grouped(findings: list[Finding], indent: str = "  ") -> list[str]:
    """Lines grouped by slide: lesson-level first, then slides in order."""
    groups: dict = {}
    for f in findings:
        groups.setdefault(f.slide if f.slide is not None else 0, []).append(f)
    out: list[str] = []
    for key in sorted(groups):
        fs = groups[key]
        out.append(indent + fs[0].where())
        out.extend(indent + "  " + f.line() for f in fs)
    return out


_SLIDE_PATH = re.compile(r"^\$\.slides\[(\d+)\]\.?(.*)$")


def from_schema(msg: str, data) -> Finding:
    """Wrap a schema message ('$.slides[3].options: needs at least 2 item(s)')."""
    path, _, why = msg.partition(": ")
    m = _SLIDE_PATH.match(path)
    slide = title = None
    field = path
    if m and isinstance(data, dict):
        i = int(m.group(1))
        slide = i + 1
        field = m.group(2)
        try:
            s = data["slides"][i]
            title = _slide_title(s)
        except (KeyError, IndexError, TypeError):
            title = ""
    return Finding("SCHEMA", why or msg, slide=slide, title=title or "", field=field, fix="see shared/schemas/<kind>.schema.json")


def _slide_title(s) -> str:
    if not isinstance(s, dict):
        return ""
    for k in ("title", "term", "question", "quote"):
        v = s.get(k)
        if isinstance(v, str) and v.strip():
            return v.strip()
    return str(s.get("layout") or "")
