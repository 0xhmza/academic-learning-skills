#!/usr/bin/env python3
"""ALS command line: the deterministic half of the toolkit.

Claude writes small JSON data files; this tool validates them, builds HTML pages,
exports Anki decks and calendars, and keeps the learner workspace (profile, progress) consistent.

Run `python als.py <command> -h` for details.
"""
from __future__ import annotations

import argparse
import datetime as dt
import glob
import json
import os
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from als_lib import anki, build, extract, ics, paths, progress, report, scaffold, settings, workspace  # noqa: E402
from als_lib.findings import grouped, infos, unchecked  # noqa: E402
from als_lib.lessoncheck import default_depth_name  # noqa: E402
from als_lib.validate import check_file, validate_file  # noqa: E402

for stream in (sys.stdout, sys.stderr):
    try:
        stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass


def ws_of(args) -> Path:
    return paths.workspace(getattr(args, "home", None))


def fail(msg: str, code: int = 1) -> int:
    print(f"error: {msg}", file=sys.stderr)
    return code


def ensure_module(ws: Path, module_id: str | None) -> None:
    """Create the workspace and the module when missing, so a first lesson needs no init / module new step.

    Only folders and empty metadata files are created: the module title is read from its id ('linear-algebra'
    becomes 'Linear algebra'), nothing else is invented.
    """
    if not (ws / "profile.md").exists():
        workspace.init(ws)
        print(f"created workspace {ws.resolve()}", file=sys.stderr)
    if module_id and not (paths.module_dir(ws, module_id) / "module.md").exists():
        title = workspace.readable_title(module_id)
        workspace.new_module(ws, module_id, title)
        print(f"created module {module_id} in {paths.module_dir(ws, module_id).resolve()} "
              f"(title '{title}'; change it in module.md)", file=sys.stderr)


def in_ws(args, f: str) -> str:
    """A relative path that starts with modules/ and is not found here resolves against the workspace."""
    path = Path(f)
    if path.is_absolute() or path.exists() or not path.parts or path.parts[0] != "modules":
        return f
    ws = ws_of(args)
    if (ws / path).exists() or len(path.parts) < 2 or not (Path.cwd() / path.parts[0] / path.parts[1]).exists():
        return str(ws / path)
    return f


def expand(files: list[str], args=None) -> list[str]:
    """Accept folders and glob patterns as well as files (PowerShell and cmd do not expand `*`)."""
    out: list[str] = []
    for f in files:
        if args is not None and not any(ch in f for ch in "*?["):
            f = in_ws(args, f)
        elif args is not None and Path(f).parts[:1] == ("modules",) and not glob.glob(f):
            f = str(ws_of(args) / f)
        path = Path(f)
        if path.is_dir():
            out += [str(x) for x in sorted(path.glob("*.json")) if x.name != "topics.json"]
        elif any(ch in f for ch in "*?["):
            out += sorted(glob.glob(f)) or [f]
        else:
            out.append(f)
    return out


# ---------------------------------------------------------------- commands

def cmd_where(args) -> int:
    ws = ws_of(args)
    print(ws)
    print("exists" if (ws / "profile.md").exists() else "not initialised (run: als.py init)")
    return 0


def cmd_init(args) -> int:
    ws = ws_of(args)
    created = workspace.init(ws, args.name or "", args.programme or "", args.timezone or "", args.languages or "en", args.goals or "")
    print(f"workspace: {ws}")
    for p in created:
        print(f"  created {p.relative_to(ws) if p != ws else p}")
    if not created:
        print("  already set up; nothing changed")
    return 0


def cmd_remember(args) -> int:
    p = workspace.remember(ws_of(args), args.text, "Avoid" if args.avoid else args.section)
    print(f"saved to {p}")
    return 0


def cmd_note(args) -> int:
    text = args.text if args.text != "-" else sys.stdin.read()
    p = workspace.add_note(ws_of(args), args.title, text, args.module)
    print(p)
    return 0


def cmd_module(args) -> int:
    ws = ws_of(args)
    if args.action == "new":
        if not args.title:
            return fail("--title is required")
        created = workspace.new_module(ws, args.id, args.title, args.code or "", args.term or "", args.exam_date or "", args.subject or "")
        print(f"module {args.id}: {paths.module_dir(ws, args.id)}")
        for p in created:
            print(f"  created {p.relative_to(ws)}")
        return 0
    if args.action == "list":
        for m in workspace.modules(ws):
            print(f"{m['id']:<28} {m.get('title', ''):<40} exam {m.get('exam_date') or '-':<10} topics {len(m.get('topics', []))}")
        return 0
    if args.action == "log":
        if not args.text:
            return fail("--text is required")
        workspace.log(ws, args.id, args.text)
        print("logged")
        return 0
    return fail(f"unknown action {args.action}")


def _report(f: str, errs: list, warns: list, head: str) -> None:
    """Text report: a status line and errors grouped by slide on stdout, warnings grouped on stderr; values read
    off a figure are listed after them, for a person to confirm against the page image."""
    warns, notes = infos(warns)
    counts = f"{len(errs)} error(s), {len(warns)} warning(s)" + (f", {len(unchecked(notes))} unchecked value(s)" if notes else "")
    print(f"{head} {f}" + (f": {counts}" if errs or warns or notes else ""))
    for line in grouped(errs):
        print(line)
    if warns:
        sys.stdout.flush()
        print(f"warnings for {f}:", file=sys.stderr)
        for line in grouped(warns):
            print(line, file=sys.stderr)
        sys.stderr.flush()
    _print_unchecked(f, notes)


