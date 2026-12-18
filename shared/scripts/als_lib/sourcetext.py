"""Grounding against the extracted source text: page locators, text lookup, fuzzy quotes, numbers.

`ALS extract` writes `<stem>.txt` with `=== <stem> p.N ===` headers (build-up pages are merged into
the later page that repeats them, so their headers are absent). This module reads those files and
answers: which pages does a `src` locator name, do they exist, is a quote on them, and which numbers
on a slide appear nowhere on them.
"""
from __future__ import annotations

import difflib
import re
import unicodedata
from pathlib import Path

from . import paths

# ---------------------------------------------------------------- thresholds (conventions)
# Quotes are meant to be verbatim; 0.85 leaves room for extraction damage (ligatures, hyphenation,
# dropped symbols) without accepting a paraphrase. Convention, tuned on hand-made damaged copies.
QUOTE_MATCH = 0.85
# `given` restates a task and is often typeset with LaTeX; we ask that 60 % of its words and numbers
# occur in one window of the cited pages. Convention.
GIVEN_RECALL = 0.6
# Integers up to 12 are counts, indices, exponents and step numbers far more often than source values,
# so the number check ignores them. Convention.
SMALL_INT = 12
# A page range wider than this is treated as a typo, not a citation. Convention.
MAX_RANGE = 2000

DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")

# words that introduce page or slide numbers in a locator, in en, de and ar (ش = slide, ص = page)
PAGE_PREFIXES = {"p", "pp", "page", "pages", "s", "ss", "sl", "slide", "slides", "seite", "seiten", "s",
                 "folie", "folien", "f", "ش", "ص", "صفحة", "شريحة"}
_LOC = re.compile(r"(?:(?P<pre>[^\W\d_]+)\.?\s*)?(?P<nums>\d+(?:\s*[-–]\s*\d+)?(?:\s*,\s*\d+(?:\s*[-–]\s*\d+)?)*)")
_HEAD = re.compile(r"^=== (.+?) p\.(\d+)(?: \(.*\))? ===\s*$", re.M)


def parse_pages(spec) -> list[int] | None:
    """'12-19' / '14,17' / 3 -> sorted page numbers; None when nothing readable is there."""
    if isinstance(spec, bool):
        return None
    if isinstance(spec, int):
        return [spec] if spec > 0 else None
    if not isinstance(spec, str):
        return None
    text = spec.translate(DIGITS).strip()
    text = re.sub(r"^[^\W\d_]+\.?\s*", "", text)  # 'p.12-19' -> '12-19'
    if not text or not re.fullmatch(r"\d+(?:\s*[-–]\s*\d+)?(?:\s*,\s*\d+(?:\s*[-–]\s*\d+)?)*", text):
        return None
    return _expand(text)


def _expand(nums: str) -> list[int] | None:
    out: set[int] = set()
    for part in nums.split(","):
        a, _, b = part.replace("–", "-").partition("-")
        lo = int(a)
        hi = int(b) if b.strip() else lo
        if hi < lo or hi - lo > MAX_RANGE:
            return None
        out.update(range(lo, hi + 1))
    return sorted(out)


def locator_pages(loc: str) -> list[int]:
    """Page numbers in a locator such as 'p.3-4', 's.12, 14', 'slides 1-5', 'ش.3-5'.

    Numbers after other words ('fig. 2', 'eq. 3') are not pages. A volume prefix ('4:421') is dropped.
    """
    text = re.sub(r"\b\d+:(?=\d)", "", loc.translate(DIGITS))
    pages: list[int] = []
    for k, m in enumerate(_LOC.finditer(text)):
        pre = (m.group("pre") or "").lower()
        if pre and pre not in PAGE_PREFIXES:
            continue
        if not pre and (k > 0 or text[:m.start()].strip() or re.match(r"\.\d", text[m.end():])):
            continue  # a bare number counts only alone at the start ('12-14'), not '§3.2' or '3.2'
        got = _expand(re.sub(r"\s", "", m.group("nums")))
        if got:
            pages.extend(got)
    return sorted(set(pages))


def parse_src(src: str) -> list[tuple[str, list[int]]]:
    """'L3 s.12-14; G 4:421' -> [('L3', [12, 13, 14]), ('G', [421])]."""
    out: list[tuple[str, list[int]]] = []
    for part in str(src or "").split(";"):
        part = part.strip()
        if not part:
            continue
        sid, _, loc = part.partition(" ")
        out.append((sid.strip(), locator_pages(loc)))
    return out


# ---------------------------------------------------------------- finding and reading the text files

