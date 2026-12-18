"""Render check and screenshots for built lesson pages, with a headless Chromium-family browser.

`measure` opens the page with ?measure=1. The page walks every slide at every step at a 1280x800 window,
measures what the data validator cannot see (overflow, overlapping or clipped labels, contrast, text size,
maths that failed to render) and writes the result into the DOM as a JSON script element (id als-measure). The browser
is run with --dump-dom and a virtual-time budget; this module reads that block and turns it into findings
(rule ids R-*, registered in findings.RULES).

`shot` writes one PNG per slide with --screenshot, using the page's deep links
(?slide=N&step=K|last|all&mode=…&view=…&still=1).

Standard library only. No network access of its own (the page may load fonts and KaTeX as usual).
"""
from __future__ import annotations

import json
import sys
import re
import shutil
import subprocess
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import cdp
from .findings import ERROR, RULES, WARNING, Finding
from .pdf import find_browser

WINDOW = (1280, 800)
BUDGET_MS = 60000          # virtual time: idle waits (fonts, maths, timers) cost almost no real time
RETRY_BUDGET_MS = 180000   # the one retry when the page did not finish (a slow or busy machine)
TIMEOUT_S = 180
INFO = "info"              # findings an author need not act on (a slide that scrolls); listed with --verbose only
NO_BROWSER = ("render check skipped: no Chrome, Edge, Chromium or Brave found "
              "(set ALS_BROWSER to the browser's path)")

_BLOCK = re.compile(r'<script type="application/json" id="als-measure">(\{.*?\})</script>', re.S)
_DATA = re.compile(r'<script[^>]*\bid="als-data"[^>]*>(.*?)</script>', re.S)


class Unavailable(RuntimeError):
    """No browser, or the browser could not produce a result: the check is skipped, not failed."""


# ---------------------------------------------------------------- browser

def _url(html: Path, query: dict) -> str:
    q = "&".join(f"{k}={v}" for k, v in query.items() if v not in (None, ""))
    return html.resolve().as_uri() + ("?" + q if q else "")


_DELTA_FILE = Path(tempfile.gettempdir()) / "als-headless-window.json"


def _delta(browser: str) -> tuple[int, int]:
    """With --dump-dom some browsers give the page a smaller viewport than --window-size (window chrome);
    the difference is learnt once per browser and kept in the temp folder."""
    try:
        d = json.loads(_DELTA_FILE.read_text(encoding="utf-8")).get(browser)
        return (int(d[0]), int(d[1])) if d else (0, 0)
    except (OSError, ValueError, TypeError, IndexError):
        return (0, 0)


def parse_window(spec: str | None) -> tuple[int, int]:
    """'1440x900' -> (1440, 900); None -> the default 1280x800."""
    if not spec:
        return WINDOW
    m = re.fullmatch(r"\s*(\d{3,4})\s*[xX]\s*(\d{3,4})\s*", str(spec))
    if not m:
        raise ValueError(f"--window must look like 1440x900, not {spec!r}")
    return (int(m.group(1)), int(m.group(2)))


def _learn_delta(browser: str, got: list, used: tuple[int, int], size: tuple[int, int] = WINDOW) -> bool:
    """Record the viewport difference; True when it changed (the run should be repeated)."""
    try:
        dx, dy = used[0] - int(got[0]), used[1] - int(got[1])
    except (TypeError, ValueError, IndexError):
        return False
    need = (max(0, dx + used[0] - size[0]), max(0, dy + used[1] - size[1]))
    if abs(int(got[0]) - size[0]) <= 2 and abs(int(got[1]) - size[1]) <= 2:
        return False
    try:
        data = json.loads(_DELTA_FILE.read_text(encoding="utf-8")) if _DELTA_FILE.exists() else {}
    except (OSError, ValueError):
        data = {}
    data[browser] = list(need)
    try:
        _DELTA_FILE.write_text(json.dumps(data), encoding="utf-8")
    except OSError:
        pass
    return True