def _print_unchecked(f: str, notes: list) -> None:
    if notes:
        sys.stdout.flush()
        print(f"values read off a figure, not machine-checked (confirm each against the page image) in {f}:", file=sys.stderr)
        for u in unchecked(notes):
            print(f"  slide {u['slide']} {u['value']} ({u['page']}): {u['sentence']}", file=sys.stderr)
        sys.stderr.flush()


def _findings_json(errs, warns) -> dict:
    """Findings for --json without repeated text: each slide title once under "slides"; a finding carries
    rule, slide and only the fields it has (field, found, why, fix)."""
    titles = {}
    for f in list(errs) + list(warns):
        if getattr(f, "slide", None) and getattr(f, "title", ""):
            titles.setdefault(str(f.slide), f.title)

    def one(f) -> dict:
        d = f.as_dict()
        return {k: v for k, v in d.items() if k in ("rule", "slide") or (k != "title" and v not in ("", None))}

    titles = {k: titles[k] for k in sorted(titles, key=int)}
    warns, notes = infos(list(warns))
    return {"slides": titles, "errors": [one(e) for e in errs], "warnings": [one(w) for w in warns],
            "unchecked": unchecked(notes)}


def _json_out(results: list[dict]) -> None:
    """One object per file (a list for several); each finding on one line, so a reviewer reads it at a glance."""
    def dump(obj, ind: str) -> str:
        if isinstance(obj, dict) and obj:
            inner = ind + " "
            return "{\n" + ",\n".join(f"{inner}{json.dumps(k)}: {dump(v, inner)}" for k, v in obj.items()) + "\n" + ind + "}"
        if isinstance(obj, list) and obj and all(isinstance(x, dict) for x in obj):
            inner = ind + " "
            return "[\n" + ",\n".join(inner + json.dumps(x, ensure_ascii=False) for x in obj) + "\n" + ind + "]"
        if isinstance(obj, list) and obj:
            inner = ind + " "
            return "[\n" + ",\n".join(inner + dump(x, inner) for x in obj) + "\n" + ind + "]"
        return json.dumps(obj, ensure_ascii=False)
    print(dump(results[0] if len(results) == 1 else results, ""))


def cmd_validate(args) -> int:
    bad = 0
    results = []
    for f in expand(args.files, args):
        errs, warns = check_file(Path(f), partial=args.partial, text_dirs=args.text_dir or [])
        bad += bool(errs)
        if args.json:
            results.append({"file": f, "ok": not errs, **_findings_json(errs, warns)})
        else:
            _report(f, errs, warns, "FAIL" if errs else "ok  ")
    if args.json:
        _json_out(results)
    return 1 if bad else 0


def cmd_build(args) -> int:
    ws = ws_of(args)
    rc = 0
    files = expand(args.files, args)
    results = []
    for f in files:
        out = None
        try:
            out, warns = build.build_file(Path(f), Path(args.out) if args.out and len(files) == 1 else None, ws, not args.no_due,
                                          partial=args.partial, text_dirs=args.text_dir or [])
            errs = []
        except build.BuildError as exc:
            errs, warns = exc.errors, exc.warnings
            if not errs:  # a template problem, not a data problem
                print(f"FAIL {f}\n  {exc}", file=sys.stderr)
            rc = 1
        except (ValueError, OSError) as exc:
            print(f"FAIL {f}\n  {exc}", file=sys.stderr)
            rc = 1
            continue
        render_note = ""
        if out and not errs and not args.partial and not getattr(args, "no_measure", False) and _is_lesson(Path(f)):
            r_errs, r_warns, render_note = _render_check(Path(out))
            if r_errs:
                rc = 1
            errs, warns = list(r_errs), list(warns) + list(r_warns)
        if args.json:
            results.append({"file": f, "ok": not errs, "out": str(out) if out else None,
                            **_findings_json(errs, warns), "render": render_note})
        elif errs and out:  # the page was written; the render check found problems in it
            _report(f, errs, warns, "FAIL")
            print(f"  page written: {Path(out).resolve()}")
            if render_note:
                print(render_note)
        elif errs:
            _report(f, errs, warns, "FAIL")
        elif out:
            print(Path(out).resolve())
            warns, notes = infos(list(warns))
            print(_counts(Path(f), warns) + (f", {len(unchecked(notes))} unchecked value(s)" if notes else "")
                  + (" (partial check)" if args.partial else ""))
            if warns:  # details on stderr, so stdout stays two lines
                sys.stdout.flush()
                for line in grouped(warns):
                    print(line, file=sys.stderr)
            _print_unchecked(f, notes)
            if render_note:
                sys.stdout.flush()
                print(render_note, file=sys.stderr)
    if args.json:
        _json_out(results)
    return rc


def _is_lesson(src: Path) -> bool:
    try:
        return paths.read_json(src).get("kind") == "lesson"
    except (OSError, ValueError, AttributeError):
        return False