class SourceText:
    def __init__(self, path: Path, pages: dict[int, str]):
        self.path = path
        self.pages = pages
        self.guessed = False  # True when taken as the only text file in reach, not found by name
        self.first = min(pages) if pages else 0
        self.last = max(pages) if pages else 0
        self._norm: dict[int, list[str]] = {}

    def resolve(self, n: int) -> int | None:
        """Page n, or the later page a merged build-up page went into; None when out of range."""
        if n in self.pages:
            return n
        if self.first < n < self.last:
            return min(p for p in self.pages if p > n)
        return None

    def words(self, n: int) -> list[str]:
        if n not in self._norm:
            self._norm[n] = norm_words(self.pages.get(n, ""))
        return self._norm[n]


def read_text(path: Path) -> SourceText:
    raw = Path(path).read_text(encoding="utf-8", errors="replace")
    heads = list(_HEAD.finditer(raw))
    pages: dict[int, str] = {}
    for i, m in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(raw)
        pages[int(m.group(2))] = raw[m.end():end].strip()
    return SourceText(Path(path), pages)


def module_root(base_dir: Path | None) -> Path | None:
    """modules/<id>/ for a data file inside a module."""
    if base_dir is None:
        return None
    mod = paths.module_of(base_dir / "x")
    if not mod:
        return None
    p = base_dir.resolve()
    while p.parent != p:
        if p.parent.name == "modules" and p.name == mod:
            return p
        p = p.parent
    return None


def find_texts(data: dict, base_dir: Path | None, text_dirs: list[Path]) -> tuple[dict[str, SourceText], dict[str, str]]:
    """({source id: text}, {source id: why it was not found}) for every source with an id."""
    found: dict[str, SourceText] = {}
    missing: dict[str, str] = {}
    if base_dir is None and not text_dirs:
        return found, missing
    mod = module_root(base_dir)
    roots = [d for d in ([mod, base_dir] if mod else [base_dir]) if d is not None]
    for src in data.get("sources") or []:
        if not isinstance(src, dict) or not src.get("id"):
            continue
        sid = str(src["id"])
        cands: list[Path] = []
        if src.get("text"):
            t = Path(str(src["text"]))
            cands += [t] if t.is_absolute() else [r / t for r in roots] + [d / t.name for d in text_dirs]
        else:
            stems = [Path(str(src["file"])).stem] if src.get("file") else []
            stems.append(sid)
            dirs = list(text_dirs) + [r / "sources" / "text" for r in roots]
            cands += [d / f"{stem}.txt" for d in dirs for stem in stems]
        hit = next((c for c in cands if c.is_file()), None)
        if hit:
            try:
                st = read_text(hit)
            except OSError as exc:
                missing[sid] = f"could not read {hit}: {exc}"
                continue
            if st.pages:
                found[sid] = st
            else:
                missing[sid] = f"{hit.name} has no '=== … p.N ===' page headers"
        else:
            stem = Path(str(src["file"])).stem if src.get("file") else sid
            missing[sid] = f"sources[].text {src['text']!r} not found" if src.get("text") else f"no sources/text/{stem}.txt"
    # One source, one text file in reach (the PDF was renamed, e.g. lecture.pdf): use it, and say so.
    ids = [str(x["id"]) for x in data.get("sources") or [] if isinstance(x, dict) and x.get("id")]
    if len(ids) == 1 and ids[0] in missing and "not found" not in missing[ids[0]] and "could not" not in missing[ids[0]]:
        dirs = list(text_dirs) + [r / "sources" / "text" for r in roots]
        txts = sorted({p.resolve() for d in dirs if Path(d).is_dir() for p in Path(d).glob("*.txt")})
        if len(txts) == 1:
            try:
                st = read_text(txts[0])
            except OSError:
                st = None
            if st is not None and st.pages:
                st.guessed = True
                found[ids[0]] = st
                del missing[ids[0]]
    return found, missing


# ---------------------------------------------------------------- fuzzy matching

def norm_words(s: str) -> list[str]:
    s = unicodedata.normalize("NFKC", str(s or "")).translate(DIGITS).replace("­", "")
    s = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", s)          # hyphenated line breaks
    s = re.sub(r"\\[a-zA-Z]+", " ", s)                      # LaTeX commands
    s = s.replace("{,}", ",")
    return re.findall(r"\w+(?:[.,]\d+)*", s.lower())