def _run(browser: str, args: list[str], timeout: int = TIMEOUT_S, window: tuple[int, int] = WINDOW) -> subprocess.CompletedProcess:
    prof = tempfile.mkdtemp(prefix="als-browser-")
    try:
        cmd = [browser, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
               "--disable-extensions", "--hide-scrollbars", f"--user-data-dir={prof}",
               f"--window-size={window[0]},{window[1]}"] + args
        return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    finally:
        shutil.rmtree(prof, ignore_errors=True)


def parse_dump(dom: str) -> dict:
    """The als-measure JSON from a --dump-dom result. Raises Unavailable when it is missing."""
    found = _BLOCK.findall(dom or "")
    if not found:
        raise Unavailable("the page did not finish the render check (is it a lesson page built by this version?)")
    try:
        data = json.loads(found[-1])
    except ValueError as exc:
        raise Unavailable(f"unreadable render-check result: {exc}") from exc
    if not data.get("done"):
        raise Unavailable("the render check did not complete")
    return data


_RESULT_JS = "(function(){var e=document.getElementById('als-measure');return e?e.textContent:''})()"


def _measure_cdp(b: "cdp.Browser", url: str, size: tuple[int, int]) -> dict:
    """The check in a DevTools-driven page with an exact viewport. It waits for the page's own result (real
    time, no virtual-time budget), so a busy machine makes it slower, not wrong."""
    page = b.page(*size)
    try:
        page.goto(url)
        txt = page.wait_for(_RESULT_JS, timeout=TIMEOUT_S)
    finally:
        page.close()
    if not txt:
        raise Unavailable(f"the page did not finish the render check in {TIMEOUT_S} s")
    return parse_dump('<script type="application/json" id="als-measure">' + txt + '</script>')


def run_measure(html: Path, mode: str = "light", view: str | None = None, browser: str | None = None,
                size: tuple[int, int] = WINDOW, session: "cdp.Browser | None" = None) -> dict:
    """Run the in-page check once; returns the parsed result (with 'seconds' added). With a DevTools session
    the page is driven directly; otherwise (or when that fails) one --dump-dom run with a virtual-time budget."""
    browser = browser or find_browser()
    if not browser:
        raise Unavailable(NO_BROWSER)
    t0 = time.time()
    url = _url(html, {"measure": "1", "mode": mode, "view": view})
    if session is not None:
        try:
            data = _measure_cdp(session, url, size)
            if not _size_ok(data, size):
                data = _measure_cdp(session, url, size)  # the size did not take: once more, in a fresh page
        except (cdp.CDPError, OSError, Unavailable):
            try:  # once more, in a fresh page
                data = _measure_cdp(session, url, size)
            except (cdp.CDPError, OSError, Unavailable) as exc:
                raise Unavailable(f"render check skipped after retry: {exc}") from exc
        data["seconds"] = round(time.time() - t0, 1)
        return data
    for attempt in range(2):
        dx, dy = _delta(browser)
        window = (size[0] + dx, size[1] + dy)
        data = _dump_once(browser, url, window)
        if attempt or not _learn_delta(browser, data.get("viewport") or [], window, size):
            break
    data["seconds"] = round(time.time() - t0, 1)
    return data


def _size_ok(data: dict, size: tuple[int, int]) -> bool:
    """True when the page ran at the requested viewport (within 2 px)."""
    vp = data.get("viewport") or []
    try:
        return abs(int(vp[0]) - size[0]) <= 2 and abs(int(vp[1]) - size[1]) <= 2
    except (TypeError, ValueError, IndexError):
        return False


def _start_session(browser: str) -> "cdp.Browser | None":
    """A DevTools session (exact viewport), tried twice: a busy machine can be slow to open the port. None
    means the --dump-dom path, whose viewport depends on the browser's window chrome."""
    for wait in (45.0, 90.0):
        try:
            return cdp.Browser(browser, start_timeout=wait)
        except cdp.CDPError:
            continue
    return None


