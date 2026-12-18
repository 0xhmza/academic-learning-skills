"""Semantic and teaching checks for lesson files (kind = "lesson").

`check_lesson(data, ctx)` returns a list of Finding objects (see findings.py for the rule table).
Rules marked whole-lesson are skipped with `partial=True` (`ALS build --partial`), so a first chunk of
slides can be checked before the rest exists.

Every threshold is defined once below with where the number comes from. "Convention" means the number is
an engineering default chosen so the rule fires on clearly bad cases and stays quiet on the example
lessons, not a value taken from a study.
"""
from __future__ import annotations

import difflib
import math
import re
from pathlib import Path

from . import calc, extract, sourcetext, viz_ids
from .findings import Finding, around, excerpt

# ---------------------------------------------------------------- thresholds and word lists

# Scope caps: one core concept per lesson file, sized for one sitting. Conventions, not research findings.
# They count teaching slides only (visible at default depth): questions (check, recall, opening questions), title,
# section, objectives and summary never cost budget, so retrieval practice is never traded for slides.
# Above LONG_LESSON teaching slides (learn mode) the validator warns; above MAX_TEACHING it is an error. There is
# no cap on the total: a total cap made authors drop section slides and checks to stay under it.
MAX_TEACHING = 18
LONG_LESSON = 14
# Slide face: graders passed slides of 180-270 visible words and failed a 449-word steps slide and a 365-word
# slide whose bridge and intuition blocks were on the face. 320 fired on six slides of the densest example; 336 is
# the smallest threshold at which at most four example slides fire. Convention, calibrated on those.
DENSE_SLIDE = 336
# Assertion titles of 16-23 words competed with the slide body in grading; 14 keeps a claim to one line or two.
MAX_TITLE_WORDS = 14
# Takeaway that restates the title (L-FN-4; graders docked it on five of six re-graded lessons): at least this share of its
# content words are in the title, or at most TAKEAWAY_NEW words are new while most of it is in the title. Convention.
TAKEAWAY_IN_TITLE = 0.8
TAKEAWAY_NEW = 2
# Pitfall slides per lesson: one or two distinct, common misconceptions; a third dilutes them. Convention.
MAX_PITFALLS = 2
# A point longer than this is a paragraph; it belongs in `detail` or `explain`. Convention.
LONG_POINT = 220
# More bullets than this do not fit one screen at the template's type sizes. Convention.
MAX_POINTS = 6
# Near-empty slide: fewer explanation words than this. Replaces the 0.4 floors (45 / 15 / 20 words),
# which models met trivially; set low so only empty slides fire. Convention.
NEAR_EMPTY = {"learn": 12, "revise": 6}
# Two strings count as near-copies when difflib's ratio reaches this. Convention.
NEAR_COPY = 0.8
# Length cue: the key is longer than every distractor by at least 25 % (the longest distractor is at most 80 %
# of it), measured on the rendered text without maths or markdown markup. Replaces 0.4's 14 words / 1.6x /
# 8 words; the 80 % rule follows the item-writing literature summarised in the research report (F1 >= 0.83).
KEY_LEN_RATIO = 0.8
# Below this many plain characters the length cue is noise ("$10$" against "$5$"). Convention.
KEY_LEN_FLOOR = 25
# Key in the same position in every check: only judged with at least this many checks. Convention.
KEY_POS_MIN_CHECKS = 3
# Retrieval gap: more teaching slides than this without a check or recall. The research gives no
# minimum spacing; the gap threshold is a convention (the example lessons peak at 6).
RETRIEVAL_GAP = 6
# Coverage clustering: with at least 9 open pages and 4 citing slides, warn when the last third of the
# range receives more than 60 % of the citations (end-of-source over-weighting). Convention; 6 fired on short decks
# whose content simply sits in their last pages.
COV_MIN_PAGES = 9
COV_MIN_SLIDES = 4
COV_END_SHARE = 0.6
# Heat rows are rounded for display; allow half a unit in the last place per cell (2 decimals). Convention.
ROW_SUM_CELL_TOL = 0.005
ROW_SUM_MIN_TOL = 0.01
# Term-before-definition: a use on the slide right before the definition is the concrete lead-in that
# the planning arc asks for, so only uses two or more slides earlier are reported. Convention.
TERM_EARLY_BY = 2
# Edge crossings in a flow tolerated before a warning. Convention (drawing guidance: none if avoidable).
MAX_CROSSINGS = 0

DEPTH_RANK = {"core": 0, "brief": 0, "medium": 1, "standard": 1, "deep": 2}
NO_SRC_NEEDED = {"title", "summary", "section"}
STRUCTURAL_OR_CHECK = {"title", "section", "objectives", "summary", "check", "recall"}
VISUAL_LAYOUTS = set(viz_ids.KINDS) | {"diagram", "figure"}
STEP_NUM_REF = re.compile(r"\b(?:lines?|steps?)\s+(\d+(?:\s*(?:,|and|&|–|-|to)\s*\d+)*)", re.I)
BOLD_TERM = re.compile(r"\*\*([^*\n]{4,48})\*\*")
CAMEL_OR_HYPHEN_TERM = re.compile(r"\b(?:[A-Z][a-z]+[A-Z][A-Za-z0-9]+|[A-Z][a-z]+(?:-[A-Z][a-z]+)+)\b")
GENERIC_BOLD = {"note", "notes", "example", "given", "result", "answer", "step", "common mistake", "why it fails",
                "correct", "key point", "summary", "warning"}
MATH_SEG = re.compile(r"\$\$.*?\$\$|\$[^$\n]+\$|\\\(.*?\\\)|\\\[.*?\\\]|\\begin\{.*?\\end\{[^}]*\}|`[^`\n]+`", re.S)
TEX_CMD = re.compile(r"\\[a-zA-Z]{2,}")
RAW_KEYS = {"math", "formula", "sym", "svg", "code", "image", "fn", "src", "id", "layout", "file", "lang", "macros",
            "url", "from", "to", "resolves", "tests", "text_file"}
META_SKIP_KEYS = RAW_KEYS | {"alt", "notes", "level", "grounded", "style", "shape", "kind", "reveal", "ownCase"}

# Meta-reporting. Phrases with a reporting verb narrate the document and are errors; bare nouns are
# often harmless and are warnings. English only: the phrases are English.
_DOC = r"(?:slides?|lecture|script|handout|pdf|deck|course\s+notes?|source)"
_VERB = (r"(?:mentions?|names?|states?|shows?|lists?|notes?|gives?|introduces?|defines?|covers?|omits?|ends?"
         r"|says?|explains?|describes?|does\s+not|doesn't|do\s+not|don't)")
META_VERB = [
    re.compile(r"\bthe\s+(?:source\s+|lecture\s+|motivation\s+|original\s+|course\s+|first\s+|last\s+|next\s+)?" + _DOC + r"(?:'s)?\s+" + _VERB + r"\b", re.I),
    re.compile(r"\b(?:quoted|shown|listed|mentioned|stated|given|referenced)\s+(?:on|in)\s+(?:the\s+)?(?:slide|slides|lecture|script|pdf|handout|source|page)\b", re.I),
    re.compile(r"\b(?:slides?|lecture|script|handout|pdf)\s+(?:do|does)\s+not\s+(?:specify|define|explain|give|show|provide|include|state)\b", re.I),
    re.compile(r"\bthey\s+do\s+not\s+specify\b", re.I),
    re.compile(r"\b(?:slides?|pages?)\s+\d+\s+(?:of|in)\s+the\s+(?:lecture|handout|script|pdf|deck|course|notes)\b", re.I),
    re.compile(r"\bas\s+(?:the\s+)?(?:lecture|handout|notes|script)\s+(?:page|slide|p\.)\s*\d+\s+"
               r"(?:notes|says|shows|states|mentions|lists|puts\s+it)\b", re.I),
    re.compile(r"\bthe\s+lecturer\s+" + _VERB + r"\b", re.I),
]
# Pointers within the lesson itself are teaching, not narration: "as the next slide shows", "this slide",
# "two slides back", "later in this lesson". They are blanked out before the patterns run.
_ORDINAL = r"(?:next|previous|preceding|following|coming|earlier|later|last|final|first|opening|this|that|these|those)"
IN_LESSON = {
    "en": re.compile(r"\b(?:the\s+)?" + _ORDINAL + r"\s+(?:\w+\s+)?slides?\b(?!\s+(?:of|in)\s+the\s+(?:lecture|handout|script|pdf|course))"
                     r"|\b(?:one|two|three|four|five|a\s+few|\d+)\s+slides?\s+(?:back|ago|earlier|later|ahead|on)\b"
                     r"|\b(?:earlier|later)\s+in\s+this\s+(?:lesson|section)\b"
                     r"|\b(?:the\s+)?slides?\s+(?:about|on|where|that\s+(?:shows?|showed|introduced|explains?))\s+(?!(?:the\s+)?(?:lecture|handout|script|pdf|course)\b)", re.I),
    "de": re.compile(r"\b(?:die|der|den|dem|auf\s+der|in\s+der)?\s*(?:nächsten?|vorigen?|vorherigen?|folgenden?|letzten?|ersten?"
                     r"|diese[rnm]?|obigen?)\s+Folien?\b(?!\s+\d)", re.I),
    "ar": re.compile(r"(?:ال)?(?:شريحة|شرائح)\s+(?:ال)?(?:تالية|سابقة|لاحقة|قادمة|أخيرة|أولى|ماضية)"
                     r"|(?:هذه|تلك)\s+(?:ال)?(?:شريحة|شرائح)"),
}
# A sentence that states a conflict or an error in the material, as source-grounding.md asks ("the lecture labels
# this overfitting; the exercise sheet calls it underfitting"), names the documents on purpose: it is not handout
# talk. It needs an error word, or two different documents set against each other (';', 'but', 'whereas'…).
_CONFLICT_WORD = {
    # 'error' alone is not enough: in a machine-learning course 'the training error' is ordinary content
    "en": r"\b(?:disagree\w*|conflict\w*|contradict\w*|inconsisten\w*|sign\s+error|typo|misprint|mislabel+ed"
          r"|incorrect(?:ly)?|(?:an?|the)\s+(?:error|mistake|slip)\s+(?:in|on)|(?:is|are|looks?|seems?)\s+wrong)\b",
    "de": r"\b(?:widersprech\w*|widersprich\w*|Widerspruch|Vorzeichenfehler|Tippfehler|Druckfehler"
          r"|(?:ein|einen)\s+Fehler\s+(?:in|auf|im)|(?:ist|sind|scheint)\s+falsch|uneinheitlich\w*)\b",
    "ar": r"(?:تناقض|يتناقض|تتناقض|تعارض|يتعارض|تتعارض|خطأ\s+مطبعي|غير\s+صحيح|يختلف\s+عن|تختلف\s+عن)",
}
_CONFLICT_DOCS = {
    "en": r"\b(?:lecture|slides?|script|handout|notes|exercise\s+sheet|exercises?|tutorial|textbook|book|paper|exam|solution|"
          r"worksheet|course)\b",
    "de": r"\b(?:Vorlesung|Folien?|Skript|Übung(?:sblatt)?|Lehrbuch|Buch|Klausur|Musterlösung|Lösung|Tutorium)\w*",
    "ar": r"(?:المحاضرة|الشرائح|الملزمة|المذكرة|التمرين|التمارين|ورقة\s+التمارين|الكتاب|الامتحان|الحل)",
}
_CONFLICT_TURN = {"en": r";|\b(?:but|whereas|while|however|instead)\b", "de": r";|\b(?:aber|während|wohingegen|jedoch|dagegen)\b",
                  "ar": r"؛|;|(?:لكن|بينما|غير\s+أن|في\s+حين)"}
_SENTENCE = re.compile(r"\S.*?(?:[.!?؟]+(?=\s|$)|$)", re.S)  # a sentence ends at . ! ? before a space: 0.5 stays whole


def _mask_conflicts(text: str, lang: str) -> str:
    """Blank the sentences of `text` that state a conflict between documents or an error in one, keeping positions."""
    if lang not in _CONFLICT_WORD:
        return text
    word, docs, turn = (re.compile(x[lang], re.I) for x in (_CONFLICT_WORD, _CONFLICT_DOCS, _CONFLICT_TURN))
    out = list(text)
    for m in _SENTENCE.finditer(text):
        s = m.group(0)
        named = {d.group(0).lower() for d in docs.finditer(s)}
        if not named:
            continue
        if word.search(s) or (len(named) >= 2 and turn.search(s)):
            out[m.start():m.end()] = " " * (m.end() - m.start())
    return "".join(out)


# The lesson's own case, marked in its sentence ("A new case, not from your notes: …"). Numbers in that sentence
# (and, in `given`, the rest of the problem statement) are the case's inputs, not claims about the source. What
# follows a consequence word ('so', 'which gives') is derived and still needs calc.
OWN_CASE = {
    "en": re.compile(r"\bnew\s+(?:case|example|scenario|set\s+of\s+\w+)\b|\bnot\s+(?:from|in)\s+(?:your|the)\s+"
                     r"(?:notes|lecture|handout|slides|material|script|course)\b|\b(?:our|my|the\s+lesson's|an?)\s+own\s+"
                     r"(?:example|case|numbers|values|data)\b|\bmade[-\s]up\b|\binvented\b(?!\s+(?:by|in|at)\b)|\bhypothetical\b", re.I),
    "de": re.compile(r"\bneue[rsn]?\s+(?:Fall|Beispiel|Szenario|Satz)\b|\bnicht\s+aus\s+(?:deinen|den|der|dem)\s+"
                     r"(?:Unterlagen|Vorlesung|Folien|Skript|Notizen)\b|\beigene[sn]?\s+(?:Beispiel|Fall|Zahlen|Werte)\b"
                     r"|\b(?:ausgedacht|erfunden|angenommen)\w*\b(?!\s+(?:von|im|in)\b)", re.I),
    "ar": re.compile(r"(?:حالة|مثال|أمثلة)\s+جديد(?:ة)?|ليس(?:ت)?\s+من\s+(?:موادك|ملاحظاتك|مذكراتك|المحاضرة|الملزمة|الشرائح)"
                     r"|من\s+عندنا|(?:قيم|أرقام|بيانات)\s+(?:افتراضية|مفترضة)|افتراضي(?:ة)?"),
}
_CONSEQUENCE = {
    "en": re.compile(r"\b(?:so|hence|therefore|thus|then|giving|gives|yields?|which\s+gives|results?\s+in)\b|=>|⇒|→", re.I),
    "de": re.compile(r"\b(?:also|daher|somit|damit|folglich|ergibt|ergeben|liefert)\b|=>|⇒|→", re.I),
    "ar": re.compile(r"(?:إذن|لذلك|لذا|وبالتالي|فيكون|فتكون|فيصبح|فتصبح|يعطي|تعطي|ينتج)|=>|⇒|→"),
}


def own_case_spans(text: str, lang: str, whole_rest: bool = False) -> list[str]:
    """Parts of `text` that state a marked own case's inputs: the marking sentence up to a consequence word, or with
    `whole_rest` (a `given` problem statement) everything from the marking sentence on, again up to a consequence word."""
    pat = OWN_CASE.get(lang)
    if not pat or not text:
        return []
    out: list[str] = []
    for m in _SENTENCE.finditer(text):
        if not pat.search(m.group(0)):
            continue
        span = text[m.start():] if whole_rest else m.group(0)
        cut = _CONSEQUENCE[lang].search(MATH_SEG.sub(lambda mm: "\0" * len(mm.group(0)), span))
        out.append(span[:cut.start()] if cut else span)
        if whole_rest:
            break
    return out