def _render_check(page: Path) -> tuple[list, list, str]:
    """The render check for `build`: light mode only; never fails the build because of the browser."""
    from als_lib import measure
    if page.suffix.lower() not in (".html", ".htm"):
        return [], [], "render check skipped: the page is not named .html, so a browser will not open it as a page"
    try:
        errs, warns, notes = measure.measure_file(page, ["light"])
    except measure.Unavailable as exc:
        msg = str(exc)
        return [], [], msg if msg.startswith("render check skipped") else f"render check skipped: {msg}"
    except Exception as exc:  # noqa: BLE001 - a browser problem must never fail the build
        return [], [], f"render check skipped: {exc}"
    return errs, warns, "render check: " + "; ".join(notes)


def cmd_measure(args) -> int:
    from als_lib import measure
    page = Path(in_ws(args, args.html))  # modules/… resolves against the workspace, as in build
    if page.suffix.lower() == ".json":
        return fail(f"{page} is a data file: build it first (ALS build {page}), then measure the .html")
    if not page.exists():
        return fail(f"no such page: {page}")
    modes = ["light", "dark"] if args.mode == "both" else [args.mode]
    try:
        size = measure.parse_window(args.window)
    except ValueError as exc:
        return fail(str(exc))
    try:
        errs, warns, notes = measure.measure_file(page, modes, args.view, size, verbose=args.verbose)
    except measure.Unavailable as exc:
        msg = str(exc)
        print(msg if msg.startswith("render check skipped") else f"render check skipped: {msg}")
        return 0
    if args.json:
        _json_out([{"file": str(page), "ok": not errs, "errors": [e.as_dict() for e in errs],
                    "warnings": [w.as_dict() for w in warns], "notes": notes}])
    else:
        _report(str(page), errs, warns, "FAIL" if errs else "ok  ")
        sys.stdout.flush()
        info = [n for n in notes if n.startswith("info ")]
        print("render check: " + "; ".join(n for n in notes if n not in info))
        for n in info:
            print("  " + n)
    return 1 if errs else 0


def cmd_shot(args) -> int:
    from als_lib import measure
    page = Path(in_ws(args, args.html))  # modules/… resolves against the workspace, as in build
    if page.suffix.lower() == ".json":
        return fail(f"{page} is a data file: build it first (ALS build {page}), then take shots of the .html")
    if not page.exists():
        return fail(f"no such page: {page}")
    try:
        slides = measure.parse_slides(args.slide, measure.slide_count(page))
    except ValueError as exc:
        return fail(str(exc))
    step = str(args.step)
    if step not in ("last", "all", "each") and not step.isdigit():
        return fail("--step must be last, all, each or a step number")
    try:
        size = measure.parse_window(args.window)
    except ValueError as exc:
        return fail(str(exc))
    try:
        shots = measure.shot(page, slides, step, args.mode, args.view, Path(args.out) if args.out else None, size=size, full=not args.fixed)
    except measure.Unavailable as exc:
        print(str(exc))
        return 0
    for p in shots:
        print(p)
    return 0


def _counts(src: Path, warns: list) -> str:
    """One line: what was built, e.g. 'lesson: 15 slides, 3 checks, 2 warnings'."""
    try:
        data = paths.read_json(src)
    except (OSError, ValueError):
        return f"{len(warns)} warning(s)"
    kind = data.get("kind")
    w = f"{len(warns)} warning{'s' * (len(warns) != 1)}"
    if kind == "lesson":
        slides = [x for x in data.get("slides") or [] if isinstance(x, dict)]
        checks = sum(1 for x in slides if x.get("layout") in ("check", "recall") and x.get("pre") is not True)
        return f"lesson: {len(slides)} slides, {checks} check{'s' * (checks != 1)}, {w}"
    items = {"deck": "cards", "quiz": "questions", "sheet": "blocks", "events": "events"}.get(kind)
    if items:
        return f"{kind}: {len(data.get(items) or [])} {items}, {w}"
    if kind == "exam":
        return f"exam: {sum(len(x.get('questions') or []) for x in data.get('sections') or [])} questions, {w}"
    return f"{kind}: {w}"


def cmd_outline(args) -> int:
    from als_lib.outline import outline
    data = paths.read_json(Path(in_ws(args, args.file)))
    if data.get("kind") != "lesson":
        return fail("outline reads lesson files (kind must be 'lesson')")
    sys.stdout.write(outline(data, show_all=args.all))
    return 0


def _load_deck(path: str) -> dict:
    errs, _ = validate_file(Path(path))
    if errs:
        raise ValueError("deck is invalid:\n  " + "\n  ".join(errs))
    data = paths.read_json(Path(path))
    if data.get("kind") != "deck":
        raise ValueError("not a deck file (kind must be 'deck')")
    return data


def _out_for(src: str, out: str | None, suffix: str) -> Path:
    if out:
        return Path(out)
    p = Path(src).resolve()
    if p.parent.name == "data" and paths.module_of(p):
        return p.parent.parent / "out" / (p.stem + suffix)
    return p.with_suffix(suffix)


