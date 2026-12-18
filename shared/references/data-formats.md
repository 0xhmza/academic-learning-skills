# Writing data files (token-cheap)

Never write HTML, CSS or JS for study pages. Write one JSON data file, then `ALS build` it.

1. Start from a starter: `ALS new <kind> modules/<id>/data/<name>.json --title "…" --module <id> --subject "…"`
   (or read `shared/starters/<kind>.json`, a valid example of every field). Replace its content.
2. `ALS build <file>` validates and builds. Fix any reported error and build again. Each finding names a rule id
   (table in `cli.md`), the slide, the offending words and a fix; `--json` gives the same as data, `--partial`
   checks a first chunk of a lesson without the whole-lesson rules.
3. To change content later, edit the JSON and rebuild; the page keeps the student's light/dark choice.

Full contracts: `shared/schemas/*.schema.json` and `shared/schemas/common.md`. The essentials:

- **Envelope:** `als: "1"`, `kind`, `title`; optional `subtitle`, `module`, `subject`, `lang`, `sources`.
- **Rich text** fields accept `**bold**`, `*italic*`, `` `code` ``, links, `- lists`, `$maths$`, `$$display$$`.
  In JSON, escape backslashes in LaTeX: `"$\\frac{a}{b}$"`.
- **Provenance:** `src` ("L3 s.12"), `bridge` (badged gap-fill), `intuition` (tutor's analogy), and `grounded: false` on any item. A `bridged` lesson (default) requires `sources` and cites `src` on every source slide while permitting badged `bridge`/`intuition`; a `strict` lesson (`strict_only=on`) rejects `bridge` and `grounded: false`.
- **Lesson scaffolds:** `ALS new lesson <out.json> --outline "title,pre,points,steps,check,pitfall,summary" --source "L3=sources/L03.pdf"`
  writes one skeleton slide per layout (with `lead`, `explain`, `detail`, `captions`, `predict`, `feedback`, `ask`
  placeholders) using the student's saved preset; `pre` is an opening guess.
- **Lesson structure fields** (all optional; `ALS validate` checks the links):
  - envelope `coverage: [{source, pages: "1-13", skipped: [{pages: "13", why: "reading list"}]}]`: every page in
    `pages` is cited by some slide's `src` for that source or skipped with a reason; `sources[].text` points at the
    extracted text (default `sources/text/<stem>.txt`), against which `src` pages, `quote`, `given` and numbers are checked.
  - any slide: `id` (lowercase-kebab, unique), `alt` (one line for screen readers), `notes` (presenter notes, a
    string; on `plot` slides only, `notes` is instead a list of figure annotations `[{at: [x, y], text}]`).
  - check/recall: a short `title` naming the topic, not the answer (the outline and slide list show it).
  - check/recall: `pre: true` = opening guess (needs `id`; no right/wrong shown, no `explain`; not retrieval practice);
    exactly one later slide has `resolves: "<that id>"`; that slide says in one clause each why the other options
    fail (`L-PRE-5` warns when it shares no word with a wrong option). `tests: ["<id>", …]` = earlier visible slides it tests.
    Give each `pitfall` and each worked example (`steps` with a `result`) an `id` and list it in the `tests` of a
    later check or recall that practises it (or add a `predict` row to the steps); otherwise `L-TST-2` warns.
    An opening (`pre`) item never counts as the test.
  - check: `feedback` = one string per option (why that option is right or wrong).
  - steps row: `predict` = a question shown before that row's `math`/`why`. Pitfall: `ask` = asked after `wrong`, before `why`.
  - any slide: `calc` = the author's verification ledger, **never shown to the learner**: lines such as
    `"0.06 * 0.2 * 0.2 = 0.0024"`. `ALS validate` evaluates both sides (numbers, `+ - * / **` or `^`,
    parentheses, `sqrt exp log ln log2 log10 sin cos tan tanh erf normcdf floor ceil abs min max round comb
    factorial`, `pi`, `e`; nothing else). A number on the right must match to its printed precision; an
    expression on the right (`"2/6 = 1/3"`, `"10^40 = 1e40"`) must give the same value. A wrong line is error
    `L-CALC-1`. A right side that checks out, like every number in a `steps` row, counts as computed on this and
    later slides, so `L-SRC-4` does not flag it. Use it for every number you computed rather than read off a page.
    A value read off a figure on the cited page is not computed: say so in its sentence ("read off the figure on
    p.6: …") and the validator lists it under `unchecked` (`L-SRC-6`, info) for a reviewer to confirm.
  - any slide: `ownCase` = one line, **never shown to the learner**, naming the lesson's own case on that slide and
    its given numbers (`"made-up logits 1.8, 2.9 and -0.4"`). Those numbers count as the case's inputs on this and
    later slides, so `L-SRC-4` does not flag them; every value derived from them still needs a `steps` row or
    `calc`. The slide's text still marks the case as the lesson's own. Without `ownCase`, numbers in the sentence
    that marks a new case ("A new case, not from your notes: …"; German "neuer Fall", "nicht aus deinen
    Unterlagen"; Arabic "مثال جديد", "ليس من موادك") are inputs up to a consequence word ("so", "which gives"),
    and in `given` the rest of the problem statement is too; numbers in `bridge`, `intuition` and on
    `"grounded": false` slides are not checked.
  - plot: `areas: [{curve, fn, base, from, to, id, label, tone}]` = shaded regions under a curve (`curve` = a
    curve id, default the first curve; or `fn` = an expression in x), down to the x-axis or to a second curve
    (`base`), between `from` and `to` (clamped to the x range); `tone` is `accent`, `accent2`, `good`, `bad` or
    `muted`; ids default to `a1`, `a2`…; painted under the curves, each its own auto step after the curves.
    `ALS validate` rejects an unknown `curve`/`base` id, `from` ≥ `to`, an area outside the x range and an
    unknown tone (`L-VIS-3`).
  - plot: `axes: "zero" | "edge"` = axes through 0, or along the left and bottom of the plot; by default they
    go through 0 unless a curve, point or scatter mark would run through that axis's tick numbers, and then
    that axis moves to the edge. Every curve in one plot gets its own colour: an authored `style` keeps its
    colour unless an earlier curve already has it, the rest take the unused colours.
  - grid: a number cell is shown in its shortest form (`0.240` → `0.24`); write it as a string (`"0.240"`,
    `"−0.073"`) to keep its digits; numeric strings are still shaded by `heat`.
  - flow: `shape: "cycle"` places three or more nodes on a circle, clockwise from the top, in the order given;
    node `at: [column, row]` keeps that row even for a node alone in its column (rows may be fractional, `0.5`);
    an object edge may carry `curve` = the bend (perpendicular offset of the control point in viewBox units;
    positive bends to the right of travel). Bent edges are left out of the crossing check (`L-VIS-6`).
  - bars: `highlight` counts bars from 1.
  - figure: `captions[0]` is the caption for the whole figure (step 1) and `captions[k]` the caption for mark k
    (step k + 1); a mark without one shows its own `label` and `text`. Give `1 + len(marks)` captions; with
    `len(marks)` the last mark falls back to its own text; any other count warns (`L-VIS-14`).
  - `autoplaySec` is honoured only in `present` mode.
  - envelope `depth` and `explain` are legacy: leave them out and the mode sets them (learn: medium depth;
    revise and present: brief). `depth: "deep"` is written only on request, to show optional material by default.
  - maths: no space just inside the dollars (`$s_0 =$ N`, not `$s_0 = $ N`), or the page prints it raw (`TEX-3`).
- **Topics:** `topic` on cards/questions = topic id from `topics.json` (drives mastery).

| Kind | Items | Notes |
|---|---|---|
| `deck` | `cards[]`: `basic` (front/back), `reverse` (also back→front), `cloze` (`text` with `{{c1::answer::hint}}`) | ids stable across edits; they key the review schedule |
| `lesson` | `slides[]` with `layout`: title, objectives, section, points, text, definition, formula, steps, table, compare, timeline, code, quote, pitfall, recall, check, summary, and the visuals plot, flow, grid (`rowLabels`/`colLabels`/`heat`), layers, tree, bars, figure, diagram | fail-closed validation in `learn` mode (teaching slides at default depth: a warning above 14, an error above 18; questions, title, section, objectives and summary do not count and have no limit; `lead` + `explain` + `detail`, no meta-reporting verbs, all `macros` used, per-step visual `captions`, default-depth closure on `level` tags, coverage ledger, `pre`/`resolves`/`tests` links); `mode`, `grounding`, `bridge`, `intuition`, `level`, `more` (see the visual-lesson skill) |
| `quiz` | `questions[]` with `type`: mcq, multi, numeric (`tolerance`, `unit`), text (`answer`, `keywords`), cloze (`text` with `{{1}}` + `blanks`), order (`items` in correct order) | `hints[]` graded; `solution[]` revealed step by step; `difficulty` 1–3 |
| `exam` | `sections[].questions[]` with `points`, `space`, `solution`, `marking[]`, `parts[]` | printable; solutions hidden / inline / at the end |
| `sheet` | `blocks[]`: section, definition, formula, keypoints, example, warning, table, quote; `layout` notes or cheatsheet | notes get a contents list from 4 sections |
| `events` | `events[]` with `start` (date or datetime), `end`/`durationMin`, `allDay`, `category`, `alarmsMin[]` | input for `ALS ics` |

## Size guidance

- Deck: 15–40 cards per lecture. Lesson: 10–14 teaching slides plus its questions (cap: 18 teaching slides, a convention for one sitting; questions, title, section, objectives and summary never count and have no limit). Quiz: 8–20 questions. Exam: as long as the real one.
- Keep each string short; long strings cost tokens and hurt recall. A card front under ~150 characters.
- Lesson slide face: at most ~336 words visible at default depth without a click (title, lead, the layout's
  text, `given`, explain, takeaway, badged `bridge` and `intuition`; not `more`, notes, `calc`, `alt`, feedback or
  hidden answers) or `L-TCH-8` warns; a title of at most 14 words outside maths
  (`L-TCH-9`); a `takeaway` that says something the title does not: 80 % of its content words in the title, or
  at most two new ones while more are shared, warns (`L-FN-4`). A `steps` slide needs a `why` on at least one
  maths row (`L-STP-1`), not on every row. The subtitle, objectives and opening question use plain words for a
  term a later slide defines, or the plain words first and the term in brackets (`L-TERM-4`).