_DE_DOC = r"(?:Vorlesung|Skript|Folien|Foliensatz|Handout|PDF|Dozent(?:in)?|Unterlagen|Vorlesungsfolien)"
_DE_VERB = r"(?:erwähn|nenn|zeig|sag|list|beschreib|erklär|definier|behandel|gib|geb|führ|stell)(?:t|et|en|n)?"
_DE_PART = r"(?:erwähnt|gezeigt|genannt|aufgeführt|angegeben|beschrieben|erklärt|definiert|behandelt|dargestellt)"
_AR_DOC = r"(?:المحاضرة|المحاضر|المحاضِر|الملزمة|الشرائح|المذكرة|المذكرات|الملف|المقرر)"
_AR_VERB = r"(?:ذكر|ذكرت|يذكر|تذكر|عرض|عرضت|يعرض|تعرض|قال|قالت|يقول|تقول|شرح|شرحت|يشرح|تشرح|بيّن|بيّنت|بين|بينت|يبين|تبين|وضّح|وضح|وضحت|يوضح|توضح|سرد|سردت|تسرد|يسرد|أورد|أوردت|تورد|يورد)"
META_VERB_LANG = {
    "de": [
        re.compile(r"\b(?:die|das|der|im|laut)\s+" + _DE_DOC + r"\w*\s+" + _DE_VERB + r"\b", re.I),
        re.compile(r"\b(?:in|auf|im)\s+(?:der|dem|den)?\s*" + _DE_DOC + r"\w*\s+(?:wird|werden|wurde|wurden|ist|sind)?\s*" + _DE_PART + r"\b", re.I),
        re.compile(r"\bFolie\s+\d+\s+der\s+Vorlesung\b", re.I),
    ],
    "ar": [
        re.compile(r"(?<!\w)(?:كما\s+)?" + _AR_VERB + r"\s+" + _AR_DOC + r"(?!\w)"),
        re.compile(r"(?<!\w)" + _AR_DOC + r"\s+" + _AR_VERB + r"(?!\w)"),
        re.compile(r"(?<!\w)(?:ال)?شريحة\s+\d+\s+من\s+(?:ال)?محاضرة"),
    ],
}
META_BARE = [
    re.compile(r"\bthe\s+(?:source\s+|lecture\s+|motivation\s+|original\s+|course\s+)?slides?\b", re.I),
    re.compile(r"\bthe\s+(?:lecture|script|handout|pdf|deck)'s\b(?!\s+(?:figure|plot|chart|graph|diagram|screenshot|image|picture)s?\b)", re.I),
    re.compile(r"\b(?:in|from)\s+the\s+(?:lecture|handout|script|course\s+notes)\b(?!\s+(?:hall|room|theatre)\b)", re.I),
    re.compile(r"\bsource\s+(?:example|slide|slides|text|page|figure|material)\b", re.I),
    re.compile(r"\bfrom\s+the\s+(?:slide|slides|lecture\s+slides|pdf|handout)\b", re.I),
    re.compile(r"\bon\s+page\s+\d+\b", re.I),
    re.compile(r"\bnext\s+lecture\b", re.I),
]

# Quiz word lists, per language. A list applies only to lessons in its language.
ALL_ABOVE = {"en": r"\ball\s+of\s+the\s+above\b", "de": r"\balle\s+(?:der\s+)?(?:oben\s+genannten|obigen)\b",
             "ar": r"(?:كل|جميع)\s+ما\s+سبق"}
NONE_ABOVE = {"en": r"\bnone\s+of\s+the\s+above\b", "de": r"\bkeine\s+der\s+(?:oben\s+genannten|obigen)\b",
              "ar": r"لا\s+شيء\s+مما\s+سبق|لا\s+شيء\s+مما\s+ذكر"}
NEGATIVE_STEM = {"en": r"\b(?:which|what|select|choose)\b.*?\b(not|except|false|incorrect|least)\b",
                 "de": r"\b(?:welche[rsnm]?|was|wähle)\b.*?\b(nicht|keine?|außer|falsch)\b"}
ABSOLUTE = {"en": r"\b(always|never)\b", "de": r"\b(immer|nie|niemals)\b"}
# "each row of $A$ sums to 1" / "every column … sums to 1": a claim about one axis of one grid.
SUM_TO_ONE = {"en": r"\b(?P<axis>rows?|columns?)\b(?P<gap>[^;]{0,80}?)\bsum(?:s|med|ming)?\s+to\s+\$?\s*1(?:\.0+)?(?![\d.])"}
# Acronyms every university student knows; anything else needs its expansion once. Convention.
COMMON_ACRONYMS = {"PDF", "GPU", "CPU", "URL", "HTML", "AI", "OK", "USA", "UK", "EU", "UN", "DNA", "RNA", "ID",
                   "TV", "PC", "PhD", "CEO", "FAQ", "PIN", "ATM", "IQ", "NASA", "SI"}
CAPS_WORDS = {"NOT", "AND", "OR", "ALL", "NONE", "TRUE", "FALSE", "NO", "YES", "EXCEPT", "ONLY", "IF", "THE", "A"}
ROMAN = re.compile(r"^[IVXLCDM]+$")
ACRONYM = re.compile(r"(?<![\w-])([A-Z]{2,6}[0-9]?)(s?)(?!\w)")


# ---------------------------------------------------------------- small helpers (also used by tools)

def _words(x) -> int:
    if isinstance(x, str):
        return len(re.sub(r"[$*`{}\\]", " ", x).split())
    if isinstance(x, list):
        return sum(_words(y) for y in x)
    return 0


# Words a learner sees on the face of a slide at default depth without a click, badged bridge and intuition
# blocks, given and takeaway included. Left out: what needs a click (more), author-only fields (notes, calc, alt),
# answers and feedback shown only after a response, raw maths, code and drawings. Captions and per-step code
# comments show one at a time, so only the longest counts.
_FACE_SKIP = RAW_KEYS | {"more", "notes", "calc", "ownCase", "alt", "feedback", "level", "grounded", "style",
                         "shape", "kind", "reveal", "kicker", "pre", "x", "y", "ticks", "cells", "values", "data",
                         "rowLabels", "colLabels", "highlight", "steps_tokens", "dir", "at", "edges", "focus"}
_ONE_AT_A_TIME = {"captions"}


def face_words(s: dict, def_rank: int = 1) -> int:
    def count(x, key=None) -> int:
        if key in _FACE_SKIP:
            return 0
        if isinstance(x, str):
            return _words(x)
        if isinstance(x, list):
            items = [y for y in x if not (isinstance(y, dict) and level_rank(y) > def_rank)]
            if key in _ONE_AT_A_TIME or (key == "explain" and s.get("layout") == "code"):
                return max((count(y) for y in items), default=0)
            return sum(count(y) for y in items)
        if isinstance(x, dict):
            return sum(count(v, k) for k, v in x.items() if not str(k).startswith("_"))
        return 0
    if s.get("layout") == "flow":  # node labels are short tags; count them, not the edge syntax
        return count({k: v for k, v in s.items() if k != "nodes"}) + sum(
            _words(viz_ids.parse_node(n).get("label")) + _words(viz_ids.parse_node(n).get("sub")) for n in s.get("nodes") or [])
    return count(s)


def explanation_words(s: dict) -> int:
    """Words on a slide that explain rather than state: lead, explain, bridge, point details, step reasons, captions…"""
    n = sum(_words(s.get(k)) for k in ("lead", "explain", "bridge", "intuition", "takeaway", "about", "captions",
                                         "caption", "comment", "note", "body", "example", "given", "result"))
    if s.get("layout") == "pitfall":
        n += sum(_words(s.get(k)) for k in ("wrong", "why", "right"))
    for key, fields in (("points", ("detail",)), ("steps", ("why", "text")), ("parts", ("means",)),
                        ("events", ("detail",)), ("marks", ("text",))):
        for item in s.get(key) or []:
            if isinstance(item, dict):
                n += sum(_words(item.get(f)) for f in fields)
    for col in s.get("columns") or []:
        if isinstance(col, dict):
            n += _words(col.get("text")) + sum(_words(p.get("detail")) for p in col.get("points") or [] if isinstance(p, dict))
    return n


def resolve_lesson_mode(data: dict) -> str:
    """Effective lesson mode ('learn', 'revise', or 'present') from envelope fields."""
    m = data.get("mode")
    if m in ("learn", "revise", "present"):
        return m
    if data.get("explain") == "off" or data.get("view") == "present":
        return "present"
    if data.get("explain") == "short":
        return "revise"
    return "learn"


# Default depth when the envelope has no `depth`: the mode sets it (mirrors settings.PRESETS).
MODE_DEPTH = {"learn": "medium", "revise": "brief", "present": "brief"}


def default_depth_name(data: dict) -> str:
    d = str(data.get("depth") or MODE_DEPTH.get(resolve_lesson_mode(data), "medium")).lower()
    return "medium" if d == "standard" else (d if d in DEPTH_RANK else "medium")


def level_rank(item) -> int:
    if not isinstance(item, dict):
        return 0
    return DEPTH_RANK.get(str(item.get("level") or "").lower(), 0)


def _collect_strings(obj, out: list[str]) -> None:
    if isinstance(obj, str):
        out.append(obj)
    elif isinstance(obj, list):
        for y in obj:
            _collect_strings(y, out)
    elif isinstance(obj, dict):
        for v in obj.values():
            _collect_strings(v, out)


def _text_of(s: dict, skip: set[str] = META_SKIP_KEYS) -> str:
    buf: list[str] = []
    _collect_strings({k: v for k, v in s.items() if k not in skip and not str(k).startswith("_")}, buf)
    return "\n".join(buf)


_AR_PREFIX = r"[وف]?(?:[بكل]?(?:ال)?|لل)"  # Arabic proclitics: و ف ب ك ل and the article, as in وعصبون، بالعصبون، للعصبون


def _word_pattern(term: str) -> str:
    """A regex for `term` as a whole word. Arabic attaches 'and', 'by', 'to' and the article to the
    next word, so an Arabic term may carry those in front of it (with or without its own article)."""
    t = str(term)
    if t[:1] and "؀" <= t[0] <= "ۿ":
        core = t[2:] if t.startswith("ال") and len(t) > 3 else t
        return r"(?<!\w)" + _AR_PREFIX + re.escape(core) + r"(?!\w)"
    return r"(?<!\w)" + re.escape(t) + r"(?!\w)"


def _has_term(blob: str, term: str) -> bool:
    return bool(re.search(_word_pattern(term), blob, re.I))


def _extract_hidden_terms(slide: dict) -> list[str]:
    """Distinctive terms on a slide: definition term, bold terms, CamelCase, Capitalised-Hyphen."""
    blob = _text_of(slide)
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


def tested_by(slides: list) -> dict[int, list[str]]:
    """{slide index: what practises it}: later non-opening items that list its id in `tests` (as 1-based slide
    numbers), and 'predict' when one of its own steps rows asks for a prediction. An opening (`pre`) item
    never counts: it comes before the teaching."""
    ids = {s.get("id"): i for i, s in enumerate(slides) if isinstance(s, dict) and s.get("id")}
    out: dict[int, list[str]] = {}
    for j, t in enumerate(slides):
        if not isinstance(t, dict) or t.get("pre") is True:
            continue
        for tid in t.get("tests") or []:
            k = ids.get(tid)
            if k is not None and k < j:
                out.setdefault(k, []).append(str(j + 1))
    for i, s in enumerate(slides):
        if isinstance(s, dict) and any(isinstance(r, dict) and str(r.get("predict") or "").strip() for r in s.get("steps") or []):
            out.setdefault(i, []).append("predict")
    return out


def find_meta_phrases(slide: dict, lang: str = "en") -> list[tuple[str, str, bool]]:
    """[(field path, matched phrase, has reporting verb)] for meta-reporting inside a slide. English has both
    the reporting-verb patterns (L-META-1) and the bare pointers at the document (L-META-2); German and Arabic
    have the reporting-verb patterns only."""
    hits: list[tuple[str, str, bool]] = []
    groups = (((META_VERB, True), (META_BARE, False)) if lang == "en"
              else ((META_VERB_LANG[lang], True),) if lang in META_VERB_LANG else ())
    pointer = IN_LESSON.get(lang)

    def walk(x, path: str, key: str | None = None) -> None:
        if key in META_SKIP_KEYS:
            return
        if isinstance(x, str):
            # blank in-lesson pointers, keeping positions, so the excerpt still comes from the original text
            masked = pointer.sub(lambda mm: " " * len(mm.group(0)), x) if pointer else x
            masked = _mask_conflicts(masked, lang).replace("’", "'")  # a stated conflict names the documents on purpose
            if lang in OWN_CASE:  # 'a new case, not from the lecture' marks the lesson's own case, as the skill asks
                masked = OWN_CASE[lang].sub(lambda mm: " " * len(mm.group(0)), masked)
            if lang in READ_OFF:  # 'read off the lecture's figure' says where a value comes from: allowed
                masked = "".join(" " * len(mm.group(0)) if READ_OFF[lang].search(mm.group(0)) else mm.group(0)
                                 for mm in re.finditer(r"\S.*?(?:[.!?؟]+(?=\s|$)|$)|\s+", masked, re.S))
            for pats, verb in groups:
                m = next((mm for mm in (p.search(masked) for p in pats) if mm), None)
                if m:
                    hits.append((path, around(x, m.start(), m.end()), verb))
                    return
        elif isinstance(x, list):
            for i, y in enumerate(x):
                walk(y, f"{path}[{i}]", key)
        elif isinstance(x, dict):
            for k, v in x.items():
                if not str(k).startswith("_"):
                    walk(v, f"{path}.{k}" if path else k, k)

    walk(slide, "")
    return hits


def _plain(s) -> str:
    """Text without markup, lower-cased, for comparisons. LaTeX command names are kept as words
    ('$1 - \\alpha$' and '$1 - \\beta$' must stay different); only the markup around them goes."""
    t = str(s or "")
    t = re.sub(r"\\([a-zA-Z]+)", r" \1 ", t)
    t = re.sub(r"[{}]", "", t)  # x^{2} reads as x^2
    t = re.sub(r"[$*`\\]", " ", t)  # ^ and _ stay: $x^2$ and $x_2$ differ
    return " ".join(t.lower().split())


def _near(a, b) -> bool:
    pa, pb = _plain(a), _plain(b)
    if not pa or not pb:
        return False
    return difflib.SequenceMatcher(None, pa, pb, autojunk=False).ratio() >= NEAR_COPY


def _lang(data: dict) -> str:
    return str(data.get("lang") or "en").split("-")[0].lower()


def _slide_title(s: dict) -> str:
    for k in ("title", "term", "question", "quote"):
        v = s.get(k)
        if isinstance(v, str) and v.strip():
            return v.strip()
    return str(s.get("layout") or "")


# ---------------------------------------------------------------- context

class Ctx:
    """Where a lesson lives (for finding extracted text) and whether whole-lesson rules apply."""

    def __init__(self, base_dir: Path | None = None, text_dirs=(), partial: bool = False):
        self.base_dir = Path(base_dir).resolve() if base_dir else None
        self.text_dirs = [Path(d).resolve() for d in text_dirs or []]
        self.partial = partial


class _Out:
    def __init__(self, slides: list):
        self.slides = slides
        self.items: list[Finding] = []

    def add(self, rule: str, why: str, i: int | None = None, field: str = "", found: str = "", fix: str = "",
            severity: str | None = None, data=None) -> None:
        title = _slide_title(self.slides[i]) if i is not None and i < len(self.slides) and isinstance(self.slides[i], dict) else ""
        self.items.append(Finding(rule, why, slide=None if i is None else i + 1, title=title, field=field,
                                  found=found, fix=fix, severity=severity, data=data))


# ---------------------------------------------------------------- visuals

VIZ_MAX_W = 800          # mirrors viz.js MAX_W
VIZ_MAX_FLOW_ROWS = 3
VIZ_MAX_H = 540          # the page limits a figure to 56% of the screen height


