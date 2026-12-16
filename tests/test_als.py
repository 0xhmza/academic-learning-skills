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
        self.assertIn("'nope'", joined)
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
        d["slides"][1].pop("src")
        d["slides"][2]["grounded"] = False
        d.pop("sources")
        joined = "\n".join(validate_data(d)[0])
        self.assertIn("strict grounding needs 'src'", joined)
        self.assertIn("'grounded: false' is not allowed", joined)
        self.assertIn("$.sources", joined)
        d["grounding"] = "extended"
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
        self.assertIn("id 'nope'", joined)
        self.assertIn("unknown name 'evil'", joined)
        self.assertIn("matches no grid or cell", joined)
        self.assertIn("edge x>zzz", joined)
        self.assertNotIn("'-axes'", joined)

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
        self.assertEqual(d["depth"], "medium")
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
        self.assertEqual((d["mode"], d["grounding"], d["explain"], d["sources"]), ("learn", "bridged", "full", [{"id": "L3", "file": "sources/L03.pdf"}]))
        self.assertNotIn("macros", d)  # unused starter macros are stripped on --outline
        self.assertEqual(len(validate_data(d)[0]), 3)  # the three content slides still need their src
        for s in d["slides"][1:4]:
            s["src"] = "L3 s.1"
        errs, warns = validate_data(d)
        self.assertEqual(errs, [])
        self.assertEqual(warns, [])
        # --strict-only and --mode present
        out2 = self.tmp / "lesson-strict.json"
        self.assertEqual(self.run_cli("new", "lesson", str(out2), "--title", "S", "--mode", "present", "--strict-only", "--outline", "title,points,summary", "--source", "L1=L01.pdf"), 0)
        d2 = json.loads(out2.read_text(encoding="utf-8"))
        self.assertEqual((d2["mode"], d2["grounding"], d2["view"]), ("present", "strict", "present"))
        self.assertEqual(self.run_cli("new", "lesson", str(out), "--force", "--outline", "title,nonsense"), 1)

    def test_build_embeds_components_and_images(self):
        d = self.lesson()
        fig = next(s for s in d["slides"] if s["layout"] == "figure")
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
        errs = validate_data(d)[0]
        joined = "\n".join(errs)
        self.assertIn("lacks 'lead'", joined)
        self.assertIn("lacks 'explain'", joined)
        self.assertIn("lack 'detail'", joined)
        self.assertIn("thin teaching slide", joined)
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
        self.assertTrue(any("contradictory settings" in e for e in errs), errs)

    def test_scope_cap_rejects_over_18_slides(self):
        d = self.base_lesson()
        d["slides"] = [d["slides"][0]] + [dict(self.base_slide()) for _ in range(18)]  # 19 slides total
        errs = validate_data(d)[0]
        self.assertTrue(any("max 18" in e for e in errs), errs)
        d["slides"].pop()  # 18 slides
        self.assertEqual(validate_data(d)[0], [])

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
        bad_phrases = [
            "The motivation slide mentions that dot products grow large.",
            "The slides name Cohen's kappa and Krippendorff's alpha. They do not specify their formulas.",
            "As quoted on the slide, the source example illustrates ambiguity.",
            "The lecture mentions this variant briefly without defining it.",
            "Walk through the lecture's 3-token toy example.",
            "Recall the equation shown on page 3 before continuing.",
            "We will derive Positional Encodings in the next lecture.",
        ]
        for phrase in bad_phrases:
            with self.subTest(phrase=phrase):
                d = self.base_lesson()
                d["slides"][1]["explain"] = phrase + " " + d["slides"][1]["explain"]
                errs = validate_data(d)[0]
                self.assertTrue(any("banned meta-reporting" in e for e in errs), errs)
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
        self.assertTrue(any("needs 'src'" in e for e in validate_data(d_no_src)[0]))
        # Marking the whole slide grounded:false exempts it from src in bridged mode
        d_no_src["slides"][1]["grounded"] = False
        self.assertEqual(validate_data(d_no_src)[0], [])
        # Strict-only rejects bridge and grounded:false
        d["grounding"] = "strict"
        errs = validate_data(d)[0]
        self.assertTrue(any("'bridge' is not allowed" in e for e in errs), errs)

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
        errs = "\n".join(validate_data(d)[0])
        self.assertIn("per-step 'captions'", errs)
        self.assertIn("have 'math' without 'why'", errs)
        self.assertIn("check slide needs 'explain'", errs)
        # Broken LaTeX in a lesson is now a hard error
        d_math = self.base_lesson()
        d_math["slides"][1]["explain"] += " Unwrapped \\alpha breaks typesetting."
        self.assertTrue(any("LaTeX outside" in e for e in validate_data(d_math)[0]))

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
                d = {
                    "als": "1", "kind": "lesson", "title": "Scaffold check", "mode": "learn",
                    "grounding": "bridged", "sources": [{"id": "L1", "title": "Lecture 1"}],
                    "slides": [slide],
                }
                errs, warns = validate_data(d)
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
        self.assertIn("prose references line/step 4", errs)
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
        self.assertIn("visible summary slide references", errs2)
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
        self.assertIn("flow node 'orphan' has no connecting edges", joined_w)
        self.assertIn("correct option is much longer", joined_w)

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
        self.assertIn("tree has 8 leaves", joined)
        self.assertIn("grid has 20 total columns", joined)
        self.assertIn("split the figure over two slides", joined)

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


if __name__ == "__main__":
    unittest.main()
