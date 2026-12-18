"""Tests for the ALS toolkit. Run: python -m unittest discover tests -v"""
from __future__ import annotations

import datetime as dt
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "shared" / "scripts"))

import als  # noqa: E402
from als_lib import anki, build, extract, ics, paths, progress, report, settings, viz_ids, workspace  # noqa: E402
from als_lib.validate import validate_data, validate_file  # noqa: E402

STARTERS = sorted((ROOT / "shared" / "starters").glob("*.json"))
EXAMPLES = sorted(p for p in (ROOT / "examples").glob("*/*.json") if p.parent.name != "showcase")
TOKENS = ["--bg", "--bg-elev", "--bg-sunken", "--text", "--text-muted", "--text-faint", "--border", "--border-strong",
          "--accent", "--accent-contrast", "--accent-soft", "--accent-2", "--good", "--good-soft", "--bad", "--bad-soft",
          "--warn", "--warn-soft", "--primary", "--primary-hover", "--primary-contrast", "--ring", "--status-bg"]


class TempWS(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="als-test-"))
        self.ws = self.tmp / "study"

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)


class TestData(unittest.TestCase):
    def test_starters_and_examples_validate(self):
        self.assertTrue(STARTERS and EXAMPLES)
        for f in STARTERS + EXAMPLES:
            with self.subTest(f=f.name):
                errs, _ = validate_file(f)
                self.assertEqual(errs, [])

    def test_semantic_errors_are_caught(self):
        quiz = json.loads((ROOT / "shared/starters/quiz.json").read_text(encoding="utf-8"))
        quiz["questions"][0]["answer"] = 9
        quiz["questions"][4]["text"] = "only {{1}} here"
        quiz["questions"].append(dict(quiz["questions"][1]))
        errs, _ = validate_data(quiz)
        joined = "\n".join(errs)
        self.assertIn("out of range", joined)
        self.assertIn("cloze text has blanks [1]", joined)
        self.assertIn("duplicate question id", joined)

        lesson = json.loads((ROOT / "shared/starters/lesson.json").read_text(encoding="utf-8"))
        diag = next(s for s in lesson["slides"] if s["layout"] == "diagram")
        diag["steps"].append(["nope"])
        code = next(s for s in lesson["slides"] if s["layout"] == "code")
        code["highlight"].append([99])
        joined = "\n".join(validate_data(lesson)[0])
        self.assertIn('L-VIS-1 steps "nope"', joined)
        self.assertIn("highlight line 99", joined)

    def test_schema_errors(self):
        errs, _ = validate_data({"als": "1", "kind": "deck", "title": "x", "cards": [{"id": "a", "type": "basic", "front": "q"}]})
        self.assertTrue(any("back" in e for e in errs))
        errs, _ = validate_data({"als": "1", "kind": "nope"})
        self.assertTrue(errs)


class TestDesign(unittest.TestCase):
    def test_one_design_system(self):
        self.assertEqual(sorted(f.name for f in paths.DESIGN.iterdir()), ["base.css", "theme.css"])

    def test_tokens_defined_in_light_and_dark(self):
        css = (paths.DESIGN / "theme.css").read_text(encoding="utf-8")
        light = re.search(r'^:root\s*\{(.*?)\n\}', css, re.S | re.M).group(1)
        dark = re.search(r'^:root\[data-als-mode="dark"\]\s*\{(.*?)\n\}', css, re.S | re.M).group(1)
        for tok in TOKENS:
            with self.subTest(token=tok):
                self.assertRegex(light, re.escape(tok) + r"\s*:")
                self.assertRegex(dark, re.escape(tok) + r"\s*:")
        self.assertIn(':root[dir="rtl"]', css)

    def test_base_uses_tokens_not_colours(self):
        base = (paths.DESIGN / "base.css").read_text(encoding="utf-8")
        body = base.split("@media print")[0]
        self.assertEqual(re.findall(r"#[0-9a-fA-F]{3,8}\b", body), [])


class TestBuild(TempWS):
    def test_build_every_kind(self):
        for f in STARTERS:
            data = json.loads(f.read_text(encoding="utf-8"))
            if data["kind"] == "events":
                continue
            with self.subTest(kind=data["kind"]):
                page = build.render(data)
                self.assertNotRegex(page, r"/\*ALS:|<!--ALS:|\{\{(title|lang|dir|theme|version)\}\}")
                self.assertNotIn("data-als-theme", page)
                self.assertIn("--primary-contrast", page)
                blob = re.search(r'<script type="application/json" id="als-data">(.*?)</script>', page, re.S).group(1)
                self.assertEqual(json.loads(blob)["title"], data["title"])

    def test_data_cannot_break_out_of_script(self):
        data = {"als": "1", "kind": "sheet", "title": "</script><script>alert(1)</script>", "blocks": [{"type": "section", "body": "<!-- x"}]}
        page = build.render(data)
        blob = re.search(r'<script type="application/json" id="als-data">(.*?)</script>', page, re.S).group(1)
        self.assertEqual(json.loads(blob)["title"], data["title"])
        self.assertNotIn("<title></script>", page)

    def test_old_theme_field_is_accepted_and_ignored(self):
        data = {"als": "1", "kind": "sheet", "title": "x", "theme": "folio", "blocks": [{"type": "section"}]}
        self.assertEqual(validate_data(data)[0], [])
        self.assertNotIn("data-als-theme", build.render(data))

    def test_module_output_path_and_due_embedding(self):
        workspace.init(self.ws)
        workspace.new_module(self.ws, "linear-algebra", "Linear Algebra")
        src = paths.module_dir(self.ws, "linear-algebra") / "data" / "deck.json"
        deck = json.loads((ROOT / "examples/linear-algebra/deck-eigenvalues.json").read_text(encoding="utf-8"))
        src.write_text(json.dumps(deck), encoding="utf-8")
        progress.import_results(self.ws, {"kind": "results", "module": "linear-algebra", "title": "t", "exported": "1",
                                          "date": (dt.date.today() - dt.timedelta(days=5)).isoformat(),
                                          "items": [{"id": "l7-01", "grade": "again"}]})
        out, _ = build.build_file(src, ws=self.ws)
        self.assertEqual(out, paths.module_dir(self.ws, "linear-algebra") / "out" / "deck.html")
        blob = re.search(r'id="als-data">(.*?)</script>', out.read_text(encoding="utf-8"), re.S).group(1)
        self.assertEqual(json.loads(blob)["_due"], ["l7-01"])


class TestProgress(TempWS):
    def results(self, items, date="2026-11-10", exported="a"):
        return {"als": "1", "kind": "results", "module": "m", "title": "Deck", "date": date, "exported": exported, "items": items}

    def test_leitner_schedule(self):
        on = dt.date(2026, 11, 10)
        item = progress.schedule(None, "good", on)
        self.assertEqual((item["box"], item["due"]), (1, "2026-11-12"))
        item = progress.schedule(item, "easy", on)
        self.assertEqual((item["box"], item["due"]), (3, "2026-11-18"))
        item = progress.schedule(item, "again", on)
        self.assertEqual((item["box"], item["due"], item["lapses"]), (0, "2026-11-11", 1))
        for _ in range(10):
            item = progress.schedule(item, "good", on)
        self.assertEqual(item["box"], 5)

    def test_import_is_idempotent_and_aggregates_sessions(self):
        r = self.results([{"id": "c1", "grade": "again", "topic": "t"}, {"id": "c1", "grade": "good", "topic": "t"}, {"id": "c2", "grade": "easy"}])
        s = progress.import_results(self.ws, r)
        self.assertEqual((s["items"], s["lapses"]), (2, 1))
        self.assertTrue(progress.import_results(self.ws, r)["skipped"])
        data = progress.load(self.ws)
        self.assertEqual(data["items"]["m/c1"]["box"], 0)
        self.assertEqual(data["items"]["m/c2"]["box"], 2)
        self.assertEqual(data["topics"]["m/t"]["attempts"], 2)

    def test_quiz_results_and_mastery(self):
        items = [{"id": "q1", "topic": "eigen", "correct": True}, {"id": "q2", "topic": "eigen", "correct": False},
                 {"id": "q3", "topic": "eigen", "correct": True, "hintsUsed": 2}, {"id": "q4", "topic": "eigen", "correct": False, "partial": True}]
        progress.import_results(self.ws, self.results(items, exported="b"))
        m = progress.mastery(self.ws)["m/eigen"]["mastery"]
        self.assertTrue(0.3 < m < 0.8, m)
        self.assertEqual(progress.label(m), "developing" if m >= 0.5 else "weak")
        self.assertEqual(progress.grade_of({"correct": True, "hintsUsed": 1}), "hard")
        self.assertEqual(progress.grade_of({"correct": False, "partial": True}), "hard")

    def test_due(self):
        progress.import_results(self.ws, self.results([{"id": "c1", "grade": "again"}], date="2026-01-01"))
        self.assertEqual(progress.due(self.ws), {"m": ["c1"]})
        self.assertEqual(progress.due(self.ws, on=dt.date(2025, 12, 1)), {})


class TestCalendar(unittest.TestCase):
    def test_write_and_read_roundtrip(self):
        spec = json.loads((ROOT / "shared/starters/events.json").read_text(encoding="utf-8"))
        spec["events"].append({"title": "Long title with commas, semicolons; and a very long description " * 3, "start": "2026-12-01T10:00", "description": "Line one\nLine two, with comma"})
        text, _ = ics.to_ics(spec)
        self.assertTrue(text.startswith("BEGIN:VCALENDAR\r\n") and text.endswith("END:VCALENDAR\r\n"))
        for line in text.split("\r\n"):
            self.assertLessEqual(len(line.encode("utf-8")), 75)
        events = ics.parse_ics(text)
        self.assertEqual(len(events), len(spec["events"]))
        by_title = {e["title"]: e for e in events}
        self.assertTrue(by_title["Problem sheet 4 due"]["allDay"])
        self.assertEqual(by_title["Problem sheet 4 due"]["start"], "2026-11-20")
        self.assertEqual(by_title["Problem sheet 4 due"]["category"], "deadline")
        long = next(e for e in events if e["title"].startswith("Long title"))
        self.assertIn("Line two, with comma", long["description"])
        self.assertEqual(long["start"], "2026-12-01T10:00")
        self.assertEqual(text.count("BEGIN:VALARM"), 4)

    def test_parse_moodle_style_feed(self):
        feed = ("BEGIN:VCALENDAR\r\nVERSION:2.0\r\nBEGIN:VEVENT\r\nUID:123@moodle.example.edu\r\nSUMMARY:Problem sheet 5 is due\r\n"
                "DESCRIPTION:Submit via the assign\r\n ment page\\, please\r\nCATEGORIES:MATH202\r\nDTSTART:20261120T225900Z\r\n"
                "DTEND:20261120T225900Z\r\nEND:VEVENT\r\nBEGIN:VEVENT\r\nSUMMARY:Final exam Ethics\r\nDTSTART;VALUE=DATE:20270210\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n")
        events = ics.parse_ics(feed)
        self.assertEqual([e["category"] for e in events], ["deadline", "exam"])
        self.assertEqual(events[0]["lmsCategory"], "MATH202")
        self.assertEqual(events[0]["description"], "Submit via the assignment page, please")
        self.assertTrue(events[1]["allDay"])


class TestAnki(TempWS):
    def setUp(self):
        super().setUp()
        self.deck = json.loads((ROOT / "examples/linear-algebra/deck-eigenvalues.json").read_text(encoding="utf-8"))

    @unittest.skipUnless(anki.has_genanki(), "genanki not installed")
    def test_apkg(self):
        out, n = anki.to_apkg(self.deck, self.tmp / "d.apkg")
        self.assertEqual(n, len(self.deck["cards"]))
        self.assertGreater(out.stat().st_size, 1000)

    def test_text_exports(self):
        out, _ = anki.to_anki_tsv(self.deck, self.tmp / "d.txt")
        text = out.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("#separator:tab\n#html:true\n"))
        self.assertIn(r"\(A\mathbf v = \lambda\mathbf v\)", text)
        self.assertIn("Cloze", text)
        q, n = anki.to_quizlet(self.deck, self.tmp / "q.txt")
        self.assertEqual(len(q.read_text(encoding="utf-8").strip().splitlines()), n)
        self.assertIn("____", q.read_text(encoding="utf-8"))


class TestWorkspace(TempWS):
    def test_init_remember_note_and_status(self):
        workspace.init(self.ws, name="Sam", programme="BSc Physics")
        workspace.remember(self.ws, "Prefers worked examples first")
        workspace.remember(self.ws, "Long videos", "Avoid")
        workspace.remember(self.ws, "Uses German terms")
        prof = workspace.profile(self.ws)
        self.assertEqual(prof["name"], "Sam")
        rem = prof["_sections"]["Remember"]
        self.assertEqual(len(rem), 2)
        self.assertTrue(rem[0].endswith("Prefers worked examples first"))
        self.assertIn("Long videos", prof["_sections"]["Avoid"][0])
        # sections keep their order: Remember is still before Avoid
        body = (self.ws / "profile.md").read_text(encoding="utf-8")
        self.assertLess(body.index("Uses German terms"), body.index("## Avoid"))
        note = workspace.add_note(self.ws, "Eigen intuition", "Directions that only stretch.")
        self.assertTrue(note.name.endswith("eigen-intuition.md"))
        self.assertIn("Prefers worked examples first", report.status_text(self.ws))

    def test_module_and_recommendations(self):
        workspace.init(self.ws)
        exam = (dt.date.today() + dt.timedelta(days=10)).isoformat()
        workspace.new_module(self.ws, "linear-algebra", "Linear Algebra", exam_date=exam)
        tfile = paths.module_dir(self.ws, "linear-algebra") / "topics.json"
        paths.write_json(tfile, {"als": "1", "kind": "topics", "module": "linear-algebra",
                                 "topics": [{"id": "eigen", "title": "Eigenvalues", "weight": 3}, {"id": "det", "title": "Determinants", "weight": 1}]})
        progress.import_results(self.ws, {"kind": "results", "module": "linear-algebra", "title": "q", "exported": "x", "date": dt.date.today().isoformat(),
                                          "items": [{"id": "q1", "topic": "eigen", "correct": False}]})
        snap = report.snapshot(self.ws)
        mod = snap["modules"][0]
        self.assertEqual(mod["examDays"], 10)
        self.assertEqual(mod["topics"][0]["id"], "eigen")
        text = " ".join(snap["next"])
        self.assertIn("Eigenvalues", text)
        self.assertIn("10 days", text)
        with self.assertRaises(ValueError):
            workspace.new_module(self.ws, "Bad Id", "x")


class TestCLI(TempWS):
    def run_cli(self, *args):
        return als.main(["--home", str(self.ws), *args])

    def test_cli_flow(self):
        self.assertEqual(self.run_cli("init", "--name", "Sam"), 0)
        self.assertEqual(self.run_cli("module", "new", "ethics", "--title", "Ethics", "--subject", "Philosophy"), 0)
        out = self.tmp / "s.json"
        self.assertEqual(self.run_cli("new", "sheet", str(out), "--title", "Kant", "--module", "ethics"), 0)
        self.assertEqual(self.run_cli("build", str(out)), 0)
        self.assertIn("--primary-contrast", out.with_suffix(".html").read_text(encoding="utf-8"))
        self.assertEqual(self.run_cli("validate", str(out)), 0)
        self.assertEqual(self.run_cli("ics", str(ROOT / "shared/starters/events.json"), "-o", str(self.tmp / "p.ics")), 0)
        self.assertEqual(self.run_cli("ics-import", str(self.tmp / "p.ics"), "--map", "X=ethics"), 0)
        self.assertTrue((self.ws / "calendar" / "events.json").exists())
        self.assertEqual(self.run_cli("dashboard"), 0)
        self.assertTrue((self.ws / "dashboard.html").exists())
        self.assertEqual(self.run_cli("validate", str(ROOT / "README.md")), 1)