def _plain_len(s) -> int:
    t = "" if s is None else str(s)
    if "$" not in t and "\\" not in t:
        return len(t)
    t = re.sub(r"\\[a-zA-Z]+", "x", t)
    return len(re.sub(r"[${}^_\\]", "", t))


def _rendered_len(s) -> int:
    """Characters a reader sees: markdown marks and link targets dropped, text-style maths commands read as their
    argument, other maths commands as one symbol, maths braces and scripts markers dropped."""
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", str(s or ""))
    t = re.sub(r"\*\*|[*`]", "", t)
    t = re.sub(r"\\(?:text|mathrm|operatorname|mathbf|mathit|textbf)\s*\{([^{}]*)\}", r"\1", t)
    t = re.sub(r"\\[a-zA-Z]+", "x", t)
    t = re.sub(r"[${}^_\\]", "", t)
    return len(" ".join(t.split()))


def _text_w(s, px: float = 7.6) -> float:
    return _plain_len(s) * px


def _node_w(n: dict) -> float:
    lw = _text_w(n.get("label"), 7.6)
    sw = _text_w(n.get("sub"), 7.6)  # viz.js nodeBox measures the sub line with GLYPH too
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


def _is_cycle(s: dict) -> bool:
    """viz.js draws "shape": "cycle" flows with three or more nodes on a circle."""
    return s.get("layout") == "flow" and s.get("shape") == "cycle" and len(s.get("nodes") or []) > 2


def _curved_edges(raw_edges) -> list[bool]:
    """Parallel to viz_ids.parse_edges: whether the author bent the edge with "curve"."""
    out: list[bool] = []
    for e in raw_edges or []:
        if isinstance(e, str):
            out.extend([False] * max(0, len(e.partition(":")[0].split(">")) - 1))
        elif isinstance(e, list) and len(e) >= 2:
            out.append(False)
        elif isinstance(e, dict):
            out.append(e.get("curve") is not None)
    return out


def _flow_layout(s: dict):
    """Mirror of the viz.js flow layering: (nodes, edges, back edge indexes, {id: (main, cross)}, columns,
    curved edge indexes). A cycle puts the nodes on a unit circle, clockwise from the top."""
    nodes = [viz_ids.parse_node(n) for n in s.get("nodes") or []]
    by_id = {str(n.get("id") or ""): n for n in nodes}
    pairs = viz_ids.parse_edges(s.get("edges"))
    bent = _curved_edges(s.get("edges"))
    kept = [(a, b, k < len(bent) and bent[k]) for k, (a, b) in enumerate(pairs) if a in by_id and b in by_id]
    edges = [(a, b) for a, b, _ in kept]
    curved = {idx for idx, (_, _, c) in enumerate(kept) if c}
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
    layer = {str(n.get("id") or ""): 0 for n in nodes}
    for _ in range(len(nodes)):
        moved = False
        for idx, (a, b) in enumerate(edges):
            if idx not in back and a != b and layer[b] < layer[a] + 1:
                layer[b] = layer[a] + 1
                moved = True
        if not moved:
            break
    cols: dict[int, list[dict]] = {}
    for n in nodes:
        at = n.get("at")
        c = int(at[0]) if isinstance(at, list) and at and isinstance(at[0], (int, float)) else layer[str(n.get("id") or "")]
        cols.setdefault(c, []).append(n)
    def row_of(n):
        at = n.get("at")
        return at[1] if isinstance(at, list) and len(at) > 1 and isinstance(at[1], (int, float)) else None

    pos: dict[str, tuple[float, float]] = {}
    if _is_cycle(s):
        for k, n in enumerate(nodes):
            ang = -math.pi / 2 + k * 2 * math.pi / len(nodes)
            pos[str(n.get("id") or "")] = (math.cos(ang), math.sin(ang))
        return nodes, edges, back, pos, cols, curved
    has_manual = any(isinstance(n.get("at"), list) for n in nodes)
    for c, col in cols.items():
        col.sort(key=lambda n: row_of(n) if row_of(n) is not None else 1e6)
        if has_manual:  # a node with "at" sits on its own row (rows may be fractional); others fill free rows
            used = {row_of(n) for n in col if row_of(n) is not None}
            free = 0
            for n in col:
                row = row_of(n)
                if row is None:
                    while free in used:
                        free += 1
                    row = free
                    used.add(free)
                pos[str(n.get("id") or "")] = (float(c), float(row))
        else:
            for ri, n in enumerate(col):
                pos[str(n.get("id") or "")] = (float(c), ri - (len(col) - 1) / 2.0)
    return nodes, edges, back, pos, cols, curved


def _crossings(s: dict) -> list[tuple[str, str]]:
    nodes, edges, back, pos, _, curved = _flow_layout(s)
    cycle = _is_cycle(s)
    seen: set[tuple[str, str]] = set()
    segs = []
    for idx, (a, b) in enumerate(edges):
        # an edge the author bent ("curve") is routed by hand; off a cycle, back edges and reverse pairs are
        # drawn curved; on a cycle every edge is a gently bowed chord, the closing back edge included
        if idx in curved or a == b or (b, a) in seen or (not cycle and idx in back):
            seen.add((a, b))
            continue
        seen.add((a, b))
        segs.append((a, b, pos[a], pos[b]))

    def orient(p, q, r) -> float:
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])

    out = []
    for i in range(len(segs)):
        for j in range(i + 1, len(segs)):
            a1, b1, p1, q1 = segs[i]
            a2, b2, p2, q2 = segs[j]
            if len({a1, b1, a2, b2}) < 4:
                continue
            d1, d2 = orient(p1, q1, p2), orient(p1, q1, q2)
            d3, d4 = orient(p2, q2, p1), orient(p2, q2, q1)
            if d1 * d2 < 0 and d3 * d4 < 0:
                out.append((f"{a1}>{b1}", f"{a2}>{b2}"))
    return out