def cmd_anki(args) -> int:
    try:
        deck = _load_deck(args.deck)
    except ValueError as exc:
        return fail(str(exc))
    fmt = args.format
    if fmt == "apkg" and not anki.has_genanki():
        print("genanki is not installed (pip install genanki); writing an Anki text import instead.", file=sys.stderr)
        fmt = "anki-tsv"
    suffix = {"apkg": ".apkg", "anki-tsv": ".anki.txt", "quizlet": ".quizlet.txt", "csv": ".csv"}[fmt]
    out = _out_for(args.deck, args.out, suffix)
    fn = {"apkg": anki.to_apkg, "anki-tsv": anki.to_anki_tsv, "quizlet": anki.to_quizlet, "csv": anki.to_csv}[fmt]
    path, n = fn(deck, out)
    print(f"wrote {path} ({n} notes)")
    if fmt == "apkg":
        print("  import: double-click the file, or Anki > File > Import. Re-importing updates the same notes.")
    elif fmt == "anki-tsv":
        print("  import: Anki > File > Import, choose this file; note types and deck are read from its header.")
    return 0


def cmd_ics(args) -> int:
    src = Path(args.events)
    errs, _ = validate_file(src)
    if errs:
        return fail("events file is invalid:\n  " + "\n  ".join(errs))
    spec = paths.read_json(src)
    try:
        text, notes = ics.to_ics(spec)
    except ValueError as exc:
        return fail(str(exc))
    out = Path(args.out) if args.out else src.with_suffix(".ics")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(text.encode("utf-8"))
    print(f"wrote {out} ({len(spec['events'])} events)")
    for n in notes:
        print(f"  note: {n}")
    return 0


def cmd_ics_import(args) -> int:
    ws = ws_of(args)
    source = args.source or os.environ.get("ALS_MOODLE_ICS_URL")
    if not source:
        return fail("give a file or URL, or set ALS_MOODLE_ICS_URL")
    try:
        text = ics.fetch(source)
    except Exception as exc:  # network, file and format errors all end here
        return fail(f"could not read the calendar: {exc}")
    events = ics.parse_ics(text)
    mapping = dict(m.split("=", 1) for m in (args.map or []) if "=" in m)
    for e in events:
        cat = e.get("lmsCategory", "")
        e["module"] = mapping.get(cat) or args.module or (cat or None)
    if args.since:
        events = [e for e in events if e["start"][:10] >= args.since]
    out = Path(args.out) if args.out else ws / "calendar" / "events.json"
    existing = []
    if out.exists() and not args.replace:
        try:
            existing = paths.read_json(out).get("events", [])
        except ValueError:
            existing = []
    by_key = {(e.get("id") or e["title"] + e["start"]): e for e in existing}
    for e in events:
        by_key[e.get("id") or e["title"] + e["start"]] = e
    merged = sorted(by_key.values(), key=lambda e: e["start"])
    paths.write_json(out, {"als": "1", "kind": "events", "calendar": "Imported LMS calendar", "events": merged})
    cats: dict[str, int] = {}
    for e in events:
        cats[e["category"]] = cats.get(e["category"], 0) + 1
    print(f"imported {len(events)} events into {out} ({', '.join(f'{v} {k}' for k, v in sorted(cats.items())) or 'none'})")
    unmapped = sorted({e.get("lmsCategory") for e in events if e.get("lmsCategory") and e.get("lmsCategory") not in mapping})
    if unmapped and not args.module:
        print("  LMS course labels without a module mapping: " + ", ".join(unmapped))
        print("  map them with --map 'LABEL=module-id'")
    return 0


def cmd_progress(args) -> int:
    ws = ws_of(args)
    if args.action == "import":
        rc = 0
        for f in args.files:
            try:
                res = progress.import_results(ws, paths.read_json(Path(f)), args.module, f)
            except (ValueError, OSError) as exc:
                print(f"FAIL {f}: {exc}", file=sys.stderr)
                rc = 1
                continue
            if res["skipped"]:
                print(f"skip {f} ({res['reason']})")
            else:
                print(f"ok   {f}: {res['items']} items in {res['module']}, {res['lapses']} forgotten, topics: {', '.join(res['topics']) or '-'}")
        return rc
    if args.action == "show":
        print(json.dumps(progress.load(ws), indent=2, ensure_ascii=False))
        return 0
    return fail(f"unknown action {args.action}")


def cmd_due(args) -> int:
    ws = ws_of(args)
    d = progress.due(ws, args.module, within_days=args.within)
    if args.json:
        print(json.dumps(d, indent=2))
        return 0
    if not d:
        print("nothing due")
        return 0
    for mod, ids in sorted(d.items()):
        print(f"{mod}: {len(ids)} due")
        if args.verbose:
            print("  " + ", ".join(ids))
    return 0


def cmd_status(args) -> int:
    ws = ws_of(args)
    if args.json:
        print(json.dumps(report.snapshot(ws), indent=2, ensure_ascii=False, default=str))
        return 0
    text = report.status_text(ws, max_lines=40)
    print(text or f"no workspace at {ws} (run: als.py init)")
    if text:
        recs = report.snapshot(ws)["next"]
        if recs:
            print("Next:")
            for r in recs:
                print("  - " + r.replace("**", "").replace("*", ""))
    return 0


