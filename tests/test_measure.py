"""Render check (als_lib.measure, `als.py measure` / `shot`): parsing and formatting from a canned DOM dump,
the rule registry, and an integration run that is skipped when no headless browser is installed."""
from __future__ import annotations

import io
import json
import re
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "shared" / "scripts"))

from als_lib import build, measure  # noqa: E402
from als_lib.findings import RULES, grouped  # noqa: E402
from als_lib.pdf import find_browser  # noqa: E402

RESULT = {
    "done": True, "slides": 3, "viewport": [1280, 800], "mode": "light", "view": "guided", "math": "ok", "steps": 7,
    "findings": [
        {"rule": "R-OVL-1", "severity": "error", "slide": 2, "step": 3, "title": "Edges meet in the middle",
         "field": "a>b / c>b", "found": 'dot" over "dot', "why": "two labels in the drawing overlap",
         "fix": 'shorten the edge label, or give that edge a "curve"'},
        {"rule": "R-OVF-1", "severity": "warning", "slide": 3, "step": 0, "title": "Wide table", "field": "rows",
         "found": "212px cut off", "why": "the table is wider than the slide", "fix": "use fewer columns"},
        {"rule": "R-OVF-1", "severity": "error", "slide": 3, "step": 1, "title": "Wide table", "field": "math",
         "found": "a+b", "why": "a display formula is cut off", "fix": "split the formula"},
        {"rule": "R-NOPE-9", "severity": "error", "slide": 1, "why": "unknown rules are ignored"},
    ],
}
DUMP = ("<html><body><script>/* the JSON script element (id als-measure) */</script>"
        '<script type="application/json" id="als-data">{"kind":"lesson","slides":[{},{},{}]}</script>'
        '<script type="application/json" id="als-measure">' + json.dumps(RESULT).replace("<", "\\u003c") + "</script></body></html>")


