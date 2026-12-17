"""Pedagogical quality auditor for ALS visual lessons (.json or built .html).

Computes quantitative metrics mirroring the forensic audit criteria:
  - Slide counts and scope adherence (teaching slides at default depth: warning above 14, error above 18;
    questions, title, section, objectives and summary do not count and have no limit)
  - Teaching-slide explanation word counts (mean, median, min, max)
  - Coverage of lead, explain/about, points[].detail, takeaway, visual explain & per-step captions
  - Banned meta-reporting phrase count (with slide + phrase details)
  - Unused LaTeX macros
  - Visual diversity (real data/math/matrix/diagram visuals vs flowcharts)
  - Tagged gap-fills (bridge, intuition, grounded: false)
  - Fail-closed v0.4.0 validator errors & warnings

Usage:
    python tools/audit_lesson.py path/to/lesson.json [or .html]
    python tools/audit_lesson.py --compare arm_a.html arm_b.html
    python tools/audit_lesson.py --json path/to/lesson.html
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "shared" / "scripts"))

from als_lib import validate, viz_ids  # noqa: E402


def load_lesson(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".html":
        m = re.search(r'<script type="application/json" id="als-data">(.*?)</script>', text, re.S)
        if not m:
            raise ValueError(f"no als-data JSON block found in {path}")
        return json.loads(m.group(1))
    return json.loads(text)


def audit_data(data: dict) -> dict:
    slides = data.get("slides") or []
    teaching = [s for s in slides if s.get("layout") not in validate.STRUCTURAL_OR_CHECK]
    checks = [s for s in slides if s.get("layout") in ("check", "recall")]
    visuals = [s for s in slides if s.get("layout") in validate.VISUAL_LAYOUTS]
    flows = [s for s in visuals if s.get("layout") == "flow"]
    points_slides = [s for s in slides if s.get("layout") == "points"]

    word_counts = [validate.explanation_words(s) for s in teaching]
    lead_ok = sum(1 for s in teaching if str(s.get("lead") or "").strip())
    own_head_layouts = {"definition", "quote", "check", "recall"}
    own_head_slides = [s for s in slides if s.get("layout") in own_head_layouts]
    own_head_lead = sum(1 for s in own_head_slides if str(s.get("lead") or "").strip())

    def has_explain(s: dict) -> bool:
        lay = s.get("layout")
        if lay == "text":
            return bool(str(s.get("body") or "").strip())
        if lay == "code":
            return bool(str(s.get("about") or "").strip())
        return bool(str(s.get("explain") or "").strip())

    explain_ok = sum(1 for s in teaching if has_explain(s))
    explain_words_only = [
        validate._words(s.get("body" if s.get("layout") == "text" else "about" if s.get("layout") == "code" else "explain"))
        for s in teaching
        if has_explain(s)
    ]
    takeaway_ok = sum(1 for s in teaching if str(s.get("takeaway") or "").strip())

    total_pts = sum(len(s.get("points") or []) for s in points_slides)
    detail_pts = sum(
        1
        for s in points_slides
        for item in (s.get("points") or [])
        if isinstance(item, dict) and str(item.get("detail") or "").strip()
    )

    vis_explain_ok = sum(1 for s in visuals if str(s.get("explain") or "").strip())
    vis_captions_ok = 0
    for s in visuals:
        if s.get("layout") == "figure":
            marks = s.get("marks") or []
            if (marks and all(str(m.get("text") or "").strip() for m in marks)) or str(s.get("caption") or "").strip():
                vis_captions_ok += 1
        else:
            step_n = len(s["steps"]) if s.get("steps") else (viz_ids.auto_step_count(s) if s.get("layout") in viz_ids.KINDS else 1)
            caps = s.get("captions")
            if caps and len(caps) == step_n and all(str(c or "").strip() for c in caps):
                vis_captions_ok += 1
            elif step_n <= 1 and str(s.get("caption") or "").strip():
                vis_captions_ok += 1

    meta_hits: list[dict] = []
    for idx, s in enumerate(slides):
        for field_path, phrase, has_verb in validate.find_meta_phrases(s, str(data.get("lang") or "en").split("-")[0].lower()):
            meta_hits.append({"slide": idx + 1, "field": field_path, "phrase": phrase,
                              "severity": "error" if has_verb else "warning"})

    macros = data.get("macros") or {}
    buf: list[str] = []
    validate._collect_strings(slides, buf)
    blob = "\n".join(buf)
    unused_macros = [k for k in macros if not re.search(re.escape(str(k)) + r"(?![A-Za-z])", blob)]

    bridge_n = sum(1 for s in slides if str(s.get("bridge") or "").strip())
    intuition_n = sum(1 for s in slides if str(s.get("intuition") or "").strip())
    ungrounded_n = sum(1 for s in slides if s.get("grounded") is False)
    deep_tagged = sum(1 for s in slides if s.get("level") in ("medium", "deep"))
    def_depth = validate.default_depth_name(data)
    def_rank = validate.DEPTH_RANK.get(def_depth, 1)
    hidden_slides = sum(1 for s in slides if validate.level_rank(s) > def_rank)
    budget = sum(1 for s in teaching if validate.level_rank(s) <= def_rank)  # what L-SCOPE-1/2 count
    hidden_steps = sum(
        1
        for s in slides
        if s.get("layout") == "steps" and validate.level_rank(s) <= def_rank
        for row in (s.get("steps") or [])
        if isinstance(row, dict) and validate.level_rank(row) > def_rank
    )
    code_slides = sum(1 for s in slides if s.get("layout") == "code")

    titled_teaching = [s for s in teaching if s.get("layout") not in ("definition", "quote") and str(s.get("title") or "").strip()]
    claim_titles = sum(1 for s in titled_teaching if len(str(s["title"]).split()) >= 4)

    errs, warns = validate.validate_data(data)

    return {
        "title": data.get("title", ""),
        "mode": validate.resolve_lesson_mode(data),
        "grounding": data.get("grounding", ""),
        "depth": data.get("depth", ""),
        "explain_setting": data.get("explain", ""),
        "total_slides": len(slides),
        "teaching_slides": len(teaching),
        "budget_slides": budget,
        "check_recall_slides": len(checks),
        "visual_slides": len(visuals),
        "flow_visuals": len(flows),
        "non_flow_visuals": len(visuals) - len(flows),
        "visual_layouts": [s.get("layout") for s in visuals],
        "words_mean": round(statistics.mean(word_counts), 1) if word_counts else 0.0,
        "words_median": round(statistics.median(word_counts), 1) if word_counts else 0.0,
        "words_min": min(word_counts) if word_counts else 0,
        "words_max": max(word_counts) if word_counts else 0,
        "explain_prose_mean": round(statistics.mean(explain_words_only), 1) if explain_words_only else 0.0,
        "lead_covered": lead_ok,
        "lead_total": len(teaching),
        "own_head_lead_covered": own_head_lead,
        "own_head_total": len(own_head_slides),
        "explain_covered": explain_ok,
        "explain_total": len(teaching),
        "points_detail_covered": detail_pts,
        "points_detail_total": total_pts,
        "visual_explain_covered": vis_explain_ok,
        "visual_captions_covered": vis_captions_ok,
        "takeaway_covered": takeaway_ok,
        "claim_headline_covered": claim_titles,
        "claim_headline_total": len(titled_teaching),
        "meta_reporting_count": len(meta_hits),
        "meta_reporting_slides": sorted({h["slide"] for h in meta_hits}),
        "meta_reporting_hits": meta_hits,
        "macros_defined": len(macros),
        "macros_unused": unused_macros,
        "bridge_count": bridge_n,
        "intuition_count": intuition_n,
        "grounded_false_count": ungrounded_n,
        "level_tagged_slides": deep_tagged,
        "hidden_slides_at_default_depth": hidden_slides,
        "hidden_steps_at_default_depth": hidden_steps,
        "code_slides": code_slides,
        "v040_error_count": len(errs),
        "v040_warning_count": len(warns),
        "v040_errors": errs,
        "v040_warnings": warns,
    }


def audit_file(path: Path) -> dict:
    return audit_data(load_lesson(path))


def _ratio(a: int, b: int) -> str:
    if b == 0:
        return "0/0 (n/a)"
    return f"{a}/{b} ({round(a / b * 100)}%)"


def format_compare(name_a: str, a: dict, name_b: str, b: dict) -> str:
    rows = [
        ("Envelope (`mode` / `grounding` / `explain`)", f"{a['mode']} / {a['grounding'] or '-'} / {a['explain_setting'] or '-'}", f"{b['mode']} / {b['grounding'] or '-'} / {b['explain_setting'] or '-'}"),
        ("Total slides (no cap)", str(a["total_slides"]), str(b["total_slides"])),
        ("Teaching slides at default depth (warn > 14, cap 18)", str(a["budget_slides"]), str(b["budget_slides"])),
        ("Teaching / Check+Recall slides", f"{a['teaching_slides']} / {a['check_recall_slides']}", f"{b['teaching_slides']} / {b['check_recall_slides']}"),
        ("Explanation words/slide (mean / median / min–max)", f"{a['words_mean']} / {a['words_median']} / {a['words_min']}–{a['words_max']}", f"{b['words_mean']} / {b['words_median']} / {b['words_min']}–{b['words_max']}"),
        ("Side-panel `explain`/`about` mean words", str(a["explain_prose_mean"]), str(b["explain_prose_mean"])),
        ("`lead` bridge coverage (teaching slides)", _ratio(a["lead_covered"], a["lead_total"]), _ratio(b["lead_covered"], b["lead_total"])),
        ("`lead` on `OWN_HEAD` (`def`/`quote`/`check`/`recall`)", _ratio(a["own_head_lead_covered"], a["own_head_total"]), _ratio(b["own_head_lead_covered"], b["own_head_total"])),
        ("`explain`/`about`/`body` coverage", _ratio(a["explain_covered"], a["explain_total"]), _ratio(b["explain_covered"], b["explain_total"])),
        ("`points[].detail` coverage", _ratio(a["points_detail_covered"], a["points_detail_total"]), _ratio(b["points_detail_covered"], b["points_detail_total"])),
        ("`takeaway` coverage", _ratio(a["takeaway_covered"], a["teaching_slides"]), _ratio(b["takeaway_covered"], b["teaching_slides"])),
        ("Visual slides (non-flow / flow)", f"{a['visual_slides']} ({a['non_flow_visuals']} / {a['flow_visuals']})", f"{b['visual_slides']} ({b['non_flow_visuals']} / {b['flow_visuals']})"),
        ("Visual `explain` coverage", _ratio(a["visual_explain_covered"], a["visual_slides"]), _ratio(b["visual_explain_covered"], b["visual_slides"])),
        ("Visual step-matched `captions` coverage", _ratio(a["visual_captions_covered"], a["visual_slides"]), _ratio(b["visual_captions_covered"], b["visual_slides"])),
        ("Assertion-style titles (>= 4 words)", _ratio(a["claim_headline_covered"], a["claim_headline_total"]), _ratio(b["claim_headline_covered"], b["claim_headline_total"])),
        ("Banned meta-reporting hits (slides)", f"{a['meta_reporting_count']} ({len(a['meta_reporting_slides'])} slides)", f"{b['meta_reporting_count']} ({len(b['meta_reporting_slides'])} slides)"),
        ("Unused LaTeX macros", f"{len(a['macros_unused'])} / {a['macros_defined']}", f"{len(b['macros_unused'])} / {b['macros_defined']}"),
        ("Tagged gap-fills (`bridge` / `intuition` / `grounded:false`)", f"{a['bridge_count']} / {a['intuition_count']} / {a['grounded_false_count']}", f"{b['bridge_count']} / {b['intuition_count']} / {b['grounded_false_count']}"),
        ("Hidden at default depth (slides / steps)", f"{a['hidden_slides_at_default_depth']} / {a['hidden_steps_at_default_depth']}", f"{b['hidden_slides_at_default_depth']} / {b['hidden_steps_at_default_depth']}"),
        ("Code walkthrough slides", str(a["code_slides"]), str(b["code_slides"])),
        ("v0.4.0 hard build errors / warnings", f"{a['v040_error_count']} / {a['v040_warning_count']}", f"{b['v040_error_count']} / {b['v040_warning_count']}"),
    ]
    lines = [f"| Metric | {name_a} | {name_b} |", "|---|---|---|"]
    for label, va, vb in rows:
        lines.append(f"| {label} | {va} | {vb} |")
    return "\n".join(lines)


def main(argv=None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("files", nargs="+", help="One lesson (.json/.html), or two with --compare")
    p.add_argument("--compare", action="store_true", help="Print side-by-side Markdown comparison table for two lessons")
    p.add_argument("--json", action="store_true", help="Print raw JSON metrics")
    args = p.parse_args(argv)
    if args.compare:
        if len(args.files) != 2:
            print("error: --compare expects exactly two files", file=sys.stderr)
            return 1
        pa, pb = Path(args.files[0]), Path(args.files[1])
        a, b = audit_file(pa), audit_file(pb)
        if args.json:
            print(json.dumps({"a": a, "b": b}, indent=2, ensure_ascii=False))
        else:
            print(format_compare(pa.stem, a, pb.stem, b))
        return 0
    for f in args.files:
        res = audit_file(Path(f))
        if args.json:
            print(json.dumps(res, indent=2, ensure_ascii=False))
        else:
            print(f"=== {f} ===")
            print(f"  slides: {res['total_slides']} total ({res['teaching_slides']} teaching ({res['budget_slides']} at default depth count against the budget), {res['check_recall_slides']} check/recall, {res['code_slides']} code, {res['visual_slides']} visual: {res['visual_layouts']})")
            print(f"  words/teaching slide: mean {res['words_mean']}, median {res['words_median']}, range {res['words_min']}-{res['words_max']} (explain mean {res['explain_prose_mean']})")
            print(f"  coverage: lead {_ratio(res['lead_covered'], res['lead_total'])}, explain {_ratio(res['explain_covered'], res['explain_total'])}, points.detail {_ratio(res['points_detail_covered'], res['points_detail_total'])}, visual captions {_ratio(res['visual_captions_covered'], res['visual_slides'])}")
            print(f"  depth: {res['hidden_slides_at_default_depth']} hidden slide(s), {res['hidden_steps_at_default_depth']} hidden step(s) at default depth")
            print(f"  defects: {res['meta_reporting_count']} meta-reporting hits, {len(res['macros_unused'])} unused macros, {res['v040_error_count']} v0.4.0 errors, {res['v040_warning_count']} warnings")
            for err in res["v040_errors"]:
                print(f"    error: {err}")
            for warn in res["v040_warnings"]:
                print(f"    warning: {warn}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