def _dump_once(browser: str, url: str, window: tuple[int, int]) -> dict:
    """One --dump-dom run. When the page has not written its result (the browser stopped before the check
    finished), it is run once more with a longer budget before the check is reported as skipped."""
    last: Exception | None = None
    for budget in (BUDGET_MS, RETRY_BUDGET_MS):
        try:
            res = _run(browser, [f"--virtual-time-budget={budget}", "--dump-dom", url], window=window,
                       timeout=TIMEOUT_S if budget == BUDGET_MS else TIMEOUT_S * 2)
        except subprocess.TimeoutExpired as exc:
            last = exc
            continue
        except (OSError, subprocess.SubprocessError) as exc:
            raise Unavailable(f"render check skipped: the browser did not run ({exc})") from exc
        try:
            return parse_dump(res.stdout)
        except Unavailable as exc:
            last = exc
    raise Unavailable(f"render check skipped after retry: {last}")


# ---------------------------------------------------------------- findings

def to_findings(result: dict, mode: str = "", info: list | None = None) -> list[Finding]:
    """Errors and warnings as Findings. Info findings (severity 'info') are never warnings: they go to `info`
    as one-line notes when a list is given, and are dropped otherwise."""
    out = []
    for f in result.get("findings") or []:
        rule = f.get("rule")
        if rule not in RULES:
            continue
        if f.get("severity") == INFO:
            if info is not None:
                info.append(f"info {rule} slide {f.get('slide')}" + (f" step {f['step']}" if f.get("step") else "")
                            + f" \"{f.get('title') or ''}\": {f.get('found') or ''} ({f.get('why') or ''})")
            continue
        sev = f.get("severity") if f.get("severity") in (ERROR, WARNING) else None
        field = " ".join(x for x in (f"step {f['step']}" if f.get("step") else "", f.get("field") or "") if x)
        why = f.get("why") or ""
        if mode:
            why += f" ({mode} mode)"
        out.append(Finding(rule, why, slide=f.get("slide"), title=f.get("title") or "", field=field,
                           found=f.get("found") or "", fix=f.get("fix") or "", severity=sev))
    return out


def measure_file(html: Path, modes: list[str], view: str | None = None,
                 size: tuple[int, int] = WINDOW, verbose: bool = False) -> tuple[list[Finding], list[Finding], list[str]]:
    """(errors, warnings, notes) for one page over one or two colour modes. Findings that repeat in the second
    mode are reported once. With verbose, info findings (slides taller than the window) are added to the notes."""
    infos: list[str] = []
    browser = find_browser()
    if not browser:
        raise Unavailable(NO_BROWSER)
    seen: set = set()
    allf: list[Finding] = []
    notes: list[str] = []
    session = _start_session(browser)
    try:
        results = [run_measure(html, mode, view, browser, size, session) for mode in modes]
    finally:
        if session is not None:
            session.close()
    for i, (mode, res) in enumerate(zip(modes, results)):
        vp = "x".join(str(v) for v in (res.get("viewport") or [])) or "?"
        notes.append(f"{mode}: {res.get('slides')} slides, {res.get('steps')} steps checked at {vp} in {res.get('seconds')} s")
        if not _size_ok(res, size):
            notes.append(f"the page ran at {vp}, not {size[0]}x{size[1]}: figure sizes and chip placement differ there; "
                         "run the check again")
        if res.get("math") != "ok":
            notes.append("maths not checked: the maths library could not load (offline?)")
        for f in to_findings(res, mode if len(modes) > 1 and i else "", infos if verbose and not i else None):
            key = (f.rule, f.slide, f.found.rsplit(" at ", 1)[0])
            if key in seen:
                continue
            seen.add(key)
            allf.append(f)
    return [f for f in allf if f.is_error], [f for f in allf if not f.is_error], notes + infos


# ---------------------------------------------------------------- screenshots

def slide_count(html: Path) -> int:
    m = _DATA.search(html.read_text(encoding="utf-8", errors="replace"))
    if not m:
        raise ValueError(f"{html} has no data block: is it a page built by als.py?")
    data = json.loads(m.group(1))
    return len(data.get("slides") or [])