def best_window(needle: list[str], hay: list[str], score, width: int) -> tuple[float, int]:
    if not needle or not hay:
        return 0.0, 0
    best, at = 0.0, 0
    for i in range(0, max(1, len(hay) - width + 1)):
        sc = score(needle, hay[i:i + width])
        if sc > best:
            best, at = sc, i
            if best >= 1.0:
                break
    return best, at


def _seq(a: list[str], b: list[str]) -> float:
    return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()


def _recall(a: list[str], b: list[str]) -> float:
    pool = list(b)
    hits = 0
    for w in a:
        if w in pool:
            pool.remove(w)
            hits += 1
    return hits / len(a) if a else 1.0


def match(text: str, st: SourceText, pages: list[int], mode: str) -> tuple[bool, str]:
    """(found, nearest window text). mode 'quote' = verbatim, 'given' = most words present."""
    if mode == "quote":
        needle = norm_words(text)
        width, score, need = len(needle), _seq, QUOTE_MATCH
    else:  # word order and typesetting differ between a task statement and the page: count words
        needle = [w for w in norm_words(text) if len(w) > 1 or w.isdigit()]
        width, score, need = 2 * len(needle), _recall, GIVEN_RECALL
    if not needle:
        return True, ""
    best, where, best_page = 0.0, 0, None
    for p in pages:
        hay = st.words(p)
        if mode == "quote" and " ".join(needle) in " ".join(hay):
            return True, ""
        sc, at = best_window(needle, hay, score, width)
        if sc > best or best_page is None:
            best, where, best_page = sc, at, p
    if best >= need or best_page is None:
        return True, ""
    hay = st.words(best_page)
    near = " ".join(hay[where:where + min(width, 15)])
    return False, f"p.{best_page}: {near}"


# ---------------------------------------------------------------- numbers

_MATH = re.compile(r"\$\$.*?\$\$|\$[^$\n]+\$", re.S)
_CODE = re.compile(r"`[^`\n]+`")
# A number as written: '96,485' (thousands, when the comma has exactly three digits after it), '0.3', '1,5'
# (decimal comma), '1200'. '0.3,2' is two numbers. Signs are not part of a value: lessons and pages write
# −70 mV, -70 mV and 70 mV below zero, so values are compared by magnitude.
_NUM = re.compile(r"(?<![\w.^_\\])(?<!\^\{)(?<!_\{)(?:\d{1,3}(?:,\d{3})+(?:\.\d+)?(?![\d,])|\d+\.\d+|\d+,\d+|\d+)(?!\d)(?P<pct>\s?%)?")
# thousands written with a thin space: 96\,485 (LaTeX), 96 485 (U+202F, U+2009, U+00A0 or a plain space)
_GROUP = re.compile(r"(?<![\d.,])(\d{1,3})(?:(?:\\,|\\ |\\;|[\u202f\u2009\u00a0 ])(\d{3}))+(?![\d,.]\d)")


_ARITH = re.compile(r"[+*/^×÷·]|(?<![=<>])-(?=\s*[\d(\\])|\\(?:cdot|times|frac|sqrt|div|exp|log|sum)")


def _ungroup(t: str) -> str:
    return _GROUP.sub(lambda m: re.sub(r"\\[,; ]|[\u202f\u2009\u00a0 ]", "", m.group(0)), t)


def _normal(text: str) -> str:
    t = unicodedata.normalize("NFKC", str(text or "")).translate(DIGITS)
    t = t.replace("−", "-").replace("{,}", ",").replace("٫", ".").replace("٬", ",")  # Arabic decimal/thousands marks
    return _ungroup(t)


# A number right after one of these is a reference (section, page, line, figure), not a quantity:
# 'EHU 4.6', '§3.2', 'p. 12', 'line 15', 'STAT 1020'.
_REF_BEFORE = re.compile(r"(?:§\s*|\b(?i:section|sec\.|chapter|ch\.|pp?\.|s\.|slides?|page|fig\.|figure|table|eq\.|"
                         r"equation|line|lines|step|steps|row|column|col\.|no\.|nr\.|vol\.|paragraph|para\.|seite|folie|"
                         r"abschnitt|kapitel|zeile|abb\.)\s*|\b[A-Z]{2,}\s)$")  # the acronym part is case-sensitive


# A pair of whole numbers in brackets inside maths is a tuple, not a decimal comma: $(1,1)$, $[0,1]$.
_PAIR = re.compile(r"(?<=[(\[])\s*(\d+),(\d+)\s*(?=[)\]])")
# '60, 000' in extracted page text: thousands split by a comma and a space.
_SPLIT_THOUSANDS = re.compile(r"(?<![\d.,])\d{1,3}(?:,\s\d{3})+(?![\d,.]\d)")
# Index pairs right after an identifier are positions, not numbers: S[2,2], A(1,3), W_{1}[2,3].
_INDEX = re.compile(r"(?<=[A-Za-z_}\]])[\[(]\s*\d+\s*(?:,\s*\d+\s*)+[\])]")