def _chars_for(box_w: float, px: float = 7.6, pad: float = 34.0) -> int:
    """Longest label (plain characters) that fits a box of box_w pixels; 0 when shortening cannot help
    because even the minimum box (92px, viz.js) is wider than box_w."""
    if box_w < 92.0:
        return 0
    return int((box_w - pad) // px)


def _widest(nodes: list[dict]) -> str:
    best = max(nodes, key=_node_w, default={})
    lab = str(best.get("label") or "")
    if _text_w(best.get("sub"), 7.6) > _text_w(lab, 7.6):
        lab = str(best.get("sub") or "")
    return f"'{excerpt(lab, 6)}', {_plain_len(lab)} characters"


def _node_h(n: dict) -> float:
    return _node_w(n) if n.get("shape") == "circle" else (60.0 if n.get("sub") else 44.0)


def _wide_cycle(o: _Out, i: int, s: dict, nodes: list[dict], pos: dict) -> None:
    """viz.js cycle: radius from the widest node and the longest edge label, so the circle grows with both."""
    lab_w = 0.0
    for e in s.get("edges") or []:
        lab = e.partition(":")[2] if isinstance(e, str) else (e[2] if isinstance(e, list) and len(e) > 2
                                                              else e.get("label") if isinstance(e, dict) else "")
        lab_w = max(lab_w, _text_w(lab))
    max_w = max(_node_w(n) for n in nodes)
    max_h = max(_node_h(n) for n in nodes)
    span = max(max_w, max_h) + max(34.0, lab_w + 36.0 if lab_w else 0.0)
    r = max(90.0, span / (2 * math.sin(math.pi / len(nodes))))
    xs, ys = [], []
    for n in nodes:
        x, y = pos[str(n.get("id") or "")]
        xs += [x * r - _node_w(n) / 2, x * r + _node_w(n) / 2]
        ys += [y * r - _node_h(n) / 2, y * r + _node_h(n) / 2]
    w, h = max(xs) - min(xs) + 36.0, max(ys) - min(ys) + 36.0
    if w > VIZ_MAX_W or h > VIZ_MAX_H:
        big = f"~{int(round(w))}×{int(round(h))}px (max ~{VIZ_MAX_W}×{VIZ_MAX_H}px)"
        o.add("L-VIS-5", f"cycle is {big}: {len(nodes)} nodes on a circle sized by the widest label ({_widest(nodes)})"
              + (" and the longest edge label" if lab_w else ""), i, "nodes",
              fix="shorten node and edge labels, use fewer nodes on the cycle, or drop \"shape\": \"cycle\" to lay it out left to right")


def _wide_figure(o: _Out, i: int, s: dict) -> None:
    """Size warnings that say what to change in the data: label length, count per level, or a split."""
    layout = s.get("layout")
    if layout == "flow":
        nodes, edges, back, pos, cols_map, _ = _flow_layout(s)
        if not nodes:
            return
        if _is_cycle(s):
            _wide_cycle(o, i, s, nodes, pos)
            return
        max_c = max(cols_map) if cols_map else -1
        cols = [cols_map.get(c, []) for c in range(max_c + 1)]
        has_manual = any(isinstance(n.get("at"), list) for n in nodes)
        widest = _widest(nodes)
        if s.get("dir") == "down":
            max_w = max((_node_w(n) for n in nodes), default=92.0)
            max_n = max((len(col) for col in cols), default=0)
            est_w = max_n * (max_w + 28.0) - 28.0 + 36.0
            if est_w > VIZ_MAX_W:
                fit_n = max(1, int((VIZ_MAX_W - 36.0 + 28.0) // (max_w + 28.0)))
                chars = _chars_for((VIZ_MAX_W - 36.0 + 28.0) / max(1, max_n) - 28.0)
                o.add("L-VIS-5", f"flow is ~{int(round(est_w))}px wide (max ~{VIZ_MAX_W}px): {max_n} nodes side by side in one "
                      f"stage, each as wide as the widest label ({widest})", i, "nodes",
                      fix=(f"shorten labels to at most {chars} characters, or " if chars >= 4 else "")
                      + f"put at most {fit_n} nodes in one stage")
            est_h = len(cols) * 90.0 - 46.0 + 36.0
            if est_h > VIZ_MAX_H:
                fit = int((VIZ_MAX_H - 36.0 + 46.0) // 90.0)
                o.add("L-VIS-5", f"flow has {len(cols)} stages top to bottom (~{int(round(est_h))}px tall, max ~{VIZ_MAX_H}px)",
                      i, "nodes", fix=f"use at most {fit} stages with \"dir\": \"down\", drop \"dir\" to run left to right, "
                      "or split the flow over two slides")
            return
        gap = 78.0 if _flow_has_labels(s.get("edges")) else 56.0
        pad = 18.0
        col_w = [max([92.0] + [_node_w(n) for n in col]) for col in cols]
        if not col_w:
            return
        if has_manual:
            est_w = pad * 2 + sum(col_w) + max(0, len(col_w) - 1) * gap
            if est_w > VIZ_MAX_W:
                chars = _chars_for((VIZ_MAX_W - pad * 2 - (len(col_w) - 1) * gap) / len(col_w))
                o.add("L-VIS-5", f"flow with manual 'at' positions is ~{int(round(est_w))}px wide (max ~{VIZ_MAX_W}px): "
                      f"{len(col_w)} columns, widest label {widest}", i, "nodes",
                      fix=(f"shorten labels to at most {chars} characters, " if chars >= 4 else "")
                      + "use fewer 'at' columns, or \"dir\": \"down\"")
            return
        rows, cur = 1, pad * 2 + col_w[0]
        for w in col_w[1:]:
            if cur + gap + w <= VIZ_MAX_W:
                cur += gap + w
            else:
                rows += 1
                cur = pad * 2 + w
        if rows > VIZ_MAX_FLOW_ROWS:
            per_row = max(1, int((VIZ_MAX_W - pad * 2 + gap) // (max(col_w) + gap)))
            need = -(-len(col_w) // VIZ_MAX_FLOW_ROWS)  # stages per row to fit in the allowed rows
            chars = _chars_for((VIZ_MAX_W - pad * 2 - (need - 1) * gap) / need)
            o.add("L-VIS-5", f"flow would wrap onto {rows} rows (max {VIZ_MAX_FLOW_ROWS}): {len(col_w)} stages, each as wide "
                  f"as its widest label (widest {widest})", i, "nodes",
                  fix=(f"shorten labels to at most {chars} characters, " if chars >= 4 else "")
                  + f"use at most {per_row * VIZ_MAX_FLOW_ROWS} stages, or split the flow over two slides")
    elif layout == "tree":
        leaves, max_w = 0, 0.0
        labels: list[dict] = []

        def walk(t) -> None:
            nonlocal leaves, max_w
            if isinstance(t, str):
                node, kids = {"label": t, "shape": s.get("shape")}, []
            elif isinstance(t, list) and t:
                node, kids = {"label": str(t[0]), "shape": s.get("shape")}, t[1:]
            elif isinstance(t, dict):
                node, kids = {"label": t.get("label"), "sub": t.get("sub"), "shape": s.get("shape")}, t.get("children") or []
            else:
                return
            labels.append(node)
            max_w = max(max_w, _node_w(node))
            if not kids:
                leaves += 1
            for k in kids:
                walk(k)

        walk(s.get("root"))
        est_w = max(1, leaves) * (max_w + 18.0) + 32.0
        if est_w > VIZ_MAX_W:
            fit_leaves = max(1, int((VIZ_MAX_W - 32.0) // (max_w + 18.0)))
            chars = _chars_for((VIZ_MAX_W - 32.0) / max(1, leaves) - 18.0)
            o.add("L-VIS-5", f"tree is ~{int(round(est_w))}px wide (max ~{VIZ_MAX_W}px): the widest label ({_widest(labels)}) "
                  f"sets every leaf's width, and there are {leaves} leaves", i, "root",
                  fix=(f"shorten labels to at most {chars} characters, or " if chars >= 4 else "")
                  + f"use at most {fit_leaves} leaves (bottom-level nodes); else split the tree over two slides")
    elif layout == "grid":
        grids = s.get("grids") or [{"cells": s.get("cells") or [], "label": s.get("label"), "op": s.get("op"),
                                    "rowLabels": s.get("rowLabels"), "colLabels": s.get("colLabels")}]
        g0_rows = grids[0].get("cells") or []
        g0_cols = max([len(grids[0].get("colLabels") or [])] + [len(r) for r in g0_rows], default=0)
        size = float(s.get("cell") or (56 if len(grids) == 1 and len(g0_rows) <= 3 and g0_cols <= 3 else 40))
        total_cols, est_w, widest_cell = 0, 32.0, ""
        for idx, g in enumerate(grids):
            rows = g.get("cells") or []
            r_labs, c_labs = g.get("rowLabels") or [], g.get("colLabels") or []
            cols = max([len(c_labs)] + [len(r) for r in rows], default=0)
            total_cols += cols
            wide = size
            for r in rows:
                for v in r:
                    w = _text_w("" if v is None else v, 7.6) + 14.0
                    if w > wide:
                        wide, widest_cell = w, str(v)
            for lbl in c_labs:
                w = _text_w("" if lbl is None else lbl, 6.8) + 12.0
                if w > wide:
                    wide, widest_cell = w, str(lbl)
            rlw = (max((_text_w("" if lbl is None else lbl, 6.8) for lbl in r_labs), default=0.0) + 12.0) if r_labs else 0.0
            op = g.get("op")
            if op:
                est_w += max(34.0, _text_w(str(op), 7.6) + 18.0) if "$" in str(op) else 34.0
            lbl_w = _text_w(g.get("label"), 7.6) if g.get("label") else 0.0
            est_w += max(rlw + cols * wide, lbl_w)
            if idx > 0:
                est_w += 18.0
        if est_w > VIZ_MAX_W:
            fit_cols = max(1, int(total_cols * VIZ_MAX_W // est_w))
            cause = (f"every column is as wide as the widest cell or column label ('{excerpt(widest_cell, 6)}', "
                     f"{_plain_len(widest_cell)} characters)") if widest_cell else f"{total_cols} columns of {int(size)}px"
            o.add("L-VIS-5", f"grid is ~{int(round(est_w))}px wide (max ~{VIZ_MAX_W}px) with {total_cols} columns: {cause}",
                  i, "cells", fix=("shorten cell values and column labels (round numbers, use symbols), " if widest_cell else "")
                  + f"use at most {fit_cols} columns in total"
                  + (", or put the grids on separate slides" if len(grids) > 1 else ", or set a smaller \"cell\""))


def _visual_labels(s: dict, raw: bool = False) -> list[str]:
    layout = s.get("layout")
    labs: list = []
    if layout == "plot":
        labs += [s.get("xlabel"), s.get("ylabel")]
        for key in ("curves", "areas", "scatter", "lines", "points"):
            labs += [x.get("label") for x in s.get(key) or [] if isinstance(x, dict)]
        labs += [x.get("text") for x in s.get("notes") or [] if isinstance(x, dict)]
    elif layout == "flow":
        labs += [viz_ids.parse_node(n).get("label") for n in s.get("nodes") or []]
        for e in s.get("edges") or []:
            if isinstance(e, str):
                labs.append(e.partition(":")[2])
            elif isinstance(e, list) and len(e) > 2:
                labs.append(e[2])
            elif isinstance(e, dict):
                labs.append(e.get("label"))
    elif layout == "tree":
        def walk(t):
            if isinstance(t, str):
                labs.append(t)
            elif isinstance(t, list) and t:
                labs.append(str(t[0]))
                for k in t[1:]:
                    walk(k)
            elif isinstance(t, dict):
                labs.append(t.get("label"))
                for k in t.get("children") or []:
                    walk(k)
        walk(s.get("root"))
    elif layout == "bars":
        labs += list(s.get("labels") or [])
    elif layout == "layers":
        labs += [x.get("label") for x in s.get("layers") or [] if isinstance(x, dict)]
    elif layout == "grid":
        for g in viz_ids.grid_list(s):
            labs += [g.get("label")] + list(g.get("rowLabels") or []) + list(g.get("colLabels") or [])
        labs.append(s.get("label"))
    elif layout == "diagram":
        labs += [re.sub(r"<[^>]+>", "", t) for t in re.findall(r"<text\b[^>]*>(.*?)</text>", str(s.get("svg") or ""), re.S)]
    elif layout == "figure":
        labs += [m.get("label") for m in s.get("marks") or [] if isinstance(m, dict)]
    out, seen = [], set()
    for lab in labs:
        p = _plain(lab)
        if p and p not in seen:
            seen.add(p)
            out.append(str(lab) if raw else p)
    return out


def _label_keys(raw: str) -> list[str]:
    """Ways prose names a label: in full, without a trailing '(unit)', or by its leading symbol
    ('$E_K \\approx -89$ mV' is named by $E_K$)."""
    keys = [_plain(raw)]
    keys.append(_plain(re.sub(r"\s*\([^()]*\)\s*$", "", raw)))
    m = re.search(r"\$([^$]+)\$", raw)
    if m:
        sym = re.split(r"\\approx|=|<|>|\\le|\\ge|\\sim", m.group(1))[0]
        if sym.strip():
            keys.append(_plain(sym))
    return [k for k in dict.fromkeys(keys) if k]


def _label_hits(labels: list[str], text: str, raw: list[str] | None = None) -> int:
    body = " " + _plain(text) + " "
    keys = [_label_keys(r) for r in raw] if raw is not None else [[lab] for lab in labels]
    return sum(1 for ks in keys if any(re.search(_word_pattern(k), body) for k in ks))


def _step_tokens(o: _Out, i: int, s: dict, known: set[str], strict_captions: bool) -> None:
    """A visual's steps: 'id' reveals, '!id' emphasises for one step; steps accumulate, so '-id' does nothing."""
    for g in s.get("steps") or []:
        for tok in g:
            name = tok[1:] if tok[:1] in "-!" else tok
            if tok[:1] == "-":
                o.add("L-VIS-13", "later steps add to earlier ones; a removed part cannot be shown", i, "steps", tok,
                      "drop the token, or show the change as a second drawing beside the first")
            if s.get("layout") == "grid":
                cells = viz_ids.grid_expand(s, name)
                if not cells or any(c not in known for c in cells):
                    o.add("L-VIS-1", "matches no grid or cell", i, "steps", tok, 'e.g. "in.r1c1", "in.row2", "in.r1c1:r2c2"')
            elif name not in known:
                where = "the SVG" if s.get("layout") == "diagram" else f"this {s.get('layout')} (ids: {', '.join(sorted(known)) or 'none'})"
                o.add("L-VIS-1", f"id is not in {where}", i, "steps", tok, "use one of the ids listed")
    caps = s.get("captions")
    step_count = len(s["steps"]) if s.get("steps") else (viz_ids.auto_step_count(s) if s.get("layout") in viz_ids.KINDS else 1)
    sev = None if strict_captions else "warning"
    if caps is not None and step_count and len(caps) != step_count:
        o.add("L-VIS-2", f"{len(caps)} captions for {step_count} steps", i, "captions", "",
              "one caption per step, saying what that step adds", severity=sev)
    elif strict_captions and caps is not None and any(not str(c or "").strip() for c in caps):
        o.add("L-VIS-2", "a caption is empty; every step needs one", i, "captions", fix="one caption per step")
    elif strict_captions and step_count > 1 and not caps and not str(s.get("caption") or "").strip():
        o.add("L-VIS-2", f"{step_count} steps but no per-step captions beneath the graphic", i, "captions",
              fix='"captions": ["what step 1 adds", "what step 2 adds", …]')


def _visual_numbers(o: _Out, i: int, s: dict, lang: str) -> None:
    layout = s.get("layout")
    if layout == "plot":
        xr, yr = s.get("x"), s.get("y")
        okx = isinstance(xr, list) and len(xr) == 2 and all(isinstance(v, (int, float)) for v in xr)
        oky = isinstance(yr, list) and len(yr) == 2 and all(isinstance(v, (int, float)) for v in yr)

        def inside(v, rng) -> bool:
            return rng[0] - 1e-9 <= v <= rng[1] + 1e-9

        bad = []
        for key in ("points", "notes"):
            for k, p in enumerate(s.get(key) or []):
                at = p.get("at") if isinstance(p, dict) else None
                if isinstance(at, list) and len(at) >= 2 and all(isinstance(v, (int, float)) for v in at[:2]):
                    if (okx and not inside(at[0], xr)) or (oky and not inside(at[1], yr)):
                        bad.append(f"{key}[{k}] at {at[:2]}")
        for k, ln in enumerate(s.get("lines") or []):
            if isinstance(ln, dict):
                if okx and isinstance(ln.get("x"), (int, float)) and not inside(ln["x"], xr):
                    bad.append(f"lines[{k}] x={ln['x']}")
                if oky and isinstance(ln.get("y"), (int, float)) and not inside(ln["y"], yr):
                    bad.append(f"lines[{k}] y={ln['y']}")
        for k, sc in enumerate(s.get("scatter") or []):
            for pt in (sc.get("data") or []) if isinstance(sc, dict) else []:
                if isinstance(pt, list) and len(pt) >= 2 and ((okx and not inside(pt[0], xr)) or (oky and not inside(pt[1], yr))):
                    bad.append(f"scatter[{k}] {pt[:2]}")
                    break
        if bad:
            o.add("L-VIS-7", f"outside the axes x {xr} / y {yr}; it is drawn off the frame", i, bad[0].split(" ")[0],
                  "; ".join(bad[:3]), "widen \"x\"/\"y\" or move the point inside them")
    elif layout == "bars":
        n = len(s.get("values") or [])
        bad = [h for h in s.get("highlight") or [] if isinstance(h, int) and not 1 <= h <= n]
        if bad:
            o.add("L-VIS-8", f"bars are counted from 1 (first bar = 1, last = {n}), as viz.js reads them", i, "highlight",
                  str(bad), (f'"highlight": [{", ".join(str(h + 1) for h in s["highlight"] if isinstance(h, int))}] '
                             "if you counted from 0" if 0 in bad and all(isinstance(h, int) and 0 <= h < n for h in s["highlight"])
                             else f'"highlight": [{min(n, 1)}] … [{n}]'))
    elif layout == "grid":
        _sum_claims(o, i, s, lang)


def _grid_names(g: dict) -> list[str]:
    """How prose names a grid: its id, and a maths symbol leading its label ('$A$: row = to')."""
    names = [str(g.get("id") or "")]
    label = str(g.get("label") or "")
    m = re.match(r"\s*\$([^$]{1,12})\$", label)
    if m:
        names.append(m.group(1).strip())
    title = re.sub(r"^\s*\$[^$]*\$\s*:?\s*", "", label).split(":")[0].strip()
    if len(title) >= 4:
        names.append(title)  # the grid's title, e.g. 'Attention weights'
    return [n for n in names if n]


_MATRIX_NAME = re.compile(r"\$\s*(?:\\mathbf\{)?([A-Z])(?:\})?(?:_\{?\w+\}?)?(?:\^\{?\\?\w+\}?)?\s*\$"
                          r"|\b(?:matrix|of|grid|table|in)\s+([A-Z])\b")


def _names_other_matrix(sentence: str, names: list[str]) -> bool:
    """The sentence names a matrix that is not this grid ('columns of $A$ sum to 1' beside grid B)."""
    own = {n.strip() for n in names}
    for m in _MATRIX_NAME.finditer(sentence):
        sym = m.group(1) or m.group(2)
        if sym and sym not in own:
            return True
    return False


def _names_grid(sentence: str, names: list[str]) -> bool:
    for n in names:
        if re.search(r"\$\s*" + re.escape(n) + r"\s*\$", sentence):
            return True
        if len(n) > 1 and re.search(r"(?<![\w\\])" + re.escape(n) + r"(?!\w)", sentence):
            return True
        if len(n) == 1 and re.search(r"\b(?:of|in|grid|table|matrix)\s+" + re.escape(n) + r"\b", sentence):
            return True
    return False


def _sum_claims(o: _Out, i: int, s: dict, lang: str) -> None:
    """L-VIS-9: a sentence says the rows (or columns) of a grid sum to 1; check that grid along that axis.

    The claim is tied to the grid the sentence names; with several grids and none named it is ambiguous and
    not checked. A negated claim ('not each column') is not a claim."""
    pat = SUM_TO_ONE.get(lang)
    if not pat:
        return
    texts = [str(x) for x in [s.get("lead"), s.get("explain"), s.get("caption"), s.get("takeaway")] +
             list(s.get("captions") or []) if x]
    sentences = [x for t in texts for x in re.split(r"(?<!\d)[.;:!?](?!\d)\s+", t)]
    top_heat = s.get("heat")
    grids = [g for g in viz_ids.grid_list(s) if g.get("heat") or (top_heat and not s.get("grids"))]

    def names_of(g: dict) -> list[str]:  # a single grid takes its label from the slide
        return _grid_names(g if s.get("grids") else dict(g, label=s.get("label")))
    for sent in sentences:
        for m in re.finditer(pat, sent, re.I):
            if re.search(r"\bnot\b|n't\b", m.group("gap"), re.I):
                continue
            axis = "column" if m.group("axis").lower().startswith("col") else "row"
            named = [g for g in grids if _names_grid(sent, names_of(g))]
            # with one grid and no name, the claim is about it only if the sentence names no other matrix
            lone = grids if len(grids) == 1 and not _names_other_matrix(sent, names_of(grids[0])) else []
            targets = named or lone
            for g in targets:
                cells = [r for r in g.get("cells") or [] if isinstance(r, list)]
                lines = cells if axis == "row" else [list(c) for c in zip(*cells)] if cells else []
                for r, line in enumerate(lines):
                    vals = [v for v in line if v is not None]
                    if not vals or not all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in vals):
                        continue
                    tol = max(ROW_SUM_MIN_TOL, ROW_SUM_CELL_TOL * len(vals))
                    if abs(sum(vals) - 1.0) > tol:
                        gid = g.get("id") or "grid"
                        o.add("L-VIS-9", f"the text says each {axis} sums to 1, but {axis} {r + 1} of {gid!r} sums to "
                              f"{round(sum(vals), 4)}", i, f"cells (grid {gid})", str(line),
                              f"recompute the {axis} (in Python) or correct the sentence")
                        return


# ---------------------------------------------------------------- main entry

def check_lesson(data: dict, ctx: Ctx | None = None) -> list[Finding]:
    ctx = ctx or Ctx()
    slides = [s if isinstance(s, dict) else {} for s in data.get("slides", [])]
    o = _Out(slides)
    mode = resolve_lesson_mode(data)
    lang = _lang(data)
    def_depth = default_depth_name(data)
    def_rank = DEPTH_RANK.get(def_depth, 1)
    whole = not ctx.partial

    def visible(s: dict) -> bool:
        return level_rank(s) <= def_rank

    # ---- envelope
    if data.get("mode") is None and data.get("depth") == "deep" and data.get("explain") == "short":
        o.add("L-ENV-1", "depth 'deep' with explain 'short' contradict each other", None, "explain",
              fix='"mode": "learn" for full teaching or "mode": "revise" for compact review')
    if "autoplaySec" in data and mode != "present":
        o.add("L-ENV-2", f"ignored in {mode} mode, where the learner sets the pace", None, "autoplaySec",
              str(data.get("autoplaySec")), 'remove it, or set "mode": "present"')
    teaching = sum(1 for x in slides if x.get("layout") not in STRUCTURAL_OR_CHECK and visible(x))
    not_counted = ("questions (check, recall, opening questions), title, section, objectives and summary do not count "
                   "and have no limit")
    if whole and teaching > MAX_TEACHING:
        o.add("L-SCOPE-1", f"{teaching} teaching slides at default depth (max {MAX_TEACHING}) is more than one sitting; "
              f"{not_counted}", None, "slides",
              fix="split at a section break into two lessons and say so in the handover")
    elif whole and mode == "learn" and teaching > LONG_LESSON:  # slides hidden at default depth are optional material
        o.add("L-SCOPE-2", f"{teaching} teaching slides at default depth is long for one sitting (warning above "
              f"{LONG_LESSON}, error above {MAX_TEACHING}); {not_counted}", None, "slides",
              fix="keep teaching every page inside the requested range and keep the questions; move optional material "
              "to `more` or `level: deep`; if the topic is too big, propose a split in the handover rather than "
              "dropping pages or questions silently")
    macros = data.get("macros") or {}
    if whole and isinstance(macros, dict) and macros:
        buf: list[str] = []
        _collect_strings(slides, buf)
        blob = "\n".join(buf)
        for name in macros:
            if not re.search(re.escape(str(name)) + r"(?![A-Za-z])", blob):
                o.add("L-MAC-1", "defined but never used", None, "macros", str(name), "remove it from macros")

    grounding = data.get("grounding")
    strict, bridged = grounding == "strict", grounding == "bridged"
    sources = data.get("sources") or []
    source_ids = [str(x.get("id")) for x in sources if isinstance(x, dict) and x.get("id")]
    if (strict or bridged) and not sources:
        o.add("L-GND-1", "a grounded lesson lists the material it is built from", None, "sources",
              fix='"sources": [{"id": "L3", "title": "Lecture 3", "file": "sources/L03.pdf"}]')

    # ---- ids, pre / resolves / tests
    ids: dict[str, int] = {}
    for i, s in enumerate(slides):
        sid = s.get("id")
        if isinstance(sid, str) and sid:
            if sid in ids:
                o.add("L-ID-1", f"also used by slide {ids[sid] + 1}", i, "id", sid, f'"id": "{sid}-2"')
            else:
                ids[sid] = i
    pre_slides = [i for i, s in enumerate(slides) if s.get("pre") is True]
    for i in pre_slides:
        s = slides[i]
        if s.get("layout") not in ("check", "recall"):
            o.add("L-PRE-4", f"pre on a {s.get('layout')} slide", i, "pre", fix="move the opening question to a check or recall slide")
            continue
        if not s.get("id"):
            o.add("L-PRE-1", "an opening question needs an id so a later slide can resolve it", i, "id",
                  fix='"id": "pre-slope", and "resolves": "pre-slope" on the slide that states the answer')
            continue
        resolvers = [j for j, t in enumerate(slides) if t.get("resolves") == s["id"]]
        if len(resolvers) > 1:
            o.add("L-PRE-1", f"resolved by slides {', '.join(str(j + 1) for j in resolvers)}; exactly one may", i, "id",
                  s["id"], "keep resolves on the one slide that states the answer")
        elif not resolvers and whole:
            o.add("L-PRE-1", "no later slide states the answer", i, "id", s["id"],
                  f'"resolves": "{s["id"]}" on the slide that gives the answer')
    for j, t in enumerate(slides):
        target = t.get("resolves")
        if target is None:
            continue
        k = ids.get(target)
        if k is None or slides[k].get("pre") is not True:
            o.add("L-PRE-2", "names no pre question", j, "resolves", str(target),
                  'point at the id of a check/recall slide with "pre": true')
        elif k >= j:
            o.add("L-PRE-2", f"the pre question is slide {k + 1}, which comes after this answer", j, "resolves", str(target),
                  "move the pre question before the slide that resolves it")
        elif not visible(t):
            o.add("L-PRE-3", f"hidden at default depth '{def_depth}', so the learner never sees the answer", j, "resolves",
                  str(target), "remove 'level' from this slide or resolve the question on a core slide")
        else:
            missed = _unanswered_options(slides[k], t, lang)
            if missed:
                o.add("L-PRE-5", f"the answer to the opening question (slide {k + 1}) does not touch "
                      f"{'this wrong option' if len(missed) == 1 else 'these wrong options'}", j, "resolves",
                      "; ".join(excerpt(x, 8) for x in missed), "say in one clause each why the other options fail")
    for i, s in enumerate(slides):
        for tid in s.get("tests") or []:
            k = ids.get(tid)
            if k is None:
                o.add("L-TST-1", "no slide has this id", i, "tests", str(tid), '"tests": ["<id of an earlier slide>"]')
            elif k >= i:
                o.add("L-TST-1", f"slide {k + 1} comes after this item, so it tests untaught content", i, "tests", str(tid),
                      "test only earlier slides, or move this item later")
            elif not visible(slides[k]):
                o.add("L-TST-1", f"slide {k + 1} is hidden at default depth '{def_depth}'", i, "tests", str(tid),
                      "test a core slide, or remove 'level' from the tested slide")

    # ---- blocks that are taught but never practised afterwards
    has_checks = any(x.get("layout") in ("check", "recall") and x.get("pre") is not True for x in slides)
    if whole and (has_checks or any(x.get("tests") for x in slides)):
        tested = tested_by(slides)
        for i, s in enumerate(slides):
            worked = s.get("layout") == "steps" and s.get("result")
            if not visible(s) or not (s.get("layout") == "pitfall" or worked) or tested.get(i):
                continue
            what = "the misconception on this pitfall" if s.get("layout") == "pitfall" else "this worked example"
            sid = s.get("id")
            o.add("L-TST-2", f"{what} is never practised: no later check or recall lists "
                  f"{repr(sid) if sid else 'it'} in its `tests`" + ("" if s.get("layout") == "pitfall" else ", and no row has a `predict`"),
                  i, "tests", "",
                  ("" if sid else 'give this slide an "id", then ')
                  + "add its id to the `tests` of the check that practises it, or add a check "
                  "(questions do not count against the slide budget)")

    # ---- per slide
    pitfalls: list[int] = []
    check_keys: list[tuple[int, int, int]] = []
    for i, s in enumerate(slides):
        layout = s.get("layout")
        src = str(s.get("src") or "").strip()
        blank_src = " (the scaffold's empty src placeholder is still to be filled in)" if "src" in s and not src else ""

        # `notes` is the presenter-notes string, except on plot where viz.js draws notes[] = [{at, text}]
        if isinstance(s.get("notes"), list) and layout != "plot":
            o.add("SCHEMA", "notes is the presenter-notes text here; a list of {at, text} annotations exists only on plot",
                  i, "notes", fix='"notes": "What to say on this slide."')
        _calc_lines(o, i, s)
        if layout in ("check", "recall") and not str(s.get("title") or "").strip():
            o.add("L-QZ-12", "without a title the outline and the slide list show the whole question", i, "title",
                  excerpt(s.get("question") or s.get("prompt")),
                  '"title": "<2-5 words naming the case, not the answer>"')

        if strict:
            if s.get("grounded") is False:
                o.add("L-GND-2", "strict lessons carry only material from the sources", i, "grounded",
                      fix="omit the added content, or switch strict_only off")
            if str(s.get("bridge") or "").strip():
                o.add("L-GND-3", "strict lessons carry no gap-fills", i, "bridge", excerpt(s.get("bridge")),
                      fix="omit it and name the undefined term in the handover, or switch strict_only off")
            if layout not in NO_SRC_NEEDED and not src:
                o.add("L-GND-4", "a strict lesson cites the material behind every slide" + blank_src, i, "src", fix='"src": "L3 p.12"')
            if layout == "steps" and any(isinstance(r, dict) and r.get("grounded") is False for r in s.get("steps", [])):
                o.add("L-GND-2", "a step row is marked grounded: false", i, "steps", fix="drop the row or switch strict_only off")
        elif bridged:
            if layout not in NO_SRC_NEEDED and s.get("grounded") is not False and not src:
                o.add("L-GND-4", "a grounded slide cites where it comes from" + blank_src, i, "src",
                      fix='"src": "L3 p.12", or "grounded": false if the whole slide is added background')
        if src and source_ids and not any(part.strip().split(" ")[0] in source_ids for part in src.split(";")):
            o.add("L-GND-5", f"listed source ids: {', '.join(source_ids)}", i, "src", src, f'"src": "{source_ids[0]} p.1"')

        # check / recall
        if layout == "check":
            opts = [str(x) for x in s.get("options", [])]
            n = len(opts)
            ans = s.get("answer")
            key_ok = isinstance(ans, int) and 0 <= ans < n
            if isinstance(ans, int) and ans >= n:
                o.add("L-QZ-1", f"index {ans} is out of range for {n} options (counting from 0)", i, "answer", str(ans),
                      f'"answer": {max(0, n - 1)}')
            seen_opts: dict[str, int] = {}
            for k, opt in enumerate(opts):
                key = _plain(opt)
                if key in seen_opts:
                    o.add("L-QZ-2", f"options {seen_opts[key] + 1} and {k + 1} are the same", i, f"options[{k}]", excerpt(opt),
                          "make every option a distinct, plausible error")
                else:
                    seen_opts[key] = k
            if lang in ALL_ABOVE:
                for k, opt in enumerate(opts):
                    if re.search(ALL_ABOVE[lang], opt, re.I):
                        o.add("L-QZ-3", "'all of the above' rewards partial knowledge", i, f"options[{k}]", excerpt(opt),
                              "replace it with a distractor tied to a named error")
            if key_ok and lang in NONE_ABOVE and re.search(NONE_ABOVE[lang], opts[ans], re.I):
                o.add("L-QZ-4", "'none of the above' as the key tests nothing", i, f"options[{ans}]", excerpt(opts[ans]),
                      "state the correct answer as the key; 'none of the above' may only be a distractor")
            fb = s.get("feedback")
            if isinstance(fb, list) and len(fb) != n:
                o.add("L-QZ-5", f"{len(fb)} feedback entries for {n} options", i, "feedback", fix="one entry per option, in option order")
            if mode != "present" and s.get("pre") is not True and not str(s.get("explain") or "").strip():
                o.add("L-QZ-6", "after answering, the learner needs why the key holds and why the others fail", i, "explain",
                      fix='"explain": "B holds because …; A confuses …; C forgets …"')
            # an opening question deliberately offers tempting beliefs: option-style lints (QZ-7, 9, 10, 11) skip it
            opening = s.get("pre") is True
            if key_ok and n >= 2 and mode != "present" and not opening:
                lens = [_rendered_len(x) for x in opts]
                others = sorted((ln for k, ln in enumerate(lens) if k != ans), reverse=True)
                if lens[ans] >= KEY_LEN_FLOOR and others[0] <= KEY_LEN_RATIO * lens[ans]:
                    o.add("L-QZ-7", f"the key ({lens[ans]} characters) is the longest; the next is {others[0]}; length gives it away",
                          i, f"options[{ans}]", excerpt(opts[ans]), "shorten the key or lengthen the distractors to similar size")
            if lang in NEGATIVE_STEM:
                q = str(s.get("question") or "")
                m = re.search(NEGATIVE_STEM[lang], q, re.I | re.S)
                if m:
                    w = m.group(1)
                    emph = w.isupper() or re.search(r"\*{1,2}" + re.escape(w) + r"\*{1,2}", q, re.I)
                    if not emph:
                        o.add("L-QZ-8", "a negative stem is misread unless the negation stands out", i, "question",
                              around(q, m.start(1), m.end(1)), f"write **{w}** or {w.upper()}")
            if lang in ABSOLUTE and not opening:
                for k, opt in enumerate(opts):
                    m = re.search(ABSOLUTE[lang], opt, re.I)
                    if m:
                        o.add("L-QZ-9", f"'{m.group(1)}' marks an option as false for test-wise learners", i, f"options[{k}]",
                              excerpt(opt), "state the condition instead of an absolute")
                        break
            nums = [_as_number(x) for x in opts]
            if not opening and n >= 3 and all(v is not None for v in nums) and nums != sorted(nums) and nums != sorted(nums, reverse=True):
                o.add("L-QZ-10", "numeric options read faster in order", i, "options", ", ".join(opts),
                      "sort the options and move answer to the key's new index")
            if key_ok and not opening:
                check_keys.append((i, ans, n))
        if layout == "pitfall":
            pitfalls.append(i)
            if str(s.get("ask") or "").strip() and not str(s.get("why") or "").strip():
                o.add("L-PIT-3", "the learner answers ask, then why shows the reason; why is missing", i, "ask",
                      excerpt(s.get("ask")), '"why": "It fails because …"')

        # visuals
        known: set[str] | None = None
        if layout == "diagram":
            svg = str(s.get("svg", ""))
            if not svg.lstrip().startswith("<svg"):
                o.add("L-VIS-10", "the drawing must be one <svg> element", i, "svg", excerpt(svg, 6), "<svg viewBox='0 0 400 200' …>…</svg>")
            if re.search(r"<script|\bon\w+\s*=", svg, re.I):
                o.add("L-VIS-11", "they are removed when the page is built", i, "svg", fix="drop scripts and on…= handlers")
            known = set(re.findall(r"""\bid\s*=\s*["']([^"']+)["']""", svg))
        elif layout in viz_ids.KINDS:
            known, problems = viz_ids.ids(s)
            for msg in problems:
                o.add("L-VIS-3", msg, i, layout, fix="see the component's section in the visual-lesson components reference")
            if layout == "flow":
                nodes = [viz_ids.parse_node(n) for n in s.get("nodes") or []]
                edges = viz_ids.parse_edges(s.get("edges"))
                if len(nodes) >= 2 and edges:
                    connected = {a for a, b in edges} | {b for a, b in edges}
                    for nd in nodes:
                        nid = str(nd.get("id") or "")
                        if nid and nid not in connected:
                            o.add("L-VIS-4", "a node without edges is not part of the mechanism", i, "nodes", nid,
                                  "connect it with an edge or remove it")
                cross = _crossings(s)
                if len(cross) > MAX_CROSSINGS:
                    o.add("L-VIS-6", f"{len(cross)} edge crossing(s) after layout make the flow hard to follow", i, "edges",
                          "; ".join(f"{a} × {b}" for a, b in cross[:3]),
                          "reorder the nodes so each edge joins neighbours on the circle, or bend one edge with \"curve\""
                          if _is_cycle(s) else 'reorder nodes with "at": [column, row] so edges do not cross')
            _wide_figure(o, i, s)
            _visual_numbers(o, i, s, lang)
        if known is not None:
            _step_tokens(o, i, s, known, strict_captions=(mode == "learn"))

        if layout == "code":
            lines = len(str(s.get("code", "")).splitlines())
            for g in s.get("highlight", []):
                for ln in g:
                    if ln < 1 or ln > lines:
                        o.add("L-VIS-8", f"highlight line {ln} outside 1..{lines}", i, "highlight", str(ln), f"[[1, {lines}]]")
            if isinstance(s.get("explain"), str):
                o.add("L-TCH-7", "on a code slide explain lists one comment per highlight step", i, "explain",
                      excerpt(s.get("explain")), '"explain": ["step 1 comment", …], "about": "overall prose"')

        if layout == "table":
            width = len(s.get("columns") or (s.get("rows") or [[]])[0])
            for k, row in enumerate(s.get("rows", [])):
                if len(row) != width:
                    o.add("L-TAB-1", f"row {k + 1} has {len(row)} cells, expected {width}", i, f"rows[{k}]", fix="pad or merge cells")

        if layout == "figure":
            for k, m in enumerate(s.get("marks", [])):
                if m.get("x", 0) + m.get("w", 0) > 100.5 or m.get("y", 0) + m.get("h", 0) > 100.5:
                    o.add("L-VIS-12", "x + w and y + h are percentages of the image and must stay within 100", i,
                          f"marks[{k}]", fix='"x": 10, "w": 35')
                if mode == "learn" and not str(m.get("text") or "").strip():
                    o.add("L-VIS-12", "a spotlighted region needs a text callout", i, f"marks[{k}].text",
                          fix='"text": "This region …"')
            caps, n_marks = s.get("captions"), len(s.get("marks") or [])
            if isinstance(caps, list) and caps and len(caps) not in (n_marks, n_marks + 1):
                o.add("L-VIS-14", f"{len(caps)} captions for {n_marks} marks: the page reads captions[0] as the whole figure "
                      f"and captions[k] as mark k, so {'the extra captions are never shown' if len(caps) > n_marks + 1 else 'the marks after the last caption show only their own label and text'}",
                      i, "captions", fix=f"give {n_marks + 1} captions: one for the whole figure, then one per mark")
            if mode == "learn" and not s.get("marks") and not str(s.get("caption") or (s.get("captions") or [""])[0] or "").strip():
                o.add("L-VIS-12", "a figure needs a caption or marks with text", i, "caption", fix='"caption": "What the figure shows …"')

        if layout in ("points", "summary", "objectives"):
            pts = s.get("points", [])
            if layout == "points" and len(pts) > MAX_POINTS:
                o.add("L-TCH-6", f"{len(pts)} points on one slide (max ~{MAX_POINTS})", i, "points", fix="split the slide")
            long_k = next((k for k, x in enumerate(pts) if len(str(x.get("text", "")) if isinstance(x, dict) else str(x)) > LONG_POINT), None)
            if long_k is not None:
                x = pts[long_k]
                o.add("L-TCH-6", f"a point longer than {LONG_POINT} characters", i, f"points[{long_k}]",
                      excerpt(x.get("text") if isinstance(x, dict) else x), "keep the claim short; move the reasoning into detail or explain")
            if layout == "points" and mode == "learn":
                missing = [str(k + 1) for k, item in enumerate(pts) if not (isinstance(item, dict) and str(item.get("detail") or "").strip())]
                if missing:
                    o.add("L-TCH-3", f"points {', '.join(missing)} lack detail", i, "points",
                          fix='{"text": "claim", "detail": "why it holds"}')

        if layout == "steps":
            rows = s.get("steps") or []
            if mode == "learn":  # a why belongs where a principle is applied, not on routine algebra
                math_rows = [r for r in rows if isinstance(r, dict) and str(r.get("math") or "").strip()]
                if math_rows and not any(str(r.get("why") or "").strip() for r in math_rows):
                    o.add("L-STP-1", f"{len(math_rows)} row(s) with maths and not one says why", i, "steps",
                          fix='add "why" to the row(s) where a rule or principle is applied; routine algebra needs none')
            for k, row in enumerate(rows):
                if not isinstance(row, dict):
                    continue
                if mode != "present" and str(row.get("predict") or "").strip() and \
                        not (str(row.get("math") or "").strip() or str(row.get("why") or "").strip()):
                    o.add("L-STP-3", "predict hides this row's math and why until the next press, and the row has neither, "
                          "so that press reveals nothing", i, f"steps[{k}].predict", excerpt(row.get("predict")),
                          "put the row's result in math or why; text only sets up the step")
                why = row.get("why")
                if mode != "present" and str(why or "").strip() and (_near(why, row.get("text")) or _near(why, row.get("math"))):
                    o.add("L-FN-2", "why should give the reason for the step, not restate it", i, f"steps[{k}].why", excerpt(why),
                          '"why": "the power rule with n = 2"')
            if visible(s):
                hidden_rows = [(k + 1, row.get("level")) for k, row in enumerate(rows) if isinstance(row, dict) and level_rank(row) > def_rank]
                if hidden_rows:
                    first_hidden, hidden_lvl = hidden_rows[0]
                    prose = [str(s.get(k) or "") for k in ("lead", "explain", "bridge", "intuition", "takeaway", "result")]
                    for row in rows:
                        if isinstance(row, dict) and level_rank(row) <= def_rank:
                            prose.extend([str(row.get("text") or ""), str(row.get("why") or "")])
                    bad: list[int] = []
                    for m in STEP_NUM_REF.finditer("\n".join(prose)):
                        for raw in re.findall(r"\d+", m.group(1)):
                            if int(raw) >= first_hidden and int(raw) not in bad:
                                bad.append(int(raw))
                    if bad:
                        o.add("L-STP-2", f"step {first_hidden} is level '{hidden_lvl}', so line/step {', '.join(map(str, bad))} "
                              f"vanishes or renumbers at default depth '{def_depth}'", i, "explain", "",
                              "remove 'level' from core rows or avoid hard-coded line numbers")

        # meta-reporting (English, German and Arabic phrases)
        if mode != "present":
            for path, phrase, verb in find_meta_phrases(s, lang):
                o.add("L-META-1" if verb else "L-META-2",
                      "narrates the document instead of teaching the subject" if verb else "points at the document, not the subject",
                      i, path, phrase, "teach it directly ('you'); badge undefined handout terms with bridge")

        # slide face: a long title and a crowded face both fail a glance at the slide
        if layout not in STRUCTURAL_OR_CHECK and visible(s):
            tw = len(MATH_SEG.sub(" ", str(s.get("title") or "")).split())
            if tw > MAX_TITLE_WORDS:
                o.add("L-TCH-9", f"the title has {tw} words outside maths (max {MAX_TITLE_WORDS}); it competes with the slide body",
                      i, "title", excerpt(s.get("title"), 8), f"state the claim in at most {MAX_TITLE_WORDS} words; move the rest into the lead")
            if mode in ("learn", "revise"):
                fw = face_words(s, def_rank)
                if fw > DENSE_SLIDE:
                    o.add("L-TCH-8", f"{fw} words on the slide face at default depth (warning above {DENSE_SLIDE}); "
                          "too much to take in at a glance", i, "", "",
                          "split it into two slides at a natural break (a teaching slide costs budget, a question does not) "
                          "or move side detail into `more`")

        # teaching text
        if layout not in STRUCTURAL_OR_CHECK and mode != "present":
            title = str(s.get("title") or "").strip()
            if layout not in ("definition", "quote") and title and "$" not in title and len(title.split()) == 1:
                o.add("L-TCH-5", "a bare topic label; a full-sentence claim says what to learn", i, "title", title,
                      '"title": "Eigenvectors are the directions a matrix only stretches"')
            body_field = "body" if layout == "text" else ("about" if layout == "code" else "explain")
            body = str(s.get(body_field) or "").strip()
            if mode == "learn" and not str(s.get("lead") or "").strip():
                o.add("L-TCH-1", f"a {layout} slide needs a lead linking it to the previous slide", i, "lead",
                      fix='"lead": "With X in hand, you can now …"')
            if not body:
                o.add("L-TCH-2", f"a {layout} slide needs {body_field}: what a lecturer would say here", i, body_field,
                      fix=f'"{body_field}": "Read the … as …; this matters because …"')
            words = explanation_words(s)
            floor = NEAR_EMPTY.get(mode, 0)
            if words < floor:
                o.add("L-TCH-4", f"only {words} words explain this slide; it cannot teach alone", i, body_field, excerpt(body),
                      "say what the slide shows, why it holds, and how it links to the example")
            # function gates
            if layout in VISUAL_LAYOUTS and body:
                labels = _visual_labels(s)
                if len(labels) >= 2 and _label_hits(labels, body, _visual_labels(s, raw=True)) < 2:
                    o.add("L-FN-1", "explain should walk through the visual by its own labels (at least two)", i, body_field,
                          excerpt(body), "name the parts as labelled: " + ", ".join(labels[:3]))
            lead = s.get("lead")
            if str(lead or "").strip():
                prev = slides[i - 1] if i > 0 else {}
                if _near(lead, prev.get("takeaway")):
                    o.add("L-FN-3", "lead repeats the previous takeaway instead of linking forward", i, "lead", excerpt(lead),
                          '"lead": "Because …, the next question is …"')
                elif _near(lead, title):
                    o.add("L-FN-3", "lead repeats the title instead of linking from the previous slide", i, "lead", excerpt(lead),
                          '"lead": "Because …, the next question is …"')
            tk = s.get("takeaway")
            rep = "a near-copy" if str(tk or "").strip() and _near(tk, title) else takeaway_repeats_title(title, tk, lang)
            if rep:
                o.add("L-FN-4", f"the takeaway repeats the title ({rep})", i, "takeaway", excerpt(tk),
                      "the takeaway states the consequence or the point to remember, not the claim again")

    # ---- lesson-level
    if whole and len(check_keys) >= KEY_POS_MIN_CHECKS and len({a for _, a, _ in check_keys}) == 1:
        pos = check_keys[0][1]
        o.add("L-QZ-11", f"the key is option {chr(65 + pos)} in all {len(check_keys)} checks", None, "answer",
              fix="vary the key position")
    for n, i in enumerate(pitfalls):
        before = [s for s in slides[:i] if s.get("layout") not in STRUCTURAL_OR_CHECK | {"pitfall"}]
        if not before:
            o.add("L-PIT-1", "a misconception is refuted after the correct case is taught", i, "",
                  fix="move the pitfall after the slide that teaches the correct rule")
        if whole and n == MAX_PITFALLS:
            o.add("L-PIT-2", f"{len(pitfalls)} pitfalls; more than {MAX_PITFALLS} dilutes them", i, "",
                  fix="keep the most common errors, and keep each pitfall to one belief")
    if whole and mode != "present":
        _retrieval(o, slides, visible)
    if mode != "present":
        _terms(o, slides, visible, def_depth, def_rank, lang)
    _coverage(o, data, slides, source_ids, mode, whole, ctx)
    _grounding(o, data, slides, ctx, lang)
    _math(o, data)
    return o.items


_STOP = {
    "en": set("that this with from into than then they them their there these those what which when where while have "
              "been were will would could should about after before because only also just more most less least very "
              "each every some many much such does done your yours over under same other another".split()),
    "de": set("dass diese dieser dieses einer eines einem einen nicht auch noch nach wenn weil oder aber sind wird "
              "werden wurde haben hatte immer schon mehr weniger sehr jede jeder jedes".split()),
    "ar": set("الذي التي الذين هذا هذه ذلك تلك عندما حيث لكن أيضا فقط كل بعض أكثر أقل".split()),
}


def _singular(w: str) -> str:
    if w.endswith("ies"):
        return w[:-3] + "y"
    if w.endswith(("sses", "xes", "zes", "ches", "shes")):
        return w[:-2]
    if w.endswith("s") and not w.endswith(("ss", "us", "is")):
        return w[:-1]
    return w


def _content_keys(text: str, lang: str) -> set[str]:
    """Content words of a text as loose keys: lower-cased, maths and markup dropped, Arabic proclitics stripped,
    English plurals singular ('copies' meets 'copy', 'ideas' meets 'idea'), cut to five letters so 'saturates' and
    'saturation' meet. Words of three letters or fewer are dropped in every language."""
    t = MATH_SEG.sub(" ", str(text or "")).lower()
    out = set()
    for w in re.findall(r"[^\W\d_]+", t):
        if lang == "ar":
            w = re.sub(r"^(?:وال|بال|فال|كال|لل|ال|و|ف|ب)(?=\w{3})", "", w)
        if len(w) < 4 or w in _STOP.get(lang, _STOP["en"]):
            continue
        if lang == "en" and len(w) > 4:
            w = _singular(w)
        out.add(w[:5])
    return out


def takeaway_repeats_title(title, takeaway, lang: str) -> str:
    """'' unless the takeaway restates the title: at least TAKEAWAY_IN_TITLE of its content words are in the title,
    or no more than TAKEAWAY_NEW are new and more of them are shared than new (so a short takeaway that shares one
    word with the title but says something else passes). Otherwise a short account of the overlap."""
    t, k = _content_keys(title, lang), _content_keys(takeaway, lang)
    if not k or not t:
        return ""
    shared, new = k & t, k - t
    if len(shared) / len(k) >= TAKEAWAY_IN_TITLE or (len(new) <= TAKEAWAY_NEW and len(shared) > len(new)):
        return f"{len(shared)} of its {len(k)} content words are in the title"
    return ""


_SHORT_STOP = set("the and for are but not you its was has had can all any too one two how why who may out off yes "
                  "die der das und ist ein mit von den dem nur hat".split())


def _unanswered_options(pre: dict, answer_slide: dict, lang: str) -> list[str]:
    """Wrong options of an opening question that share no content word with the slide that answers it.
    Lenient on purpose. Numeric options are skipped; a symbol-only option ('Cl⁻') counts as answered when the
    slide writes the symbol."""
    opts = [str(x) for x in pre.get("options") or []]
    ans = pre.get("answer")
    if not opts or not isinstance(ans, int) or all(_as_number(x) is not None for x in opts):
        return []
    text = _text_of(answer_slide)
    said = _content_keys(text, lang)
    flat = re.sub(r"[$\s]", "", text)
    out = []
    for k, opt in enumerate(opts):
        if k == ans or _as_number(opt) is not None:
            continue
        keys = _content_keys(opt, lang)
        sym = re.sub(r"[$\s]", "", opt)
        if not keys:  # only short words ('It is too big'): compare those, not the wording
            short = {w for w in re.findall(r"[^\W\d_]{3,}", opt.lower()) if w not in _SHORT_STOP}
            if short:
                if not short & set(re.findall(r"[^\W\d_]{3,}", text.lower())):
                    out.append(opt)
                continue
        if (keys and not keys & said) or (not keys and sym and sym not in flat):
            out.append(opt)
    return out


def _as_number(opt: str):
    t = re.sub(r"[$\s]", "", str(opt))
    t = t.replace("−", "-").replace("{,}", "")
    try:
        return float(t)
    except ValueError:
        return None


# ---------------------------------------------------------------- retrieval structure

def _retrieval(o: _Out, slides: list[dict], visible) -> None:
    def is_retrieval(s):
        return s.get("layout") in ("check", "recall") and s.get("pre") is not True

    def is_teaching(s):
        return s.get("layout") not in STRUCTURAL_OR_CHECK

    run = 0
    flagged = False
    for i, s in enumerate(slides):
        if not visible(s):
            continue
        if is_retrieval(s):
            run, flagged = 0, False
        elif is_teaching(s):
            run += 1
            if run > RETRIEVAL_GAP and not flagged:
                o.add("L-RET-1", f"{run} teaching slides in a row without a check or recall", i, "",
                      fix="add a `check`, `recall` or a `predict` row on the ideas just taught (questions do not count against the slide budget)")
                flagged = True
    vis = [(i, s) for i, s in enumerate(slides) if visible(s)]
    summ = next((i for i, s in vis if s.get("layout") == "summary"), None)
    if summ is not None and not any(is_retrieval(s) for i, s in vis if i < summ):
        o.add("L-RET-2", "no retrieval practice before the summary", summ, "",
              fix="add a cumulative `check` or `recall` before the summary (questions do not count against the slide budget)")
    for k, (i, s) in enumerate(vis):
        if s.get("layout") != "steps" or any(isinstance(r, dict) and str(r.get("predict") or "").strip() for r in s.get("steps") or []):
            continue
        if not any(isinstance(r, dict) and str(r.get("math") or "").strip() for r in s.get("steps") or []):
            continue  # an argument or procedure in prose, not a computed worked example (example-problem pairs)
        for j, t in vis[k + 1:]:
            lay = t.get("layout")
            if lay == "steps":
                if any(isinstance(r, dict) and str(r.get("predict") or "").strip() for r in t.get("steps") or []):
                    break
                continue
            if is_retrieval(t) or (lay == "pitfall" and str(t.get("ask") or "").strip()):
                break
            if lay in ("summary", "section", "title") or t.get("pre") is True:
                break
            o.add("L-RET-3", f"slide {j + 1} starts a new idea before the learner works on this example", i, "",
                  fix='add a `check`, `recall` or a `predict` row on this example ' + '(questions do not count against the slide budget)')
            break


# ---------------------------------------------------------------- terms

def _defined_terms(s: dict) -> list[str]:
    out: list[str] = []
    if s.get("layout") == "definition" and isinstance(s.get("term"), str):
        out += [t.strip() for t in re.split(r",|;| and ", re.sub(r"[*_`$]", "", s["term"])) if t.strip()]
    for k in ("lead", "explain", "bridge", "intuition", "body", "definition", "takeaway", "comment", "detail"):
        for m in BOLD_TERM.finditer(str(s.get(k) or "")):
            t = m.group(1).strip()
            if t.endswith(":") or len(t.split()) > 4 or t.lower() in GENERIC_BOLD or "$" in t:
                continue
            out.append(t)
    for p in s.get("points") or []:
        if isinstance(p, dict):
            for m in BOLD_TERM.finditer(str(p.get("detail") or "")):
                out.append(m.group(1).strip())
    return [t for t in out if len(t) >= 4]


# A bolded term counts as *defined* only in a defining sentence ('**X** is/means …', 'called **X**'); bold is
# mostly emphasis. English and German patterns; in other languages only a definition slide's term counts.
DEFINING_AFTER = {"en": r"\s+(?:is|are|means|refers\s+to|denotes|describes)\b",
                  "de": r"\s+(?:ist|sind|bedeutet|bezeichnet|heißt)\b"}
DEFINING_BEFORE = {"en": r"\b(?:called|known\s+as|termed|named|defined\s+as)\s+$",
                   "de": r"\b(?:genannt|heißt|bezeichnet\s+man\s+als)\s+$"}


def _defining_terms(s: dict, lang: str) -> list[str]:
    """Terms this slide defines: a definition slide's term, or a bolded term in a defining sentence."""
    out: list[str] = []
    if s.get("layout") == "definition" and isinstance(s.get("term"), str):
        out += [t.strip() for t in re.split(r",|;| and ", re.sub(r"[*_`$]", "", s["term"])) if t.strip()]
    if lang in DEFINING_AFTER:
        for _, text in _strings(s):
            for m in BOLD_TERM.finditer(text):
                t = m.group(1).strip()
                if t.endswith(":") or len(t.split()) > 4 or t.lower() in GENERIC_BOLD or "$" in t:
                    continue
                if re.match(DEFINING_AFTER[lang], text[m.end():], re.I) or \
                        re.search(DEFINING_BEFORE[lang], text[:m.start()], re.I):
                    out.append(t)
    return [t for t in out if len(t) >= 4]


def _strings(obj, path: str = "", key: str | None = None):
    """(field path, string) for every visible string of a slide."""
    if key in META_SKIP_KEYS:
        return
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, list):
        for k, y in enumerate(obj):
            yield from _strings(y, f"{path}[{k}]", key)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if not str(k).startswith("_"):
                yield from _strings(v, f"{path}.{k}" if path else k, k)


def _first_use(s: dict, term: str) -> tuple[str, str]:
    for path, text in _strings(s):
        m = re.search(_word_pattern(term), text, re.I)
        if m:
            return path, around(text, m.start(), m.end(), 9)
    return "", term


# The written-out name of an acronym, before or after it: 'Recall-Oriented Understudy for Gisting Evaluation (ROUGE)',
# 'ROUGE (Recall-Oriented Understudy for Gisting Evaluation)'.
_EXPANSION = re.compile(r"\b(?:[A-Z][\w]*(?:-[\w]+)*\s+(?:(?:for|of|and|the|to|in|on|with)\s+)*){1,8}\(\s*[A-Z]{2,}[\w.-]*\s*\)"
                        r"|\b[A-Z]{2,}[\w.-]*\s*\((?:[A-Z][\w]*(?:-[\w]+)*[\s,]*(?:(?:for|of|and|the|to|in|on|with)\s+)*){2,}\)")


def _expanded(ac: str, text: str) -> bool:
    """Whether an acronym's expansion has been given: 'full name (AC…', '**AC** = …', 'AC stands for …',
    'AC: …', or its letters spelled out in bold ('**B**eginning, **I**nside, **O**utside')."""
    a = re.escape(ac)
    # 'AC (full name', also with a version glued on: 'GPT-3 (Generative Pre-trained Transformer 3)'
    if re.search(r"(?<!\w)" + a + r"(?:-?[\w.]+)?s?\s*\((?=[^)]*[a-z])", text) or re.search(r"\(\s*" + a + r"s?\b", text):
        return True
    if re.search(r"\([^()]*[a-z][^()]*[,;]\s*" + a + r"s?\s*\)", text):  # '(a hidden Markov model, HMM)'
        return True
    if re.search(r"(?<!\w)\**" + a + r"\**\s*(?:=|:|—|–|stands\s+for|is\s+short\s+for|means)", text):
        return True
    return all(re.search(r"\*\*" + ch + r"\*\*[a-z]", text) for ch in ac if ch.isalpha())


_OPENING_NAME = {"subtitle": "subtitle", "objectives": "objectives", "question": "opening question",
                 "options": "opening question's options"}


def _opening_texts(s: dict) -> list[tuple[str, str]]:
    """(field, text) a learner reads before any teaching: the title slide's subtitle (not the lesson title, which may
    name the topic), the objectives, an opening (`pre`) question and its options."""
    lay = s.get("layout")
    if lay == "title":
        return [("subtitle", str(s.get("subtitle") or ""))]
    if lay == "objectives":
        return [("objectives", _text_of(s))]
    if lay in ("check", "recall") and s.get("pre") is True:
        return [("question", str(s.get("question") or s.get("prompt") or "")),
                ("options", "\n".join(str(x) for x in s.get("options") or []))]
    return []


def _terms(o: _Out, slides: list[dict], visible, def_depth: str, def_rank: int, lang: str = "en") -> None:
    vis = [(i, s) for i, s in enumerate(slides) if visible(s)]
    texts = {i: _text_of(s) for i, s in vis}
    # opening questions are judged by L-TERM-4, which also covers the subtitle and objectives
    teach = {i for i, s in vis if s.get("layout") not in ("title", "objectives", "section") and s.get("pre") is not True}
    # L-TERM-4: the subtitle, objectives or opening question use a term a later slide defines
    first_def: dict[str, tuple[int, str]] = {}
    for j, s in vis:
        for term in _defining_terms(s, lang):
            first_def.setdefault(term.lower(), (j, term))
    for i, s in vis:
        for field, text in _opening_texts(s):
            plain = re.sub(r"\([^()]*\)|\[[^\[\]]*\]", " ", text)  # 'plain words (term)' is the fix
            for j, term in first_def.values():
                if j > i and _has_term(plain, term):
                    o.add("L-TERM-4", f"'{term}' is used in the {_OPENING_NAME[field]} before slide {j + 1} defines it",
                          i, field, term, f"say it in plain words here, or put the plain words first and '{term}' in brackets")
    # L-TERM-1: used two or more slides before the slide that defines it
    reported: set[str] = set()
    for pos, (j, s) in enumerate(vis):
        for term in _defining_terms(s, lang):
            low = term.lower()
            if low in reported:
                continue
            reported.add(low)
            for i, t in vis[:max(0, pos - TERM_EARLY_BY + 1)]:
                if i not in teach or not _has_term(_EXPANSION.sub(" ", texts[i]), term):
                    continue  # 'Recall' inside 'Recall-Oriented Understudy … (ROUGE)' names the acronym, not the term
                if any(_has_term(x, term) for x in (BOLD_TERM.findall(texts[i]))):
                    break  # bolded (defined) where it is first used
                field, ctx_words = _first_use(t, term)
                o.add("L-TERM-1", f"used here ({ctx_words}), but defined only on slide {j + 1}", i, field, term,
                      f"define {term} where it is first used, or move the defining slide earlier")
                break
    # L-TERM-2: acronyms without expansion
    seen_ac: set[str] = set()
    full = ""
    # single capital letters used as maths symbols: 'QKV' made of $Q$, $K$, $V$ is not an acronym
    symbols: set[str] = set()
    for i, s in vis:
        for seg in MATH_SEG.findall(texts[i]):
            symbols.update(re.findall(r"(?<![A-Za-z\\])([A-Z])(?![A-Za-z])", seg))
    # labels of a visual (grid rows/columns, bars, nodes) are named by the visual itself: 'ADV' as a tag column
    labels: set[str] = set()
    whole_text = "\n".join(texts[i] for i, _ in vis)
    for _, s in vis:
        for key in ("rowLabels", "colLabels", "labels"):
            labels.update(str(x).strip() for x in s.get(key) or [] if isinstance(x, str))
        for g in s.get("grids") or []:
            if isinstance(g, dict):
                for key in ("rowLabels", "colLabels"):
                    labels.update(str(x).strip() for x in g.get(key) or [] if isinstance(x, str))
    for i, s in vis:
        own = _text_of(s)
        full += "\n" + own
        if s.get("layout") == "title":
            continue
        bare = MATH_SEG.sub(" ", own)
        bare = re.sub(r"\\[a-zA-Z]+(?:\{[^{}]*\})*", " ", bare)  # raw LaTeX such as \frac{RT}{F}
        new: list[str] = []
        for m in ACRONYM.finditer(bare):
            ac = m.group(1)
            if ac in seen_ac or ac in CAPS_WORDS or ROMAN.match(ac) or ac in COMMON_ACRONYMS or set(ac) <= symbols:
                continue
            seen_ac.add(ac)
            if ac in labels:
                continue
            if re.search(r"(?<![\w*])" + ac.lower() + r"(?![\w*])", whole_text):
                continue  # the word in capitals for emphasis ('the NEXT tag'), not an acronym
            if _expanded(ac, full):
                continue
            new.append(ac)
        if new:
            o.add("L-TERM-2", "an acronym needs its expansion at first use", i, "", ", ".join(new[:5]),
                  f"write the full name once: 'full name ({new[0]})'")
    # L-TERM-3: visible objectives/summary/check use a term introduced only on a hidden slide
    hidden = [(i, s) for i, s in enumerate(slides) if level_rank(s) > def_rank]
    if not hidden:
        return
    vis_teach = "\n".join(_text_of(s) for s in slides if level_rank(s) <= def_rank and s.get("layout") not in STRUCTURAL_OR_CHECK)
    only: list[tuple[str, int]] = []
    seen: set[str] = set()
    for hi, hs in hidden:
        for term in _extract_hidden_terms(hs):
            if term.lower() not in seen and not _has_term(vis_teach, term):
                seen.add(term.lower())
                only.append((term, hi))
    for i, s in enumerate(slides):
        if level_rank(s) > def_rank or s.get("layout") not in ("objectives", "summary", "check", "recall"):
            continue
        blob = _text_of(s)
        for term, hi in only:
            if _has_term(blob, term):
                o.add("L-TERM-3", f"introduced only on slide {hi + 1}, hidden at default depth '{def_depth}'", i, "", term,
                      f"promote slide {hi + 1} to core or drop the term here")


# ---------------------------------------------------------------- coverage ledger

def _citations(slides: list[dict]) -> list[tuple[int, str, list[int]]]:
    out = []
    for i, s in enumerate(slides):
        for sid, pages in sourcetext.parse_src(s.get("src") or ""):
            out.append((i, sid, pages))
    return out


def _coverage(o: _Out, data: dict, slides: list[dict], source_ids: list[str], mode: str, whole: bool,
              ctx: Ctx | None = None) -> None:
    cov = data.get("coverage")
    texts = None
    if whole and cov and ctx is not None and (ctx.base_dir is not None or ctx.text_dirs):
        texts = sourcetext.find_texts(data, ctx.base_dir, ctx.text_dirs)[0]
    grounded = data.get("grounding") in ("strict", "bridged")
    if cov is None:
        if whole and grounded and source_ids and mode in ("learn", "revise"):
            sid = source_ids[0]
            o.add("L-COV-2", "no page ledger, so omitted pages go unnoticed", None, "coverage",
                  fix=f'"coverage": [{{"source": "{sid}", "pages": "1-12", "skipped": [{{"pages": "2", "why": "agenda"}}]}}]')
        return
    cites = _citations(slides)
    for k, entry in enumerate(cov if isinstance(cov, list) else []):
        if not isinstance(entry, dict):
            continue
        sid = str(entry.get("source") or "")
        field = f"coverage[{k}]"
        if source_ids and sid not in source_ids:
            o.add("L-COV-4", f"source {sid!r} is not in sources ({', '.join(source_ids)})", None, field + ".source", sid,
                  f'"source": "{source_ids[0]}"')
            continue
        pages = sourcetext.parse_pages(entry.get("pages"))
        if not pages:
            o.add("L-COV-4", "pages must be a range or list such as '12-19' or '3,5,7-9'", None, field + ".pages",
                  str(entry.get("pages")), '"pages": "12-19"')
            continue
        skipped: set[int] = set()
        for n, sk in enumerate(entry.get("skipped") or []):
            sp = sourcetext.parse_pages(sk.get("pages")) if isinstance(sk, dict) else None
            if not sp:
                o.add("L-COV-4", "skipped pages must be a range or list", None, f"{field}.skipped[{n}].pages",
                      str(sk.get("pages") if isinstance(sk, dict) else sk), '"pages": "14,17"')
                continue
            outside = [p for p in sp if p not in pages]
            if outside:
                o.add("L-COV-4", f"skipped page(s) {sourcetext_ranges(outside)} lie outside {entry.get('pages')}", None,
                      f"{field}.skipped[{n}].pages", str(sk.get("pages")), "skip only pages inside the declared range")
            skipped.update(sp)
        if not whole:
            continue
        cited: dict[int, float] = {}
        citing_slides = 0
        for i, csid, cpages in cites:
            if csid != sid:
                continue
            inside = [p for p in cpages if p in pages]
            if inside:
                citing_slides += 1
            for p in inside:
                cited[p] = cited.get(p, 0.0) + 1.0 / len(inside)
        missing = [p for p in pages if p not in cited and p not in skipped]
        st = (texts or {}).get(sid)
        if st is not None:
            # a build-up page that ALS extract merged into a later page is covered when that page is cited
            missing = [p for p in missing if p in st.pages or st.resolve(p) not in cited]
        if missing:
            builds = {p: st.resolve(p) for p in missing if st is not None and p not in st.pages and st.resolve(p)}
            why = f"page(s) {sourcetext_ranges(missing)} of {sid} are neither cited by a slide nor skipped"
            if builds:
                why += "; " + ", ".join(f"p.{p} is a build-up of p.{q}" for p, q in sorted(builds.items())[:3]) + \
                       " (citing that page covers both)"
            hint = "" if st is not None else \
                f'; a build-up page that ALS extract merged into the next goes under skipped with "why": "build-up of p.N"'
            o.add("L-COV-1", why, None, field, sourcetext_ranges(missing),
                  f'teach them and cite "src": "{sid} p.{missing[0]}", or add {{"pages": "{missing[0]}", "why": "…"}} to skipped'
                  + hint)
        open_pages = [p for p in pages if p not in skipped]
        if len(open_pages) >= COV_MIN_PAGES and citing_slides >= COV_MIN_SLIDES:
            tail = set(open_pages[len(open_pages) * 2 // 3:])
            total = sum(cited.values())
            share = sum(v for p, v in cited.items() if p in tail) / total if total else 0.0
            if share > COV_END_SHARE:
                o.add("L-COV-3", f"{round(share * 100)} % of citations fall in the last third of {entry.get('pages')}",
                      None, field, fix="give the early pages their share of slides, or narrow the declared range")


def sourcetext_ranges(nums: list[int]) -> str:
    out: list[str] = []
    start = prev = None
    for n in sorted(nums):
        if prev is not None and n == prev + 1:
            prev = n
            continue
        if start is not None:
            out.append(str(start) if start == prev else f"{start}-{prev}")
        start = prev = n
    if start is not None:
        out.append(str(start) if start == prev else f"{start}-{prev}")
    return ",".join(out)


# ---------------------------------------------------------------- grounding against extracted text

# Fields whose numbers are not claims about the source: markup, ids, the author's own additions, the calc
# ledger, and geometry (where a thing is drawn, not what it says).
_NUM_SKIP = {"src", "id", "layout", "svg", "code", "image", "fn", "file", "lang", "macros", "alt", "notes", "level",
             "grounded", "style", "shape", "kind", "reveal", "bridge", "intuition", "calc", "sym", "steps_tokens",
             "resolves", "tests", "answer", "pre", "highlight", "ownCase"}
_GEOMETRY = {"at", "x", "y", "box", "r", "w", "h", "size", "cell", "ticks", "dpi", "width", "height", "from", "to",
             "curve", "offset", "angle", "dx", "dy", "anchor", "max", "min", "zoom"}
_PLOT_GEOMETRY = {"curves", "scatter", "points", "lines", "areas", "notes"}
# A cited page with fewer non-space characters than this is a figure page: its numbers live in the image.
# Same threshold ALS extract uses to flag "no text: figure or image".
FIGURE_PAGE_CHARS = extract.THIN_CHARS


def _number_fields(s: dict) -> list[tuple[str, str]]:
    """(field path, text) for every place a slide states a number: prose, maths, table cells, grid cells."""
    out: list[tuple[str, str]] = []

    def walk(v, path: str, key: str | None) -> None:
        if key in _NUM_SKIP or key in _GEOMETRY or (key in _PLOT_GEOMETRY and s.get("layout") == "plot"):
            return
        if key == "steps" and s.get("layout") != "steps":
            return  # a visual's reveal tokens
        if isinstance(v, bool) or v is None:
            return
        if isinstance(v, (int, float)):
            out.append((path, repr(v) if isinstance(v, float) else str(v)))
        elif isinstance(v, str):
            out.append((path, v))
        elif isinstance(v, list):
            for k, y in enumerate(v):
                if isinstance(y, dict) and y.get("grounded") is False:
                    continue
                walk(y, f"{path}[{k}]", key)
        elif isinstance(v, dict):
            for k2, y in v.items():
                if not str(k2).startswith("_"):
                    walk(y, f"{path}.{k2}" if path else k2, k2)

    walk(s, "", None)
    return out


# The slide says a value is read off a figure: 'read off the header', 'read from the plot', 'the figure's σ'.
READ_OFF = {
    "en": re.compile(r"\bread\s+(?:\S+\s+){0,3}?off\b|\bread\s+(?:from|on)\s+(?:the|its|this|each)\s+(?:\S+\s+){0,2}?"
                     r"(?:figure|plot|chart|graph|image|screenshot|screen|diagram|axis|axes|curve|header|picture|timeline)s?\b"
                     r"|\b(?:shown|printed|plotted|marked|labelled|labeled)\s+(?:in|on)\s+(?:the|its|each)\s+(?:\S+['’]s\s+)?"
                     r"(?:figure|plot|chart|graph|image|screenshot|diagram|picture|panel)s?\b"
                     r"|\bthe\s+(?:\S+['’]s\s+)?(?:figure|plot|chart|graph|screenshot|diagram|panel)['’]s\b"
                     r"|\b(?:from|in|on)\s+the\s+(?:\S+['’]s\s+)?(?:figure|plot|chart|graph|screenshot|diagram|picture)\b", re.I),
    "de": re.compile(r"\babgelesen\b|\babzulesen\b|\bablesen\b|\blies\s+(?:\S+\s+){0,3}?ab\b"
                     r"|\b(?:in|aus|auf)\s+der\s+(?:Abbildung|Grafik|Graphik|Kurve|Darstellung)\b"
                     r"|\b(?:im|aus\s+dem|auf\s+dem)\s+(?:Diagramm|Bild|Screenshot|Plot|Schaubild)\b", re.I),
    "ar": re.compile(r"(?:نقرأ|اقرأ|تُقرأ|تقرأ|يُقرأ|يقرأ|مقروءة|قراءة)\s+(?:\S+\s+){0,2}?(?:من|على)\s+(?:ال)?(?:شكل|رسم|مخطط|صورة|منحنى)"
                     r"|(?:في|من|على)\s+(?:ال)?(?:شكل|رسم|مخطط|منحنى|صورة)\b"),
}


def _read_off_values(s: dict, lang: str) -> set[str]:
    """Numbers in the sentences of a slide that say they are read off a figure (up to a consequence word)."""
    pat = READ_OFF.get(lang)
    vals: set[str] = set()
    if not pat:
        return vals
    for _, text in _number_fields(s):
        for m in _SENTENCE.finditer(text):
            if pat.search(m.group(0)):
                span = m.group(0)
                cut = _CONSEQUENCE[lang].search(MATH_SEG.sub(lambda mm: "\0" * len(mm.group(0)), span))
                for _, c in sourcetext.numbers_in(span[:cut.start()] if cut else span, lang):
                    vals |= c
    return vals


def _shows_cited_page(s: dict, refs) -> bool:
    """A figure slide whose image is the rendered page it cites ('…-p003.png', 'p008-crop.png')."""
    if s.get("layout") != "figure" or not s.get("image"):
        return False
    m = re.search(r"(?:^|[-_ ])p0*(\d+)(?=[-_. ])", Path(str(s["image"])).name)
    return bool(m) and any(int(m.group(1)) in (pages or []) for _, pages in refs)


def _sentence_with(text: str, tok: str) -> str:
    for m in _SENTENCE.finditer(str(text)):
        if tok in m.group(0):
            return excerpt(m.group(0).strip(), 40)
    return excerpt(str(text), 40)


def _named_version(text: str, tok: str, page: str) -> bool:
    """A version number glued to a name ('Sonnet-3.5', 'Gemini 1.5'): a name, not a quantity, when the cited page
    has the same name and number."""
    flat = re.sub(r"\s+", " ", page).lower()
    for m in re.finditer(r"(?:\b[A-Za-z][\w]*-|\b[A-Z][\w]*\s)" + re.escape(tok) + r"(?![\d.,]\d)", text):
        if re.sub(r"\s+", " ", m.group(0)).lower() in flat:
            return True
    return False


def _own_values(s: dict, lang: str) -> set[str]:
    """Inputs of the lesson's own case on this slide: numbers in a sentence that marks the case (in `given`, the
    rest of the problem statement too), and the numbers of the slide's `ownCase` line. Derived values are not
    included: they still need a shown computation or calc."""
    vals: set[str] = set()
    for field, text in _number_fields(s):
        for span in own_case_spans(text, lang, whole_rest=field == "given" or field.endswith(".given")):
            for _, c in sourcetext.numbers_in(span, lang):
                vals |= c
    for _, c in sourcetext.numbers_in(str(s.get("ownCase") or ""), lang):
        vals |= c
    return vals


def _calc_values(s: dict, lang: str) -> set[str]:
    """Values a slide computes in view of the reader or in its calc ledger."""
    vals: set[str] = set()
    for line in s.get("calc") or []:
        ok, right, _ = calc.check_line(str(line))
        if ok and calc.RHS.match(right):
            vals |= sourcetext._canon(right.lstrip("+-"), "en")
        elif ok:  # an expression on the right ('2/6 = 1/3'): its value, rounded as a slide would print it
            v = abs(calc.evaluate(right))
            vals |= {f"{v:.{k}f}".rstrip("0").rstrip(".") or "0" for k in range(0, 7)}
    for _, text in _number_fields(s):
        vals |= sourcetext.derived_numbers(text, lang)
    if s.get("layout") == "steps":
        for r in s.get("steps") or []:
            if isinstance(r, dict):
                for k in ("math", "text", "why", "predict"):
                    for _, c in sourcetext.numbers_in(str(r.get(k) or ""), lang):
                        vals |= c
        for _, c in sourcetext.numbers_in(str(s.get("result") or ""), lang):
            vals |= c
    return vals


def _calc_lines(o: _Out, i: int, s: dict) -> None:
    for k, line in enumerate(s.get("calc") or []):
        ok, _, why = calc.check_line(str(line))
        if not ok:
            o.add("L-CALC-1", why, i, f"calc[{k}]", str(line), '"calc": ["0.06 * 0.2 * 0.2 = 0.0024"]')





def _grounding(o: _Out, data: dict, slides: list[dict], ctx: Ctx, lang: str) -> None:
    if ctx.base_dir is None and not ctx.text_dirs:
        return
    texts, missing = sourcetext.find_texts(data, ctx.base_dir, ctx.text_dirs)
    cited_ids = {sid for i, sid, _ in _citations(slides) if slides[i].get("grounded") is not False}
    lacking = [sid for sid in sorted(cited_ids) if sid in missing]
    if lacking:
        src_by_id = {str(x.get("id")): x for x in data.get("sources") or [] if isinstance(x, dict) and x.get("id")}
        first = src_by_id.get(lacking[0], {})
        pdf = first.get("file") or f"<{lacking[0]} PDF>"
        mod = data.get("module")
        where = f"--module {mod}" if mod else "-o sources/text"
        o.add("L-SRC-0", f"no extracted text for {', '.join(lacking)} ({missing[lacking[0]]}), so src pages, quotes and numbers are unchecked",
              None, "sources", fix=f'ALS extract {pdf} {where}; or name the file: "text": "sources/text/<name>.txt" '
                                   f'in the {lacking[0]} entry of sources; or pass --text-dir')
    for sid, st in texts.items():
        if st.guessed:
            rel = f"sources/text/{st.path.name}"
            o.add("L-SRC-5", f"used {st.path.name}, the only extracted text found, for {sid}", None, "sources",
                  st.path.name, f'"text": "{rel}" in the {sid} entry of sources')
    if not texts:
        return
    # Values known so far, growing slide by slide: computed (steps, prose or calc), or already verified
    # against a cited page on an earlier slide (a value grounded once may be reused later).
    derived: set[str] = set()
    for i, s in enumerate(slides):
        derived |= _calc_values(s, lang) | _own_values(s, lang)
        if s.get("grounded") is False:
            continue
        refs = sourcetext.parse_src(s.get("src") or "")
        if not refs:
            continue
        pages_by: dict[str, list[int]] = {}
        all_text = True
        for sid, pages in refs:
            st = texts.get(sid)
            if st is None:
                all_text = False
                continue
            if not pages:
                o.add("L-SRC-1", "the locator names no page", i, "src", str(s.get("src")), f'"src": "{sid} p.{st.first}"')
                continue
            bad = [p for p in pages if st.resolve(p) is None]
            if bad:
                guess = "; this file was guessed, so it may be the wrong one" if st.guessed else ""
                o.add("L-SRC-1", f"{sid} has pages {st.first}-{st.last} in {st.path.name}{guess}", i, "src", str(s.get("src")),
                      f'cite a page that exists, e.g. "{sid} p.{st.last}", or re-extract the pages you use',
                      severity="warning" if st.guessed else None)
            if bad:
                all_text = False  # numbers cannot be checked against pages the text does not have
            good = sorted({st.resolve(p) for p in pages if st.resolve(p) is not None})
            if good:
                pages_by.setdefault(sid, []).extend(good)
        if not pages_by:
            continue
        layout = s.get("layout")
        # quote wording is checked; `given` restates a problem in the lesson's own words, so only its numbers are
        if layout == "quote" and str(s.get("quote") or "").strip():
            val = str(s.get("quote")).strip()
            nearest, ok = "", False
            for sid, pages in pages_by.items():
                found, near = sourcetext.match(val, texts[sid], pages, "quote")
                if found:
                    ok = True
                    break
                nearest = nearest or near
            if not ok:
                o.add("L-SRC-2", "not on the cited pages" + (f"; nearest {nearest}" if nearest else ""), i, "quote",
                      excerpt(val), "copy the wording from the page, or cite the page it is on")
        if layout in ("check", "recall") or not all_text:
            continue
        pool: set[str] = set()
        figure_pages: list[str] = []
        for sid, pages in pages_by.items():
            for p in pages:
                page = texts[sid].pages.get(p, "")
                pool |= sourcetext.source_numbers(page)
                if len(re.sub(r"\s", "", page)) < FIGURE_PAGE_CHARS:
                    figure_pages.append(f"p.{p}")
        stray: list[tuple[str, str]] = []
        unread: list[dict] = []  # values the slide says it read off a figure: listed for a person to confirm
        seen_tok: set[str] = set()
        page_blob = " ".join(texts[sid].pages.get(p, "") for sid, pages in pages_by.items() for p in pages)
        read_off = _read_off_values(s, lang)
        shows_page = _shows_cited_page(s, refs)
        for field, text in _number_fields(s):
            for tok, cands in sourcetext.numbers_in(text, lang):
                if cands & pool:
                    derived |= cands  # verified here; later slides may reuse it
                    continue
                if cands & derived or tok in seen_tok or _named_version(text, tok, page_blob):
                    continue
                seen_tok.add(tok)
                if cands & read_off or shows_page:  # declared as read off the figure: not machine-checked
                    derived |= cands  # later slides may reuse it; values derived from it still need calc
                    unread.append({"slide": i + 1, "value": tok, "page": str(s.get("src") or ""),
                                   "field": field, "sentence": _sentence_with(text, tok)})
                    continue
                stray.append((tok, field))
        if unread:
            where = ", ".join(figure_pages) or str(s.get("src") or "")
            o.add("L-SRC-6", (f"{where} {'is a figure page' if len(figure_pages) == 1 else 'are figure pages'}; " if figure_pages else "")
                  + f"{len(unread)} value(s) read off a figure on {where} are not machine-checked", i, unread[0]["field"],
                  ", ".join(f"{u['value']} ({u['field']})" for u in unread[:6]),
                  "confirm each against the page image (listed under unchecked); values derived from them still need calc",
                  data=unread)
        if not stray:
            continue
        found = ", ".join(f"{tok} ({field})" for tok, field in stray[:6])
        if figure_pages:
            o.add("L-SRC-6", f"{', '.join(figure_pages)} {'is a figure page' if len(figure_pages) == 1 else 'are figure pages'}; "
                  "numbers read from its image cannot be checked", i, stray[0][1], found,
                  'say in the sentence that the values are read off the figure (they are then listed for a reviewer to '
                  'confirm); computed values go in "calc": ["<expression> = <value>"]', severity="warning")
        else:
            o.add("L-SRC-4", "not on the cited pages and not produced by a shown computation", i, stray[0][1], found,
                  'take the value from the cited page, or record how it was computed: "calc": ["<expression> = <value>"]; '
                  'for the lesson\'s own case, mark it in the sentence that gives its numbers ("A new case, not from your notes: …") '
                  'or name its given numbers in "ownCase"; for a value read off a figure, say so in its sentence '
                  '("read off the figure on p.N: …")')


# ---------------------------------------------------------------- maths typesetting

_TEXISH = re.compile(r"[\\^_={}]|^[A-Za-z]{1,3}(?:'|\d)?$")


def spaced_math(text: str) -> list[str]:
    """`$…$` spans with a space just inside a dollar ('$s_0 = $ N'): the page prints them raw. Dollars are
    paired in order; a pair that opens or closes on a digit is money ('$5 and $6'), not maths."""
    s = re.sub(r"\$\$.*?\$\$", lambda m: " " * len(m.group(0)), str(text or ""), flags=re.S)
    marks = [m.start() for m in re.finditer(r"(?<!\\)\$", s)]
    out = []
    for a, b in zip(marks[0::2], marks[1::2]):
        body = s[a + 1:b]
        if "\n" in body or not body.strip():
            continue
        if body[:1].isdigit() or s[b + 1:b + 2].isdigit():
            continue
        if (body[:1].isspace() or body[-1:].isspace()) and _TEXISH.search(body.strip()):
            out.append(excerpt(text[max(0, a - 12):b + 14], 12))
    return out


def _math(o: _Out, data: dict) -> None:
    hits: list[tuple[str, str, str]] = []

    def walk(x, path: str, key: str | None = None) -> None:
        if key in RAW_KEYS:
            return
        if isinstance(x, str):
            rest = MATH_SEG.sub(" ", x)
            m = TEX_CMD.search(rest)
            if m:
                hits.append((path, "TEX-1", m.group(0)))
            elif len(re.findall(r"(?<![\\\d])\$(?!\d)", rest)) % 2 == 1:
                hits.append((path, "TEX-2", excerpt(x)))
            else:
                hits.extend((path, "TEX-3", span) for span in spaced_math(x))
        elif isinstance(x, list):
            for i, y in enumerate(x):
                walk(y, f"{path}[{i}]", key)
        elif isinstance(x, dict):
            for k, v in x.items():
                if not str(k).startswith("_"):
                    walk(v, f"{path}.{k}" if path else k, k)

    walk(data, "")
    for path, rule, found in hits[:10]:
        m = re.match(r"^slides\[(\d+)\]\.?(.*)$", path)
        i = int(m.group(1)) if m else None
        field = m.group(2) if m else path
        if rule == "TEX-1":
            o.add("TEX-1", "LaTeX outside $…$ is printed raw", i, field, found, "wrap the expression in $…$", severity="error")
        elif rule == "TEX-3":
            o.add("TEX-3", "a space just inside $…$ keeps the maths from rendering; the page shows the dollars", i, field,
                  found, "remove the space inside the dollars: $s_0 =$ N, or put the unit outside: $s_0$ = N", severity="error")
        else:
            o.add("TEX-2", "an unpaired $ swallows the text after it", i, field, found, "close every $…$", severity="error")
    if len(hits) > 10:
        o.add("TEX-1", f"… and {len(hits) - 10} more maths problems", None, "", "", "", severity="error")