def numbering_note(html: Path, slides: list[int] | None = None) -> str:
    """One line for `shot` when the page hides slides at its default depth: the slide numbers given (and in the
    file names) follow the data file, while the page counts only the slides it shows. Empty when they agree."""
    m = _DATA.search(html.read_text(encoding="utf-8", errors="replace"))
    if not m:
        return ""
    data = json.loads(m.group(1))
    rank = {"core": 0, "medium": 1, "standard": 1, "deep": 2}
    lv = [rank.get(str(s.get("level") or "core"), 0) for s in data.get("slides") or []]
    if not any(lv):
        return ""
    default = {"brief": 0, "core": 0, "medium": 1, "standard": 1, "deep": 2}.get(str(data.get("_depth") or data.get("depth") or ""),
                                                                           1 if data.get("mode", "learn") == "learn" else 0)
    shown = [k + 1 for k, v in enumerate(lv) if v <= default]
    if len(shown) == len(lv):
        return ""
    pairs = []
    for k in (slides or [])[:6]:
        if k not in shown:
            pairs.append(f"{k} is hidden at the default depth (shot opens it at depth deep)")
        elif shown.index(k) + 1 != k:
            pairs.append(f"{k} is the page's slide {shown.index(k) + 1}")
    return ("slide numbers follow the data file (all " + str(len(lv)) + " slides); the page shows " + str(len(shown))
            + " at its default depth and counts only those" + (": " + ", ".join(pairs) if pairs else ""))


def parse_slides(spec: str | None, n: int) -> list[int]:
    """'3' | '3-5' | '1,4,7' | 'all' -> 1-based slide numbers (clamped to 1..n)."""
    if not spec or spec == "all":
        return list(range(1, n + 1))
    out: list[int] = []
    for part in str(spec).split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            lo, hi = int(a), int(b)
            out += list(range(lo, hi + 1))
        else:
            out.append(int(part))
    bad = [k for k in out if k < 1 or k > n]
    if bad:
        raise ValueError(f"slide {bad[0]} is out of range (the page has {n} slides)")
    return sorted(set(out))


_STEPS = re.compile(r'<html[^>]*\sdata-als-steps="(\d+)"')
_NEED_H = re.compile(r'<html[^>]*\sdata-als-need-h="(\d+)"')
MAX_SHOT_H = 4000


def need_height(html: Path, slide: int, step: str, mode: str, view: str | None, browser: str,
                width: int = WINDOW[0]) -> int:
    """The window height that shows the whole slide at this step (the page reports it on a deep link)."""
    dx, dy = _delta(browser)
    res = _run(browser, ["--virtual-time-budget=8000", "--dump-dom",
                         _url(html, {"slide": slide, "step": step, "mode": mode, "view": view, "still": "1"})],
               window=(width + dx, WINDOW[1] + dy))
    m = _NEED_H.search(res.stdout)
    return min(MAX_SHOT_H, int(m.group(1))) if m else WINDOW[1]


def step_count(html: Path, slide: int, view: str | None = None, browser: str | None = None) -> int:
    """How many steps the page shows for one slide (read from a deep-linked DOM dump)."""
    browser = browser or find_browser()
    if not browser:
        raise Unavailable(NO_BROWSER)
    res = _run(browser, ["--virtual-time-budget=4000", "--dump-dom",
                         _url(html, {"slide": slide, "view": view, "still": "1"})])
    m = _STEPS.search(res.stdout)
    if not m:
        raise Unavailable("the page did not report its steps (is it a lesson page built by this version?)")
    return int(m.group(1))