def _canon(tok: str, lang: str) -> set[str]:
    """Candidate numeric values for a token; a comma is read both ways unless the language decides."""
    out: set[str] = set()
    if "," in tok:
        if re.fullmatch(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?", tok) and not lang.startswith(DECIMAL_COMMA):
            reads = [tok.replace(",", ""), tok.replace(",", ".")] if "." not in tok else [tok.replace(",", "")]
        elif lang.startswith(DECIMAL_COMMA):
            reads = [tok.replace(".", "").replace(",", ".")]
        else:
            reads = [tok.replace(",", ""), tok.replace(",", ".")]
    else:
        reads = [tok]
    for r in reads:
        if r.count(".") > 1:
            continue
        intp, _, frac = r.partition(".")
        intp = intp.lstrip("0") or "0"
        frac = frac.rstrip("0")
        out.add(f"{intp}.{frac}" if frac else intp)
    return out


DECIMAL_COMMA = ("de", "fr", "es", "it", "nl", "pt", "ru", "pl", "tr")


def _with_percent(vals: set[str], pct: bool) -> set[str]:
    """'5 %' also matches 0.05 (and the reverse is handled on the other side)."""
    if not pct:
        return vals
    out = set(vals)
    for v in vals:
        out |= _canon(f"{float(v) / 100:.12f}", "en")
    return out


def numbers_in(text: str, lang: str = "en") -> list[tuple[str, set[str]]]:
    """[(token as written, candidate values)] for numbers that are not identifiers, exponents or small integers."""
    t = _MATH.sub(lambda mm: _PAIR.sub(r"\1, \2", mm.group(0)), _INDEX.sub(" ", _CODE.sub(" ", _normal(text))))
    out = []
    for m in _NUM.finditer(t):
        tok = m.group(0).rstrip(" %").strip()
        if _REF_BEFORE.search(t[max(0, m.start() - 12):m.start()]):
            continue
        vals = _with_percent(_canon(tok, lang), bool(m.group("pct")))
        if all(_small(v) for v in _canon(tok, lang)):
            continue
        out.append((m.group(0).strip(), vals))
    return out


def _small(v: str) -> bool:
    return "." not in v and int(v) <= SMALL_INT


def source_numbers(text: str) -> set[str]:
    """Every value on a page, with each decimal also rounded to fewer places (lessons round)."""
    vals: set[str] = set()
    t = _normal(text)
    for m in _NUM.finditer(t):
        tok = m.group(0).rstrip(" %").strip()
        for v in _with_percent(_canon(tok, "en") | _canon(tok, "de"), bool(m.group("pct"))):
            vals.add(v)
            ip, _, fr = v.partition(".")
            for k in range(len(fr)):
                try:
                    r = round(float(v), k)
                except ValueError:
                    continue
                s = f"{r:.{k}f}" if k else str(int(round(float(v))))
                vals |= _canon(s, "en")
    # thousands that the PDF text split with a comma and a space: '60, 000' is also 60000
    for m in _SPLIT_THOUSANDS.finditer(t):
        vals.add(str(int(re.sub(r"\D", "", m.group(0)))))
    return vals


# Arithmetic written in prose: '3 × 5 = 15', '120 / 1.5 ≈ 80'
_PROSE_CALC = re.compile(r"\d[\d.,]*\s*(?:[+×x*·/÷−-]\s*\d[\d.,]*\s*)+(?:=|≈)\s*-?\d[\d.,]*")


def derived_numbers(text: str, lang: str = "en") -> set[str]:
    """Values produced by a shown computation: what follows '=' or '≈' after arithmetic, in maths or in prose."""
    vals: set[str] = set()
    plain = _MATH.sub(" ", str(text or ""))
    for m in _PROSE_CALC.finditer(_normal(plain)):
        right = re.split(r"=|≈", m.group(0))[-1]
        for _, cands in numbers_in(right, lang):
            vals |= cands
    for seg in _MATH.findall(str(text or "")):
        pieces = re.split(r"=|\\approx|≈", seg.strip("$"))
        for left, right in zip(pieces, pieces[1:]):
            if _ARITH.search(left) and re.search(r"\d|\\sqrt", left):
                for _, cands in numbers_in(right, lang):
                    vals |= cands
    return vals
