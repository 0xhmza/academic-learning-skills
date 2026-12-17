"""Rebuild the lesson-benchmark fixtures (Python standard library only).

For every folder in evals/lesson-bench/fixtures/:
  1. figures/*.svg  -> figures/*.png  (raster, so the PDF page carries no extractable text)
  2. slides.html    -> slides.pdf     (headless Chrome / Edge / Chromium / Brave)
  3. compute.py     -> JSON, compared with key.json["computed"]
  4. `als.py extract` on the new PDF: page count and the pages that come out with (almost) no text

Usage:
  python evals/lesson-bench/build_fixtures.py               # everything
  python evals/lesson-bench/build_fixtures.py viterbi-hmm   # one fixture
  python evals/lesson-bench/build_fixtures.py --check       # only steps 3 and 4 (no browser needed)

Set ALS_BROWSER to the browser executable if it is not found automatically.
Exit status is non-zero if any step fails or a check disagrees.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FIXTURES = HERE / "fixtures"
ALS = ROOT / "shared" / "scripts" / "als.py"

BROWSERS = ["chrome", "google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "msedge",
            "microsoft-edge", "brave", "brave-browser"]
BROWSER_PATHS = [
    r"%ProgramFiles%\Google\Chrome\Application\chrome.exe",
    r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe",
    r"%LocalAppData%\Google\Chrome\Application\chrome.exe",
    r"%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe",
    r"%ProgramFiles%\Microsoft\Edge\Application\msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
]
# What each fixture's PDF must look like after extraction.
EXPECT = {
    "viterbi-hmm": {"figure_pages": []},
    "hume-induction": {"figure_pages": []},
    "action-potential": {"figure_pages": [6, 9, 12]},
    "p-values-ar": {"figure_pages": []},
}


def find_browser() -> str | None:
    env = os.environ.get("ALS_BROWSER")
    if env and Path(env).exists():
        return env
    for name in BROWSERS:
        hit = shutil.which(name)
        if hit:
            return hit
    for raw in BROWSER_PATHS:
        p = Path(os.path.expandvars(raw))
        if "%" not in str(p) and p.exists():
            return str(p)
    return None


def run_browser(browser: str, args: list[str], url: str, profile: Path) -> subprocess.CompletedProcess:
    cmd = [browser, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
           f"--user-data-dir={profile}", "--run-all-compositor-stages-before-draw",
           "--virtual-time-budget=5000", *args, url]
    return subprocess.run(cmd, capture_output=True, text=True, timeout=180)


def render_figures(folder: Path, browser: str, profile: Path) -> list[str]:
    done = []
    for svg in sorted((folder / "figures").glob("*.svg")):
        png = svg.with_suffix(".png")
        page = profile.parent / f"{svg.stem}.html"
        page.write_text(
            "<!doctype html><html><head><style>html,body{margin:0;padding:0;overflow:hidden;background:#fff}"
            "img{display:block;width:1280px;height:720px}</style></head>"
            f"<body><img src=\"{svg.resolve().as_uri()}\"></body></html>", encoding="utf-8")
        if png.exists():
            png.unlink()
        run_browser(browser, ["--hide-scrollbars", "--window-size=1280,720", "--force-device-scale-factor=2",
                              f"--screenshot={png.resolve()}"], page.resolve().as_uri(), profile)
        if not png.exists():
            raise RuntimeError(f"browser did not write {png}")
        done.append(png.name)
    return done


def print_pdf(folder: Path, browser: str, profile: Path) -> Path:
    html, pdf = folder / "slides.html", folder / "slides.pdf"
    if pdf.exists():
        pdf.unlink()
    res = run_browser(browser, ["--no-pdf-header-footer", f"--print-to-pdf={pdf.resolve()}"], html.resolve().as_uri(), profile)
    if not pdf.exists():
        raise RuntimeError(f"browser did not write {pdf} (exit {res.returncode}): {res.stderr.strip()[:300]}")
    return pdf


def check_compute(folder: Path) -> str:
    script = folder / "compute.py"
    if not script.exists():
        return "no compute.py"
    res = subprocess.run([sys.executable, str(script)], capture_output=True, text=True, encoding="utf-8", cwd=folder)
    if res.returncode != 0:
        raise RuntimeError(f"{script} failed:\n{res.stderr.strip()}")
    fresh = json.loads(res.stdout)
    key = json.loads((folder / "key.json").read_text(encoding="utf-8"))
    if key.get("computed") != fresh:
        raise RuntimeError(f"{folder.name}: key.json 'computed' differs from compute.py output; paste the new output in")
    return "compute.py output matches key.json"


def check_extract(folder: Path) -> str:
    pdf = folder / "slides.pdf"
    with tempfile.TemporaryDirectory() as tmp:
        # As the skill runs it (build-up pages merged) ...
        res = subprocess.run([sys.executable, str(ALS), "extract", str(pdf), "-o", tmp, "--toc"],
                             capture_output=True, text=True, encoding="utf-8")
        if res.returncode != 0:
            raise RuntimeError(f"als extract failed: {res.stderr.strip()[:300]}")
        # ... and once more with every page kept, for per-page character counts.
        full = Path(tmp) / "all"
        res2 = subprocess.run([sys.executable, str(ALS), "extract", str(pdf), "-o", str(full), "--keep-builds"],
                              capture_output=True, text=True, encoding="utf-8")
        if res2.returncode != 0:
            raise RuntimeError(f"als extract failed: {res2.stderr.strip()[:300]}")
        text = (full / "slides.txt").read_text(encoding="utf-8")
    key = json.loads((folder / "key.json").read_text(encoding="utf-8"))
    counts = {int(n): len(re.sub(r"\s", "", body)) for n, body in
              re.findall(r"=== slides p\.(\d+)[^\n]*===\n(.*?)(?=\n=== slides p\.|\Z)", text, re.S)}
    engine = re.search(r"characters \((\w+)\)", res.stdout)
    total = re.search(r"(\d+)\s+pages", res.stdout)
    merged = re.search(r"build-up pages left out[^:]*:\s*(.+)", res.stdout)
    thin = sorted(n for n, c in counts.items() if c < 40)
    want = EXPECT.get(folder.name, {}).get("figure_pages", [])
    if not set(want) <= set(thin):
        raise RuntimeError(f"{folder.name}: figure pages {want} should extract (almost) no text; thin pages are {thin}")
    expected_pages = key.get("total_pages")
    if expected_pages and total and int(total.group(1)) != expected_pages:
        raise RuntimeError(f"{folder.name}: PDF has {total.group(1)} pages, key says {expected_pages}")
    flat = " ".join(text.split())
    for item in key.get("verbatim", []):
        if " ".join(item["text"].split()) not in flat:
            raise RuntimeError(f"{folder.name}: verbatim passage not found in the PDF text: {item['text'][:60]}...")
    expected_builds = key.get("build_up_pages")
    got_builds = merged.group(1).strip() if merged else ""
    if expected_builds is not None and got_builds != expected_builds:
        raise RuntimeError(f"{folder.name}: extract merged build-up pages {got_builds!r}, key says {expected_builds!r}")
    return (f"extract: {total.group(1) if total else '?'} pages via {engine.group(1) if engine else '?'}; "
            f"build-up pages merged: {got_builds or 'none'}; "
            f"thin pages {thin} (non-space chars {[counts[n] for n in thin]})")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", nargs="*", help="fixture folder names (default: all)")
    ap.add_argument("--check", action="store_true", help="skip figure rendering and PDF printing")
    args = ap.parse_args(argv)
    folders = [FIXTURES / n for n in args.names] if args.names else sorted(p for p in FIXTURES.iterdir() if p.is_dir())
    browser = None if args.check else find_browser()
    if not args.check and not browser:
        print("no Chrome/Edge/Chromium/Brave found; set ALS_BROWSER or use --check", file=sys.stderr)
        return 2
    failed = False
    with tempfile.TemporaryDirectory() as tmp:
        profile = Path(tmp) / "profile"
        profile.mkdir()
        for folder in folders:
            print(f"== {folder.name}")
            try:
                if not args.check:
                    figs = render_figures(folder, browser, profile)
                    if figs:
                        print("  figures:", ", ".join(figs))
                    print("  pdf:", print_pdf(folder, browser, profile).relative_to(ROOT))
                print(" ", check_compute(folder))
                print(" ", check_extract(folder))
            except Exception as exc:  # report and continue with the next fixture
                failed = True
                print(f"  FAILED: {exc}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
