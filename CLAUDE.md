# Working on this repository

Academic Learning Skills is a Claude Code plugin: skills (Markdown instructions) plus a small Python CLI
and HTML templates that turn JSON data into study pages.

## Layout

```
.claude-plugin/        plugin.json, marketplace.json (keep versions equal)
skills/<name>/         SKILL.md (+ references/) — one folder per skill
commands/als-*.md      thin slash-command wrappers that name a skill and a mode
hooks/                 SessionStart hook: prints workspace status when a study/ folder exists
shared/
  scripts/als.py       CLI entry point; logic in shared/scripts/als_lib/
  templates/           core.js + one HTML template per kind (deck, lesson, quiz, exam, sheet, dashboard);
                       i18n.js = interface translations (English text is the key; ar, de);
                       viz.js = visual components for lessons (ids mirrored in als_lib/viz_ids.py)
  design-systems/      base.css (component contract, shadcn-style shapes) + theme.css (the one set of tokens)
  schemas/             JSON Schemas per kind + common.md
  starters/            one valid example data file per kind (what Claude copies)
  references/          shared guidance read by several skills
examples/<module>/     showcase data; examples/showcase/ holds built pages (python tools/build_examples.py)
examples/gallery/      lessons that use every layout and field (English and Arabic); rebuilt by
                       tools/build_examples.py, so a new layout or field gets a slide here
tests/                 unittest suite; tests/js/ = Node tests for core.js (maths conversion, i18n);
                       test_measure.py = render check (skips its browser run when none is installed)
tools/                 build_examples.py, i18n_keys.py (translation coverage),
                       trigger_overlap.py and trigger_run.py (trigger evals for evals/triggers.json)
```

## Conventions

- **Skills reference shared files relatively** from their own folder: `../../shared/...`. The test suite
  checks that every backticked `../../shared/...` and `references/...` path exists.
- **Front matter must be valid YAML.** Avoid `": "` inside unquoted values; command files quote all values.
  Skill `description` ≤ 1024 characters and carries the trigger phrases.
- **Templates:** only use classes from `base.css` plus template-local classes built on theme tokens. Never
  hard-code colours. Markers `/*ALS:EARLY*/`, `/*ALS:CSS*/`, `/*ALS:CORE*/`, `<!--ALS:DATA-->` and
  `{{title}}`, `{{lang}}`, `{{dir}}`, `{{version}}` are filled by `als_lib/build.py`. There is one design
  system: don't reintroduce per-subject themes or a theme picker; change `theme.css` tokens instead.
- **Visual components** (`viz.js`): when ids or auto steps change, change `als_lib/viz_ids.py`, the
  schema and `skills/visual-lesson/references/components.md` with them.
- **Rich text** is rendered by `ALS.md` (core.js) and `richtext.py` (Anki); keep them in sync when adding syntax.
- **Interface text:** every user-visible string in a template goes through `T('English text')`; add it to
  every language in `i18n.js` (`python tools/i18n_keys.py` lists gaps; a test fails on them).
- **Right-to-left:** use logical CSS (`inline-start`, `text-align: start`, `padding-inline-*`), never
  `left`/`right`, so pages mirror; keep maths, code and drawings `direction: ltr`.
- **Panels:** wrap a hideable region with `ALS.panel(id, node)`; the status bar and handles pick it up.
- **`calc`** (any lesson slide) is checked by the validator and never rendered; templates must not show it.
- **Lesson rules** live in `als_lib/findings.py` `RULES`; each id needs a row in the rule table of
  `shared/references/cli.md` (a test enforces it).
- **Render rules** (`R-…`, overflow, overlapping or clipped labels, contrast, failed maths) are emitted by
  `lesson.html` when the page is measured, and are registered in the same `RULES` table and `cli.md` row list.
- **Keyboard:** the help dialog lists `ALS.helpKeys` and `ALS.helpSections`; every single-key shortcut
  checks `ALS.shortcutsOn()`, so the "Single-key shortcuts" switch can turn it off.
- **Pomodoro** lives in `core.js` and is shared by the lesson, flashcard and trainer pages.
- **Lesson text and Arabic:** never justify lesson prose (spacing words out leaves rivers, and joined
  Arabic letters must not be stretched apart); keep European digits in maths, code and plots, with one
  digit family per lesson; dim Arabic text with a solid colour token, not opacity, because transparent
  joined letters show their overlaps. `--text-faint` is for decoration only (borders, dividers,
  placeholders); content text uses `--text-muted` or stronger, since faint grey fails text contrast.
- **Shell quoting:** files with LaTeX backslashes must be written with the file tool; shell heredocs
  and `python -c` strings can halve them.
- **Data format changes** need: schema update, starter update, semantic checks in `validate.py` if needed,
  template support, `shared/references/data-formats.md`, and a test.
- **Python:** standard library only (genanki optional), 3.9+. Write files with `encoding="utf-8"`.
- **Safety rules** for skills live in `shared/references/integrity.md`; new skills must link it if they act
  on accounts, graded work or downloads.
- **Skill wording:** state the rule once with a one-clause reason; keep absolutes ("never", "always")
  for what the validator enforces; point to a reference with the condition for reading it. The
  validator's messages are the gate list, so skills do not restate them.
- **Trigger evals:** `evals/triggers.json`; indirect prompts must share no content word with the
  skill's name or description (`python tools/trigger_overlap.py`). `tools/trigger_run.py` runs the set
  through headless sessions; it is billed, so start with `--dry-run`.

## Before committing

```
python -m unittest discover tests
python tools/build_examples.py
python tools/trigger_overlap.py
```

Preview built pages with `python -m http.server 8642` from the repo root (the desktop app's preview reads
`.claude/launch.json`).
