# Changelog

## Unreleased

- **Visual lessons redesigned: verified content and active learning first.** The `visual-lesson` skill is
  rewritten around two equal aims: everything on a slide is supported by the student's source, and the
  learner guesses, retrieves and explains instead of only reading.
  - *Teaching arc.* An opening question with a committed guess and no answer shown (`pre` + `id`,
    answered later by a slide with `resolves`); a learner turn directly after each worked example
    (`predict` on `steps` rows, or a check on the next slide); a second case compared side by side;
    every teaching slide, worked examples and pitfalls included, tested by a later item, with a
    cumulative item before the summary (`tests` names what an item tests); a new term named only on the
    slide with its first example or picture, in plain words before that; one idea per slide; one short
    `pitfall` with an `ask`; `check` options each explained (`feedback`);
    `intuition` analogies optional, with a fixed shape. Word floors and the fixed check spacing are gone.
  - *Grounding.* Quote first, follow the source's method, compute every number in Python, and account
    for every page in a `coverage` ledger; the build checks locators, quotes and numbers against the
    extracted text.
  - *Workflow.* No setup step: `extract`, `settings` and `new` with `--module` create the workspace and
    module, and `modules/…` paths resolve inside it. `ALS new lesson --outline` takes a `pre` token for
    the opening question and writes a `coverage` entry per source. `ALS build` reports every problem
    with its rule id and fix in one run and is repeated until it exits 0; `--partial` checks the first
    slides early, `--json` gives machine-readable output. A full build also runs the render check
    (`R-` rules, as `ALS measure`) in a headless browser, and the slides with drawings are looked at
    with one `ALS shot` call. Every derived number is recorded in a slide's `calc`, which the build
    re-evaluates and never shows. `ALS outline` prints
    what the learner sees for a fresh-context reviewer subagent that answers twelve yes/no items with
    quoted evidence.
  - *Scope.* Every requested page is taught. Only teaching slides count: learn mode warns above 14 and
    the build stops above 18; questions, title, section, objectives and summary are unlimited, so
    retrieval is never traded for room. A range too long for one sitting is still built, and
    the handover proposes a split (or two lessons are built). `check` and `recall` slides take a short topic title that does not give the answer away. Up to two
    pitfalls, one belief each.
  - *Components documented.* Plot `areas[]` (with a two-tailed p-value example), flow `"shape": "cycle"`,
    `at` and `curve` semantics, grid cells as strings revealed one per step, bars `highlight` as a list.
  - *Skill files.* `SKILL.md` is shorter, carries everything needed on every run near the top, defines
    `ALS` through `${CLAUDE_PLUGIN_ROOT}` and pre-approves it with `allowed-tools`, and ends with a fixed
    handover template. References are read only when their condition applies: `lesson-design.md`,
    `components.md` (one positive `flow` rule, drawing rules, builds that accumulate, a biology example),
    `source-grounding.md` (renamed from the skill's `grounding.md`), and the new `technical-fidelity.md`
    and `reviewer.md`. The description is shorter and names what the skill is not for.
  - *Trigger evals.* `evals/triggers.json` holds direct, indirect, near-miss and control prompts for
    this skill; `tools/trigger_overlap.py` checks that indirect prompts share no word with the
    description and `tools/trigger_run.py` runs the set through headless sessions.
- **One design system in the spirit of shadcn/ui.** The four subject themes (Blueprint, Folio, Clinic, Ledger), subject routing, the theme picker and `als.py theme` are gone. Every page uses `shared/design-systems/theme.css`: neutral greys, near-black primary buttons, hairline borders, small shadows, Geist and Geist Mono (IBM Plex Sans Arabic for right-to-left), with a blue accent kept for diagrams and highlights. `base.css` follows shadcn's component shapes: cards, 36px buttons and inputs with a focus ring, tabs-style segmented controls, badges, alerts, popover menus and toasts. Light/dark switching is unchanged. `--theme` flags and `theme:` in `profile.md`/`module.md` are removed; a `theme` field in older data files still validates and is ignored.
- **Consistent figure sizing in lessons.** Every lesson SVG is capped at its natural `viewBox` width so small figures are never magnified, small single grids (≤ 3×3) use 56-unit cells, and grid layouts include the grid title in the `viewBox` width. Wide horizontal `flow` diagrams without manual `at` positions wrap onto balanced rows automatically, and `validate` warns when a flow, tree, or grid will still be too wide to read comfortably.

## 0.3.0 - 2026-11-12

Feedback round on the visual lessons: typography, animation, layout, design, accessibility, languages and
depth of explanation.

- **Maths is always typeset.** Plain-text maths is converted automatically: Unicode symbols (σ(z), x₁,
  O(n²), ∂L/∂w), equations of simple terms (f(3) = 6, p < 0.05), powers and subscripts (x^2, a_n), numbers
  next to maths, chemical formulas (H₂O) and `egin{...}` environments. Fields named `math`, `formula`
  and `sym` accept values wrapped in `$…$`. Diagram labels and plot ticks use the maths font; labels
  containing `$…$` are typeset by KaTeX inside the drawing. The build warns about LaTeX outside `$…$` and
  about unpaired `$`. Display formulas shrink to fit instead of scrolling.
- **No more flashing in animated diagrams.** A new slide starts in its final starting state with
  transitions suspended, so elements of later steps no longer appear and vanish.
- **No stray scrollbars; scrollbars follow the theme.** Slide content never scrolls horizontally; every
  scrollbar that remains uses the theme colours in light and dark mode.
- **Folio and Ledger redesigned.** Folio is now a literary quarterly (Fraunces and Newsreader, warm paper,
  plum ink); Ledger is the financial pages (DM Serif Display and DM Sans, newsprint, Oxford blue).
  Blueprint and Clinic keep their looks; all four have Arabic font stacks and a status bar colour.
- **Collapsible panels and a status bar.** Every page has hideable panels (header, outline sidebar,
  controls, status bar), a focus mode (Z) that hides them all, and small handles to bring them back. The
  status bar shows slide and step, depth, view and reading time left, a study timer, a 25/50 minute focus
  countdown, the clock and text size controls. Flashcards, the trainer, exams, sheets and the dashboard
  have it too, with data that fits them (accuracy and pace, correct answers and hints, reading time).
- **Arabic and right-to-left support in every template.** `"lang": "ar"` (or he, fa, ur) mirrors the page:
  text, lists, outline, navigation and key arrows; maths, code and diagrams stay left-to-right. Arabic
  interface text and German for all 245 strings (`shared/templates/i18n.js`, checked by
  `tools/i18n_keys.py`), Arabic font pairings per theme, Arabic subject names route to themes, and Anki
  exports of Arabic decks are right-to-left.
- **Lessons explain instead of outlining.** Slides carry `lead`, `explain`, per-point `detail`, `why` per
  derivation row and `takeaway`; `intuition` holds the tutor's own, labelled analogies. New `text`,
  `section` and `objectives` layouts. Study view (explanations on the page, default) and present view
  (compact, key V). Outline sidebar (key T), "all at once" switch (key A). The build warns about thin
  slides. New settings `lesson_explain`, `lesson_intuition`, `lesson_view`.
- **Skills updated from the research.** Retrieval, spacing and successive relearning, pretesting,
  self-explanation, generative learning, ICAP, multimedia principles and tutor behaviour from LearnLM's
  pedagogy principles (`shared/references/learning-science.md`). Practice adds diagnostic questions,
  confidence ratings, find-the-error questions and why-questions; the coach asks for a one-minute summary
  and recommends a weak topic's prerequisites first; flashcards count a card as learned only after
  recalls on several days.
- Examples: eigenvalue and Kant lessons rewritten with explanations, plus an Arabic lesson on the
  derivative. 38 tests (9 more) including Node tests for the maths conversion.

## 0.2.0 — 2026-11-10

Visual lessons: faithful to the source, adjustable, cheaper to write.

- **Strict source grounding** is the default for lessons. A lesson with `"grounding": "strict"` lists its
  `sources`, cites `src` on every slide and may not contain added content; the build enforces it. The
  skill asks the student instead of guessing when the material is unclear.
- **Lesson settings** in `profile.md` or a module's `module.md`, read and changed with `als.py settings`:
  depth (brief, medium, deep; default medium), audience (first-time, revision), grounding, order, when to ask, checks, visuals, notes, language.
- **Depth switch** in the page (key D): slides and derivation rows tagged `level` are shown or hidden, so one
  file serves every depth. `more` adds an on-demand explanation per slide (key E).
- **Visual components**: `plot` (curves from expressions or data), `flow`, `grid` (with ranges such as
  `in.r1c1:r3c3`), `layers`, `tree`, `bars`, and `figure` (the lecturer's own image with spotlight marks,
  embedded at build time). Step tokens `-id` (hide) and `!id` (highlight), `focus`, self-drawing lines,
  built-in arrowheads.
- **New layouts**: `formula` (symbol by symbol), `table`, `pitfall`, `recall`; `steps` gains `given`,
  `result`, `why` and per-row `level`. LaTeX `macros` per file. German labels with `"lang": "de"`.
- **`/als-settings`** command shows or changes the saved settings; a depth word after `/als-lesson <topic>`
  applies to one run.
- **CLI**: `extract` (page-numbered text and page images from PDFs, build-up slides merged, figure-only
  pages reported), `settings`, `new lesson --outline/--source/--depth/--grounding`; `build` and `validate`
  accept folders and globs.

## 0.1.0 — 2026-11-10

First release.

- Nine skills: study-coach, module-setup, explain, visual-lesson, flashcards, practice, planner,
  lms-connect, resources; 16 slash commands.
- Learner workspace (`study/`): profile with Remember/Avoid preferences, notes, modules with topic maps and
  error logs, Leitner spaced repetition and topic mastery in `progress.json`.
- Templates: flashcards, animated lesson, interactive trainer, printable exam, study sheet, dashboard.
- Four design systems (Blueprint, Folio, Clinic, Ledger) with light and dark modes, in-page switching
  and subject routing.
- CLI `shared/scripts/als.py`: init, remember, note, module, validate, build, anki (.apkg / Anki text /
  Quizlet / CSV), ics, ics-import (Moodle calendar export), progress import, due, status, dashboard, pdf,
  new.
- SessionStart hook with a compact study status.
- Examples for linear algebra, ethics, cell biology and microeconomics; 22 tests.