class TestParsing(unittest.TestCase):
    def test_parse_dump_reads_the_last_block(self):
        data = measure.parse_dump(DUMP)
        self.assertEqual(data["slides"], 3)
        self.assertEqual(len(data["findings"]), 4)

    def test_missing_or_broken_block_is_unavailable_not_a_crash(self):
        with self.assertRaises(measure.Unavailable):
            measure.parse_dump("<html><body>no result</body></html>")
        with self.assertRaises(measure.Unavailable):
            measure.parse_dump('<script type="application/json" id="als-measure">{"done": false}</script>')

    def test_findings_keep_the_validator_shape_and_severity(self):
        fs = measure.to_findings(measure.parse_dump(DUMP))
        self.assertEqual([f.rule for f in fs], ["R-OVL-1", "R-OVF-1", "R-OVF-1"])  # unknown rule dropped
        ovl, ovf_w, ovf_e = fs
        self.assertTrue(ovl.is_error and not ovf_w.is_error and ovf_e.is_error)
        self.assertEqual(ovl.field, "step 3 a>b / c>b")
        self.assertEqual(ovf_w.field, "rows")
        self.assertEqual(set(ovl.as_dict()), {"rule", "slide", "title", "field", "found", "why", "fix"})
        lines = grouped(fs)
        self.assertEqual(lines[0], '  slide 2 "Edges meet in the middle"')
        self.assertTrue(lines[1].startswith('    E R-OVL-1 step 3 a>b / c>b "dot" over "dot": two labels in the drawing overlap. Fix: '))
        self.assertIn('    W R-OVF-1 rows "212px cut off": the table is wider than the slide. Fix: use fewer columns', lines)

    def test_second_mode_is_named(self):
        fs = measure.to_findings(RESULT, "dark")
        self.assertTrue(fs[0].why.endswith("(dark mode)"))

    def test_slide_lists(self):
        self.assertEqual(measure.parse_slides("all", 4), [1, 2, 3, 4])
        self.assertEqual(measure.parse_slides(None, 2), [1, 2])
        self.assertEqual(measure.parse_slides("3", 5), [3])
        self.assertEqual(measure.parse_slides("2-4", 5), [2, 3, 4])
        self.assertEqual(measure.parse_slides("5,1,1", 5), [1, 5])
        with self.assertRaises(ValueError):
            measure.parse_slides("7", 5)

    def test_slide_count_from_a_built_page(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "page.html"
            p.write_text(DUMP, encoding="utf-8")
            self.assertEqual(measure.slide_count(p), 3)


class TestRegistry(unittest.TestCase):
    def test_every_rule_in_the_template_is_registered(self):
        page = (ROOT / "shared" / "templates" / "lesson.html").read_text(encoding="utf-8")
        ids = set(re.findall(r"'(R-[A-Z]+-\d+)'", page))
        self.assertGreaterEqual(ids, {"R-OVF-1", "R-OVL-1", "R-CLIP-1", "R-CON-1", "R-FNT-1", "R-MATH-1"})
        table = re.search(r"var MRULES = (\{[^}]*\})", page).group(1)
        for rid in ids:
            with self.subTest(rule=rid):
                self.assertIn(rid, RULES)
                sev = re.search(re.escape(rid) + r"': '(\w+)'", table).group(1)
                self.assertEqual(sev, RULES[rid][0], f"{rid}: lesson.html and findings.RULES disagree on the severity")

    def test_url_options_are_documented_in_the_template(self):
        page = (ROOT / "shared" / "templates" / "lesson.html").read_text(encoding="utf-8")
        for opt in ("params.get('slide')", "params.get('step')", "params.get('measure')", "params.get('still')"):
            self.assertIn(opt, page)
        core = (ROOT / "shared" / "templates" / "core.js").read_text(encoding="utf-8")
        self.assertIn("mode=(light|dark)", core)


class TestCommands(unittest.TestCase):
    def run_cli(self, *argv) -> tuple[int, str]:
        sys.path.insert(0, str(ROOT / "shared" / "scripts"))
        import als  # noqa: E402
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = als.main(list(argv))
        return rc, buf.getvalue()

    def test_no_browser_is_a_skip_not_a_failure(self):
        orig = measure.find_browser
        measure.find_browser = lambda: None
        try:
            with tempfile.TemporaryDirectory() as d:
                p = Path(d) / "page.html"
                p.write_text(DUMP, encoding="utf-8")
                rc, out = self.run_cli("measure", str(p))
                self.assertEqual(rc, 0)
                self.assertIn("render check skipped", out)
                self.assertIn("ALS_BROWSER", out)
        finally:
            measure.find_browser = orig

    def test_data_files_are_refused(self):
        rc, _ = self.run_cli("measure", "lesson.json")
        self.assertEqual(rc, 1)


@unittest.skipUnless(find_browser(), "no headless Chrome, Edge, Chromium or Brave found")
class TestInBrowser(unittest.TestCase):
    def test_measure_and_shot_on_a_small_lesson(self):
        lesson = {
            "als": "1", "kind": "lesson", "title": "Render check", "mode": "present",
            "slides": [
                # five labels on one spot: placement has four corners, so two must collide
                {"layout": "plot", "title": "Five labels on one spot", "x": [0, 4], "y": [0, 4],
                 "points": [{"at": [2 + k * 0.02, 2 + k * 0.01], "label": "marked point " + "abcde"[k]} for k in range(5)]},
                {"layout": "diagram", "title": "A label off the edge",
                 "svg": "<svg viewBox='0 0 400 120' xmlns='http://www.w3.org/2000/svg'><text class='d-text' x='380' y='60'>Runs off the edge</text></svg>"},
                {"layout": "text", "title": "Plain text", "body": "Nothing wrong here."},
            ],
        }
        with tempfile.TemporaryDirectory() as d:
            page = Path(d) / "lesson.html"
            page.write_text(build.render(lesson), encoding="utf-8")
            errs, warns, notes = measure.measure_file(page, ["light"])
            rules = {(f.rule, f.slide) for f in errs}
            self.assertIn(("R-OVL-1", 1), rules)
            self.assertIn(("R-CLIP-1", 2), rules)
            self.assertFalse(any(f.slide == 3 for f in errs + warns))
            self.assertIn("3 slides", notes[0])
            shots = measure.shot(page, [3], "last", "dark")
            self.assertEqual(len(shots), 1)
            self.assertEqual(shots[0].read_bytes()[:8], b"\x89PNG\r\n\x1a\n")

    def test_figure_slides_fit_and_area_labels_clear_the_ticks(self):
        lesson = {
            "als": "1", "kind": "lesson", "title": "Fit", "mode": "learn",
            "slides": [
                {"layout": "plot", "title": "Three growth laws diverge after x = 2",
                 "lead": "Linear, quadratic and exponential growth start together and then separate fast.",
                 "x": [0, 4], "y": [0, 16], "xlabel": "x", "ylabel": "y",
                 "curves": [{"fn": "x", "label": "linear"}, {"fn": "x^2", "label": "quadratic"},
                            {"fn": "2^x", "label": "exponential", "style": "accent"}],
                 "captions": ["The linear curve grows by the same amount each step.",
                              "The quadratic curve grows by more each step.",
                              "The exponential curve doubles each step and soon leaves the others behind."],
                 "explain": "Compare the three curves at x = 4. " * 12},
                {"layout": "plot", "title": "A thin tail", "x": [-3, 3], "y": [0, 0.45], "xlabel": "z",
                 "curves": [{"fn": "exp(-x^2/2)/sqrt(2*pi)", "label": "density"}],
                 "areas": [{"from": 1.96, "to": 3, "label": "upper tail 2.5%"}, {"from": -1, "to": 1, "label": "middle 68%"}],
                 "captions": ["The bell curve.", "The upper tail.", "The middle."], "explain": "Shares of all values."},
            ],
        }
        with tempfile.TemporaryDirectory() as d:
            page = Path(d) / "lesson.html"
            page.write_text(build.render(lesson), encoding="utf-8")
            for size in ((1280, 800), (1440, 900)):
                errs, warns, _ = measure.measure_file(page, ["light"], size=size)
                self.assertEqual([(f.rule, f.slide, f.found) for f in errs + warns], [], f"at {size}")
            shots = measure.shot(page, [1], "each", "light")
            for k, p in enumerate(shots, 1):
                self.assertTrue(p.name.endswith(f"-s01-step-{k}-light.png"), p.name)
            self.assertGreaterEqual(len(shots), 4)

    def test_faint_filled_shapes_are_reported_in_both_modes(self):
        faint = ("<svg viewBox='0 0 400 120' xmlns='http://www.w3.org/2000/svg'>"
                 "<rect class='d-fill' opacity='.25' x='20' y='20' width='160' height='60'/>"
                 "<rect class='d-fill-accent' x='220' y='20' width='160' height='60'/></svg>")
        lesson = {"als": "1", "kind": "lesson", "title": "Fills", "mode": "present",
                  "slides": [{"layout": "diagram", "title": "Two boxes", "svg": faint}]}
        with tempfile.TemporaryDirectory() as d:
            page = Path(d) / "lesson.html"
            page.write_text(build.render(lesson), encoding="utf-8")
            errs, _, _ = measure.measure_file(page, ["light", "dark"])
            found = [f.found for f in errs if f.rule == "R-CON-1"]
            self.assertTrue(any(x.startswith("d-fill at") for x in found), found)          # the faded box
            self.assertFalse(any(x.startswith("d-fill-accent") for x in found), found)    # the normal one passes

    def test_an_edge_through_a_box_is_reported(self):
        svg = ("<svg viewBox='0 0 420 120' xmlns='http://www.w3.org/2000/svg'>"
               "<g id='a'><rect class='d-fill' x='10' y='40' width='80' height='40'/></g>"
               "<g id='c'><rect class='d-fill' x='170' y='40' width='80' height='40'/></g>"
               "<g id='b'><rect class='d-fill' x='330' y='40' width='80' height='40'/></g>"
               "<g id='a&gt;b'><line class='d-line' x1='90' y1='60' x2='330' y2='60'/></g></svg>")
        lesson = {"als": "1", "kind": "lesson", "title": "Edges", "mode": "present",
                  "slides": [{"layout": "diagram", "title": "A runs to B", "svg": svg}]}
        with tempfile.TemporaryDirectory() as d:
            page = Path(d) / "lesson.html"
            page.write_text(build.render(lesson), encoding="utf-8")
            errs, _, _ = measure.measure_file(page, ["light"])
            self.assertIn("edge a → b crosses c", [f.found for f in errs if f.rule == "R-OVL-1"])

    def test_a_label_over_a_node_box_is_reported(self):
        # the label is painted after (on top of) node c, so only the label-over-node check can see it
        svg = ("<svg viewBox='0 0 420 120' xmlns='http://www.w3.org/2000/svg'>"
               "<g id='a' class='ls-node-in'><rect class='d-fill' x='10' y='40' width='80' height='40'/></g>"
               "<g id='c' class='ls-node-in'><rect class='d-fill' x='170' y='40' width='80' height='40'/></g>"
               "<g id='a&gt;c'><path class='d-line' fill='none' d='M90 60 Q130 110 170 70'/>"
               "<text class='d-text-muted' x='200' y='66' text-anchor='middle'>renews the transition</text></g></svg>")
        lesson = {"als": "1", "kind": "lesson", "title": "Labels", "mode": "present",
                  "slides": [{"layout": "diagram", "title": "A label on a box", "svg": svg}]}
        with tempfile.TemporaryDirectory() as d:
            page = Path(d) / "lesson.html"
            page.write_text(build.render(lesson), encoding="utf-8")
            errs, _, _ = measure.measure_file(page, ["light"])
            self.assertIn('renews the transition" over node c', [f.found for f in errs if f.rule == "R-OVL-1"])

    def test_raw_tex_spilled_labels_and_inline_code(self):
        # raw TeX in a hand-drawn label and in prose is a failed formula; typeset maths and code are not; a layer
        # unit label wider than its circle is reported; inline code is judged by the text it sits in
        svg = ("<svg viewBox='0 0 400 120' xmlns='http://www.w3.org/2000/svg'>"
               "<g id='a'><text class='d-text' x='20' y='60'>gain $x_1$ here</text></g></svg>")
        lesson = {"als": "1", "kind": "lesson", "title": "Raw", "mode": "present", "slides": [
            {"layout": "diagram", "title": "Raw label", "svg": svg},
            {"layout": "text", "title": "Raw prose", "body": "The rate \\alpha is set by hand, $\\frac{a}{b}$ is typeset, `\\beta` is code, and $5 or $10 is money."},
            {"layout": "layers", "title": "Units", "layers": [{"n": 2, "nodes": ["$x_1 = 1$", "$x_2 = 0$"]}, {"n": 1, "nodes": ["$y = 0.731 \\cdot w$"]}]},
            {"layout": "steps", "title": "Code", "steps": [{"text": "Use `dim=-1` here.", "math": "p = 1", "why": "`dim=-1` names the last axis."}]}]}
        with tempfile.TemporaryDirectory() as d:
            page = Path(d) / "lesson.html"
            page.write_text(build.render(lesson), encoding="utf-8")
            errs, warns, _ = measure.measure_file(page, ["light"])
            raw = [f for f in errs if f.rule == "R-MATH-1"]
            self.assertEqual(sorted(f.slide for f in raw), [1, 2], [f.found for f in raw])
            self.assertIn("text in \"svg\" is drawn as written", next(f.fix for f in raw if f.slide == 1))
            spill = [f.found for f in errs if f.rule == "R-OVL-1" and f.slide == 3]
            self.assertEqual(len(spill), 1, spill)            # x_1 = 1 fits a grown unit; the long one spills
            self.assertIn("spills out of L2", spill[0])
            self.assertFalse([f for f in warns if f.rule == "R-FNT-1" and f.slide == 4], "inline code follows its text")

    def test_an_image_that_does_not_load_is_reported_instead_of_its_chips(self):
        marks = [{"x": 10, "y": 10, "w": 20, "h": 20, "label": "left part"}, {"x": 60, "y": 50, "w": 20, "h": 20, "label": "right part"}]
        lesson = {"als": "1", "kind": "lesson", "title": "Images", "mode": "present", "slides": [
            {"layout": "text", "title": "First", "body": "Before the figure."},
            {"layout": "figure", "title": "Broken", "image": "data:image/png;base64,iVBORw0KGgoAAAAN", "alt": "a broken picture",
             "marks": marks, "captions": ["Left.", "Right."]}]}
        with tempfile.TemporaryDirectory() as d:
            page = Path(d) / "lesson.html"
            page.write_text(build.render(lesson), encoding="utf-8")
            errs, _, _ = measure.measure_file(page, ["light"])
            self.assertEqual([(f.rule, f.slide) for f in errs], [("L-IMG-1", 2)], [str(f) for f in errs])

    def test_plot_ticks_and_typeset_mark_labels(self):
        import base64, struct, zlib
        def png(w, h):  # a plain grey picture
            chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
            raw = b"".join(b"\x00" + b"\xc8" * w for _ in range(h))
            return ("data:image/png;base64," + base64.b64encode(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 0, 0, 0, 0))
                    + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")).decode())
        bell = {"layout": "plot", "title": "Bell", "x": [-4, 4], "y": [-0.1, 0.45], "curves": [{"fn": "exp(-x^2/2)/sqrt(2*pi)"}]}
        lesson = {"als": "1", "kind": "lesson", "title": "Ticks", "mode": "present", "slides": [
            bell, dict(bell, title="Bell through zero", axes="zero"),
            {"layout": "figure", "title": "Marks", "image": png(800, 450), "alt": "grey",
             "marks": [{"x": 20, "y": 30, "w": 20, "h": 20, "label": "$w^*$"}], "captions": ["All.", "The optimum."]}]}
        with tempfile.TemporaryDirectory() as d:
            page = Path(d) / "lesson.html"
            page.write_text(build.render(lesson), encoding="utf-8")
            errs, warns, _ = measure.measure_file(page, ["light"])
            self.assertEqual(sorted({(f.rule, f.slide) for f in errs + warns}), [("R-OVL-1", 2)], [str(f) for f in errs + warns])
            self.assertIn("runs through the tick number", next(f.found for f in errs if f.slide == 2))

    def test_code_with_an_explanation_gets_the_full_width_when_a_line_would_not_fit(self):
        line = "    v_next = v_prev + dt / tau * (v_rest - v_prev + r * i[k])"  # 62 characters
        slide = {"layout": "code", "title": "One long line", "lang": "python",
                 "code": "for k in range(steps):\n" + line + "\n    v_prev = v_next",
                 "highlight": [[1], [2], [3]], "explain": ["Loop over the steps.", "Move towards rest.", "Keep the value."]}
        long = dict(slide, title="Far too long", code="x = " + "a_long_name + " * 9 + "1")
        lesson = {"als": "1", "kind": "lesson", "title": "Code", "mode": "present", "slides": [slide, long]}
        with tempfile.TemporaryDirectory() as d:
            page = Path(d) / "lesson.html"
            page.write_text(build.render(lesson), encoding="utf-8")
            errs, warns, _ = measure.measure_file(page, ["light"])
            ovf = [f for f in errs + warns if f.rule == "R-OVF-1"]
            self.assertFalse([f for f in ovf if f.slide == 1], "the 62-character line fits once the explanation moves below")
            self.assertTrue([f for f in ovf if f.slide == 2], "a line wider than the slide is still reported")
            self.assertRegex(next(f.fix for f in ovf if f.slide == 2), r"the longest line is \d+ characters and about \d+ fit")

    def test_answer_fields_are_one_line_and_a_list_answer_starts_on_its_own_line(self):
        lesson = {"als": "1", "kind": "lesson", "title": "Recall", "mode": "learn",
                  "slides": [{"layout": "recall", "title": "Name them", "question": "Which two ions?",
                              "answer": "- sodium\n- potassium"}]}
        with tempfile.TemporaryDirectory() as d:
            page = Path(d) / "lesson.html"
            page.write_text(build.render(lesson), encoding="utf-8")
            res = measure._run(find_browser(), ["--virtual-time-budget=5000", "--dump-dom",
                                                measure._url(page, {"slide": "1", "step": "all", "still": "1"})])
            dom = re.sub(r"<script\b.*?</script>", "", res.stdout, flags=re.S)
            self.assertRegex(dom, r"<strong>Answer\.</strong></p>\s*<ul>")
            self.assertRegex(dom, r'<textarea[^>]*class="als-textarea ls-guess-input"[^>]*rows="1"')

    def test_calc_ledger_is_never_rendered(self):
        lesson = {
            "als": "1", "kind": "lesson", "title": "Ledger", "mode": "present",
            "slides": [
                {"layout": "steps", "title": "Worked", "steps": [{"text": "Multiply", "math": "41 \\cdot 2 = 82"}],
                 "calc": ["41 * 2 = 82 + 0"]},
                {"layout": "check", "title": "Check", "question": "What is $41 \\cdot 2$?", "options": ["82", "84"],
                 "answer": 0, "calc": ["41 * 2 = 82 + 0"]},
            ],
        }
        with tempfile.TemporaryDirectory() as d:
            page = Path(d) / "lesson.html"
            page.write_text(build.render(lesson), encoding="utf-8")
            for k in (1, 2):
                res = measure._run(find_browser(), ["--virtual-time-budget=5000", "--dump-dom",
                                                    measure._url(page, {"slide": str(k), "step": "all", "still": "1"})])
                shown = re.sub(r"<script\b.*?</script>", "", res.stdout, flags=re.S)  # the data block holds the JSON
                self.assertIn("Multiply" if k == 1 else "What is", shown, f"slide {k} did not render")
                self.assertNotIn("82 + 0", shown, f"slide {k}: the calc ledger reached the page")


class TestAuthorOnlyFields(unittest.TestCase):
    def test_calc_is_dropped_before_rendering(self):
        page = (ROOT / "shared" / "templates" / "lesson.html").read_text(encoding="utf-8")
        m = re.search(r"var AUTHOR_ONLY = \[([^\]]*)\]", page)
        self.assertTrue(m, "lesson.html lists the author-only slide fields it never shows")
        self.assertIn("'calc'", m.group(1))


if __name__ == "__main__":
    unittest.main()