def shot(html: Path, slides: list[int], step: str = "last", mode: str = "light", view: str | None = None,
         out_dir: Path | None = None, workers: int = 4, size: tuple[int, int] = WINDOW,
         full: bool = True) -> list[Path]:
    """PNGs in slide order, 1280 wide (or size). step: "last" (default), "all" (every step revealed at once, one PNG),
    a step number, or "each" (one PNG per step: -step-1, -step-2, ...). With full (the default) the picture is as
    tall as the slide's content needs (at least the window height); full=False keeps the fixed window."""
    browser = find_browser()
    if not browser:
        raise Unavailable(NO_BROWSER)
    out_dir = out_dir or html.parent / (html.stem + "-shots")
    out_dir.mkdir(parents=True, exist_ok=True)
    note = numbering_note(html, slides)
    if note:
        print(note, file=sys.stderr)
    session = _start_session(browser)
    if session is not None:
        try:
            with session:
                return _shots_cdp(session, html, slides, step, mode, view, out_dir, size, full)
        except cdp.CDPError:
            pass  # fall back to one browser run per picture
    jobs: list[tuple[int, str]] = []
    for k in slides:
        if step == "each":
            jobs += [(k, str(j)) for j in range(1, step_count(html, k, view, browser) + 1)]
        else:
            jobs.append((k, step))

    def one(job: tuple[int, str]) -> Path:
        k, st = job
        tag = ("" if st == "last" else f"-step-{st}") + ("" if size == WINDOW else f"-{size[0]}x{size[1]}")
        png = (out_dir / f"{html.stem}-s{k:02d}{tag}-{mode}.png").resolve()
        if png.exists():
            png.unlink()
        url = _url(html, {"slide": k, "step": st, "mode": mode, "view": view, "still": "1"})
        win = size
        if full:
            win = (size[0], max(size[1], need_height(html, k, st, mode, view, browser, size[0])))
        _run(browser, ["--virtual-time-budget=8000", f"--screenshot={png}", url], window=win)
        if not png.exists():
            raise Unavailable(f"the browser did not write {png.name}")
        return png

    with ThreadPoolExecutor(max_workers=max(1, min(workers, len(jobs)))) as pool:
        return list(pool.map(one, jobs))


_READY_JS = "document.documentElement.getAttribute('data-als-ready') === '1'"
_TYPESET_JS = ("(!document.querySelector('#ls-current .als-math:not([data-done])') || !!(window.ALS && ALS._katexFailed))"
               " && (!document.fonts || document.fonts.status === 'loaded')")


def _png_name(html: Path, out_dir: Path, k: int, st: str, mode: str, size: tuple[int, int]) -> Path:
    tag = ("" if st == "last" else f"-step-{st}") + ("" if size == WINDOW else f"-{size[0]}x{size[1]}")
    return (out_dir / f"{html.stem}-s{k:02d}{tag}-{mode}.png").resolve()


def _shots_cdp(b: "cdp.Browser", html: Path, slides: list[int], step: str, mode: str, view: str | None,
               out_dir: Path, size: tuple[int, int], full: bool) -> list[Path]:
    """Every picture from one browser: each in a fresh page (own storage) with an exact viewport; the page says
    when it has settled (data-als-ready) and how tall the slide is (data-als-need-h)."""
    out: list[Path] = []

    def open_page(k: int, st: str | None) -> "cdp.Page":
        page = b.page(*size)
        page.goto(_url(html, {"slide": k, "step": st, "mode": mode, "view": view, "still": "1"}))
        if not page.wait_for(_READY_JS, timeout=60):
            page.close()
            raise Unavailable(f"slide {k} did not settle in 60 s (is the page built by this version?)")
        return page

    for k in slides:
        steps = [step]
        if step == "each":
            page = open_page(k, None)
            try:
                n = int(page.eval("document.documentElement.getAttribute('data-als-steps')") or 1)
            finally:
                page.close()
            steps = [str(j) for j in range(1, n + 1)]
        for st in steps:
            png = _png_name(html, out_dir, k, st, mode, size)
            if png.exists():
                png.unlink()
            page = open_page(k, st)
            try:
                if full:
                    h = size[1]
                    for _ in range(3):  # a taller window can give a figure more room: settle on a height
                        need = min(MAX_SHOT_H, int(page.eval("+document.documentElement.getAttribute('data-als-need-h') || 0") or 0))
                        if need <= h:
                            break
                        h = need
                        page.size(size[0], h)
                        page.eval("document.documentElement.removeAttribute('data-als-need-h')")
                        time.sleep(0.35)
                        page.eval("window.dispatchEvent(new Event('resize'))")
                        time.sleep(0.15)
                # the maths of this step typeset (a resize can re-set it) and the fonts in, before the picture
                page.wait_for(_TYPESET_JS, timeout=30)
                page.screenshot(png)
            finally:
                page.close()
            out.append(png)
    return out