def cmd_dashboard(args) -> int:
    ws = ws_of(args)
    if not (ws / "profile.md").exists():
        return fail(f"no workspace at {ws} (run: als.py init)")
    data = report.dashboard_data(ws)
    out = Path(args.out) if args.out else ws / "dashboard.html"
    build.build_data(data, out)
    print(f"built {out}")
    return 0


def cmd_pdf(args) -> int:
    from als_lib.pdf import print_pdf
    src = Path(args.html)
    out = Path(args.out) if args.out else src.with_suffix(".pdf")
    try:
        p = print_pdf(src, out, args.query or "")
    except (RuntimeError, OSError) as exc:
        return fail(str(exc))
    print(f"wrote {p}")
    return 0


def cmd_new(args) -> int:
    """Copy a starter data file for a kind, so Claude edits a valid skeleton instead of writing from scratch."""
    starter = paths.SHARED / "starters" / f"{args.kind}.json"
    if not starter.exists():
        return fail(f"no starter for {args.kind}")
    out = Path(in_ws(args, args.out))
    if out.exists() and not args.force:
        return fail(f"{out.resolve()} exists (use --force to overwrite)")
    if args.module:
        paths.check_module_id(args.module)
        ws = ws_of(args)
        if args.kind == "lesson" or ws in out.resolve().parents or ws.resolve() in out.resolve().parents:
            ensure_module(ws, args.module)
    data = paths.read_json(starter)
    if args.title:
        data["title"] = args.title
    if args.module:
        data["module"] = args.module
    if args.subject:
        data["subject"] = args.subject
    if args.kind == "lesson":
        try:
            _lesson_scaffold(data, args)
        except ValueError as exc:
            return fail(str(exc))
    elif args.outline or args.source or args.mode or args.strict_only or args.depth or args.grounding:
        return fail("--outline, --source, --mode, --strict-only, --depth and --grounding only apply to lessons")
    out.parent.mkdir(parents=True, exist_ok=True)
    paths.write_json(out, data)
    print(f"wrote {out.resolve()}")
    if args.kind == "lesson":
        print(f"  mode {data.get('mode', 'learn')}, grounding {data['grounding']}, depth {default_depth_name(data)}, {len(data['slides'])} slides: {', '.join(s['layout'] for s in data['slides'])}")
    return 0


def _lesson_scaffold(data: dict, args) -> None:
    """Apply the student's lesson preset and, with --outline, build skeleton slides from scaffold.LAYOUTS."""
    ws = ws_of(args)
    cfg = settings.resolve(ws if ws.exists() else None, args.module)
    mode = args.mode or cfg["lesson_mode"]["value"]
    if not args.mode and args.depth:
        mode = settings.normalise("lesson_mode", args.depth)
    strict_only = "on" if args.strict_only else cfg["lesson_strict_only"]["value"]
    if args.grounding == "strict":
        strict_only = "on"
    elif args.grounding in ("bridged", "extended"):
        strict_only = "off"
    preset = settings.preset_defaults(mode, strict_only)
    data["mode"] = preset["mode"]
    data["grounding"] = args.grounding if args.grounding in ("strict", "bridged", "extended") else preset["grounding"]
    # the mode sets depth and explanation length, so the envelope carries neither; only an explicit
    # --depth deep in learn mode (optional material shown by default) is written
    data.pop("explain", None)
    data.pop("depth", None)
    if args.depth == "deep" and preset["mode"] == "learn":
        data["depth"] = "deep"
    # a placeholder subtitle tends to survive and can give away the opening question: only on request
    data.pop("subtitle", None)
    if getattr(args, "subtitle", None):
        data["subtitle"] = args.subtitle
    if preset["view"] == "present":
        data["view"] = "present"
    else:
        data.pop("view", None)
    lang = args.lang or (cfg["lesson_lang"]["value"] if cfg["lesson_lang"]["value"] != "source" else "")
    if lang:
        data["lang"] = lang
    sources = []
    for item in args.source or []:
        sid, sep, rest = item.partition("=")
        if not sep or not sid.strip():
            raise ValueError(f"--source expects ID=path-or-title, got {item!r}")
        entry = {"id": sid.strip()}
        entry["file" if Path(rest).suffix else "title"] = rest.strip()
        sources.append(entry)
    if sources:
        data["sources"] = sources
        # the page ledger must be filled in: the pages this lesson is responsible for
        data["coverage"] = [{"source": s["id"], "pages": "", "skipped": []} for s in sources]
    if args.outline:
        names = [x.strip() for x in args.outline.split(",") if x.strip()]
        data["slides"] = scaffold.outline_slides(names)
        hint = scaffold.section_hint(names)
        if hint:
            print(hint, file=sys.stderr)
        data.pop("macros", None)  # avoid unused starter macros failing validation
        for slide in data["slides"]:
            if slide.get("layout") == "title":
                slide.pop("subtitle", None)
    if getattr(args, "subtitle", None):
        for slide in data["slides"]:
            if slide.get("layout") == "title":
                slide["subtitle"] = args.subtitle
    if data["grounding"] != "strict":
        return
    for slide in data["slides"]:
        slide.pop("grounded", None)
        slide.pop("bridge", None)