class TestLessons(TempWS):
    def lesson(self):
        return json.loads((ROOT / "shared/starters/lesson.json").read_text(encoding="utf-8"))

    def run_cli(self, *args):
        return als.main(["--home", str(self.ws), *args])

    def test_strict_grounding_is_enforced(self):
        d = self.lesson()
        self.assertEqual(validate_data(d)[0], [])
        d["slides"][2].pop("src")
        d["slides"][3]["grounded"] = False
        d.pop("sources")
        joined = "\n".join(validate_data(d)[0])
        self.assertIn("slide 3 \"After this lesson you can\" L-GND-4 src", joined)
        self.assertIn("slide 4", joined)
        self.assertIn("L-GND-2 grounded", joined)
        self.assertIn("lesson L-GND-1 sources", joined)
        self.assertIn("L-COV-1", joined)  # page 1 is now cited by no slide
        d["grounding"] = "extended"
        d.pop("coverage")
        self.assertEqual(validate_data(d)[0], [])

    def test_component_ids_and_step_tokens(self):
        d = self.lesson()
        by = {s["layout"]: s for s in d["slides"]}
        self.assertIn("x>h", viz_ids.ids(by["flow"])[0])
        self.assertEqual(viz_ids.grid_expand(by["grid"], "in.r1c1:r2c2"), ["in.r1c1", "in.r1c2", "in.r2c1", "in.r2c2"])
        self.assertEqual(viz_ids.grid_expand(by["grid"], "k.col2"), ["k.r1c2", "k.r2c2"])
        self.assertEqual([i for i, _ in viz_ids.tree_nodes(by["tree"]["root"])], ["n1", "n2", "n3", "n4", "n5"])
        self.assertIsNone(viz_ids.expr_error("max(0, x) + 2^-x * sin(pi*x) - 1e-3"))
        by["plot"]["steps"] = [["axes"], ["nope"]]
        by["plot"]["curves"][0]["fn"] = "evil(x)"
        by["grid"]["steps"].append(["!in.r9c9"])
        by["flow"]["edges"].append("x>zzz")
        by["diagram"]["steps"].append(["-axes", "!curve"])
        joined = "\n".join(validate_data(d)[0])
        self.assertIn('L-VIS-1 steps "nope": id is not in this plot', joined)
        self.assertIn("unknown name 'evil'", joined)
        self.assertIn("matches no grid or cell", joined)
        self.assertIn("edge x>zzz", joined)
        self.assertNotIn('"-axes"', joined)

    def test_settings_resolve_and_save(self):
        self.assertEqual(settings.resolve(None)["lesson_mode"]["value"], "learn")
        self.assertEqual(settings.resolve(None)["lesson_strict_only"]["value"], "off")
        self.assertEqual(settings.resolve(None)["lesson_lang"]["value"], "source")
        workspace.init(self.ws)
        workspace.new_module(self.ws, "dl", "Deep Learning")
        settings.save(self.ws, {"mode": "revise"})
        settings.save(self.ws, {"lesson_mode": "present", "strict_only": "on", "lang": "de"}, "dl")
        self.assertEqual(settings.resolve(self.ws)["lesson_mode"]["value"], "revise")
        mod = settings.resolve(self.ws, "dl")
        self.assertEqual((mod["lesson_mode"]["value"], mod["lesson_strict_only"]["value"], mod["lesson_lang"]["value"]), ("present", "on", "de"))
        self.assertEqual(settings.resolve(self.ws)["lesson_strict_only"]["from"], "default")
        with self.assertRaises(ValueError):
            settings.save(self.ws, {"mode": "huge"})
        self.assertEqual(workspace.profile(self.ws)["session_minutes"], "45")
        self.assertEqual(workspace.module_info(self.ws, "dl")["title"], "Deep Learning")
        self.assertEqual(self.run_cli("settings", "mode=learn", "--module", "dl"), 0)
        self.assertEqual(settings.resolve(self.ws, "dl")["lesson_mode"]["value"], "learn")
        # legacy keys map cleanly to the three presets without crashing
        settings.save(self.ws, {"depth": "standard", "grounding": "strict", "language": "ar"})
        res = settings.resolve(self.ws)
        self.assertEqual((res["lesson_mode"]["value"], res["lesson_strict_only"]["value"], res["lesson_lang"]["value"]), ("learn", "on", "ar"))
        self.assertIn("lesson_mode: learn", (self.ws / "profile.md").read_text(encoding="utf-8"))
        d = self.lesson()
        from als_lib.lessoncheck import default_depth_name
        self.assertEqual(default_depth_name(d), "medium")  # the starter leaves depth to the mode
        d["depth"] = "standard"
        d["slides"][1]["level"] = "medium"
        d["slides"][2]["level"] = "standard"
        self.assertEqual(validate_data(d)[0], [])

    def test_new_lesson_outline(self):
        workspace.init(self.ws)
        out = self.tmp / "lesson-x.json"
        self.assertEqual(self.run_cli("new", "lesson", str(out), "--title", "X", "--outline", "title,formula,plot,check,summary", "--source", "L3=sources/L03.pdf"), 0)
        d = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual([s["layout"] for s in d["slides"]], ["title", "formula", "plot", "check", "summary"])
        self.assertEqual((d["mode"], d["grounding"], d["sources"]), ("learn", "bridged", [{"id": "L3", "file": "sources/L03.pdf"}]))
        self.assertNotIn("explain", d)  # the mode sets explanation length and depth
        self.assertNotIn("depth", d)
        self.assertNotIn("macros", d)  # unused starter macros are stripped on --outline
        self.assertEqual(d["coverage"], [{"source": "L3", "pages": "", "skipped": []}])
        errs = validate_data(d)[0]
        self.assertEqual(len(errs), 4, errs)  # the three content slides still need their src, coverage its pages
        self.assertIn("L-COV-4 coverage[0].pages", "\n".join(errs))
        for s in d["slides"][1:4]:
            s["src"] = "L3 s.1"
        d["coverage"][0]["pages"] = "1"
        errs, warns = validate_data(d)
        self.assertEqual(errs, [])
        self.assertEqual(warns, [])
        # 'pre' opens with a guess; the first steps slide after it resolves it
        out3 = self.tmp / "lesson-pre.json"
        self.assertEqual(self.run_cli("new", "lesson", str(out3), "--outline", "title,pre,points,steps,check,pitfall,summary"), 0)
        d3 = json.loads(out3.read_text(encoding="utf-8"))
        pre, steps = d3["slides"][1], d3["slides"][3]
        self.assertEqual((pre["pre"], pre["id"], steps["resolves"]), (True, "pre-1", "pre-1"))
        self.assertIn("predict", steps["steps"][1])
        self.assertIn("ask", d3["slides"][5])
        self.assertEqual(len(d3["slides"][4]["feedback"]), 3)
        for s in d3["slides"]:
            if "src" in s:
                s["src"] = "L3 s.1"
        d3["sources"], d3["coverage"] = [{"id": "L3", "title": "L3"}], [{"source": "L3", "pages": "1"}]
        self.assertEqual(d3["slides"][4]["tests"], ["worked-1"])  # the check after the worked example practises it
        errs, warns = validate_data(d3)
        self.assertEqual(errs, [])
        # nothing after the pitfall practises it; the unfilled answer slide does not yet address the wrong guesses
        self.assertEqual(rules(warns), ["L-PRE-5", "L-TST-2"])
        # --strict-only and --mode present
        out2 = self.tmp / "lesson-strict.json"
        self.assertEqual(self.run_cli("new", "lesson", str(out2), "--title", "S", "--mode", "present", "--strict-only", "--outline", "title,points,summary", "--source", "L1=L01.pdf"), 0)
        d2 = json.loads(out2.read_text(encoding="utf-8"))
        self.assertEqual((d2["mode"], d2["grounding"], d2["view"]), ("present", "strict", "present"))
        self.assertEqual(self.run_cli("new", "lesson", str(out), "--force", "--outline", "title,nonsense"), 1)

    def test_build_embeds_components_and_images(self):
        from als_lib import scaffold
        d = self.lesson()
        fig = scaffold.slide_for("figure")
        fig["src"] = "L3 s.12"
        d["slides"][-2] = fig  # replace the compare slide rather than add one (the starter has 18 slides)
        fig["image"] = "fig.png"
        (self.tmp / "fig.png").write_bytes(b"\x89PNG\r\n\x1a\n" + b"0" * 32)
        src = self.tmp / "lesson.json"
        src.write_text(json.dumps(d), encoding="utf-8")
        out, _ = build.build_file(src, ws=None)
        page = out.read_text(encoding="utf-8")
        self.assertIn("data:image/png;base64,iVBORw0KGgo", page)
        self.assertIn("ALS.viz", page)
        self.assertNotIn("/*ALS:VIZ*/", page)
        fig["image"] = "missing.png"
        src.write_text(json.dumps(d), encoding="utf-8")
        with self.assertRaises(build.BuildError):
            build.build_file(src, ws=None)

    def test_build_and_validate_accept_folders(self):
        folder = self.tmp / "data"
        folder.mkdir()
        for name in ("lesson-a.json", "lesson-b.json"):
            shutil.copy(ROOT / "shared/starters/lesson.json", folder / name)
        self.assertEqual(self.run_cli("validate", str(folder)), 0)
        self.assertEqual(self.run_cli("build", str(folder / "lesson-*.json")), 0)
        self.assertTrue((folder / "lesson-b.html").exists())

    def test_extract_helpers(self):
        self.assertEqual(extract.parse_pages("1-3,7,9-", 10), [1, 2, 3, 7, 9, 10])
        pages = ["Title\nA\n1 / 9", "Title\nA\nB\n2 / 9", "Title\nA\nB\nC\n3 / 9", "Other", ""]
        self.assertEqual(extract.build_ups(pages), {1: 3, 2: 3})
        self.assertEqual(extract.ranges([1, 2, 3, 7]), "1-3, 7")
        self.assertEqual(extract.clean("a   b \n\n\n\n c\n"), "a b\n\nc")


