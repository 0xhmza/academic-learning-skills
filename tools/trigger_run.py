#!/usr/bin/env python3
"""Run the trigger set in evals/triggers.json through headless Claude Code sessions and grade them.

Each run starts `claude -p "<prompt>"` in a fresh temporary folder that holds a small lecture PDF,
with this repository loaded as a plugin (`--plugin-dir`) and streaming JSON output. A run is a hit
when the transcript contains a Skill tool call for the target skill (with or without the plugin
prefix) or for one of its command aliases (for visual-lesson: als-lesson). The whole transcript is
graded, not only the first action; the first action is recorded as well.

Sessions are billed. Start with --dry-run, then a single prompt (--only direct:1 --runs 1). The CLI
must be signed in (`claude auth login`), or CLAUDE_CODE_OAUTH_TOKEN or ANTHROPIC_API_KEY must be set;
runs that fail to authenticate are reported as errors and left out of the rates.

    python tools/trigger_run.py --dry-run
    python tools/trigger_run.py --only direct:1 --runs 1 --model sonnet
    python tools/trigger_run.py --runs 3 --model opus --out evals/results/opus.jsonl

Prompts are sent exactly as written in triggers.json; nothing about the user or the machine is added.
By default the child session ignores user settings (--setting-sources project) and MCP servers, so
only this plugin's skills are listed, and Claude Code's own session variables are removed from its
environment so a run started inside another session behaves like one started from a terminal.
Standard library only.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POSITIVE = {"direct", "indirect", "should"}
CLASS_ORDER = ["direct", "indirect", "near_miss", "control", "should", "should_not"]
# Variables a child session still needs; every other CLAUDE*/CLAUDECODE variable is dropped.
ENV_KEEP = {"CLAUDE_CONFIG_DIR", "CLAUDE_CODE_GIT_BASH_PATH", "CLAUDE_CODE_OAUTH_TOKEN",
            "CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX", "CLAUDE_CODE_USE_FOUNDRY"}

FIXTURE_LINES = [
    "Lecture 5: Eigenvalues and eigenvectors",
    "",
    "Definition. A non-zero vector v is an eigenvector of A if Av = lambda v.",
    "lambda is the eigenvalue belonging to v.",
    "Characteristic polynomial: det(A - lambda I) = 0.",
    "Example: A = [[2, 1], [1, 2]] has eigenvalues 1 and 3.",
    "Eigenvectors: (1, -1) for lambda = 1 and (1, 1) for lambda = 3.",
    "Diagonalisation: A = P D P^-1 when A has n independent eigenvectors.",
]


def minimal_pdf(lines: list[str]) -> bytes:
    """A one-page PDF with plain Helvetica text, so prompts about 'my lecture' have a file to find."""
    def esc(s: str) -> str:
        return s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    text = "BT /F1 12 Tf 72 740 Td 16 TL " + " ".join(f"({esc(l)}) Tj T*" for l in lines) + " ET"
    objs = [
        "<< /Type /Catalog /Pages 2 0 R >>",
        "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R "
        "/Resources << /Font << /F1 5 0 R >> >> >>",
        f"<< /Length {len(text.encode('latin-1'))} >>\nstream\n{text}\nendstream",
        "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for i, body in enumerate(objs, 1):
        offsets.append(len(out))
        out += f"{i} 0 obj\n{body}\nendobj\n".encode("latin-1")
    xref = len(out)
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode("latin-1")
    for off in offsets:
        out += f"{off:010d} 00000 n \n".encode("latin-1")
    out += f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode("latin-1")
    return bytes(out)


def make_workspace(fixture: str | None) -> Path:
    ws = Path(tempfile.mkdtemp(prefix="als-trigger-"))
    if fixture:
        shutil.copytree(fixture, ws, dirs_exist_ok=True)
    else:
        (ws / "lecture-05.pdf").write_bytes(minimal_pdf(FIXTURE_LINES))
    return ws


def child_env(keep_all: bool) -> dict[str, str]:
    env = dict(os.environ)
    if keep_all:
        return env
    for k in list(env):
        if (k == "CLAUDECODE" or k.startswith("CLAUDE_")) and k not in ENV_KEEP:
            del env[k]
    return env


def load_cases(path: Path, skill: str, classes: list[str] | None, only: str | None) -> tuple[list[dict], dict]:
    data = json.loads(path.read_text(encoding="utf-8"))["skills"]
    if skill not in data:
        raise SystemExit(f"skill {skill!r} not in {path}; choose from {', '.join(data)}")
    entry = data[skill]
    cases = []
    for cls in CLASS_ORDER:
        for i, prompt in enumerate(entry.get(cls, []), 1):
            cases.append({"class": cls, "index": i, "prompt": prompt})
    if only:
        cls, _, idx = only.partition(":")
        cases = [c for c in cases if c["class"] == cls and (not idx or c["index"] == int(idx))]
    elif classes:
        cases = [c for c in cases if c["class"] in classes]
    if not cases:
        raise SystemExit("no prompts selected")
    return cases, entry


def matches(name: str, skill: str, aliases: list[str]) -> str | None:
    base = name.strip().lstrip("/").split()[0] if name.strip() else ""
    base = base.split(":")[-1]
    if base == skill:
        return "skill"
    if base in aliases:
        return "alias"
    return None


def run_once(args, case: dict, skill: str, aliases: list[str], claude: str) -> dict:
    ws = make_workspace(args.fixture)
    cmd = [claude, "-p", case["prompt"], "--output-format", "stream-json", "--verbose",
           "--no-session-persistence", "--plugin-dir", str(ROOT), "--strict-mcp-config",
           "--max-turns", str(args.max_turns), "--max-budget-usd", str(args.max_budget_usd),
           "--permission-prompts", "none"]
    if not args.user_settings:
        cmd += ["--setting-sources", "project"]
    if args.model:
        cmd += ["--model", args.model]
    rec = {"skill": skill, "class": case["class"], "index": case["index"], "prompt": case["prompt"],
           "model": args.model or "default", "hit": False, "via": None, "skill_calls": [], "tools": [],
           "first_action": None, "plugin_listed": None, "cost_usd": None, "stopped_early": False,
           "error": None}
    if args.dry_run:
        rec["command"] = cmd
        shutil.rmtree(ws, ignore_errors=True)
        return rec
    t0 = time.time()
    proc = subprocess.Popen(cmd, cwd=ws, env=child_env(args.keep_env), stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
    timer = threading.Timer(args.timeout, proc.kill)
    timer.start()
    stderr_lines: list[str] = []
    threading.Thread(target=lambda: stderr_lines.extend(proc.stderr), daemon=True).start()
    try:
        for line in proc.stdout:
            line = line.strip()
            if not line.startswith("{"):
                continue
            try:
                ev = json.loads(line)
            except json.JSONDecodeError:
                continue
            kind = ev.get("type")
            if kind == "system" and ev.get("subtype") == "init":
                listed = [str(x) for x in (ev.get("skills") or []) + (ev.get("slash_commands") or [])]
                rec["plugin_listed"] = any(matches(x, skill, aliases) for x in listed)
            elif kind == "assistant":
                for block in (ev.get("message") or {}).get("content") or []:
                    if (block.get("type") == "text" and block.get("text", "").strip()
                            and rec["first_action"] is None and not ev.get("error")):
                        rec["first_action"] = "text"
                    if block.get("type") != "tool_use":
                        continue
                    name = block.get("name", "")
                    inp = block.get("input") or {}
                    rec["tools"].append(name)
                    target = None
                    if name == "Skill":
                        target = str(inp.get("skill") or inp.get("command") or inp.get("name") or "")
                    elif name == "SlashCommand":
                        target = str(inp.get("command") or "")
                    if rec["first_action"] is None:
                        rec["first_action"] = f"{name}:{target}" if target is not None else name
                    if target is not None:
                        rec["skill_calls"].append(target)
                        via = matches(target, skill, aliases)
                        if via and not rec["hit"]:
                            rec["hit"], rec["via"] = True, via
                        if not args.no_stop_early:
                            rec["stopped_early"] = True
                            proc.kill()
                            break
            elif kind == "result":
                rec["cost_usd"] = ev.get("total_cost_usd")
                if ev.get("is_error"):
                    rec["error"] = str(ev.get("result") or ev.get("subtype"))[:300]
            if rec["stopped_early"]:
                break
        proc.wait(timeout=30)
    except Exception as exc:  # report, do not abort the whole set
        rec["error"] = f"{type(exc).__name__}: {exc}"
        proc.kill()
    finally:
        timer.cancel()
    rec["seconds"] = round(time.time() - t0, 1)
    if proc.returncode not in (0, None) and not rec["stopped_early"] and not rec["error"]:
        tail = "".join(stderr_lines)[-300:].strip()
        rec["error"] = f"exit {proc.returncode}" + (f": {tail}" if tail else "")
    if not args.keep_workspace:
        shutil.rmtree(ws, ignore_errors=True)
    else:
        rec["workspace"] = str(ws)
    return rec


def summarise(results: list[dict], bar: dict) -> bool:
    ok = True
    print("\nclass       hits/runs  rate   bar     verdict   (runs with errors are left out of the rates)")
    for cls in CLASS_ORDER:
        rows = [r for r in results if r["class"] == cls and not r["error"]]
        if not rows:
            if any(r["class"] == cls for r in results):
                print(f"{cls:<11} no run without an error")
                ok = False
            continue
        hits = sum(r["hit"] for r in rows)
        rate = hits / len(rows)
        limit = bar.get(cls)
        if limit is None:
            verdict = "-"
        elif cls in POSITIVE:
            verdict = "pass" if rate >= limit else "below bar"
        else:
            verdict = "pass" if rate <= limit else "above bar"
        ok &= verdict in ("pass", "-")
        lim = "-" if limit is None else (f">= {limit:.2f}" if cls in POSITIVE else f"<= {limit:.2f}")
        print(f"{cls:<11} {hits:>4}/{len(rows):<5} {rate:5.2f}  {lim:<7} {verdict}")
    alias = sum(r["via"] == "alias" for r in results)
    errors = sum(bool(r["error"]) for r in results)
    cost = sum(r["cost_usd"] or 0 for r in results)
    print(f"command-alias hits: {alias}; runs with errors: {errors}; reported cost: ${cost:.2f}")
    return ok


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Run trigger prompts through headless Claude Code sessions.")
    ap.add_argument("--skill", default="visual-lesson")
    ap.add_argument("--file", default=str(ROOT / "evals" / "triggers.json"))
    ap.add_argument("--classes", help="comma-separated, e.g. direct,indirect (default: all)")
    ap.add_argument("--only", help="one class or one prompt, e.g. indirect or direct:1 (1-based)")
    ap.add_argument("--runs", type=int, default=3, help="runs per prompt (default 3)")
    ap.add_argument("--model", help="model alias or id passed to claude --model (default: Claude Code's default)")
    ap.add_argument("--max-turns", type=int, default=4, help="agent turns per run (default 4)")
    ap.add_argument("--max-budget-usd", type=float, default=0.5, help="spending cap per run (default 0.5)")
    ap.add_argument("--timeout", type=int, default=300, help="seconds per run (default 300)")
    ap.add_argument("--fixture", help="folder copied into each run's workspace (default: one small lecture PDF)")
    ap.add_argument("--out", help="append one JSON line per run to this file")
    ap.add_argument("--claude", default=None, help="path to the claude executable")
    ap.add_argument("--user-settings", action="store_true", help="also load user settings and plugins")
    ap.add_argument("--keep-env", action="store_true", help="pass Claude Code session variables to the child")
    ap.add_argument("--no-stop-early", action="store_true", help="keep running after the first Skill call")
    ap.add_argument("--keep-workspace", action="store_true")
    ap.add_argument("--dry-run", action="store_true", help="print the commands without running them")
    args = ap.parse_args(argv)

    classes = [c.strip() for c in args.classes.split(",")] if args.classes else None
    cases, entry = load_cases(Path(args.file), args.skill, classes, args.only)
    aliases = list(entry.get("aliases", []))
    bar = {k: v for k, v in (entry.get("bar") or {}).items() if isinstance(v, (int, float))}
    claude = args.claude or shutil.which("claude")
    if not claude and not args.dry_run:
        print("claude executable not found; pass --claude <path>", file=sys.stderr)
        return 2
    claude = claude or "claude"
    total = len(cases) * args.runs
    print(f"{args.skill}: {len(cases)} prompts x {args.runs} runs = {total} sessions"
          + (" (dry run)" if args.dry_run else ""))
    out = open(args.out, "a", encoding="utf-8") if args.out else None
    results = []
    try:
        for case in cases:
            for run in range(1, args.runs + 1):
                rec = run_once(args, case, args.skill, aliases, claude)
                rec["run"] = run
                results.append(rec)
                if args.dry_run:
                    print(" ".join(json.dumps(c) if " " in c else c for c in rec["command"]))
                    continue
                mark = "HIT " if rec["hit"] else "miss"
                print(f"{mark} {case['class']}:{case['index']} run {run} first={rec['first_action']} "
                      f"skills={rec['skill_calls']} listed={rec['plugin_listed']} "
                      f"{rec['seconds']}s" + (f" ERROR {rec['error']}" if rec["error"] else ""))
                if out:
                    out.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    out.flush()
    finally:
        if out:
            out.close()
    if args.dry_run:
        return 0
    return 0 if summarise(results, bar) else 1


if __name__ == "__main__":
    sys.exit(main())