def cmd_settings(args) -> int:
    ws = ws_of(args)
    if args.module:
        ensure_module(ws, paths.check_module_id(args.module))
    if args.pairs:
        pairs = {}
        for item in args.pairs:
            key, sep, value = item.partition("=")
            if not sep:
                return fail(f"use key=value, got {item!r}")
            pairs[key] = value
        target = settings.save(ws, pairs, args.module)
        print(f"saved to {target}")
    cfg = settings.resolve(ws if ws.exists() else None, args.module)
    if args.json:
        print(json.dumps({k: v["value"] for k, v in cfg.items()}, indent=2))
        return 0
    for key, info in cfg.items():
        print(f"{key:<17} {info['value']:<13} ({info['from']})  {info['help']}")
    return 0


def _copy_source(pdf: Path, sources: Path) -> None:
    """Keep the material with its module, so `--source ID=sources/<file>.pdf` and the lesson's `file` resolve."""
    if not pdf.is_file():
        return
    dest = sources / pdf.name
    if dest.exists() or pdf.resolve().parent == sources.resolve():
        return
    sources.mkdir(parents=True, exist_ok=True)
    shutil.copy2(pdf, dest)
    print(f"copied {pdf.name} to {dest.resolve()} (cite it as sources/{pdf.name})")


def _find_text(args, name: str) -> Path | None:
    """An extracted text by path, or by stem under modules/<id>/sources/text, any module's sources/text, or extract/."""
    direct = Path(in_ws(args, name))
    if direct.is_file():
        return direct
    stem = Path(name).stem if Path(name).suffix.lower() in (".txt", ".pdf", ".ipynb") else Path(name).name
    ws = ws_of(args)
    dirs = ([paths.module_dir(ws, args.module) / "sources" / "text"] if args.module else []) + \
        sorted((ws / "modules").glob("*/sources/text")) + [ws / "extract"]
    return next((d / f"{stem}.txt" for d in dirs if (d / f"{stem}.txt").is_file()), None)


def cmd_pages(args) -> int:
    path = _find_text(args, args.source)
    if path is None:
        return fail(f"no extracted text for {args.source!r}: run ALS extract <pdf> --module <id> first, or give the .txt path")
    blocks = extract.read_blocks(path)
    if not blocks:
        return fail(f"{path} has no '=== <name> p.N ===' page markers")
    try:
        wanted = extract.parse_pages(args.range, max(blocks))
    except ValueError as exc:
        return fail(str(exc))
    missing = [n for n in wanted if n not in blocks]
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    for n in wanted:
        if n in blocks:
            print(blocks[n].rstrip("\n") + "\n")
    if missing:
        print(f"not in {path.name}: p.{extract.ranges(missing)} (build-up pages merged into a later page, or not extracted)",
              file=sys.stderr)
    return 0


def cmd_extract(args) -> int:
    ws = ws_of(args)
    if args.out:
        out_dir = Path(args.out)
    elif args.module:
        ensure_module(ws, paths.check_module_id(args.module))
        out_dir = paths.module_dir(ws, args.module) / "sources" / "text"
    else:
        out_dir = ws / "extract"
    rc = 0
    if args.images_only and args.images == "none":
        args.images = "all"
    for f in args.pdfs:
        f = in_ws(args, f)
        if args.module and not args.images_only:
            _copy_source(Path(f), paths.module_dir(ws, args.module) / "sources")
        try:
            rep = extract.extract(Path(f), out_dir, args.pages, args.images, args.dpi, args.keep_builds, args.layout,
                                  text=not args.images_only, images_dir=Path(in_ws(args, args.images_dir)) if args.images_dir else None)
        except (RuntimeError, OSError, ValueError) as exc:
            print(f"FAIL {f}: {exc}", file=sys.stderr)
            rc = 1
            continue
        if rep.get("notebook") and args.images != "none":
            print(f"  {Path(f).name} is a notebook: no page images (its saved image outputs are marked in the text)")
        if not rep["text_written"]:
            print(f"text {Path(rep['text']).resolve() if rep['text'] else '(none yet)'}: left unchanged (--images-only)")
        else:
            print(f"text {Path(rep['text']).resolve()}")
            kept = f"; {rep['kept']} other page(s) kept from the existing file" if rep["kept"] else ""
            unit = "cells (cite cell N as p.N)" if rep.get("notebook") else "pages"
            print(f"  {rep['pages']} {unit}, {rep['written']} written, {rep['chars']} characters ({rep['engine']}){kept}")
        if rep["merged"]:
            print(f"  build-up pages left out (their content is on a later page): {extract.ranges(list(rep['merged']))}")
        if rep["thin"]:
            print(f"  pages without text, probably figures: {extract.ranges(rep['thin'])}")
            if not rep["images"]:
                print("    re-run with --images thin to render them, then look at the PNGs before writing about them")
        for n, path in sorted(rep["images"].items()):
            print(f"  image p.{n}: {path}")
        if args.toc:
            for n, first, chars in rep["toc"]:
                print(f"  p.{n:<4} {chars:>5}  {first}")
    return rc


# ---------------------------------------------------------------- parser