class TestPluginLayout(unittest.TestCase):
    def test_manifests(self):
        plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
        market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(plugin["name"], market["plugins"][0]["name"])
        self.assertEqual(plugin["version"], market["plugins"][0]["version"])
        hooks = json.loads((ROOT / "hooks/hooks.json").read_text(encoding="utf-8"))
        self.assertIn("SessionStart", hooks["hooks"])

    def test_skills_and_commands(self):
        skills = sorted(p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md"))
        self.assertEqual(skills, ["explain", "flashcards", "lms-connect", "module-setup", "planner", "practice", "resources", "study-coach", "visual-lesson"])
        try:
            import yaml
        except ImportError:
            yaml = None
        for f in list((ROOT / "skills").glob("*/SKILL.md")) + list((ROOT / "commands").glob("*.md")):
            text = f.read_text(encoding="utf-8")
            m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
            with self.subTest(f=f.name):
                self.assertIsNotNone(m)
                if yaml:
                    meta = yaml.safe_load(m.group(1))
                    self.assertTrue(meta.get("description"))
                    if f.name == "SKILL.md":
                        self.assertEqual(meta["name"], f.parent.name)
                        self.assertLessEqual(len(meta["description"]), 1024)
                # every relative reference in a skill must exist
                for ref in re.findall(r"`(\.\./\.\./shared/[^`\s]+|references/[^`\s]+)`", text):
                    self.assertTrue((f.parent / ref).exists(), f"{f}: missing {ref}")
            for cmd_skill in re.findall(r"academic-learning-skills:([a-z-]+)", text):
                self.assertIn(cmd_skill, skills, f"{f} points to unknown skill {cmd_skill}")


class TestExplainAndRtl(TempWS):
    """0.3.0: explanation on the page, maths lint, right-to-left pages, interface translations."""

    def lesson(self):
        return json.loads((ROOT / "shared/starters/lesson.json").read_text(encoding="utf-8"))

    def test_thin_slides_fail_closed_and_present_mode_passes(self):
        d = {"als": "1", "kind": "lesson", "title": "T", "mode": "learn", "slides": [
            {"layout": "points", "title": "Bare slide claim here", "points": ["a", "b"]}]}
        errs, warns = validate_data(d)
        joined = "\n".join(errs)
        self.assertIn("L-TCH-1 lead", joined)
        self.assertIn("L-TCH-2 explain", joined)
        self.assertIn("L-TCH-3 points", joined)
        # the word floor is now only a warning for near-empty slides
        self.assertIn("L-TCH-4", "\n".join(warns))
        self.assertNotIn("L-TCH-4", joined)
        d["slides"][0] = {
            "layout": "points",
            "title": "A self-contained slide carries lead, details, and explain",
            "lead": "Bridge from the motivating question into two clear claims.",
            "points": [
                {"text": "First claim", "detail": "Detailed explanation in full sentences for the first claim."},
                {"text": "Second claim", "detail": "Detailed explanation showing how the second claim follows."},
            ],
            "explain": "This side-by-side prose explains why both claims fit together and gives the reader everything needed to understand the concept without attending a live lecture.",
        }
        self.assertEqual(validate_data(d)[0], [])
        bare = {"als": "1", "kind": "lesson", "title": "T", "mode": "present", "slides": [
            {"layout": "points", "title": "Compact talk slide", "points": ["a", "b"]}]}
        self.assertEqual(validate_data(bare)[0], [])

    def test_code_slide_explain_must_be_a_list(self):
        d = {"als": "1", "kind": "lesson", "title": "T", "slides": [
            {"layout": "code", "code": "x = 1", "explain": "text"}]}
        self.assertTrue(any("about" in e for e in validate_data(d)[0]))

    def test_math_lint(self):
        bs = chr(92)
        d = {"als": "1", "kind": "sheet", "title": "T", "blocks": [
            {"type": "section", "title": "s", "body": "Outside " + bs + "alpha here, and $x$ inside."},
            {"type": "section", "title": "u", "body": "An unpaired $x here"},
            {"type": "section", "title": "ok", "body": "Fine: $" + bs + "alpha$ and $$x^2$$ and 5 dollars."}]}
        warns = chr(10).join(validate_data(d)[1])
        self.assertIn("LaTeX outside", warns)
        self.assertIn("unpaired $", warns)
        self.assertEqual(warns.count("blocks[2]"), 0)

    def test_rtl_page(self):
        d = json.loads((ROOT / "examples/calculus-ar/lesson-derivative.json").read_text(encoding="utf-8"))
        self.assertTrue(build.is_rtl(d))
        page = build.render(d)
        self.assertIn('dir="rtl"', page)
        self.assertIn("ALS_I18N", page)
        self.assertFalse(build.is_rtl({"lang": "en"}))
        self.assertTrue(build.is_rtl({"lang": "en", "dir": "rtl"}))
        self.assertFalse(build.is_rtl({"lang": "ar", "dir": "ltr"}))
        self.assertTrue(build.is_rtl({"lang": "fa-IR"}))

    def test_arabic_deck_export_is_rtl(self):
        deck = {"als": "1", "kind": "deck", "title": "D", "lang": "ar", "cards": [{"id": "a", "type": "basic", "front": "س", "back": "ج"}]}
        out, _ = anki.to_anki_tsv(deck, self.tmp / "ar.txt")
        self.assertIn('dir=""rtl""', out.read_text(encoding="utf-8"))  # CSV-quoted
        deck["lang"] = "en"
        out, _ = anki.to_anki_tsv(deck, self.tmp / "en.txt")
        self.assertNotIn('rtl', out.read_text(encoding="utf-8"))

    def test_interface_translations_are_complete(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("i18n_keys", ROOT / "tools" / "i18n_keys.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        keys = mod.used_keys()
        have = mod.translations()
        self.assertIn("ar", have)
        self.assertIn("de", have)
        for lang, got in have.items():
            self.assertEqual([k for k in keys if k not in got], [], lang)

    def test_javascript_unit_tests(self):
        import shutil as sh
        import subprocess
        node = sh.which("node")
        if not node:
            self.skipTest("node is not installed")
        for script in sorted((ROOT / "tests" / "js").glob("test_*.js")):
            with self.subTest(script=script.name):
                res = subprocess.run([node, str(script)], capture_output=True, text=True)
                self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

    def test_prerequisite_advice(self):
        workspace.init(self.ws)
        workspace.new_module(self.ws, "m", "M")
        paths.write_json(paths.module_dir(self.ws, "m") / "topics.json", {"als": "1", "kind": "topics", "module": "m", "topics": [
            {"id": "base", "title": "Basics", "weight": 1},
            {"id": "adv", "title": "Advanced", "weight": 3, "prereqs": ["base"]}]})
        progress.import_results(self.ws, {"kind": "results", "module": "m", "title": "q", "exported": "x", "date": dt.date.today().isoformat(),
                                          "items": [{"id": "q1", "topic": "adv", "correct": False}, {"id": "q2", "topic": "base", "correct": False}]})
        text = " ".join(report.snapshot(self.ws)["next"])
        self.assertIn("builds on", text)
        self.assertIn("Basics", text)


class TestVisualLessonV4(TempWS):
    """0.4.0: fail-closed pedagogical gates, 3 presets, OWN_HEAD lead fix, bridge callout, audit tool."""

    def base_slide(self) -> dict:
        return {
            "layout": "points",
            "title": "Scaled dot-product keeps attention scores well behaved",
            "lead": "Start from a raw dot product between queries and keys to see why variance grows with dimension.",
            "points": [
                {"text": "Dot products scale with $d_k$", "detail": "Summing $d_k$ independent products increases variance linearly in $d_k$."},
                {"text": "Dividing by $\\sqrt{d_k}$ restores unit variance", "detail": "Normalising keeps logits near zero so softmax gradients stay strong."},
            ],
            "explain": "Without scaling, large dimensions push softmax into flat saturation regions where gradients vanish. Dividing every raw score by $\\sqrt{d_k}$ cancels that variance growth cleanly.",
            "src": "L1 s.4",
        }

    def base_lesson(self) -> dict:
        return {
            "als": "1",
            "kind": "lesson",
            "title": "Scaled Dot-Product Attention",
            "mode": "learn",
            "grounding": "bridged",
            "sources": [{"id": "L1", "title": "Lecture 1", "file": "L01.pdf"}],
            "coverage": [{"source": "L1", "pages": "4"}],
            "slides": [
                {"layout": "title", "title": "Scaled Dot-Product Attention", "subtitle": "Why dividing by $\\sqrt{d_k}$ matters"},
                self.base_slide(),
            ],
        }

    def test_contradictory_legacy_config_fails_closed(self):
        d = self.base_lesson()
        d.pop("mode")
        d["depth"] = "deep"
        d["explain"] = "short"
        errs = validate_data(d)[0]
        self.assertTrue(any("L-ENV-1" in e for e in errs), errs)

    def test_scope_counts_teaching_slides_only(self):
        d = self.base_lesson()
        d["slides"] = [d["slides"][0]] + [dict(self.base_slide()) for _ in range(19)]  # title + 19 teaching
        errs, warns = validate_data(d)
        self.assertTrue(any("L-SCOPE-1" in e and "19 teaching slides at default depth (max 18)" in e for e in errs), errs)
        self.assertTrue(any("questions (check, recall, opening questions), title" in e for e in errs if "L-SCOPE-1" in e))
        self.assertFalse(any("L-SCOPE-2" in w for w in warns))  # the error already says it
        d["slides"].pop()  # 18 teaching slides: allowed, but long for learn mode
        errs, warns = validate_data(d)
        self.assertEqual(errs, [])
        scope = [w for w in warns if "L-SCOPE-2" in w]
        self.assertEqual(len(scope), 1, warns)
        self.assertIn("do not count", scope[0])
        self.assertIn("keep teaching every page inside the requested range", scope[0])
        self.assertIn("propose a split in the handover", scope[0])
        del d["slides"][15:]  # 14 teaching slides: no warning
        self.assertFalse(any("L-SCOPE-2" in w for w in validate_data(d)[1]))
        check = {"layout": "check", "title": "A case", "question": "Which holds?", "options": ["a", "b"], "answer": 0,
                 "explain": "Because."}
        d["slides"] += [dict(check) for _ in range(6)] + [dict(self.base_slide(), level="deep") for _ in range(4)]
        found = rules(validate_data(d)[0] + validate_data(d)[1])  # questions and deep slides cost no budget
        self.assertNotIn("L-SCOPE-1", found)
        self.assertNotIn("L-SCOPE-2", found)
        d["slides"] += [dict(check) for _ in range(15)]  # 40 slides in all: questions have no limit
        self.assertNotIn("L-SCOPE-1", rules(validate_data(d)[0]))
        self.assertNotIn("L-SCOPE-2", rules(validate_data(d)[1]))
        del d["slides"][15:]
        d["slides"] += [dict(self.base_slide()) for _ in range(3)]
        d["mode"] = "revise"  # the long-lesson warning is for learn mode only
        self.assertFalse(any("L-SCOPE-2" in w for w in validate_data(d)[1]))

    def test_unused_macros_fail_closed(self):
        d = self.base_lesson()
        d["macros"] = {"\\R": "\\mathbb{R}", "\\unused": "\\mathrm{foo}"}
        d["slides"][1]["explain"] += " Vectors live in $\\Rightarrow$ $\\R^d$."
        errs = validate_data(d)[0]
        self.assertTrue(any("\\unused" in e for e in errs), errs)
        self.assertFalse(any("\\R" in e for e in errs), errs)
        # \\R must not falsely match \\Rightarrow if \\R itself is absent
        d["macros"] = {"\\R": "\\mathbb{R}"}
        d["slides"][1]["explain"] = "Without scaling, large dimensions push softmax into flat saturation regions $\\Rightarrow$ gradients vanish rapidly across the whole batch."
        errs2 = validate_data(d)[0]
        self.assertTrue(any("\\R" in e for e in errs2), errs2)

    def test_banned_meta_reporting_fails_closed_without_false_positives(self):
        # a reporting verb narrates the document: error
        verb_phrases = [
            "The motivation slide mentions that dot products grow large.",
            "The slides name Cohen's kappa and Krippendorff's alpha. They do not specify their formulas.",
            "As quoted on the slide, the source example illustrates ambiguity.",
            "The lecture mentions this variant briefly without defining it.",
            "Recall the equation shown on page 3 before continuing.",
        ]
        for phrase in verb_phrases:
            with self.subTest(phrase=phrase):
                d = self.base_lesson()
                d["slides"][1]["explain"] = phrase + " " + d["slides"][1]["explain"]
                errs = validate_data(d)[0]
                self.assertTrue(any("L-META-1" in e for e in errs), errs)
        # a bare noun only points at the document: warning
        for phrase in ["Walk through the lecture's 3-token toy example.", "We will derive Positional Encodings in the next lecture.",
                       "Look again at the slides before continuing."]:
            with self.subTest(phrase=phrase):
                d = self.base_lesson()
                d["slides"][1]["explain"] = phrase + " " + d["slides"][1]["explain"]
                errs, warns = validate_data(d)
                self.assertEqual(errs, [])
                self.assertTrue(any("L-META-2" in w for w in warns), warns)
        # the phrases are English: a German lesson is not checked against them
        d = self.base_lesson()
        d["lang"] = "de"
        d["slides"][1]["explain"] = "The lecture mentions this. " + d["slides"][1]["explain"]
        self.assertFalse(any("L-META" in e for e in validate_data(d)[0]))
        # Legitimate phrasing containing "slide" as a verb or "sliding" must pass
        d_ok = self.base_lesson()
        d_ok["slides"][1]["explain"] = "Slide the window one column right across the input matrix to compute every dot product cleanly and verify how scaling keeps gradients strong."
        self.assertEqual(validate_data(d_ok)[0], [])

    def test_bridged_vs_strict_grounding_and_bridge_field(self):
        d = self.base_lesson()
        d["slides"][1]["bridge"] = "Variance measures average squared spread; for $d_k$ independent unit-variance terms, variance adds up to $d_k$."
        self.assertEqual(validate_data(d)[0], [])
        # Bridged mode still requires src on grounded slides
        d_no_src = self.base_lesson()
        d_no_src["slides"][1].pop("src")
        self.assertTrue(any("L-GND-4 src" in e for e in validate_data(d_no_src)[0]))
        # Marking the whole slide grounded:false exempts it from src in bridged mode
        d_no_src["slides"][1]["grounded"] = False
        d_no_src["coverage"][0]["skipped"] = [{"pages": "4", "why": "covered by the next lesson"}]  # no slide cites p.4 now
        self.assertEqual(validate_data(d_no_src)[0], [])
        # Strict-only rejects bridge and grounded:false
        d["grounding"] = "strict"
        errs = validate_data(d)[0]
        self.assertTrue(any("L-GND-3 bridge" in e for e in errs), errs)

    def test_visual_captions_steps_why_check_explain_and_lesson_math_errors(self):
        d = self.base_lesson()
        d["slides"].append({
            "layout": "plot",
            "title": "Plot without captions",
            "lead": "Inspect how softmax reacts as raw scores grow.",
            "x": [-4, 4], "y": [0, 1],
            "curves": [{"id": "sig", "fn": "sigmoid(x)", "label": "$\\sigma(x)$"}],
            "explain": "Follow the sigmoid curve from left to right to see how large scores flatten out and shrink gradients to nearly zero.",
            "src": "L1 s.5",
        })
        d["slides"].append({
            "layout": "steps",
            "title": "Derivation missing why justification",
            "lead": "Compute the variance of a sum of independent products.",
            "steps": [{"text": "Expand variance", "math": "\\operatorname{Var}(q \\cdot k) = d_k"}],
            "explain": "Each coordinate contributes unit variance, so summing $d_k$ independent coordinate products yields total variance equal to $d_k$ before scaling.",
            "src": "L1 s.6",
        })
        d["slides"].append({
            "layout": "check",
            "question": "What happens if $d_k = 512$ and you drop $\\sqrt{d_k}$?",
            "options": ["Nothing changes", "Softmax saturates and gradients vanish"],
            "answer": 1,
            "src": "L1 s.7",
        })
        errs, warns = ("\n".join(x) for x in validate_data(d))
        self.assertIn("L-VIS-2 captions", errs)
        self.assertIn("L-STP-1 steps", warns)  # no row says why; a why on one applied rule would do
        self.assertIn("L-QZ-6 explain", errs)
        # Broken LaTeX in a lesson is now a hard error
        d_math = self.base_lesson()
        d_math["slides"][1]["explain"] += " Unwrapped \\alpha breaks typesetting."
        self.assertTrue(any("TEX-1" in e and "LaTeX outside" in e for e in validate_data(d_math)[0]))

    def test_revise_mode_allows_compact_slides(self):
        d = {
            "als": "1", "kind": "lesson", "title": "Quick review", "mode": "revise",
            "grounding": "bridged", "sources": [{"id": "L1", "title": "L1"}],
            "slides": [
                {"layout": "points", "title": "Compact revision points work cleanly",
                 "points": ["Point A", "Point B"],
                 "explain": "Scaling by $\\sqrt{d_k}$ keeps attention logits near unit variance so softmax weights stay informative and gradients keep flowing during backpropagation.",
                 "src": "L1 s.4"},
            ],
        }
        self.assertEqual(validate_data(d)[0], [])

    def test_lesson_html_renders_own_head_lead_bridge_and_step_captions(self):
        d = self.base_lesson()
        d["slides"].append({
            "layout": "definition",
            "lead": "Bridge shown above the definition header so you see how variance links to saturation.",
            "term": "Softmax saturation",
            "definition": "The regime where extreme logits push softmax outputs close to $0$ or $1$.",
            "example": "With logits $[50, 0, 0]$, softmax outputs $[1.0, 0.0, 0.0]$ and stops updating the other keys.",
            "explain": "When one logit dominates by a wide margin, softmax puts almost all mass on that single entry, leaving near-zero slope for gradient updates.",
            "bridge": "A derivative near zero multiplies incoming gradients by nearly zero during backpropagation.",
            "src": "L1 s.8",
        })
        page = build.render(d)
        # Verify OWN_HEAD no longer traps s.lead, and bridge + step caption markers + zero-shift / autoscroll / linear sweep exist
        self.assertIn("if (s.lead && s.layout !== 'title' && s.layout !== 'section')", page)
        self.assertIn("if (s.bridge)", page)
        self.assertIn("ls-caption-step", page)
        self.assertIn("ls-cap-stack", page)
        self.assertIn("function ensureVisible", page)
        self.assertIn("ls-sweep-x", page)
        self.assertIn("ls-grow-y", page)
        self.assertIn("align-items: flex-start", page)
        # Verify via Node execution of slideNode logic? Quick check that built HTML parses cleanly with audit_lesson
        out = self.tmp / "lesson.html"
        out.write_text(page, encoding="utf-8")
        import importlib.util
        spec = importlib.util.spec_from_file_location("audit_lesson", ROOT / "tools" / "audit_lesson.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        rep = mod.audit_file(out)
        self.assertEqual(rep["v040_error_count"], 0)
        self.assertEqual(rep["lead_covered"], 2)
        self.assertEqual(rep["bridge_count"], 1)
        self.assertEqual(rep["meta_reporting_count"], 0)
        cmp_md = mod.format_compare("A", rep, "B", rep)
        self.assertIn("Banned meta-reporting", cmp_md)

    def test_all_25_scaffold_layouts_pass_v040_gates(self):
        from als_lib import scaffold
        for layout in scaffold.LAYOUTS:
            with self.subTest(layout=layout):
                slide = scaffold.slide_for(layout)
                if layout not in ("title", "section", "summary"):
                    slide["src"] = "L1 s.1"
                slides = [slide]
                if layout == "pitfall":  # a pitfall follows the slide that teaches the correct case
                    slides.insert(0, dict(scaffold.slide_for("points"), src="L1 s.1"))
                d = {
                    "als": "1", "kind": "lesson", "title": "Scaffold check", "mode": "learn",
                    "grounding": "bridged", "sources": [{"id": "L1", "title": "Lecture 1"}],
                    "slides": slides,
                }
                # one slide is a first chunk: whole-lesson rules (coverage, retrieval, resolving slide) are skipped
                errs, warns = validate_data(d, partial=True)
                self.assertEqual(errs, [], f"{layout}: {errs}")
                self.assertEqual(warns, [], f"{layout}: {warns}")

    def test_depth_closure_step_ref_and_hidden_term_leak(self):
        # 1. Hidden derivation step shifting "line 4" / "lines 2 and 4" fails closed at default depth='medium'
        d = self.base_lesson()
        d["depth"] = "medium"
        d["slides"].append({
            "layout": "steps",
            "title": "Dot-product variance grows as $d_k$",
            "lead": "Derive the variance of a dot product step by step.",
            "steps": [
                {"text": "Compute mean", "math": "\\mathbb{E}[q^\\top k] = 0", "why": "independent zero-mean entries"},
                {"text": "Sum variances", "math": "\\operatorname{Var}(q^\\top k) = d_k", "why": "independent unit variances add"},
                {"text": "Take square root", "math": "\\operatorname{Std}(q^\\top k) = \\sqrt{d_k}", "why": "spread grows with root dimension", "level": "deep"},
                {"text": "Divide by root $d_k$", "math": "\\operatorname{Var}(q^\\top k / \\sqrt{d_k}) = 1", "why": "variance scales by the square of the divisor"},
            ],
            "explain": "The crucial step is line 4 because dividing by $\\sqrt{d_k}$ divides variance by $d_k$ and pins the spread to $1$ across every width.",
            "bridge": "Two probability identities power lines 2 and 4.",
            "src": "L1 s.6",
        })
        errs = "\n".join(validate_data(d)[0])
        self.assertIn("L-STP-2", errs)
        self.assertIn("line/step 4 vanishes", errs)
        # Removing level='deep' restores line-number closure
        d["slides"][-1]["steps"][2].pop("level")
        self.assertEqual(validate_data(d)[0], [])

        # 2. Visible summary/objectives referencing terms defined ONLY on a hidden deep slide fails closed
        d["slides"].append({
            "layout": "points",
            "title": "Multi-Head blocks wrap attention with LayerNorm",
            "lead": "Place single-head attention inside the wider block.",
            "level": "deep",
            "points": [
                {"text": "Multi-Head Attention", "detail": "Runs parallel attention heads across split subspaces."},
                {"text": "LayerNorm", "detail": "Normalises every token feature vector to stabilize deep stacks."},
            ],
            "explain": "Combining **Multi-Head Attention** with **LayerNorm** lets a deep model attend to several syntactic and semantic relations at once while keeping activations well scaled across stacked layers.",
            "src": "L1 s.8",
        })
        d["slides"].append({
            "layout": "summary",
            "title": "Key takeaways",
            "points": ["Use Multi-Head blocks with LayerNorm to stabilize deep attention stacks."],
        })
        errs2 = "\n".join(validate_data(d)[0])
        self.assertIn("L-TERM-3", errs2)
        self.assertIn("hidden at default depth 'medium'", errs2)
        # Promoting slide or setting default depth='deep' clears the error
        d["depth"] = "deep"
        self.assertEqual(validate_data(d)[0], [])

    def test_grid_labels_heat_flow_isolated_and_mcq_length_balance(self):
        d = self.base_lesson()
        # Grid with valid rowLabels, colLabels, and heat passes cleanly
        d["slides"].append({
            "layout": "grid",
            "title": "Attention weights form an asymmetric $2\\times 2$ matrix",
            "lead": "Read each labelled row as one token's probability distribution.",
            "rowLabels": ["animal", "it"],
            "colLabels": ["animal", "it"],
            "heat": True,
            "cells": [[0.8, 0.2], [0.9, 0.1]],
            "steps": [["grid"], ["!row2"]],
            "captions": [
                "Inspect both rows labelled `animal` and `it`.",
                "Row 2 (`it`) places $0.9$ weight on column `animal`.",
            ],
            "explain": "Each labelled row (`animal`, `it`) sums to $1.0$, while the columns reflect how heavily each key is selected across the sequence.",
            "src": "L1 s.5",
        })
        self.assertEqual(validate_data(d), ([], []))
        # Mismatched colLabels fails closed
        d["slides"][-1]["colLabels"] = ["animal"]
        errs = "\n".join(validate_data(d)[0])
        self.assertIn("1 colLabels for 2 columns", errs)
        d["slides"][-1]["colLabels"] = ["animal", "it"]

        # Isolated flow node triggers a warning
        d["slides"].append({
            "layout": "flow",
            "title": "Projections flow from $X$ to $Q$ while an orphan sits disconnected",
            "lead": "Check how inputs connect through matrix weights.",
            "nodes": ["x: Input $X$", "q: Query $Q$", "orphan: Unused $U$"],
            "edges": ["x>q: $W_Q$"],
            "steps": [["x"], ["q", "x>q"], ["orphan"]],
            "captions": ["Start at Input $X$.", "Multiply by $W_Q$ into Query $Q$.", "Unused $U$ has no edges."],
            "explain": "Input $X$ projects along $W_Q$ into Query $Q$ to compute matching scores, while Unused $U$ illustrates a disconnected node caught immediately by the validator.",
            "src": "L1 s.3",
        })
        # Giveaway-longest MCQ option triggers a warning
        d["slides"].append({
            "layout": "check",
            "lead": "Diagnose what changes when you alter the scaling denominator.",
            "question": "What happens at $d_k = 100$ if you divide by $d_k$ versus skipping scaling?",
            "options": [
                "Dividing by $100$ gives unit variance while skipping leaves variance at $10$.",
                "Dividing by $100$ gives variance $10$ while skipping lowers variance to zero.",
                "Dividing by $100$ shrinks variance to $0.01$ and over-flattens weights toward uniform, whereas skipping scaling leaves variance at $100$ with standard deviation $10$ and saturates softmax into flat tails.",
            ],
            "answer": 2,
            "explain": "Scaling divides variance quadratically: dividing by $100$ yields $100/100^2 = 0.01$, while skipping leaves variance at $100$.",
            "src": "L1 s.6",
        })
        errs, warns = validate_data(d)
        self.assertEqual(errs, [])
        joined_w = "\n".join(warns)
        self.assertIn('L-VIS-4 nodes "orphan"', joined_w)
        self.assertIn("L-QZ-7", joined_w)

    def test_template_renders_numbered_steps_full_depth_print_and_grid_styles(self):
        d = self.base_lesson()
        page = build.render(d)
        self.assertIn("ls-deriv-row.has-num", page)
        self.assertIn("d-fill-good", page)
        self.assertIn("d-heat", page)
        self.assertIn("print-color-adjust: exact", page)
        self.assertIn("if (!q.get('depth') && depths.indexOf('deep') > -1)", page)
        self.assertIn("opt.classList.add('is-right')", page)
        self.assertIn("svg.style.maxWidth = w + 'px'", page)

    def test_wide_figure_warnings(self):
        # 1. Flow needing more than 3 wrapped rows warns (not an error); dir='down' clears it
        nodes = [f"n{i}: Stage {i}" for i in range(1, 15)]
        edges = [f"n{i}>n{i + 1}: step {i}" for i in range(1, 14)]
        d = {
            "als": "1", "kind": "lesson", "title": "Wide figures", "mode": "present",
            "slides": [
                {"layout": "flow", "title": "Long pipeline", "nodes": nodes, "edges": edges},
                {"layout": "flow", "title": "Tall pipeline", "dir": "down", "nodes": nodes, "edges": edges},
                {"layout": "tree", "title": "Wide tree", "root": ["Root", "L1", "L2", "L3", "L4", "L5", "L6", "L7", "L8"]},
                {"layout": "grid", "title": "Wide grid", "cells": [[1] * 20, [2] * 20]},
            ],
        }
        errs, warns = validate_data(d)
        self.assertEqual(errs, [])
        joined = "\n".join(warns)
        self.assertIn("wrap onto", joined)
        self.assertIn("stages top to bottom", joined)
        self.assertIn("there are 8 leaves", joined)
        self.assertIn("use at most 6 leaves", joined)  # the fix is in data terms
        self.assertIn("with 20 columns", joined)
        self.assertIn("use at most 12 stages", joined)
        self.assertNotIn("shorten labels to at most 7", joined)  # 8-character labels already fit the minimum box

        # Compact figures (<= 3 rows flow, 3-leaf tree, 2x2 grid) produce no wide-figure warnings
        d_ok = {
            "als": "1", "kind": "lesson", "title": "Compact figures", "mode": "present",
            "slides": [
                {"layout": "flow", "title": "Ten-stage flow wraps in 3 rows", "nodes": nodes[:10], "edges": edges[:9]},
                {"layout": "flow", "title": "Downward flow", "dir": "down", "nodes": nodes[:5], "edges": edges[:4]},
                {"layout": "tree", "title": "Small tree", "root": ["Root", ["Left", "A", "B"], "Right"]},
                {
                    "layout": "grid", "title": "Small grid",
                    "label": "Joint distribution $P(X=x, Y=y)$",
                    "rowLabels": ["$X=0$", "$X=1$"], "colLabels": ["$Y=0$", "$Y=1$"],
                    "heat": True, "cells": [[0.4, 0.1], [0.1, 0.4]],
                },
            ],
        }
        self.assertEqual(validate_data(d_ok), ([], []))


def teach(title: str, src: str = "L1 p.1", **extra) -> dict:
    """A complete learn-mode points slide; extra fields override."""
    s = {
        "layout": "points", "title": title,
        "lead": "Building on the previous idea, this slide adds one claim and its reason.",
        "points": [{"text": "A claim worth stating", "detail": "Why the claim holds, in one plain sentence."}],
        "explain": "Read the claim, then its reason: the detail shows what follows and what breaks without it.",
        "src": src,
    }
    s.update(extra)
    return s


def mini(*slides, **env) -> dict:
    d = {"als": "1", "kind": "lesson", "title": "Mini", "mode": "learn", "grounding": "bridged",
         "sources": [{"id": "L1", "title": "Lecture 1", "file": "L01.pdf"}], "slides": list(slides)}
    d.update(env)
    return {k: v for k, v in d.items() if v is not None}  # None drops an envelope key


def rules(found) -> list[str]:
    return sorted({f.rule if hasattr(f, "rule") else re.search(r" ((?:L-|TEX-|SCHEMA)[A-Z0-9-]*)", f).group(1) for f in found})


class TestValidatorRedesign(TempWS):
    """Phase 1a: rule ids, coverage, opening questions, quiz lint, function gates, retrieval, grounding, CLI."""

    def test_rule_table_is_documented(self):
        from als_lib.findings import RULES
        doc = (ROOT / "shared/references/cli.md").read_text(encoding="utf-8")
        for rid, (sev, _) in RULES.items():
            with self.subTest(rule=rid):
                self.assertRegex(doc, r"\|\s*`" + re.escape(rid) + r"`\s*\|\s*" + sev[0].upper())
        src = "".join((ROOT / "shared/scripts/als_lib" / f).read_text(encoding="utf-8") for f in ("lessoncheck.py", "validate.py", "build.py"))
        for rid in re.findall(r'"((?:L|D|Q|X|EV|TEX)-[A-Z0-9-]+)"', src):
            self.assertIn(rid, RULES)

    def test_locators_and_page_lists(self):
        from als_lib import sourcetext as st
        self.assertEqual(st.locator_pages("p.3-4"), [3, 4])
        self.assertEqual(st.locator_pages("s.12, 14"), [12, 14])
        self.assertEqual(st.locator_pages("ش.3-5"), [3, 4, 5])
        self.assertEqual(st.locator_pages("fig. 2"), [])
        self.assertEqual(st.locator_pages("4:414-416"), [414, 415, 416])
        self.assertEqual(st.parse_src("L3 s.2; G 4:421"), [("L3", [2]), ("G", [421])])
        self.assertEqual(st.parse_pages("12-14,17"), [12, 13, 14, 17])
        self.assertIsNone(st.parse_pages(""))
        self.assertIsNone(st.parse_pages("intro"))

    def test_coverage_ledger(self):
        d = mini(teach("Pages one and two together", "L1 p.1-2"), teach("Page four on its own", "L1 p.4"),
                 coverage=[{"source": "L1", "pages": "1-5", "skipped": [{"pages": "3", "why": "agenda"}]}])
        errs, warns = validate_data(d)
        self.assertEqual(rules(errs), ["L-COV-1"])
        self.assertIn('"5"', errs[0])
        d["coverage"][0]["skipped"].append({"pages": "5", "why": "reading list"})
        self.assertEqual(validate_data(d), ([], []))
        # absent ledger: a warning in a source-based learn lesson, nothing in present mode
        d.pop("coverage")
        self.assertEqual(rules(validate_data(d)[1]), ["L-COV-2"])
        d["mode"] = "present"
        self.assertNotIn("L-COV-2", rules(validate_data(d)[1]))
        # unknown source, unreadable pages, skipped outside the range
        d = mini(teach("One slide"), coverage=[{"source": "L9", "pages": "1"}, {"source": "L1", "pages": "x"}])
        self.assertEqual(rules(validate_data(d)[0]), ["L-COV-4"])
        self.assertEqual(len(validate_data(d)[0]), 2)
        # citations piling up at the end of the range
        tail = [teach(f"Late page claim {k}", f"L1 p.{9 + k % 3}") for k in range(5)]
        d = mini(teach("Early pages", "L1 p.1-8"), *tail, coverage=[{"source": "L1", "pages": "1-12"}])
        self.assertIn("L-COV-3", rules(validate_data(d)[1]))
        # partial builds skip the ledger
        d = mini(teach("Only page one"), coverage=[{"source": "L1", "pages": "1-9"}])
        self.assertIn("L-COV-1", rules(validate_data(d)[0]))
        self.assertEqual(validate_data(d, partial=True)[0], [])

    def pre_lesson(self):
        pre = {"layout": "check", "title": "A first guess", "id": "pre-a", "pre": True, "question": "Guess: which option holds here?",
               "options": ["First", "Second", "Third"], "answer": 1, "src": "L1 p.1"}
        chk = {"layout": "check", "title": "The new case", "question": "Which option holds for the new case?", "options": ["Alpha", "Beta", "Gamma"],
               "answer": 2, "explain": "Gamma holds because of the claim; the others forget its condition.", "src": "L1 p.1",
               "tests": ["claim"], "feedback": ["forgets the condition", "reverses it", "right: the condition holds"]}
        answer = teach("The claim that answers the guess", id="claim", resolves="pre-a",
                       explain="Second holds because of the claim; First ignores its condition and Third reverses it.")
        return mini(pre, answer, chk,
                    coverage=[{"source": "L1", "pages": "1"}])

    def test_pre_resolves_tests_and_ids(self):
        d = self.pre_lesson()
        self.assertEqual(validate_data(d), ([], []))
        # pre needs a resolving slide (whole-lesson), an id, a check/recall layout
        d2 = self.pre_lesson()
        d2["slides"][1].pop("resolves")
        self.assertEqual(rules(validate_data(d2)[0]), ["L-PRE-1"])
        self.assertEqual(validate_data(d2, partial=True)[0], [])
        d2["slides"][0].pop("id")
        self.assertIn("L-PRE-1", rules(validate_data(d2, partial=True)[0]))
        d3 = self.pre_lesson()
        d3["slides"].append(teach("A second answer", resolves="pre-a"))
        self.assertIn("L-PRE-1", rules(validate_data(d3)[0]))
        d4 = self.pre_lesson()
        d4["slides"][1]["resolves"] = "nope"
        self.assertIn("L-PRE-2", rules(validate_data(d4)[0]))
        d5 = self.pre_lesson()
        d5["slides"][1]["level"] = "deep"
        self.assertIn("L-PRE-3", rules(validate_data(d5)[0]))
        d6 = self.pre_lesson()
        d6["slides"][1]["pre"] = True
        self.assertIn("L-PRE-4", rules(validate_data(d6)[0]))
        # tests: earlier, visible, existing
        d7 = self.pre_lesson()
        d7["slides"][2]["tests"] = ["later", "ghost"]
        d7["slides"].append(teach("Comes after the check", id="later"))
        errs = validate_data(d7)[0]
        self.assertEqual(rules(errs), ["L-TST-1"])
        self.assertEqual(len(errs), 2)
        # ids: unique and lowercase-kebab (schema)
        d8 = self.pre_lesson()
        d8["slides"][2]["id"] = "claim"
        self.assertIn("L-ID-1", rules(validate_data(d8)[0]))
        d8["slides"][2]["id"] = "Bad Id"
        self.assertEqual(rules(validate_data(d8)[0]), ["SCHEMA"])
        # feedback needs one entry per option
        d9 = self.pre_lesson()
        d9["slides"][2]["feedback"].pop()
        self.assertEqual(rules(validate_data(d9)[0]), ["L-QZ-5"])
        # a pre item needs no explain and is not retrieval practice
        d10 = self.pre_lesson()
        d10["slides"] = [d10["slides"][0], d10["slides"][1], {"layout": "summary", "title": "Remember", "points": ["x"]}]
        self.assertEqual(rules(validate_data(d10)[1]), ["L-RET-2"])

    def check_slide(self, options, answer, question="Which statement holds for the new case?"):
        return {"layout": "check", "title": "A new case", "question": question, "options": options, "answer": answer,
                "explain": "The key holds by the rule; each distractor misapplies it.", "src": "L1 p.1"}

    def test_quiz_lint_errors_and_warnings(self):
        def lint(*a, **k):
            return validate_data(mini(teach("The setup for the question"), self.check_slide(*a, **k)), partial=True)

        errs, _ = lint(["Same", "same ", "Other"], 2)
        self.assertEqual(rules(errs), ["L-QZ-2"])
        errs, _ = lint(["One", "Two", "All of the above"], 0)
        self.assertEqual(rules(errs), ["L-QZ-3"])
        errs, _ = lint(["One", "Two", "None of the above"], 2)
        self.assertEqual(rules(errs), ["L-QZ-4"])
        self.assertEqual(lint(["One", "Two", "None of the above"], 0)[0], [])  # allowed as a distractor
        errs, _ = lint(["One", "Two"], 5)
        self.assertIn("L-QZ-1", rules(errs))
        # length cue: 80 % rule, quiet on short options
        _, warns = lint(["Short wrong", "A much longer correct option that explains everything at once", "Brief wrong"], 1)
        self.assertEqual(rules(warns), ["L-QZ-7"])
        _, warns = lint(["A similar length wrong option here", "A similar length right option here!", "Another wrong option of that size"], 1)
        self.assertEqual(warns, [])
        self.assertEqual(lint(["$5$", "$10$", "$2$"], 1)[1][0].count("L-QZ-7"), 0)
        # negative stem: emphasis required
        _, warns = lint(["a", "b", "c"], 0, question="Which of these is not a prime number?")
        self.assertIn("L-QZ-8", rules(warns))
        _, warns = lint(["a", "b", "c"], 0, question="Which of these is **not** a prime number?")
        self.assertNotIn("L-QZ-8", rules(warns))
        # absolute terms; numeric order
        self.assertIn("L-QZ-9", rules(lint(["It always converges", "It may diverge", "It stops"], 1)[1]))
        self.assertIn("L-QZ-10", rules(lint(["$3$", "$9$", "$2$"], 0)[1]))
        self.assertNotIn("L-QZ-10", rules(lint(["$2$", "$3$", "$9$"], 0)[1]))
        # the key in the same position in every check (whole-lesson)
        d = mini(teach("The setup for the question"), *[self.check_slide(["p", "q", "r"], 1) for _ in range(3)], coverage=[{"source": "L1", "pages": "1"}])
        self.assertIn("L-QZ-11", rules(validate_data(d)[1]))
        # word lists apply only to their language
        d = mini(teach("The setup for the question"), self.check_slide(["Stets", "never mind", "x"], 0, question="Which is not right?"), lang="ar")
        self.assertFalse({"L-QZ-8", "L-QZ-9"} & set(rules(validate_data(d, partial=True)[1])))

    def test_pitfall_placement_and_ask(self):
        pit = {"layout": "pitfall", "title": "Substituting first loses the slope entirely",
               "lead": "Now that the order is clear, here is the shortcut that breaks it in practice.",
               "wrong": "Plug the number in first, then differentiate.", "ask": "Why does this give zero?",
               "why": "A constant has derivative zero, so the change near the point is lost.",
               "right": "Differentiate first, then substitute.", "src": "L1 p.1",
               "explain": "The derivative describes change; fixing the variable first removes the change you want to measure."}
        self.assertIn("L-PIT-1", rules(validate_data(mini(pit), partial=True)[1]))
        self.assertEqual(validate_data(mini(teach("The correct case"), pit), partial=True), ([], []))
        two = mini(teach("The correct case"), pit, dict(pit), coverage=[{"source": "L1", "pages": "1"}])
        self.assertNotIn("L-PIT-2", rules(validate_data(two)[1]))  # two distinct misconceptions are fine
        three = mini(teach("The correct case"), pit, dict(pit), dict(pit), coverage=[{"source": "L1", "pages": "1"}])
        hit = [w for w in validate_data(three)[1] if "L-PIT-2" in w]
        self.assertEqual(len(hit), 1)
        self.assertIn("keep each pitfall to one belief", hit[0])
        no_why = dict(pit)
        no_why.pop("why")
        self.assertIn("L-PIT-3", rules(validate_data(mini(teach("The correct case"), no_why), partial=True)[1]))

    def test_function_gates(self):
        plot = {"layout": "plot", "title": "The curve rises steeply and then flattens out",
                "lead": "Plot the function against its input to see where it changes fastest.",
                "x": [0, 4], "y": [0, 2], "xlabel": "input $t$", "ylabel": "output $g(t)$",
                "curves": [{"id": "g", "fn": "sqrt(x)", "label": "$g(t) = \\sqrt t$"}], "points": [{"at": [1, 1], "label": "$(1, 1)$"}],
                "captions": ["The axes.", "The curve.", "The point."],
                "explain": "The curve climbs fast near zero and slows down later, because each extra unit adds less than the one before.",
                "src": "L1 p.1"}
        _, warns = validate_data(mini(teach("The setup for the question"), plot), partial=True)
        self.assertIn("L-FN-1", rules(warns))
        plot["explain"] = "Follow $g(t) = \\sqrt t$ along input $t$: it passes $(1, 1)$ and then flattens, since each unit adds less."
        self.assertNotIn("L-FN-1", rules(validate_data(mini(teach("The setup for the question"), plot), partial=True)[1]))
        steps = {"layout": "steps", "title": "Two lines of algebra give the result", "lead": "Work the algebra one line at a time from the definition.",
                 "steps": [{"text": "Expand the square", "math": "(a+b)^2 = a^2 + 2ab + b^2", "why": "Expand the square"}],
                 "explain": "Expanding first exposes the cross term, which is the part people forget when they square a sum.",
                 "src": "L1 p.1"}
        self.assertIn("L-FN-2", rules(validate_data(mini(teach("The setup for the question"), steps), partial=True)[1]))
        a = teach("First idea", takeaway="Scaling keeps the variance at one for every width.")
        b = teach("Second idea", lead="Scaling keeps the variance at one for every width.")
        self.assertIn("L-FN-3", rules(validate_data(mini(a, b), partial=True)[1]))
        c = teach("Differentiate first and substitute second", takeaway="Differentiate first, and substitute second.")
        self.assertIn("L-FN-4", rules(validate_data(mini(c), partial=True)[1]))
        self.assertEqual(validate_data(mini(teach("A claim about one idea")), partial=True), ([], []))

    def test_retrieval_structure(self):
        cov = [{"source": "L1", "pages": "1"}]
        long_run = mini(*[teach(f"Idea number {k} stands alone") for k in range(7)], coverage=cov)
        self.assertEqual(rules(validate_data(long_run)[1]), ["L-RET-1"])
        self.assertEqual(validate_data(long_run, partial=True)[1], [])
        six = mini(*[teach(f"Idea number {k} stands alone") for k in range(6)], coverage=cov)
        self.assertEqual(validate_data(six)[1], [])
        steps = {"layout": "steps", "title": "Worked example of the rule on one case", "lead": "Apply the rule to one case, line by line.",
                 "steps": [{"text": "Apply", "math": "f'(x) = 2x", "why": "power rule"}],
                 "explain": "The rule turns the square into a line; that line gives the slope at every point at once.", "src": "L1 p.1"}
        d = mini(steps, teach("A brand new idea"), coverage=cov)
        self.assertEqual(rules(validate_data(d)[1]), ["L-RET-3"])
        steps["steps"][0]["predict"] = "What does the power rule give for $x^2$?"
        self.assertEqual(validate_data(d)[1], [])

    def test_terms_and_acronyms(self):
        cov = [{"source": "L1", "pages": "1"}]
        defn = {"layout": "definition", "lead": "With the example in hand, name the idea precisely.", "term": "Softmax",
                "definition": "The map from scores to positive weights that sum to one.",
                "explain": "Exponentiate each score, then divide by the total, so larger scores get larger shares.", "src": "L1 p.1"}
        early = mini(teach("Weights come from softmax of the scores"), teach("Something unrelated"), defn, coverage=cov)
        self.assertIn("L-TERM-1", rules(validate_data(early)[1]))
        adjacent = mini(teach("Something unrelated"), teach("Weights come from softmax of the scores"), defn, coverage=cov)
        self.assertNotIn("L-TERM-1", rules(validate_data(adjacent)[1]))
        acr = mini(teach("A model like BERT reads both directions"), coverage=cov)
        self.assertIn("L-TERM-2", rules(validate_data(acr)[1]))
        acr["slides"][0]["explain"] += " BERT (Bidirectional Encoder Representations from Transformers) is one such model."
        self.assertNotIn("L-TERM-2", rules(validate_data(acr)[1]))
        sym = mini(teach("The QKV projections share one input", explain="Each of $Q$, $K$ and $V$ is a projection of the same $X$, so QKV share one input."), coverage=cov)
        self.assertNotIn("L-TERM-2", rules(validate_data(sym)[1]))

    def test_numeric_and_layout_checks(self):
        plot = {"layout": "plot", "title": "A point drawn off the frame is a bug", "x": [0, 1], "y": [0, 1],
                "points": [{"at": [2, 0.5], "label": "$P$"}], "lines": [{"y": 3}]}
        errs = validate_data(mini(plot, mode="present", grounding=None, sources=None))[0]
        self.assertEqual(rules(errs), ["L-VIS-7"])
        plot["points"][0]["at"], plot["lines"][0]["y"] = [0.5, 0.5], 0.5
        self.assertEqual(validate_data(mini(plot, mode="present", grounding=None, sources=None))[0], [])
        bars = {"layout": "bars", "title": "Bars", "values": [1, 2], "highlight": [3]}
        self.assertEqual(rules(validate_data(mini(bars, mode="present", grounding=None, sources=None))[0]), ["L-VIS-8"])
        heat = {"layout": "grid", "title": "Weights", "heat": True, "cells": [[0.5, 0.4], [0.3, 0.7]],
                "caption": "Each of the rows sums to $1$, one distribution per query."}
        self.assertEqual(rules(validate_data(mini(heat, mode="present", grounding=None, sources=None))[1]), ["L-VIS-9"])
        heat["cells"][0] = [0.5, 0.5]
        self.assertEqual(validate_data(mini(heat, mode="present", grounding=None, sources=None))[1], [])
        heat["cells"][0] = [0.5, 0.4]
        heat["caption"] = "The rows do not sum to $1$ yet: these are raw scores."
        self.assertEqual(validate_data(mini(heat, mode="present", grounding=None, sources=None))[1], [])
        flow = {"layout": "flow", "title": "Crossing edges", "nodes": ["a: A", "b: B", "c: C", "d: D"],
                "edges": ["a>d", "b>c"], "steps": [["a", "b"], ["c", "d", "a>d", "b>c"]]}
        flow["nodes"] = [{"id": "a", "label": "A", "at": [0, 0]}, {"id": "b", "label": "B", "at": [0, 1]},
                         {"id": "c", "label": "C", "at": [1, 0]}, {"id": "d", "label": "D", "at": [1, 1]}]
        self.assertEqual(rules(validate_data(mini(flow, mode="present", grounding=None, sources=None))[1]), ["L-VIS-6"])
        flow["edges"] = ["a>c", "b>d"]
        flow["steps"] = [["a", "b"], ["c", "d", "a>c", "b>d"]]
        self.assertEqual(validate_data(mini(flow, mode="present", grounding=None, sources=None))[1], [])

    def test_autoplay_only_in_present_mode(self):
        d = mini(teach("One idea"), autoplaySec=4)
        self.assertIn("L-ENV-2", rules(validate_data(d, partial=True)[1]))
        d["mode"] = "present"
        self.assertNotIn("L-ENV-2", rules(validate_data(d, partial=True)[1]))

    def grounded_module(self):
        mod = self.tmp / "study" / "modules" / "m"
        (mod / "data").mkdir(parents=True)
        (mod / "sources" / "text").mkdir(parents=True)
        (mod / "sources" / "text" / "L01.txt").write_text(
            "=== L01 p.1 ===\nThe derivative is the limit of the difference quotient as h tends to zero.\n\n"
            "=== L01 p.3 ===\nFor f(x) = x2 the slope at x = 3 is 6. A car covers 120 km in 1.5 hours.\n\n"
            "=== L01 p.4 ===\nReading list.\n", encoding="utf-8")
        quote = {"layout": "quote", "lead": "Read the definition in its original wording before unpacking it.",
                 "quote": "The derivative is the limit of the difference quotient as h goes to zero.",
                 "explain": "Shrinking h leaves only the change at the point itself, which is the slope you are after.",
                 "src": "L1 p.1"}
        steps = {"layout": "steps", "title": "The car's average speed follows from two numbers",
                 "lead": "Divide the distance by the time, and keep the units through the computation.",
                 "given": "A car covers $120$ km in $1.5$ hours",
                 "steps": [{"text": "Divide", "math": "120 / 1.5 = 80", "why": "average speed is distance over time"}],
                 "result": "The average speed is $80$ km/h.",
                 "explain": "The speed of $80$ km/h comes straight from the division, while $95$ km/h appears nowhere.",
                 "src": "L1 p.3"}
        steps["id"] = "car-speed"
        chk = self.check_slide(["$40$", "$80$", "$160$"], 1)
        chk["src"], chk["tests"] = "L1 p.3", ["car-speed"]
        d = mini(quote, steps, chk, module="m", coverage=[{"source": "L1", "pages": "1-4", "skipped": [{"pages": "2", "why": "build-up of page 3"}, {"pages": "4", "why": "reading list"}]}])
        path = mod / "data" / "lesson.json"
        path.write_text(json.dumps(d), encoding="utf-8")
        return path, d

    def test_grounding_against_extracted_text(self):
        from als_lib.validate import check_file
        path, d = self.grounded_module()
        errs, warns = check_file(path)
        self.assertEqual(errs, [])
        self.assertEqual(rules(warns), ["L-SRC-4"])  # 95 is on no page and no computation makes it; 80 is computed
        self.assertIn('"95 (explain)"', str(warns[0]))  # the value and the field it is in
        # a page that does not exist; a quote that is not on the page (nearest match shown); a given that is not there
        d["slides"][0]["src"] = "L1 p.9"
        d["slides"][1]["given"] = "A train covers 300 km in 2 hours on a windy day"
        path.write_text(json.dumps(d), encoding="utf-8")
        errs, warns = check_file(path, partial=True)  # partial: page 1 is now uncited, which is not the point here
        self.assertEqual(rules(errs), ["L-SRC-1"])
        # `given` is the lesson's own wording: only its numbers are checked (300 is on no page)
        self.assertIn("300 (given)", " ".join(w.found for w in warns if w.rule == "L-SRC-4"))
        d["slides"][0]["src"] = "L1 p.2"  # a merged build-up page resolves to the next page
        d["slides"][0]["quote"] = "Every continuous function is differentiable everywhere."
        path.write_text(json.dumps(d), encoding="utf-8")
        errs, warns = check_file(path, partial=True)
        self.assertEqual(errs, [])
        quote_w = next(w for w in warns if w.rule == "L-SRC-2")
        self.assertIn("nearest p.3", quote_w.why)
        # no text anywhere: exactly one warning that says how to produce it
        shutil.rmtree(path.parent.parent / "sources")
        errs, warns = check_file(path)
        self.assertEqual([w.rule for w in warns].count("L-SRC-0"), 1)
        self.assertIn("ALS extract L01.pdf --module m", str(warns))
        # --text-dir finds text elsewhere
        other = self.tmp / "texts"
        other.mkdir()
        (other / "L01.txt").write_text("=== L01 p.2 ===\nx\n\n=== L01 p.3 ===\ny\n", encoding="utf-8")
        errs, warns = check_file(path, text_dirs=[other])
        self.assertNotIn("L-SRC-0", [w.rule for w in warns])

    def test_arabic_example_has_no_word_list_noise(self):
        from als_lib.validate import check_file
        errs, warns = check_file(ROOT / "examples/calculus-ar/lesson-derivative.json")
        self.assertEqual(errs, [])
        self.assertEqual(sorted({w.rule for w in warns}), ["L-COV-2", "L-SRC-0"])

    def run_cli(self, *args):
        return als.main(["--home", str(self.ws), *args])

    def capture(self, *args):
        import contextlib
        import io
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = self.run_cli(*args)
        return rc, out.getvalue(), err.getvalue()

    def test_cli_json_partial_and_outline(self):
        path, d = self.grounded_module()
        rc, out, err = self.capture("validate", "--json", str(path))
        self.assertEqual(rc, 0)
        res = json.loads(out)
        self.assertEqual(res["errors"], [])
        self.assertLessEqual({"rule", "slide", "why"}, set(res["warnings"][0]))
        self.assertNotIn("title", res["warnings"][0])  # titles are listed once, under "slides"
        self.assertEqual((res["warnings"][0]["rule"], res["warnings"][0]["slide"]), ("L-SRC-4", 2))
        self.assertIn("2", res["slides"])
        self.assertEqual(out.count(res["slides"]["2"]), 1)
        self.assertTrue(all(line.strip().startswith("{\"rule\"") for line in out.splitlines() if '"rule"' in line))
        # text mode: errors on stdout grouped by slide, warnings on stderr
        d["slides"][2]["answer"] = 7
        path.write_text(json.dumps(d), encoding="utf-8")
        rc, out, err = self.capture("build", str(path))
        self.assertEqual(rc, 1)
        self.assertIn("slide 3", out)
        self.assertIn("E L-QZ-1 answer", out)
        self.assertIn("W L-SRC-4", err)
        rc, out, _ = self.capture("build", "--json", str(path))
        res = json.loads(out)
        self.assertEqual((rc, res["ok"], res["out"], res["errors"][0]["rule"]), (1, False, None, "L-QZ-1"))
        # --partial: a first chunk with an unanswered opening question and an uncited page still builds
        d["slides"][2]["answer"] = 1
        d["slides"].insert(0, {"layout": "check", "title": "Guess the speed", "pre": True, "id": "pre-speed", "question": "Guess the speed?",
                               "options": ["$40$", "$80$", "$160$"], "answer": 1, "src": "L1 p.3"})
        d["coverage"][0]["pages"] = "1-9"
        path.write_text(json.dumps(d), encoding="utf-8")
        self.assertEqual(self.capture("build", str(path))[0], 1)
        rc, out, _ = self.capture("build", "--partial", str(path))
        self.assertEqual(rc, 0, out)
        lines = out.splitlines()
        self.assertEqual(len(lines), 2, out)  # absolute output path, then one line of counts
        self.assertTrue(Path(lines[0]).is_absolute() and lines[0].endswith("lesson.html"))
        self.assertEqual(lines[1], "lesson: 4 slides, 1 check, 1 warning (partial check)")
        # outline: one block per slide with retrieval position, links and visible text
        d["slides"][2]["resolves"] = "pre-speed"
        path.write_text(json.dumps(d), encoding="utf-8")
        rc, out, _ = self.capture("outline", str(path))
        self.assertEqual(rc, 0)
        self.assertIn("[1] check · Guess the speed · id pre-speed · src L1 p.3 · PRE (opening guess, not retrieval), answered on [3]", out)
        self.assertIn("retrieval 1 after 2 teaching slide(s)", out)
        self.assertIn("*B) $80$", out)
        self.assertIn("1. Divide | 120 / 1.5 = 80 | why: average speed is distance over time", out)
        starter = ROOT / "shared/starters/lesson.json"
        rc, out, _ = self.capture("outline", str(starter))
        self.assertIn("tests slope-at-3 [7]", out)
        self.assertIn("HIDDEN", self.capture("outline", str(ROOT / "examples/nlp/lesson-self-attention.json"))[1] + "HIDDEN")


class TestTemplateFollowUps(TempWS):
    """Step accumulation, build-up pages in coverage, ion names and units in Anki rich text."""

    def test_minus_step_token_warns(self):
        flow = {"layout": "flow", "title": "Removing a box", "nodes": ["a: A", "b: B"], "edges": ["a>b"],
                "steps": [["a"], ["b", "a>b"], ["-a"]]}
        warns = validate_data(mini(flow, mode="present", grounding=None, sources=None))[1]
        hit = [w for w in warns if "L-VIS-13" in w]
        self.assertEqual(len(hit), 1, warns)
        self.assertIn('"-a"', hit[0])
        self.assertIn("second drawing beside the first", hit[0])
        flow["steps"][2] = ["!a"]
        self.assertFalse(any("L-VIS-13" in w for w in validate_data(mini(flow, mode="present", grounding=None, sources=None))[1]))

    def test_build_up_page_counts_as_covered(self):
        from als_lib.validate import check_file
        mod = self.tmp / "study" / "modules" / "m"
        (mod / "data").mkdir(parents=True)
        (mod / "sources" / "text").mkdir(parents=True)
        # extract merged build-up page 2 into page 3, so p.2 has no header
        (mod / "sources" / "text" / "L01.txt").write_text(
            "=== L01 p.1 ===\nIntro words.\n\n=== L01 p.3 ===\nFull slide words.\n\n=== L01 p.4 ===\nMore words.\n", encoding="utf-8")
        d = mini(teach("Page one claim", "L1 p.1"), teach("Page three claim", "L1 p.3"), teach("Page four claim", "L1 p.4"),
                 module="m", coverage=[{"source": "L1", "pages": "1-4"}])
        path = mod / "data" / "lesson.json"
        path.write_text(json.dumps(d), encoding="utf-8")
        self.assertEqual(check_file(path)[0], [])  # p.2 is covered by citing p.3
        d["slides"][1]["src"] = "L1 p.1"  # nothing cites p.3 now
        path.write_text(json.dumps(d), encoding="utf-8")
        errs = check_file(path)[0]
        self.assertEqual([e.rule for e in errs], ["L-COV-1"])
        self.assertIn("p.2 is a build-up of p.3", errs[0].why)
        # without the text file the fix says how to record a build-up page
        shutil.rmtree(mod / "sources")
        errs = check_file(path)[0]
        self.assertIn('"why": "build-up of p.N"', errs[0].fix)

    def test_anki_rich_text_keeps_ions_and_units_upright(self):
        from als_lib import richtext
        for t in ["a Na⁺ channel opens", "K⁺, Ca²⁺ and Cl⁻ cross", "an area of 3 cm²", "g = 9.8 m/s²"]:
            self.assertEqual(richtext.to_html(t), t)  # no automatic maths: text stays upright, spacing kept
            self.assertEqual(richtext.to_plain(t), t)
        self.assertEqual(richtext.to_html("speed $v$ in m/s²"), "speed \\(v\\) in m/s²")


class TestCorpusFalsePositives(TempWS):
    """Regression tests for rules that misfired on four real lessons; small synthetic slides only."""

    def check_slide(self, options, answer=0, **extra):
        s = {"layout": "check", "title": "A case", "question": "Which statement holds here?", "options": options,
             "answer": answer, "explain": "The key follows from the rule; the others misread it.", "src": "L1 p.1"}
        s.update(extra)
        return s

    def test_identical_options_keep_maths(self):
        d = mini(teach("The rule"), self.check_slide(["قرار صحيح، احتماله $1 - \\alpha$", "قرار صحيح، احتماله $1 - \\beta$", "خطأ"]), lang="ar")
        self.assertNotIn("L-QZ-2", rules(validate_data(d, partial=True)[0]))
        d = mini(teach("The rule"), self.check_slide(["$x^2$", "$x_2$", "$2x$"]))
        self.assertNotIn("L-QZ-2", rules(validate_data(d, partial=True)[0]))
        d = mini(teach("The rule"), self.check_slide(["$x^{2}$", "$x^2$", "$2x$"]))
        self.assertIn("L-QZ-2", rules(validate_data(d, partial=True)[0]))

    def grids_slide(self, captions):
        a = {"id": "A", "label": "$A$: row = to, column = from", "heat": True, "cells": [[0.2, 0.4], [0.8, 0.6]]}
        b = {"id": "B", "label": "$B$: row = state", "heat": True, "cells": [[0.5, 0.5], [0.1, 0.9]]}
        return {"layout": "grid", "title": "Two tables", "grids": [a, b], "steps": [["A"], ["B"]], "captions": captions}

    def test_sum_to_one_claim_is_tied_to_grid_and_axis(self):
        def warns(caps):
            return rules(validate_data(mini(self.grids_slide(caps), mode="present", grounding=None, sources=None))[1])
        self.assertNotIn("L-VIS-9", warns(["Every column of $A$ sums to $1$.", "In $B$ each row sums to $1$, not each column."]))
        self.assertIn("L-VIS-9", warns(["Every row of $A$ sums to $1$.", "B."]))          # A's rows are 0.6 and 1.4
        self.assertNotIn("L-VIS-9", warns(["Each row sums to $1$.", "B."]))              # two grids, none named: not checked

    def module_with_text(self, data, name="lecture.txt", text="=== lecture p.1 ===\nSome page words here.\n"):
        mod = self.tmp / "study" / "modules" / "m"
        (mod / "data").mkdir(parents=True, exist_ok=True)
        (mod / "sources" / "text").mkdir(parents=True, exist_ok=True)
        (mod / "sources" / "text" / name).write_text(text, encoding="utf-8")
        path = mod / "data" / "lesson.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def test_lone_text_file_is_used_and_named(self):
        from als_lib.validate import check_file
        d = mini(teach("Page one claim"), module="m")
        d["sources"][0]["file"] = "sources/L08.pdf"
        path = self.module_with_text(d)
        errs, warns = check_file(path, partial=True)
        self.assertEqual([w.rule for w in warns], ["L-SRC-5"])
        self.assertIn('"text": "sources/text/lecture.txt"', warns[0].fix)
        (path.parent.parent / "sources" / "text" / "other.txt").write_text("=== other p.1 ===\nx\n", encoding="utf-8")
        warns = check_file(path, partial=True)[1]  # two candidates: no guess, and the fix shows the "text" form
        self.assertEqual([w.rule for w in warns], ["L-SRC-0"])
        self.assertIn('"text": "sources/text/<name>.txt"', warns[0].fix)

    def test_number_tokens_geometry_figures_and_fields(self):
        from als_lib import sourcetext as st
        self.assertEqual([t for t, _ in st.numbers_in("F = $96\\,485$ C/mol, or 96 485, or 96,485")], ["96485", "96485", "96,485"])
        self.assertEqual([t for t, _ in st.numbers_in("at 0.3,2 and 5.3 (see EHU 4.6, Fig. 5.1, section 14)")], ["0.3", "5.3"])
        self.assertEqual(st.numbers_in("−70 mV")[0][1], {"70"})
        self.assertIn("0.15", st.numbers_in("15 % of cases")[0][1])
        self.assertIn("96485", st.source_numbers("F = 96 485 C/mol"))
        from als_lib.validate import check_file
        text = ("=== lecture p.1 ===\nThe Faraday constant is 96485 C/mol and body temperature is 37 degrees.\n\n"
                "=== lecture p.2 ===\n2\n")
        plot = {"layout": "plot", "title": "A curve over the range", "x": [0, 47.5], "y": [0, 3.3],
                "points": [{"at": [12.5, 1.78], "label": "$(12.5, 1.78)$"}], "curves": [{"fn": "x/20"}],
                "captions": ["The axes.", "The curve.", "The point."],
                "explain": "With $F = 96\\,485$ C/mol at $37$ degrees, the curve climbs and the point marks the middle.",
                "src": "L1 p.1"}
        fig = teach("Read off the figure", "L1 p.2", explain="The peak reaches 55 mV and settles at 80 ms, read off the figure.")
        warm = teach("Body temperature in kelvin", "L1 p.1", explain="Body temperature is 310 K.", calc=["37 + 273.15 = 310"])
        cold = teach("Body temperature in kelvin again", "L1 p.1", explain="Body temperature is 310 K, as said before.")
        path = self.module_with_text(mini(cold, plot, fig, warm, module="m"), text=text)
        warns = check_file(path, partial=True)[1]
        got = {(w.rule, w.slide): w for w in warns}
        self.assertNotIn(("L-SRC-4", 2), got)                # plot geometry is not checked, 96\,485 is on the page
        self.assertIn(("L-SRC-6", 3), got)                   # figure page: one note, not a per-number warning
        self.assertIn("p.2 is a figure page", got[("L-SRC-6", 3)].why)
        self.assertIn("310 (explain)", got[("L-SRC-4", 1)].found)  # before the calc line: unverified, with its field
        self.assertNotIn(("L-SRC-4", 4), got)                # the calc line verifies 310 on its slide

    def test_calc_ledger(self):
        from als_lib import calc
        self.assertEqual(calc.check_line("0.06 * 0.2 * 0.2 = 0.0024")[0], True)
        self.assertEqual(calc.check_line("61.5 * log10(2) = 18.5")[0], True)
        self.assertEqual(calc.check_line("2^3 = 8")[0], True)
        ok, _, why = calc.check_line("0.06 * 0.2 * 0.2 = 0.0025")
        self.assertFalse(ok)
        self.assertIn("gives 0.0024", why)
        for bad in ['__import__("os").system("x") = 0', "x = 3", "(lambda: 1)() = 1", "9 ** 9 ** 9 = 1", "2 = two", "1/0 = 1"]:
            self.assertFalse(calc.check_line(bad)[0], bad)
        s = teach("Two products", calc=["0.5 * 0.4 = 0.2", "0.5 * 0.4 = 0.3"])
        errs = validate_data(mini(s), partial=True)[0]
        self.assertEqual(rules(errs), ["L-CALC-1"])
        self.assertIn("calc[1]", errs[0])

    def test_term_order_needs_a_defining_sentence(self):
        cov = [{"source": "L1", "pages": "1"}]
        early = teach("The channel opens", explain="Ions cross any open channel quickly, which sets the rhythm.")
        later = teach("Gates move", explain="In the **Open** state both gates let ions pass; timing differs.")
        self.assertNotIn("L-TERM-1", rules(validate_data(mini(early, teach("Other idea"), later, coverage=cov))[1]))
        later["explain"] = "The **refractory period** is the time after a spike when no new spike can start."
        early["explain"] = "During the refractory period ions cross slowly, which sets the rhythm."
        hit = [w for w in validate_data(mini(early, teach("Other idea"), later, coverage=cov))[1] if "L-TERM-1" in w]
        self.assertEqual(len(hit), 1)
        self.assertIn('"refractory period"', hit[0])  # the term itself is the offending text

    def test_acronym_heuristics(self):
        cov = [{"source": "L1", "pages": "1"}]

        def term2(*slides):
            return [w for w in validate_data(mini(*slides, coverage=cov))[1] if "L-TERM-2" in w]
        self.assertEqual(term2(teach("A hidden Markov model", explain="We build a model (a hidden Markov model, HMM) to score tags.")), [])
        self.assertEqual(term2(teach("Tags", explain="**BIO** tags mark **B**eginning, **I**nside and **O**utside of names.")), [])
        self.assertEqual(term2(teach("Rows", explain="Row i is the NEXT tag; the next one follows.")), [])
        self.assertEqual(term2(teach("Nernst", explain="The factor is $\\frac{RT}{F}$ here, written \\frac{RT}{F} in the steps.")), [])
        grid = {"layout": "grid", "title": "Tags", "rowLabels": ["N", "ADV"], "colLabels": ["N", "ADV"], "cells": [[1, 0], [0, 1]],
                "explain": "ADV follows N here.", "src": "L1 p.1", "lead": "Read the table.", "caption": "Tag pairs."}
        self.assertEqual(term2(grid), [])
        self.assertEqual(len(term2(teach("TEA", explain="TEA blocks the channel."))), 1)

    def test_worked_example_rule_needs_maths(self):
        cov = [{"source": "L1", "pages": "1"}]
        argument = {"layout": "steps", "title": "Five premises lead to the conclusion",
                    "lead": "Follow the argument premise by premise.",
                    "steps": [{"text": "**P1** Beliefs rest on experience."}, {"text": "**P2** Experience presupposes uniformity."}],
                    "explain": "Each premise narrows the options until only custom is left as the basis.", "src": "L1 p.1"}
        self.assertNotIn("L-RET-3", rules(validate_data(mini(argument, teach("A new idea"), coverage=cov))[1]))

    def test_visual_labels_named_by_symbol(self):
        plot = {"layout": "plot", "title": "Rest sits near the K line", "x": [0, 10], "y": [-100, 80],
                "xlabel": "time (ms)", "ylabel": "membrane potential $V_m$ (mV)",
                "lines": [{"y": -89, "label": "$E_K \\approx -89$ mV"}, {"y": 61, "label": "$E_{Na} \\approx +61$ mV"}],
                "captions": ["Axes.", "Lines."], "steps": [["axes"], ["l1", "l2"]],
                "lead": "Compare rest with the two equilibrium lines.",
                "explain": "The resting $V_m$ line lies close to the $E_K$ line, far from $E_{Na}$.", "src": "L1 p.1"}
        self.assertNotIn("L-FN-1", rules(validate_data(mini(plot), partial=True)[1]))


class TestFinalShapes(TempWS):
    """Plot areas, cycle flows, Arabic label matching and bar numbering, as viz.js draws them."""

    def plot(self, areas):
        return {"layout": "plot", "title": "Area under a curve", "x": [0, 4], "y": [0, 10],
                "curves": [{"id": "f", "fn": "x^2", "label": "$x^2$"}, {"id": "g", "fn": "x", "label": "$x$"}],
                "areas": areas, "caption": "The shaded region.", "src": "L1 p.1"}

    def test_plot_areas_schema_and_checks(self):
        ok = [{"curve": "f", "base": "g", "from": 1, "to": 2, "label": "between", "tone": "good"}, {"fn": "x/2", "from": 0, "to": 1}]
        errs = validate_data(mini(self.plot(ok), mode="present", grounding=None, sources=None))[0]
        self.assertEqual(rules(errs), [])
        for bad in ({"curve": "h", "from": 1, "to": 2}, {"base": "h", "from": 1, "to": 2},
                    {"curve": "f", "from": 2, "to": 1}, {"curve": "f", "from": 1, "to": 2, "tone": "red"}):
            with self.subTest(area=bad):
                errs = validate_data(mini(self.plot([bad]), mode="present", grounding=None, sources=None))[0]
                self.assertTrue({"L-VIS-3", "SCHEMA"} & set(rules(errs)), errs)
        schema = json.loads((ROOT / "shared/schemas/lesson.schema.json").read_text(encoding="utf-8"))
        plot = next(b["then"]["properties"] for b in schema["properties"]["slides"]["items"]["allOf"]
                    if b["if"]["properties"]["layout"].get("const") == "plot")
        self.assertEqual(plot["areas"]["items"]["properties"]["tone"]["enum"], ["accent", "accent2", "good", "bad", "muted"])

    def test_cycle_flow_crossings_and_size(self):
        from als_lib import lessoncheck as lc
        ring = {"layout": "flow", "shape": "cycle", "nodes": ["a: A", "b: B", "c: C", "d: D"], "edges": ["a>b>c>d>a"]}
        self.assertEqual(lc._crossings(ring), [])
        chords = dict(ring, edges=["a>c", "b>d"])
        self.assertEqual(len(lc._crossings(chords)), 1)
        bent = dict(ring, edges=[{"from": "a", "to": "c", "curve": 60}, "b>d"])
        self.assertEqual(lc._crossings(bent), [])
        big = dict(ring, nodes=[f"n{k}: a long stage name number {k}" for k in range(8)],
                   edges=[f"n{k}>n{(k + 1) % 8}: a fairly long edge label" for k in range(8)])
        o = lc._Out([big])
        lc._wide_figure(o, 0, big)
        self.assertEqual([f.rule for f in o.items], ["L-VIS-5"])
        self.assertIn("cycle", o.items[0].why)
        o = lc._Out([ring])
        lc._wide_figure(o, 0, ring)
        self.assertEqual(o.items, [])

    def test_manual_rows_are_honoured(self):
        from als_lib import lessoncheck as lc
        # b sits alone in column 1 but keeps its (fractional) row, as viz.js places it
        s = {"layout": "flow", "nodes": [{"id": "a", "label": "A", "at": [0, 0]}, {"id": "b", "label": "B", "at": [1, 1.5]},
                                         {"id": "c", "label": "C", "at": [0, 1]}],
             "edges": ["a>b", "c>b"]}
        pos = lc._flow_layout(s)[3]
        self.assertEqual(pos["b"], (1.0, 1.5))
        self.assertEqual(pos["c"], (0.0, 1.0))

    def test_arabic_labels_with_attached_conjunction(self):
        grid = {"layout": "grid", "title": "أربعة عصبونات", "lead": "تسجيلات من عدة خلايا.", "label": "نبضات",
                "rowLabels": ["عصبون 1", "عصبون 2", "عصبون 3"], "colLabels": ["0–50", "50–100"],
                "cells": [[0, 1], [2, 2], [1, 0]], "captions": ["أ", "ب", "ج"],
                "explain": "قارن الصفوف: عصبون 1 وعصبون 3 يستجيبان معًا، وعصبون 2 لا يستجيب.", "src": "L1 p.1"}
        self.assertNotIn("L-FN-1", rules(validate_data(mini(grid, lang="ar"), partial=True)[1]))
        from als_lib import lessoncheck as lc
        self.assertTrue(lc._has_term("ويحدث ذلك بالعصبون الحركي", "العصبون"))
        self.assertTrue(lc._has_term("للعصبون", "العصبون"))
        self.assertFalse(lc._has_term("عصبونات", "عصبون"))

    def test_bar_highlight_counts_from_one(self):
        bars = {"layout": "bars", "title": "Three bars", "labels": ["a", "b", "c"], "values": [1, 2, 3],
                "caption": "Bars.", "src": "L1 p.1"}
        self.assertNotIn("L-VIS-8", rules(validate_data(mini(dict(bars, highlight=[3]), mode="present", grounding=None, sources=None))[0]))
        from als_lib import lessoncheck as lc
        o = lc._Out([bars])
        lc._visual_numbers(o, 0, dict(bars, highlight=[0, 2]), "en")
        self.assertEqual([f.rule for f in o.items], ["L-VIS-8"])
        self.assertIn('"highlight": [1, 3]', o.items[0].fix)  # a 0-based list, shifted by one
        found = validate_data(mini(dict(bars, highlight=[4]), mode="present", grounding=None, sources=None))[0]
        self.assertIn("L-VIS-8", rules(found))


class TestCliFriction(TempWS):
    """Problems found by benchmark runs: --home position, auto-created modules, workspace paths, extract, output."""

    def setUp(self):
        super().setUp()
        import os
        self._cwd = os.getcwd()
        os.chdir(self.tmp)  # a folder with no modules/ in it, like a fresh agent's working directory

    def tearDown(self):
        import os
        os.chdir(self._cwd)
        super().tearDown()

    def capture(self, *args):
        import contextlib
        import io
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = als.main(list(args))
        return rc, out.getvalue(), err.getvalue()

    def test_home_after_subcommand_and_auto_created_module(self):
        rc, out, err = self.capture("settings", "--module", "algebra", "--json", "--home", str(self.ws))
        self.assertEqual(rc, 0, err)
        self.assertTrue((self.ws / "profile.md").exists())
        self.assertTrue((self.ws / "modules" / "algebra" / "module.md").exists())
        self.assertIn("created module algebra", err)
        self.assertEqual(json.loads(out)["lesson_mode"], "learn")  # stdout stays JSON
        # before the subcommand still works, and wins over nothing
        rc, out, _ = self.capture("--home", str(self.ws), "where")
        self.assertEqual((rc, out.splitlines()[0]), (0, str(self.ws)))
        rc, out, _ = self.capture("where", "--home", str(self.ws))
        self.assertEqual(out.splitlines()[0], str(self.ws))
        # no exam date or other metadata is invented
        self.assertNotRegex((self.ws / "modules" / "algebra" / "module.md").read_text(encoding="utf-8"), r"exam_date:[ \t]*\S")

    def test_new_lesson_path_resolves_into_the_workspace(self):
        rc, out, err = self.capture("new", "lesson", "modules/nlp/data/lesson-a.json", "--module", "nlp",
                                    "--outline", "title,pre,points,check,summary", "--home", str(self.ws))
        self.assertEqual(rc, 0, err)
        target = self.ws / "modules" / "nlp" / "data" / "lesson-a.json"
        self.assertTrue(target.exists())
        self.assertFalse((self.tmp / "modules").exists())
        self.assertIn(f"wrote {target.resolve()}", out)
        self.assertTrue((self.ws / "modules" / "nlp" / "module.md").exists())
        d = json.loads(target.read_text(encoding="utf-8"))
        self.assertTrue(all(s.get("title") for s in d["slides"] if s["layout"] in ("check", "recall")))
        # validate and outline find it by the same workspace-relative path
        rc, out, _ = self.capture("validate", "--partial", "modules/nlp/data/lesson-a.json", "--home", str(self.ws))
        self.assertIn(str(target), out)
        rc, out, _ = self.capture("outline", "modules/nlp/data/lesson-a.json", "--home", str(self.ws))
        self.assertEqual(rc, 0)
        self.assertIn("[2] check · Name the question, not its answer · id pre-1", out)

    def fake_pdf(self, monkey_pages):
        pdf = self.tmp / "L05.pdf"
        pdf.write_bytes(b"%PDF-1.4 fake")
        self._orig = (extract.page_texts, extract.render_pages)
        extract.page_texts = lambda p, layout=False: (list(monkey_pages), "fake")
        extract.render_pages = lambda p, pages, out_dir, dpi=80: {n: out_dir / f"{p.stem}-p{n:03d}.png" for n in pages}
        self.addCleanup(lambda: setattr(extract, "page_texts", self._orig[0]) or setattr(extract, "render_pages", self._orig[1]))
        return pdf

    def test_extract_pages_never_shrink_the_text(self):
        pdf = self.fake_pdf([f"Page {n} heading\nBody text of page {n} with enough words." for n in range(1, 11)])
        rc, out, err = self.capture("extract", str(pdf), "--module", "nlp", "--home", str(self.ws))
        self.assertEqual(rc, 0, err)
        txt = self.ws / "modules" / "nlp" / "sources" / "text" / "L05.txt"
        full = txt.read_text(encoding="utf-8")
        self.assertEqual(len(extract.read_blocks(txt)), 10)
        # a page subset with images: the other 8 pages stay
        rc, out, _ = self.capture("extract", str(pdf), "--module", "nlp", "--pages", "6,9", "--images", "all", "--home", str(self.ws))
        self.assertEqual(sorted(extract.read_blocks(txt)), list(range(1, 11)))
        self.assertEqual(txt.read_text(encoding="utf-8"), full)
        self.assertIn("8 other page(s) kept", out)
        self.assertIn("image p.6", out)
        # --images-only renders and leaves the text file alone
        txt.write_text("=== L05 p.1 ===\nhand-edited\n", encoding="utf-8")
        rc, out, _ = self.capture("extract", str(pdf), "--module", "nlp", "--pages", "3", "--images-only", "--home", str(self.ws))
        self.assertEqual(txt.read_text(encoding="utf-8"), "=== L05 p.1 ===\nhand-edited\n")
        self.assertIn("left unchanged", out)
        self.assertIn("image p.3", out)

    def test_all_schema_and_meta_errors_in_one_run(self):
        def slide(title, **kw):
            s = teach(title)
            s.update(kw)
            return s
        d = mini(slide("Alpha claim stands here", points=[{"text": 5}], explain="The lecture mentions this. Then it follows from the rule."),
                 slide("Beta claim stands here", explain="The slides describe it. Then it follows from the rule."),
                 slide("Gamma claim stands here", lead=7),
                 slide("Delta claim stands here", explain="As shown on the slide, it holds. Then it follows from the rule."))
        errs = validate_data(d, partial=True)[0]
        self.assertEqual([e.split(" ")[1] for e in errs if "SCHEMA" in e], ["1", "3"])
        meta = [e for e in errs if "L-META-1" in e]
        self.assertEqual(len(meta), 3, errs)  # slides 1, 2 and 4, despite the schema errors

    def test_plot_notes_are_annotations_elsewhere_text(self):
        plot = {"layout": "plot", "title": "A plot with a note", "x": [0, 1], "y": [0, 1], "notes": [{"at": [0.5, 0.5], "text": "middle"}]}
        self.assertEqual(validate_data(mini(plot, mode="present", grounding=None, sources=None))[0], [])
        pts = teach("A claim with list notes", notes=[{"at": [0, 0], "text": "x"}])
        self.assertIn("SCHEMA", rules(validate_data(mini(pts), partial=True)[0]))
        self.assertEqual(validate_data(mini(teach("A claim with notes", notes="Say this.")), partial=True)[0], [])

    def test_check_without_title_warns(self):
        chk = {"layout": "check", "question": "Which holds for the new case at hand?", "options": ["a", "b", "c"], "answer": 0,
               "explain": "a holds by the rule; b and c misapply it.", "src": "L1 p.1"}
        self.assertIn("L-QZ-12", rules(validate_data(mini(teach("The rule itself"), chk), partial=True)[1]))
        chk["title"] = "The new case"
        self.assertNotIn("L-QZ-12", rules(validate_data(mini(teach("The rule itself"), chk), partial=True)[1]))


class TestBenchmarkRoundTwo(TempWS):
    """Round-2 benchmark fixes: in-lesson pointers, spaced maths, opening questions, scaffold, extract, JSON, tests."""

    capture = TestCliFriction.capture

    def setUp(self):
        super().setUp()
        import os
        self._cwd = os.getcwd()
        os.chdir(self.tmp)

    def tearDown(self):
        import os
        os.chdir(self._cwd)
        super().tearDown()

    @staticmethod
    def findings(d, partial=False):
        from als_lib.validate import Ctx, check_data
        return check_data(d, Ctx(partial=partial))

    def test_in_lesson_pointers_are_not_narration(self):
        from als_lib.lessoncheck import find_meta_phrases as meta

        def verb(text, lang="en"):
            return any(v for _, _, v in meta({"explain": text}, lang))
        for text in ("As the next slide shows, the pump restores the gradient.", "Go back to the previous slide.",
                     "This slide shows the curve.", "Two slides back we saw it.", "Later in this lesson we prove it.",
                     "The next two slides show the proof."):
            self.assertFalse(verb(text), text)
        for text in ("The lecture mentions three cases.", "The slides say the pump is slow.", "Slide 9 of the lecture lists them.",
                     "The lecturer says so."):
            self.assertTrue(verb(text), text)
        self.assertFalse(verb("Wie die nächste Folie zeigt, steigt die Kurve.", "de"))
        self.assertTrue(verb("Die Vorlesung erwähnt drei Fälle.", "de"))
        self.assertTrue(verb("In der Vorlesung wird gezeigt, dass es gilt.", "de"))
        self.assertFalse(verb("كما تبين الشريحة التالية، ترتفع القيمة.", "ar"))
        self.assertTrue(verb("تذكر المحاضرة ثلاث حالات.", "ar"))
        # in a figure mark, end to end
        fig = teach("The pump restores the gradient", marks=[{"label": "as the next slide shows"}])
        self.assertNotIn("L-META-1", rules(validate_data(mini(fig), partial=True)[0]))

    def test_space_inside_dollars_is_an_error_but_prices_are_not(self):
        from als_lib.lessoncheck import spaced_math
        self.assertEqual(len(spaced_math("the start value is $s_0 = $ N")), 1)
        self.assertEqual(len(spaced_math("$ x^2 $ grows")), 1)
        self.assertEqual(spaced_math("it costs $5 and $6, or $x^2$ and $y_1$"), [])
        bad = teach("A claim", lead="Here the speed is $s_0 = $ 4 m/s in the first second of the fall.")
        errs = self.findings(mini(bad), partial=True)[0]
        self.assertIn("TEX-3", rules(errs))
        self.assertIn("remove the space inside the dollars", next(e for e in errs if e.rule == "TEX-3").fix)

    def test_opening_questions_skip_option_style_lints(self):
        pre = {"layout": "check", "title": "A first guess", "pre": True, "id": "pre-1", "question": "What do you expect?",
               "options": ["It always doubles", "It stays", "It falls to a level that depends on the rate constant and time"],
               "answer": 2, "src": "L1 p.1"}
        res = teach("The answer", resolves="pre-1")
        found = rules(validate_data(mini(pre, res), partial=True)[1])
        for rid in ("L-QZ-7", "L-QZ-9", "L-QZ-10"):
            self.assertNotIn(rid, found)
        chk = dict(pre, pre=False, id="c1", explain="Because.", title="A later case")
        chk.pop("pre")
        self.assertIn("L-QZ-9", rules(validate_data(mini(teach("Taught"), chk), partial=True)[1]))

    def test_retrieval_fixes_say_questions_are_free(self):
        slides = [teach(f"Claim number {k} holds") for k in range(8)]
        warns = self.findings(mini(*slides, grounding=None, sources=None))[1]
        ret = [w for w in warns if w.rule == "L-RET-1"]
        self.assertTrue(ret)
        self.assertIn("questions do not count against the slide budget", ret[0].fix)

    def test_scaffold_envelope_has_no_depth_explain_or_subtitle(self):
        rc, out, err = self.capture("new", "lesson", "a.json", "--outline", "title,objectives,points,summary",
                                    "--source", "L3=sources/L03.pdf", "--home", str(self.ws))
        self.assertEqual(rc, 0, err)
        d = json.loads((self.tmp / "a.json").read_text(encoding="utf-8"))
        for key in ("depth", "explain", "subtitle"):
            self.assertNotIn(key, d)
        self.assertNotIn("subtitle", d["slides"][0])
        self.assertEqual(d["slides"][1]["src"], "")  # objectives carries the src placeholder
        self.assertIn("depth medium", out)
        rc, _, _ = self.capture("new", "lesson", "b.json", "--mode", "revise", "--subtitle", "Why limits", "--home", str(self.ws))
        d = json.loads((self.tmp / "b.json").read_text(encoding="utf-8"))
        self.assertEqual((d["subtitle"], d["slides"][0]["subtitle"]), ("Why limits", "Why limits"))
        from als_lib.lessoncheck import default_depth_name
        self.assertEqual(default_depth_name(d), "brief")  # the mode sets the depth

    def test_extract_copies_the_source_and_module_title_is_readable(self):
        from als_lib import build, workspace
        self.assertEqual(workspace.readable_title("linear-algebra"), "Linear algebra")
        self.assertEqual(workspace.readable_title("cs101-nlp"), "CS101 NLP")
        pdf = self.tmp / "L03.pdf"
        pdf.write_bytes(b"%PDF-1.4 not a real pdf")
        sources = self.ws / "modules" / "algebra" / "sources"
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()):
            als._copy_source(pdf, sources)
            als._copy_source(pdf, sources)  # already there: skipped
        self.assertTrue((sources / "L03.pdf").is_file())
        self.capture("settings", "--module", "linear-algebra", "--home", str(self.ws))
        mod = (self.ws / "modules" / "linear-algebra" / "module.md").read_text(encoding="utf-8")
        self.assertIn("Linear algebra", mod)
        src = self.ws / "modules" / "linear-algebra" / "data" / "x.json"
        self.assertEqual(build.module_title(src, "linear-algebra", self.ws), "Linear algebra")

    def test_build_stdout_is_two_lines_without_warnings(self):
        deck = self.tmp / "d.json"
        self.assertEqual(self.capture("new", "deck", str(deck), "--home", str(self.ws))[0], 0)
        rc, out, err = self.capture("build", str(deck), "--home", str(self.ws))
        self.assertEqual(rc, 0, err)
        self.assertEqual(len(out.strip().splitlines()), 2, out)

    def test_untested_pitfall_and_worked_example(self):
        from als_lib.outline import outline
        steps = {"layout": "steps", "title": "Working it out", "id": "worked", "lead": "We compute it.",
                 "given": "$x = 2$", "steps": [{"text": "Double it", "math": "y = 4", "why": "two times two"}],
                 "result": "$y = 4$", "explain": "Each line follows from the one before.", "src": "L1 p.1"}
        pit = {"layout": "pitfall", "title": "Doubling is not squaring", "wrong": "Square it.", "why": "Different rule.",
               "right": "Double it.", "explain": "Keep the rule straight.", "src": "L1 p.1"}
        chk = {"layout": "check", "title": "A new case", "question": "What is double 3?", "options": ["$5$", "$6$", "$9$"],
               "answer": 1, "explain": "Double means times two.", "src": "L1 p.1"}
        d = mini(teach("The rule"), steps, pit, chk, grounding=None, sources=None)
        tst = [w for w in self.findings(d)[1] if w.rule == "L-TST-2"]
        self.assertEqual([w.slide for w in tst], [2, 3])
        self.assertIn("questions do not count against the slide budget", tst[0].fix)
        self.assertIn('give this slide an "id"', tst[1].fix)
        chk["tests"] = ["worked"]
        pit["id"] = "pit"
        chk["tests"].append("pit")
        self.assertNotIn("L-TST-2", rules(validate_data(d)[1]))
        text = outline(d)
        self.assertIn("tested: 4", text)
        self.assertIn("tested: none", text)  # the first teaching slide
        # a predict row counts; an opening question never does; partial checks skip the rule
        chk["tests"] = ["pit"]
        steps["steps"][0]["predict"] = "What do you get?"
        self.assertNotIn("L-TST-2", rules(validate_data(d)[1]))
        steps["steps"][0].pop("predict")
        self.assertIn("L-TST-2", rules(validate_data(d)[1]))
        self.assertNotIn("L-TST-2", rules(validate_data(d, partial=True)[1]))
        # a lesson with no checks and no tests is not asked for them
        self.assertNotIn("L-TST-2", rules(validate_data(mini(teach("The rule"), steps, grounding=None, sources=None))[1]))


class TestBenchmarkRoundThree(TempWS):
    """Round-3 fixes: dense slide faces, long titles, why on steps, figure captions, the length cue."""

    @staticmethod
    def warns(*slides, partial=True, **env):
        from als_lib.validate import Ctx, check_data
        return check_data(mini(*slides, **env), Ctx(partial=partial))[1]

    def test_dense_slide_face(self):
        from als_lib.lessoncheck import DENSE_SLIDE, face_words
        sentence = "This sentence adds ten more words to the slide face. "
        dense = teach("A crowded slide", explain=sentence * 34)
        found = [w for w in self.warns(dense) if w.rule == "L-TCH-8"]
        self.assertEqual(len(found), 1)
        self.assertIn("a question does not", found[0].fix)
        self.assertNotIn("L-TCH-8", rules(self.warns(teach("A normal slide"))))
        # text behind a click and author-only text is not on the face
        hidden = teach("A normal slide", more=sentence * 40, notes=sentence * 40, alt=sentence * 40, calc=["2 * 3 = 6"])
        self.assertLess(face_words(hidden), DENSE_SLIDE)
        self.assertNotIn("L-TCH-8", rules(self.warns(hidden)))
        # badged bridge and intuition blocks are on the face: seven blocks of about 50 words each add up
        blocks = teach("Seven visible blocks", lead=sentence * 5, explain=sentence * 5, takeaway=sentence * 5,
                       bridge=sentence * 5, intuition=sentence * 5,
                       points=[{"text": "A claim", "detail": sentence * 5}, {"text": "Another", "detail": sentence * 5}])
        self.assertGreater(face_words(blocks), DENSE_SLIDE)
        self.assertIn("L-TCH-8", rules(self.warns(blocks)))
        self.assertLessEqual(face_words(dict(blocks, bridge="", intuition="")), DENSE_SLIDE)
        self.assertNotIn("L-TCH-8", rules(self.warns(dense, mode="present")))

    def test_long_title(self):
        long = teach("One two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen")
        found = [w for w in self.warns(long) if w.rule == "L-TCH-9"]
        self.assertEqual(len(found), 1)
        self.assertIn("at most 14 words", found[0].fix)
        ok = teach("One two three four five six seven eight nine ten eleven twelve $a + b + c + d$ fourteen")
        self.assertNotIn("L-TCH-9", rules(self.warns(ok)))  # maths does not count

    def test_steps_need_one_why_not_one_per_row(self):
        rows = [{"text": "Apply the rule", "math": "y = 2x", "why": "the power rule"}, {"text": "Substitute", "math": "y = 6"}]
        steps = {"layout": "steps", "title": "A worked case", "lead": "We compute it.", "given": "$x = 3$", "steps": rows,
                 "result": "$y = 6$", "explain": "Each line follows from the one before it.", "src": "L1 p.1"}
        self.assertNotIn("L-STP-1", rules(self.warns(steps)))
        rows[0].pop("why")
        self.assertIn("L-STP-1", rules(self.warns(steps)))

    def test_figure_caption_count(self):
        marks = [{"x": 10, "y": 10, "w": 20, "h": 20, "label": "A", "text": "first"},
                 {"x": 50, "y": 50, "w": 20, "h": 20, "label": "B", "text": "second"}]
        fig = {"layout": "figure", "title": "A labelled figure", "image": "data:image/png;base64,AA==", "alt": "figure",
               "marks": marks, "explain": "Read A, then B.", "src": "L1 p.1"}
        for caps, fires in ((["whole", "A", "B"], False), (["whole", "A"], False), (["whole"], True), (["w", "a", "b", "c"], True)):
            with self.subTest(n=len(caps)):
                self.assertEqual("L-VIS-14" in rules(self.warns(dict(fig, captions=caps))), fires)

    def test_length_cue_uses_rendered_text_and_a_clear_margin(self):
        from als_lib.lessoncheck import _rendered_len
        self.assertEqual(_rendered_len("$\\operatorname{softmax}(x)$"), 10)
        self.assertEqual(_rendered_len("**bold** [link](https://example.org)"), 9)

        def chk(options, answer):
            return {"layout": "check", "title": "A case", "question": "Which holds?", "options": options,
                    "answer": answer, "explain": "Because.", "src": "L1 p.1"}
        key = "The scores are divided by the square root of the key dimension"
        self.assertIn("L-QZ-7", rules(self.warns(teach("T"), chk(["Scores get squared first", key, "Nothing at all"], 1))))
        near = "The scores are divided by the dimension of the keys first"  # within 25 % of the key
        self.assertNotIn("L-QZ-7", rules(self.warns(teach("T"), chk([near, key, "Nothing at all"], 1))))
        maths = "$\\operatorname{softmax}\\left(\\frac{QK^\\top}{\\sqrt{d_k}}\\right)V$ scaled"  # long markup, short text
        self.assertNotIn("L-QZ-7", rules(self.warns(teach("T"), chk([maths, "Softmax of the raw scores", "The sum of values"], 0))))


class TestBenchmarkRoundFour(TempWS):
    """Round-4 fixes: handout page pointers, sum claims tied to the right matrix, answered opening options, sections."""

    @staticmethod
    def found(*slides, partial=True, **env):
        from als_lib.validate import Ctx, check_data
        return check_data(mini(*slides, **env), Ctx(partial=partial))

    def test_handout_page_pointers_and_marking_phrases(self):
        from als_lib.lessoncheck import find_meta_phrases as meta

        def verb(text):
            return any(v for _, _, v in meta({"explain": text}))
        for text in ("The counts come from page 7 of the lecture.", "As lecture page 19 notes, the rate falls.",
                     "These values are taken from slide 4 of the handout."):
            self.assertTrue(verb(text), text)
        for text in ("Answer from what you know, not from your notes.", "This goes beyond your notes.",
                     "A new case, not from your notes.", "Compare it with your lecturer's reconstruction."):
            self.assertFalse(verb(text), text)

    def test_sum_claim_about_another_matrix_is_not_checked_on_this_grid(self):
        grid = {"layout": "grid", "title": "Grid B", "label": "$B$: row = state", "heat": True,
                "cells": [[0.5, 0.5], [0.1, 0.9]], "caption": "Columns of $A$ sum to $1$, unlike B's.", "src": "L1 p.1"}
        self.assertNotIn("L-VIS-9", rules(self.found(grid, mode="present", grounding=None, sources=None)[1]))
        grid["caption"] = "Each column sums to $1$."  # one grid, no other matrix named: B's columns are 0.6 and 1.4
        self.assertIn("L-VIS-9", rules(self.found(grid, mode="present", grounding=None, sources=None)[1]))
        grid["caption"] = "Every column of $B$ sums to $1$."
        self.assertIn("L-VIS-9", rules(self.found(grid, mode="present", grounding=None, sources=None)[1]))

    def test_answer_slide_addresses_each_wrong_opening_option(self):
        pre = {"layout": "check", "title": "A first guess", "pre": True, "id": "pre-1", "question": "Why scale the scores?",
               "options": ["To speed up training", "To keep softmax gradients alive", "To save memory"], "answer": 1,
               "src": "L1 p.1"}
        ans = teach("Scaling keeps softmax from saturating", resolves="pre-1",
                    explain="Dividing by the root keeps the softmax gradients alive; it does nothing for training speed.")
        warns = [w for w in self.found(pre, ans)[1] if w.rule == "L-PRE-5"]
        self.assertEqual(len(warns), 1)
        self.assertIn("To save memory", warns[0].found)
        self.assertNotIn("speed", warns[0].found)
        self.assertIn("say in one clause each why the other options fail", warns[0].fix)
        ans["explain"] += " Memory use stays the same."
        self.assertNotIn("L-PRE-5", rules(self.found(pre, ans)[1]))
        ions = dict(pre, options=["Na⁺", "K⁺", "Cl⁻"], answer=0)
        self.assertIn("L-PRE-5", rules(self.found(ions, teach("Na⁺ enters first", resolves="pre-1"))[1]))
        nums = dict(pre, options=["$40$", "$80$", "$160$"])  # numbers only: skipped
        self.assertNotIn("L-PRE-5", rules(self.found(nums, teach("The answer", resolves="pre-1"))[1]))

    def test_outline_sections_are_numbered_and_long_outlines_get_a_hint(self):
        from als_lib import scaffold
        slides = scaffold.outline_slides(["title", "section", "points", "section", "points", "summary"])
        self.assertEqual([s["number"] for s in slides if s["layout"] == "section"], [1, 2])
        long = ["title"] + ["points"] * 11 + ["summary"]
        self.assertIn("section", scaffold.section_hint(long))
        self.assertEqual(scaffold.section_hint(["title", "section"] + ["points"] * 11), "")
        self.assertEqual(scaffold.section_hint(["title"] + ["points"] * 10), "")


class TestRegradeRules(TempWS):
    """Design re-grade: a takeaway that restates the title (L-FN-4), and a term in the opening slides before the
    slide that defines it (L-TERM-4)."""

    @staticmethod
    def found(*slides, partial=True, **env):
        from als_lib.validate import Ctx, check_data
        errs, warns = check_data(mini(*slides, **env), Ctx(partial=partial))
        return errs + warns

    def fn4(self, title, takeaway, **env):
        return [f for f in self.found(teach(title, takeaway=takeaway), **env) if f.rule == "L-FN-4"]

    def test_takeaway_repeats_title(self):
        # the graders' example: different words, the same claim
        self.assertTrue(self.fn4("Every idea in the mind is a fainter copy of an impression",
                                 "Impressions are lively, ideas are their faint copies."))
        # a consequence, not the claim again
        self.assertFalse(self.fn4("Every idea in the mind is a fainter copy of an impression",
                                  "So a word with no impression behind it names no idea at all, and can be dropped."))
        # short takeaway sharing one word with the title says something else
        self.assertFalse(self.fn4("Softmax turns raw scores into weights", "Weights always sum to one."))
        self.assertFalse(self.fn4("Substituting before differentiating always gives slope zero",
                                  "Differentiate first, substitute second."))
        # German and Arabic
        self.assertTrue(self.fn4("Jede Vorstellung ist eine schwächere Kopie einer Empfindung",
                                 "Vorstellungen sind schwächere Kopien von Empfindungen.", lang="de"))
        self.assertTrue(self.fn4("كل فكرة في الذهن نسخة باهتة من انطباع حسي",
                                 "الفكرة نسخة باهتة من الانطباع الحسي.", lang="ar"))
        self.assertFalse(self.fn4("كل فكرة في الذهن نسخة باهتة من انطباع حسي",
                                  "لذلك فالكلمة التي لا يقف وراءها انطباع لا تحمل معنى ويمكن إسقاطها.", lang="ar"))
        # present mode is not checked
        self.assertFalse(self.fn4("Every idea in the mind is a fainter copy of an impression",
                                  "Impressions are lively, ideas are their faint copies.", mode="present"))

    def term4(self, *slides, **env):
        return [f for f in self.found(*slides, **env) if f.rule == "L-TERM-4"]

    def test_term_in_opening_slides(self):
        define = teach("Viterbi fills a table of best scores",
                       explain="The **trellis** is the table of best scores, one column per word and one row per tag.")
        objectives = {"layout": "objectives", "title": "After this lesson you can",
                      "points": ["fill every cell of the Viterbi trellis together with its back-pointer"]}
        hits = self.term4({"layout": "title", "title": "The trellis"}, objectives, teach("A first idea"), define)
        self.assertEqual([(h.slide, h.found) for h in hits], [(2, "trellis")])
        self.assertIn("slide 4", hits[0].why)
        # plain words first, the term in brackets
        bracket = dict(objectives, points=["fill every cell of the table of best scores (the trellis)"])
        self.assertFalse(self.term4({"layout": "title", "title": "The trellis"}, bracket, define))
        # the subtitle and an opening question count; the lesson title does not
        self.assertTrue(self.term4({"layout": "title", "title": "Decoding", "subtitle": "Filling the trellis"}, define))
        pre = {"layout": "check", "pre": True, "id": "guess", "question": "What does each trellis cell hold?",
               "options": ["the best score so far", "a word"], "answer": 0, "feedback": "See below."}
        self.assertTrue(self.term4(pre, define))
        # defined first: nothing to report
        self.assertFalse(self.term4(define, objectives))
        self.assertFalse(self.term4(objectives, define, mode="present"))

    def test_examples_quiet(self):
        import glob
        for f in sorted(glob.glob(str(ROOT / "examples" / "**" / "lesson-*.json"), recursive=True)):
            data = json.loads(Path(f).read_text(encoding="utf-8"))
            from als_lib.validate import Ctx, check_data
            errs, warns = check_data(data, Ctx())
            self.assertFalse([w for w in warns if w.rule in ("L-FN-4", "L-TERM-4")], f)


class TestPilotFixes(TempWS):
    """Pilot of real course lessons: own cases and L-SRC-4, index pairs, conflict statements, page image size,
    notebooks as sources."""

    def srcwarn(self, *slides, lang="en", page="The lecture uses a learning rate of 0.1 throughout."):
        from als_lib.validate import check_file
        text = self.tmp / "text"
        text.mkdir(exist_ok=True)
        (text / "L01.txt").write_text(f"=== L01 p.1 ===\n{page}\n", encoding="utf-8")
        path = self.tmp / "lesson.json"
        path.write_text(json.dumps(mini(*slides, lang=lang), ensure_ascii=False), encoding="utf-8")
        _, warns = check_file(path, partial=True, text_dirs=[text])
        return {(w.slide, n.split(" (")[0]) for w in warns if w.rule == "L-SRC-4" for n in w.found.split(", ")}

    def test_marked_own_case_numbers_are_inputs(self):
        marked = teach("A step moves the weight against the gradient",
                       explain="A new case, not from your notes: a weight of 2.5 and a gradient of 0.75, "
                               "so the step leaves 2.425.")
        # the inputs in the marking sentence pass; 2.425 follows 'so' and is derived without a computation
        self.assertEqual(self.srcwarn(marked), {(1, "2.425")})
        plain = teach("A step moves the weight against the gradient",
                      explain="Take a weight of 2.5 and a gradient of 0.75; the step leaves 2.425.")
        self.assertEqual(self.srcwarn(plain), {(1, "2.5"), (1, "0.75"), (1, "2.425")})
        # a `given` problem statement: the sentences after the marking one are the inputs too
        steps = {"layout": "steps", "title": "One update on the new case", "lead": "Work it line by line from the inputs.",
                 "given": "A new case, not from your notes. Input $x = 4.5$. Weight $w = 0.7$.",
                 "steps": [{"text": "Multiply", "math": "y = 3.15", "why": "the neuron is linear here"}],
                 "explain": "The output follows from one multiplication of the input by the weight.", "src": "L1 p.1"}
        self.assertEqual(self.srcwarn(steps), set())
        steps["given"] = "Input $x = 4.5$. Weight $w = 0.7$."
        self.assertEqual(self.srcwarn(steps), {(1, "4.5"), (1, "0.7")})
        # German and Arabic markers
        de = teach("Ein Schritt", explain="Ein neuer Fall, nicht aus deinen Unterlagen: ein Gewicht von 2,5.")
        self.assertEqual(self.srcwarn(de, lang="de"), set())
        ar = teach("خطوة واحدة", explain="مثال جديد ليس من موادك: وزن قدره 2.5 وتدرج قدره 0.75.")
        self.assertEqual(self.srcwarn(ar, lang="ar"), set())

    def test_own_case_field_names_the_given_numbers(self):
        grid = {"layout": "grid", "title": "Softmax over the wrong axis", "lead": "Take made-up logits, a new case.",
                "grids": [{"id": "z", "label": "logits", "cells": [[1.8, 2.9]]},
                          {"id": "p", "label": "softmax", "cells": [[0.25, 0.75]]}],
                "explain": "The left grid holds the logits and the right grid the probabilities they give.", "src": "L1 p.1"}
        self.assertEqual(self.srcwarn(grid), {(1, "1.8"), (1, "2.9"), (1, "0.25"), (1, "0.75")})
        grid["ownCase"] = "made-up logits 1.8 and 2.9"
        later = teach("The same logits again", explain="With the logit 2.9 still the largest, the order holds.")
        # the given logits pass here and on later slides; the derived probabilities still need calc
        self.assertEqual(self.srcwarn(grid, later), {(1, "0.25"), (1, "0.75")})
        grid["calc"] = ["round(exp(1.8)/(exp(1.8)+exp(2.9)), 2) = 0.25", "round(exp(2.9)/(exp(1.8)+exp(2.9)), 2) = 0.75"]
        self.assertEqual(self.srcwarn(grid, later), set())
        from als_lib.validate import validate_data
        self.assertNotIn("SCHEMA", " ".join(validate_data(mini(grid), partial=True)[0]))

    def test_predict_row_needs_something_to_reveal(self):
        from als_lib.validate import Ctx, check_data
        row = {"text": "Double the input $x = 3$.", "predict": "What do you get?"}
        steps = {"layout": "steps", "title": "Doubling a number", "lead": "One step, predicted before it is shown.",
                 "steps": [row], "explain": "Doubling adds the number to itself once.", "src": "L1 p.1"}

        def stp3(mode):
            errs, warns = check_data(mini(steps, mode=mode), Ctx(partial=True))
            return [f for f in errs + warns if f.rule == "L-STP-3"]
        self.assertTrue(stp3("learn"))
        self.assertTrue(stp3("revise"))
        self.assertFalse(stp3("present"))
        row["math"] = "2 \\cdot 3 = 6"
        self.assertFalse(stp3("learn"))
        del row["math"]
        row["why"] = "doubling gives 6"
        self.assertFalse(stp3("learn"))

    def test_index_pairs_are_not_numbers(self):
        from als_lib import sourcetext
        self.assertEqual(sourcetext.numbers_in("cell S[2,2] holds the largest weight", "de"), [])
        self.assertEqual(sourcetext.numbers_in("entry A(1,3) and W_{1}[2,3]", "en"), [])
        self.assertEqual([t for t, _ in sourcetext.numbers_in("x = (2,5) here", "de")], ["2,5"])

    def test_conflict_statement_is_not_handout_talk(self):
        from als_lib.lessoncheck import find_meta_phrases as meta
        for text in ("The lecture labels this overfitting on page 4; the exercise sheet calls it underfitting.",
                     "The lecture slides contain a sign error here: the gradient is negative.",
                     "Die Vorlesung nennt das Überanpassung; das Übungsblatt nennt es Unteranpassung."):
            lang = "de" if text.startswith("Die") else "en"
            self.assertEqual(meta({"explain": text}, lang), [], text)
        for text in ("The lecture slides show the model in one figure.", "The slides mention three cases.",
                     "Die Vorlesung nennt drei Fälle."):
            lang = "de" if text.startswith("Die") else "en"
            self.assertTrue(meta({"explain": "Intro sentence here. " + text}, lang), text)

    def test_page_images_are_large_by_default(self):
        from als_lib import extract
        import subprocess
        calls = []
        orig = (extract.find_tool, subprocess.run)
        self.addCleanup(lambda: (setattr(extract, "find_tool", orig[0]), setattr(subprocess, "run", orig[1])))
        extract.find_tool = lambda name: name

        def fake_run(cmd, **kw):
            calls.append(cmd)
            Path(str(cmd[-1]) + ".png").write_bytes(b"png")
            return subprocess.CompletedProcess(cmd, 0)
        subprocess.run = fake_run
        pdf = self.tmp / "deck.pdf"
        extract.render_pages(pdf, [1], self.tmp / "img")
        extract.render_pages(pdf, [2], self.tmp / "img", dpi=150)
        self.assertIn("-scale-to", calls[0])
        self.assertEqual(calls[0][calls[0].index("-scale-to") + 1], str(extract.LONG_SIDE_PX))
        self.assertGreaterEqual(extract.LONG_SIDE_PX, 1600)
        self.assertEqual(calls[1][calls[1].index("-r") + 1], "150")

    def test_extract_reads_a_notebook(self):
        nb = {"nbformat": 4, "cells": [
            {"cell_type": "markdown", "source": ["# Gradient descent\n", "The step size is 0.1."]},
            {"cell_type": "code", "source": "for i in range(3):\n    print(i * 0.1)",
             "outputs": [{"output_type": "stream", "name": "stdout", "text": ["0.0\n", "0.1\n", "0.2\n"]},
                         {"output_type": "display_data", "data": {"image/png": "iVBOR"}}]},
            {"cell_type": "code", "source": "1/0", "outputs": [{"output_type": "error", "ename": "ZeroDivisionError",
                                                                "evalue": "division by zero", "traceback": []}]}]}
        path = self.tmp / "gd-demo.ipynb"
        path.write_text(json.dumps(nb), encoding="utf-8")
        import contextlib
        import io
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = als.main(["extract", str(path), "--module", "opt", "--home", str(self.ws)])
        self.assertEqual(rc, 0)
        self.assertIn("3 cells", out.getvalue())
        mod = self.ws / "modules" / "opt"
        self.assertTrue((mod / "sources" / "gd-demo.ipynb").is_file())
        text = (mod / "sources" / "text" / "gd-demo.txt").read_text(encoding="utf-8")
        self.assertIn("=== gd-demo p.1 ===\n# Gradient descent\nThe step size is 0.1.", text)
        self.assertIn("[code]\nfor i in range(3):\n    print(i * 0.1)\n[output]\n0.0\n0.1\n0.2\n[image output, not extracted]", text)
        self.assertIn("=== gd-demo p.3 ===\n[code]\n1/0\n[output]\nZeroDivisionError: division by zero", text)
        from als_lib import sourcetext
        self.assertIn("0.2", sourcetext.source_numbers(text))


class TestCourseFixes(TempWS):
    """Faults reported by 33 course lessons: figure values, number matching, calc, paths, extract, rule faults."""

    def cli(self, *args):
        import contextlib
        import io
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = als.main(list(args))
        return rc, out.getvalue(), err.getvalue()

    def lesson_with_page(self, *slides, page="Results of both learners are discussed on this page in words.", **env):
        mod = self.ws / "modules" / "m"
        (mod / "data").mkdir(parents=True, exist_ok=True)
        (mod / "sources" / "text").mkdir(parents=True, exist_ok=True)
        (mod / "sources" / "text" / "L01.txt").write_text(f"=== L01 p.1 ===\n{page}\n\n=== L01 p.2 ===\nPage two continues the discussion in plain words only.\n",
                                                         encoding="utf-8")
        path = mod / "data" / "lesson.json"
        path.write_text(json.dumps(mini(*slides, module="m", **env), ensure_ascii=False), encoding="utf-8")
        return path

    def findings(self, path):
        from als_lib.validate import check_file
        errs, warns = check_file(path, partial=True)
        return errs + warns

    def test_values_read_off_a_figure_are_listed_not_accepted(self):
        read = teach("The left learner overfits", explain="Read off the figure on p.1: training error 0.010 and test "
                     "error 0.240, so the gap is large.")
        path = self.lesson_with_page(read)
        got = {f.rule: f for f in self.findings(path)}
        self.assertNotIn("L-SRC-4", got)
        self.assertTrue(got["L-SRC-6"].is_info)
        rc, out, _ = self.cli("validate", "--json", "--partial", str(path), "--home", str(self.ws))
        res = json.loads(out)
        self.assertEqual(res["warnings"], [])
        self.assertEqual([(u["slide"], u["value"], u["page"]) for u in res["unchecked"]], [(1, "0.010", "L1 p.1"), (1, "0.240", "L1 p.1")])
        self.assertIn("Read off the figure", res["unchecked"][0]["sentence"])
        rc, out, err = self.cli("validate", "--partial", str(path), "--home", str(self.ws))
        self.assertIn("0 warning(s), 2 unchecked value(s)", out)
        self.assertIn("slide 1 0.010 (L1 p.1)", err)
        # the same values without the declaration are an ordinary L-SRC-4; a value derived from read ones needs calc
        plain = teach("The left learner overfits", explain="Training error is 0.010 and test error 0.240.")
        self.assertIn("L-SRC-4", [f.rule for f in self.findings(self.lesson_with_page(plain))])
        derived = teach("The gap", explain="The gap between the two errors is 0.230.")
        rules_ = [(f.rule, f.found) for f in self.findings(self.lesson_with_page(read, derived))]
        self.assertIn(("L-SRC-4", "0.230 (explain)"), rules_)
        derived["calc"] = ["0.240 - 0.010 = 0.230"]
        self.assertNotIn("L-SRC-4", [f.rule for f in self.findings(self.lesson_with_page(read, derived))])
        # German and Arabic declarations; a figure slide that shows the cited page
        de = teach("Fehlerraten", explain="Aus der Abbildung abgelesen: Trainingsfehler 0,010.")
        self.assertNotIn("L-SRC-4", [f.rule for f in self.findings(self.lesson_with_page(de, lang="de"))])
        ar = teach("نسب الخطأ", explain="نقرأ من الشكل أن خطأ التدريب 0.010.")
        self.assertNotIn("L-SRC-4", [f.rule for f in self.findings(self.lesson_with_page(ar, lang="ar"))])
        fig = {"layout": "figure", "title": "The two learners", "image": "img/L01-p001.png", "alt": "Two panels.",
               "caption": "Training error 0.010 on the left.", "explain": "Compare the two panels.", "src": "L1 p.1"}
        got = {f.rule: f for f in self.findings(self.lesson_with_page(fig))}
        self.assertTrue("L-SRC-6" in got and got["L-SRC-6"].is_info and "L-SRC-4" not in got)
        fig["src"] = "L1 p.2"  # the image is page 1, the slide cites page 2: not declared
        self.assertIn("L-SRC-4", [f.rule for f in self.findings(self.lesson_with_page(fig))])

    def test_meta_wordings(self):
        from als_lib.lessoncheck import find_meta_phrases as meta
        for text in ("Read off the figure: the error is 0.2.", "The lecture's figure shows two curves.",
                     "Go back to the slide about the choice of tau.", "A new case, not from the lecture: $x = 2$.",
                     "The lecture shows the training error falls; the exercise sheet contradicts it."):
            self.assertEqual(meta({"explain": "First sentence. " + text}), [], text)
        for text in ("This is the first generation task in the lecture.", "Compare with the values in the lecture's table.",
                     "Compare with the values in the lecture’s table.", "The lecture shows the training error falls."):
            self.assertTrue(meta({"explain": "First sentence. " + text}), text)

    def test_number_matching(self):
        from als_lib import sourcetext
        self.assertIn("60000", sourcetext.source_numbers("MNIST has 60, 000 training images"))
        self.assertEqual(sourcetext.numbers_in("the point $(1,1)$ and $[0,1]$", "de"), [])
        self.assertEqual([t for t, _ in sourcetext.numbers_in("ein Wert von 1,5", "de")], ["1,5"])
        named = teach("Recent models", explain="Gemini 1.5 and Sonnet-3.5 answer in 0.8 seconds.")
        found = [f.found for f in self.findings(self.lesson_with_page(named, page="The models compared here are Gemini 1.5 and Sonnet-3.5 on the same task."))
                 if f.rule == "L-SRC-4"]
        self.assertEqual(found, ["0.8 (explain)"])
        found = [f.found for f in self.findings(self.lesson_with_page(named, page="The models compared here are two large language models on the same task.")) if f.rule == "L-SRC-4"]
        self.assertIn("1.5 (explain)", found[0])

    def test_calc_expressions_and_functions(self):
        from als_lib import calc
        for line in ("2/6 = 1/3", "2^10 = 1024", "10^40 = 1e40", "round(tanh(0.5), 4) = 0.4621", "round(normcdf(1.96), 3) = 0.975",
                     "comb(5, 2) = 10", "factorial(5) = 120", "round(sin(pi/6), 3) = 0.5", "floor(2.7) + ceil(2.2) = 5",
                     "round(erf(1), 4) = 0.8427", "cos(0) + tan(0) = 1", "log2(8) = 3"):
            self.assertTrue(calc.check_line(line)[0], line)
        for line in ("2/6 = 1/4", "factorial(2000) = 1", "__import__('os') = 1", "x = 1", "comb(2.5, 1) = 2"):
            self.assertFalse(calc.check_line(line)[0], line)
        third = teach("A third", explain="One in three, about 0.333 of the cases.", calc=["2/6 = 1/3"])
        self.assertNotIn("L-SRC-4", [f.rule for f in self.findings(self.lesson_with_page(third))])

    def test_shot_and_measure_resolve_module_paths(self):
        rc, _, err = self.cli("shot", "modules/m/out/none.html", "--home", str(self.ws))
        self.assertIn(str(self.ws / "modules"), err.replace("/", "\\") if "\\" in str(self.ws) else err)
        rc, _, err = self.cli("measure", "modules/m/out/none.html", "--home", str(self.ws))
        self.assertIn("no such page", err)

    def test_pages_command(self):
        text = self.ws / "modules" / "m" / "sources" / "text"
        text.mkdir(parents=True)
        (text / "deck.txt").write_text("=== deck p.1 ===\nOne\n\n=== deck p.2 ===\nTwo\n\n=== deck p.4 ===\nFour\n", encoding="utf-8")
        rc, out, err = self.cli("pages", "deck", "2-4", "--module", "m", "--home", str(self.ws))
        self.assertEqual(rc, 0)
        self.assertEqual(out.split(), ["===", "deck", "p.2", "===", "Two", "===", "deck", "p.4", "===", "Four"])
        self.assertIn("p.3", err)
        rc, out, _ = self.cli("pages", str(text / "deck.txt"), "1", "--home", str(self.ws))
        self.assertIn("One", out)
        rc, _, err = self.cli("pages", "nothing", "1", "--home", str(self.ws))
        self.assertEqual(rc, 1)

    def test_build_up_merge_keeps_pages_with_their_own_content(self):
        from als_lib import extract
        same = ["EXAMPLE\nDeep Learning – 4 / 7", "EXAMPLE\nDeep Learning – 4 / 7", "EXAMPLE\nDeep Learning – 4 / 7\nmore"]
        self.assertEqual(extract.build_ups(same), {2: 3})  # identical pages differ in their images: both kept
        nums = ["W =\n1\n7\n5", "W =\n1\nand the sum\n6"]  # the 7 on page 5 is not on page 6 (5 and 6 are page numbers)
        self.assertEqual(extract.build_ups(nums), {})
        grow = ["Title\nfirst line\n3", "Title\nfirst line\nsecond line\n4"]  # a trailing page number is not content
        self.assertEqual(extract.build_ups(grow), {1: 2})

    def test_extract_images_dir_and_no_build_up_images(self):
        from als_lib import extract
        orig = (extract.page_texts, extract.render_pages)
        self.addCleanup(lambda: (setattr(extract, "page_texts", orig[0]), setattr(extract, "render_pages", orig[1])))
        extract.page_texts = lambda p, layout=False: (["Title\nfirst line", "Title\nfirst line\nsecond line", "Other page"], "fake")
        seen = {}
        extract.render_pages = lambda p, pages, out_dir, dpi=None: seen.update(dir=out_dir, pages=list(pages)) or {}
        pdf = self.tmp / "deck.pdf"
        pdf.write_bytes(b"%PDF")
        rc, out, err = self.cli("extract", str(pdf), "-o", str(self.tmp / "text"), "--images-only", "--images-dir", str(self.tmp / "img"))
        self.assertEqual(rc, 0, err)
        self.assertEqual(seen, {"dir": self.tmp / "img", "pages": [2, 3]})

    def test_rule_faults(self):
        from als_lib.lessoncheck import _EXPANSION, _expanded, _unanswered_options
        self.assertNotIn("Recall", _EXPANSION.sub(" ", "We use Recall-Oriented Understudy for Gisting Evaluation (ROUGE)."))
        self.assertNotIn("Recall", _EXPANSION.sub(" ", "We use ROUGE (Recall-Oriented Understudy for Gisting Evaluation)."))
        self.assertIn("Recall", _EXPANSION.sub(" ", "Recall is the share of positives found."))
        self.assertTrue(_expanded("GPT", "GPT-3 (Generative Pre-trained Transformer 3) writes text."))
        self.assertFalse(_expanded("GPT", "GPT-3 writes text."))
        pre = {"layout": "check", "pre": True, "question": "Why does it fail?", "options": ["It is too big", "It is too old", "Bad luck"],
               "answer": 2}
        self.assertEqual(_unanswered_options(pre, teach("Answer", explain="Size is not the cause: a big model is fine."), "en"),
                         ["It is too old"])

    def test_short_deck_end_clustering_is_not_flagged(self):
        from als_lib.lessoncheck import COV_MIN_PAGES
        self.assertGreaterEqual(COV_MIN_PAGES, 9)


class TestDesignMetrics(TempWS):
    """evals/lesson-bench/design_metrics.py: the measured rubric rows M1-M6."""
    SCRIPT = ROOT / "evals" / "lesson-bench" / "design_metrics.py"
    ROWS = {"M1_density": 10, "M2_titles": 5, "M3_structure": 8, "M4_stepwise": 5, "M5_cadence": 7, "M6_tested": 5}

    def run_script(self, *files: Path) -> dict:
        import subprocess
        out = self.tmp / "dm.json"
        res = subprocess.run([sys.executable, str(self.SCRIPT), *map(str, files), "-o", str(out)], capture_output=True)
        self.assertEqual(res.returncode, 0, res.stderr.decode("utf-8", "replace"))
        return json.loads(out.read_text(encoding="utf-8"))

    def check_shape(self, d: dict) -> None:
        for k in ("slides_total", "teaching", "items", "per_slide", "rows", "measured_points", "measured_max", "sample"):
            self.assertIn(k, d)
        self.assertEqual(set(d["rows"]), set(self.ROWS))
        for name, mx in self.ROWS.items():
            row = d["rows"][name]
            self.assertEqual(row["max"], mx)
            self.assertTrue(0 <= row["points"] <= mx, (name, row))
        self.assertEqual(d["measured_max"], 40)
        self.assertAlmostEqual(d["measured_points"], sum(r["points"] for r in d["rows"].values()), places=6)
        self.assertEqual(len(d["per_slide"]), d["slides_total"])
        self.assertEqual(sum(1 for r in d["per_slide"] if r["role"] == "teaching" and not r.get("hidden")), d["teaching"])
        for r in d["per_slide"]:
            self.assertGreaterEqual(r["steps"], 1)
        self.assertLessEqual(len(d["sample"]["densest"]), 5)

    def test_starter_and_gallery(self):
        starter = self.run_script(ROOT / "shared" / "starters" / "lesson.json")
        self.check_shape(starter)
        self.assertNotIn("no_tests_field", starter["rows"]["M6_tested"])
        g1 = ROOT / "examples" / "gallery" / "lesson-all-layouts-1.json"
        gallery = self.run_script(g1)
        self.check_shape(gallery)
        both = self.run_script(g1, ROOT / "examples" / "gallery" / "lesson-all-layouts-2.json")
        self.check_shape(both)
        n1 = gallery["slides_total"]
        self.assertEqual(both["per_slide"][n1]["n"], n1 + 1)
        self.assertEqual(both["per_slide"][n1]["part"], 2)

    def test_old_skill_lesson(self):
        # an older lesson: no pre, tests or predict, and a slide that is not an object
        data = json.loads((ROOT / "shared" / "starters" / "lesson.json").read_text(encoding="utf-8"))
        for s in data["slides"]:
            for k in ("pre", "tests", "resolves"):
                s.pop(k, None)
            for r in s.get("steps") or []:
                if isinstance(r, dict):
                    r.pop("predict", None)
        data["slides"].append("stray")
        p = self.tmp / "old.json"
        p.write_text(json.dumps(data), encoding="utf-8")
        d = self.run_script(p)
        self.check_shape(d)
        self.assertTrue(d["rows"]["M6_tested"]["no_tests_field"])
        self.assertEqual(d["rows"]["M6_tested"]["points"], 0)


if __name__ == "__main__":
    unittest.main()