def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="als.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--home", help="learner workspace (default: $ALS_HOME or ./study)")
    p.add_argument("--version", action="version", version=f"academic-learning-skills {paths.version()}")
    sub = p.add_subparsers(dest="cmd", required=True)
    # --home is accepted after the subcommand too; SUPPRESS keeps a value given before it
    home = argparse.ArgumentParser(add_help=False)
    home.add_argument("--home", default=argparse.SUPPRESS, help="learner workspace (default: $ALS_HOME or ./study)")
    plain_add = sub.add_parser
    sub.add_parser = lambda *a, **k: plain_add(*a, parents=[home], **k)

    s = sub.add_parser("where", help="print the workspace path")
    s.set_defaults(fn=cmd_where)

    s = sub.add_parser("init", help="create the learner workspace")
    s.add_argument("--name"); s.add_argument("--programme"); s.add_argument("--timezone"); s.add_argument("--languages"); s.add_argument("--goals", help="semicolon-separated")
    s.set_defaults(fn=cmd_init)

    s = sub.add_parser("remember", help="append a dated preference to profile.md")
    s.add_argument("text"); s.add_argument("--avoid", action="store_true", help="file under ## Avoid"); s.add_argument("--section", default="Remember")
    s.set_defaults(fn=cmd_remember)

    s = sub.add_parser("note", help="save a note to notes/YYYY-MM-DD-<title>.md")
    s.add_argument("title"); s.add_argument("text", help="note text, or - to read stdin"); s.add_argument("--module")
    s.set_defaults(fn=cmd_note)

    s = sub.add_parser("module", help="create, list or log modules")
    s.add_argument("action", choices=["new", "list", "log"]); s.add_argument("id", nargs="?", default="")
    s.add_argument("--title"); s.add_argument("--code"); s.add_argument("--term"); s.add_argument("--exam-date", dest="exam_date"); s.add_argument("--subject"); s.add_argument("--text")
    s.set_defaults(fn=cmd_module)

    def check_flags(s):
        s.add_argument("--json", action="store_true", help='print {"errors": [...], "warnings": [...]} per file')
        s.add_argument("--partial", action="store_true", help="lesson: skip whole-lesson rules (slide count, coverage, retrieval spacing) to check a first chunk")
        s.add_argument("--text-dir", action="append", help="lesson: folder with extracted <stem>.txt files (repeatable; default sources/text beside the module)")

    s = sub.add_parser("validate", help="check data files against the schemas")
    s.add_argument("files", nargs="+"); check_flags(s)
    s.set_defaults(fn=cmd_validate)

    s = sub.add_parser("build", help="build HTML pages from data files")
    s.add_argument("files", nargs="+"); s.add_argument("-o", "--out"); s.add_argument("--no-due", action="store_true", help="do not embed today's due cards")
    s.add_argument("--no-measure", action="store_true", help="lesson: skip the render check in a headless browser")
    check_flags(s)
    s.set_defaults(fn=cmd_build)

    s = sub.add_parser("outline", help="read-only text view of a lesson, slide by slide (for review and grading)")
    s.add_argument("file"); s.add_argument("--all", action="store_true", help="include slides and rows hidden at default depth")
    s.set_defaults(fn=cmd_outline)

    # `measure <page.html>` (render-and-measure gate, phase 2b) is added here as one more subparser.

    s = sub.add_parser("anki", help="export a deck to Anki (.apkg), Anki text, Quizlet or CSV")
    s.add_argument("deck"); s.add_argument("-o", "--out"); s.add_argument("--format", choices=["apkg", "anki-tsv", "quizlet", "csv"], default="apkg")
    s.set_defaults(fn=cmd_anki)

    s = sub.add_parser("ics", help="write an .ics calendar from an events file")
    s.add_argument("events"); s.add_argument("-o", "--out")
    s.set_defaults(fn=cmd_ics)

    s = sub.add_parser("ics-import", help="import an .ics file or URL (e.g. Moodle calendar export) into calendar/events.json")
    s.add_argument("source", nargs="?", help="path or URL (default: $ALS_MOODLE_ICS_URL); URLs are never printed"); s.add_argument("--module", help="assign all events to this module")
    s.add_argument("--map", action="append", help="LMS course label=module-id (repeatable)"); s.add_argument("--since", help="YYYY-MM-DD"); s.add_argument("-o", "--out"); s.add_argument("--replace", action="store_true")
    s.set_defaults(fn=cmd_ics_import)

    s = sub.add_parser("progress", help="import results exported from flashcard/trainer pages, or show progress")
    s.add_argument("action", choices=["import", "show"]); s.add_argument("files", nargs="*"); s.add_argument("--module")
    s.set_defaults(fn=cmd_progress)

    s = sub.add_parser("due", help="list items due for review")
    s.add_argument("--module"); s.add_argument("--within", type=int, default=0, help="include items due in the next N days"); s.add_argument("--json", action="store_true"); s.add_argument("-v", "--verbose", action="store_true")
    s.set_defaults(fn=cmd_due)

    s = sub.add_parser("status", help="workspace summary and recommendations")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_status)

    s = sub.add_parser("dashboard", help="build the progress dashboard page")
    s.add_argument("-o", "--out")
    s.set_defaults(fn=cmd_dashboard)

    s = sub.add_parser("pdf", help="print a built page to PDF with headless Chrome/Edge")
    s.add_argument("html"); s.add_argument("-o", "--out"); s.add_argument("--query", help="page options, e.g. solutions=end or print=1")
    s.set_defaults(fn=cmd_pdf)

    s = sub.add_parser("measure", help="render check of a built lesson in a headless browser (overlap, clipping, contrast, size, maths)")
    s.add_argument("html"); s.add_argument("--mode", choices=["light", "dark", "both"], default="light")
    s.add_argument("--view", choices=["guided", "study", "present"]); s.add_argument("--json", action="store_true")
    s.add_argument("--window", help="window size, default 1280x800 (e.g. 1440x900)")
    s.add_argument("-v", "--verbose", action="store_true", help="also list info findings: slides taller than the window (they scroll; nothing to fix)")
    s.set_defaults(fn=cmd_measure)

    s = sub.add_parser("shot", help="PNG screenshots of lesson slides (1280 wide, as tall as the slide), one per slide")
    s.add_argument("html"); s.add_argument("--slide", default="all", help="3, 3-5, 1,4 or all (numbered as in the data file)")
    s.add_argument("--step", default="last", help="last (default); all = every step revealed at once; each = one PNG per step; or a step number")
    s.add_argument("--mode", choices=["light", "dark"], default="light"); s.add_argument("--view", choices=["guided", "study", "present"])
    s.add_argument("-o", "--out", help="output folder (default <page>-shots beside the page)")
    s.add_argument("--window", help="window size, default 1280x800 (e.g. 1440x900; added to the file names)")
    s.add_argument("--fixed", action="store_true", help="keep the window height (default: the picture grows to show the whole slide)")
    s.set_defaults(fn=cmd_shot)

    s = sub.add_parser("new", help="start a data file from a valid starter")
    s.add_argument("kind", choices=["deck", "lesson", "quiz", "exam", "sheet", "events"]); s.add_argument("out")
    s.add_argument("--title"); s.add_argument("--module"); s.add_argument("--subject"); s.add_argument("--force", action="store_true")
    s.add_argument("--outline", help="lesson: comma-separated layouts, one skeleton slide each, e.g. title,pre,points,steps,check,pitfall,summary ('pre' = opening guess)")
    s.add_argument("--source", action="append", help="lesson: ID=file-or-title of the material (repeatable), e.g. L3=sources/L03.pdf")
    s.add_argument("--mode", choices=["learn", "revise", "present"], help="lesson: preset mode (default from `als.py settings`: learn)")
    s.add_argument("--strict-only", action="store_true", help="lesson: forbid badged gap-fills (bridge / grounded:false)")
    s.add_argument("--depth", choices=["brief", "medium", "deep", "standard"], help="lesson (legacy): maps to mode unless --mode is given")
    s.add_argument("--grounding", choices=["strict", "bridged", "extended"], help="lesson (legacy): override grounding contract")
    s.add_argument("--lang", help="lesson: language code for built-in labels (en, de, ar)")
    s.add_argument("--subtitle", help="lesson: subtitle for the envelope and the title slide (none is written otherwise)")
    s.set_defaults(fn=cmd_new)

    s = sub.add_parser("settings", help="show or change lesson settings (mode, strict_only, lang)")
    s.add_argument("pairs", nargs="*", help="key=value to save, e.g. mode=revise strict_only=on lang=de"); s.add_argument("--module", help="read or save for one module")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_settings)

    s = sub.add_parser("extract", help="lecture PDFs (or Jupyter notebooks, one page per cell) to page-numbered text (and page images) for citing")
    s.add_argument("pdfs", nargs="+"); s.add_argument("-o", "--out", help="output folder"); s.add_argument("--module", help="write to modules/<id>/sources/text")
    s.add_argument("--pages", help="e.g. 1-20,25; with an existing text file only these pages are replaced, the rest are kept")
    s.add_argument("--images", choices=["none", "thin", "all"], default="none", help="render pages as PNG: those without text, or all (of --pages)")
    s.add_argument("--images-only", action="store_true", help="render page images (default all of --pages) and leave the text file alone")
    s.add_argument("--images-dir", help="folder for the page images (default: beside the text); give each lesson its own")
    s.add_argument("--dpi", type=int, help=f"page image resolution (default: {extract.LONG_SIDE_PX} px on the long side)"); s.add_argument("--toc", action="store_true", help="list the first line of every page")
    s.add_argument("--keep-builds", action="store_true", help="keep slides that only add a line to the previous one"); s.add_argument("--layout", action="store_true", help="keep the page layout (wider text)")
    s.set_defaults(fn=cmd_extract)

    s = sub.add_parser("pages", help="print a page range of an extracted text, with its page markers")
    s.add_argument("source", help="the extracted text file, or its name (stem of the PDF), looked up under sources/text")
    s.add_argument("range", help="pages, e.g. 12-18 or 3,5,9-11")
    s.add_argument("--module", help="look in modules/<id>/sources/text first")
    s.set_defaults(fn=cmd_pages)
    return p


def main(argv=None) -> int:
    args = parser().parse_args(argv)
    try:
        return args.fn(args) or 0
    except (ValueError, FileNotFoundError) as exc:
        return fail(str(exc))


if __name__ == "__main__":
    sys.exit(main())
