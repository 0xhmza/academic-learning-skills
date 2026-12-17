# Visual lesson redesign: results

Branch `visual-lesson-redesign`, not committed. Plan: [Visual lesson implementation plan.md](Visual%20lesson%20implementation%20plan.md).
Raw numbers and per-round notes: [bench/working-notes.md](bench/working-notes.md).

## Outcome

The redesigned `visual-lesson` skill was tested by having Opus build lessons from four hard lectures
(Viterbi decoding, Hume on induction, the action potential, p-values in Arabic) and grading each lesson
blind against a hidden answer key. Compared with the old skill, on the latest round run for each lecture:

| Measure | Old skill | New skill |
|---|---|---|
| Source questions a reader can answer from the lesson alone (of 40) | 39½ | 39 |
| Wrong values / unsupported values / own examples not marked | 0 / 4 / 6 | 0 / 2 / 1 |
| Planted trap handled | 4 of 4 | 4 of 4 |
| Questions the learner answers, per lesson | 3 | 10 to 12 |
| Teaching-structure items passed (of 12) | 3 to 6 | 9 to 12 |
| Lesson-design score (of 100) | 51 to 87 | 74 to 85 |
| Builds per lesson | 3 to 8 | 6 to 10 |
| Tokens per lesson | 132k to 195k | 165k to 197k |

Accuracy was already at the ceiling with the old skill, and it stays there. The gain is in teaching: every
new lesson opens with a question the learner commits to, practises straight after each worked example,
tests every taught block later, and is reviewed in a fresh context before hand-over. The cost is about
10 % more tokens on average and roughly twice the wall-clock time, most of it the review step and the
longer lessons (27 to 32 slides, of which 13 or 14 teach and the rest are questions and signposts).

On the lesson-design score the new skill is ahead on three lectures (Viterbi 68 → 84, Hume 51 → 74,
action potential 62 → 79) and level on the fourth (p-values 87 → 85, within grader noise). One new lesson
reaches the "ready" band of 85; the other three land in "revise", mostly for a term used before its
example and a takeaway that repeats its title.

The design score replaces the scorecard of the slide-design SOP used during the rounds. That scorecard was
written for slides shown while a lecturer talks; three of its rows did not apply to self-paced pages and
one judged row alone moved a lesson by 25 points. Its numbers are kept in the working notes.

## What changed

**Skill text** (`skills/visual-lesson/`): `SKILL.md` rewritten as a nine-step workflow (9,900 characters)
with four references read on demand: lesson design, components, source grounding, technical fidelity, and
a twelve-item brief for a fresh-context reviewer. The rules that moved the benchmark most:
teach every requested page; questions and section slides never count against the slide budget; name a
term on the slide with its first example; the learner's turn follows the worked example at once; every
taught block is tested later; the lesson's own examples and outside definitions are marked; each number
goes through a `calc` line that the build recomputes.

**Validator and CLI** (`shared/scripts/als_lib/`): the checks are now a rule table of 95 ids, each with a
one-line fix, documented in `shared/references/cli.md`. New: source-text grounding checks, coverage
accounting per page, `calc` recomputation, opening-question and "tested by" rules, dense-slide and
long-title warnings, `ALS outline`, `ALS measure` (a render check in a headless browser: overlaps, clipped
labels, contrast, failed maths, sideways scrolling), `ALS shot` (screenshots per slide and step), a
scaffold that writes the teaching arc, and `--json` output for the reviewer.

**Templates and interface** (`shared/templates/`, `shared/design-systems/`): the shadcn/ui "new-york" look
as plain CSS components (switch, popover, dialog, tooltip, toggle group, outline button, callouts), one
theme, light and dark. New in the lesson page: opening questions without feedback, predict rows and
pitfall prompts with one-line answer fields, per-option feedback, plot areas, cycle flows, automatic edge
and label routing, figure marks with captions, text alternatives for drawings, a single-key-shortcut
switch, and deep links for slide, step, view and mode. Arabic pages mirror fully, with numbers, units and
ions kept left to right.

**Pomodoro timer** (the added feature): in the status bar of lesson, flashcard and trainer pages (key
`M`): 25-minute focus rounds, short and long breaks, state kept across the pages of a module.

**Layout gallery** (`examples/gallery/`): five lessons that between them use every layout and field, in
English and Arabic, rebuilt by `tools/build_examples.py` into `examples/showcase/`.

**Benchmark** (`evals/lesson-bench/`): four fixtures (lecture PDF, student request, hidden key with ten
questions, must-have points, computed values and one planted trap each), a packet builder, a script that
measures the countable design properties of a lesson, and the reader and grader briefs.

## How the benchmark works

1. A generator (Opus, high effort, unattended) gets the plugin, the lecture PDF and the student's message,
   and logs every build.
2. A blind reader (Sonnet) sees only the lesson as text. It first tries the checks without the lesson, to
   find answers that leak through wording, then answers the key's ten questions from the lesson alone.
3. A blind grader (Opus) gets the lesson, the source, the key and the reader's answers, recomputes every
   number, and scores coverage, must-have points, value fidelity, the trap, quotations, check quality,
   twelve teaching-structure items and lesson design.

Packets carry neutral codes, so the grader does not know which skill version wrote a lesson. One run per
cell, so small differences are within grader noise.

**Lesson design (100 points)** is built for a learner who studies alone. Forty points are measured by
`evals/lesson-bench/design_metrics.py` from the lesson data, with the same counts the build uses: share of
teaching slides at or under 336 visible words (10), titles of at most 14 words (5), a main element that is
more than bullets or prose (8), reveal in two or more steps (5), the longest run of teaching slides
without a learner turn (7), and the share of teaching slides a later item tests (5). Sixty points are
judged, six rows of 10 scored 10, 5 or 0 against written anchors, each on named slides: one focal element,
picture and words together, a form that fits the content, plain words before terms, one running case,
and a slide that can be followed without a lecturer. Accuracy and the teaching arc are scored in their own
sections and not again here. Bands: ready from 85, revise from 70, rework below.

## Results by lecture

Scores are old skill → round 1 → round 2 → round 3 (round 3 was run on the two lowest lectures). The
design score was graded once at the end, on the old-skill lesson and the latest new-skill lesson.

Design score in detail (measured of 40, judged of 60; for old-skill lessons the "tested" row is left out
and the total is scaled, because the old data format could not declare what an item tests):

| Lecture | Old skill: measured, judged, total | New skill: measured, judged, total |
|---|---|---|
| Viterbi | 24.7 of 35, 40, **68** | 39.0, 45, **84** |
| Hume | 28.2 of 35, 20, **51** | 39.3, 35, **74** |
| Action potential | 23.6 of 35, 35, **62** | 39.2, 40, **79** |
| p-values (Arabic) | 33.0 of 35, 50, **87** | 40.0, 45, **85** |

The measured half is where the new skill gains most: old-skill lessons had median slides of 254 to 310
words on three lectures, titles of up to 20 words and four or five teaching slides in a row before the
first question. In the judged half, "picture and words together" and "one running case" are strong in
both; "plain words before terms" is the weakest row everywhere (0 on three old lessons, 5 on three new
ones).

| Lecture | Questions answered (of 10) | Learner items | Structure (of 12) | Design (of 100), old → latest | Builds | Tokens (thousands) |
|---|---|---|---|---|---|---|
| Viterbi | 10 → 10 → 10 | 3 → 3 → 10 | 6 → 9 → 11 | 68 → 84 | 3 → 10 → 10 | 176 → 212 → 187 |
| Hume | 9½ → 9½ → 9½ → 9½ | 3 → 3 → 10 → 10 | 6 → 9 → 10 → 9 | 51 → 74 | 4 → 11 → 7 → 6 | 132 → 169 → 159 → 165 |
| Action potential | 10 → 10 → 10 → 10 | 3 → 3 → 11 → 12 | 3 → 9 → 9 → 12 | 62 → 79 | 8 → 9 → 7 → 6 | 195 → 180 → 189 → 193 |
| p-values (Arabic) | 10 → 7½ → 9½ | 3 → 3 → 11 | 6 → 9 → 11 | 87 → 85 | 3 → 9 → 6 | 185 → 213 → 197 |

What each round found and fixed:

- **Round 1** raised structure everywhere but cost 9 to 11 builds, and authors cut teaching content to
  satisfy the tools: predict rows dropped because answer boxes were 200 px tall and tall slides were
  reported; in the Arabic lesson three requested pages were deferred to stay at 16 slides (the one
  coverage regression). Fixes: budget counts teaching slides only, tall slides no longer reported, one-line
  answer boxes, "tested by" in the outline, terms named at their first example.
- **Round 2** recovered the lost pages and tripled the practice, at 6 to 10 builds. New problems: three
  lessons hit a 28-slide total cap; without the height warning some slides became dense (449 words); with
  ten questions per lesson a few questions had flaws. Fixes: no total cap, warnings above 320 visible
  words and 14 title words, the reviewer solves every question from its stem, lecturer's reconstructions
  and outside definitions are labelled, code and diagram layout defects.
- **Round 3** reached 6 builds on both re-run lectures, and the action-potential lesson passed all twelve
  structure items. Remaining deductions are listed under "What is still open".

## Model tiers

Same lecture (Viterbi), same skill snapshot, same grading:

| Model | Tokens | Builds | Questions answered | Structure (of 12) | Design (of 100) | Notes |
|---|---|---|---|---|---|---|
| Opus (high effort) | 187k | 10 | 10 | 11 | 84 | 1 of 10 items guessable from option length |
| Sonnet | 197k | 12 | 10 | 6 | 86 | split into two lessons at the old slide cap; practice not adjacent to the worked example; no second case |
| Haiku | 205k | 5 | 10 | 8 | 78 | skipped the review; 2 of 7 items guessable; 2 must-have points missing; one sentence inverts the matrix reading the trap is about |

No model produced a wrong number, because the build recomputes values and checks claims against the
source. Token use does not separate the tiers. The teaching arc does: Opus passes 11 of 12 structure
items, Haiku 8 and Sonnet 6. On slide design alone Sonnet (86) is level with Opus (84): its slides are
well built one by one, and what it loses is the order of teaching (practice not next to the worked
example, no second case). So the skill should stay aimed at Opus; Sonnet is usable with a human look at
the structure; Haiku is not recommended, because it skipped the review and inverted one statement.

## Visual checks

An independent reviewer (Opus, no edit rights) looked at every slide of the five gallery lessons and two
example lessons in light and dark mode, at 1280 and 390 px, in Guided, Study and Present views, step by
step, and in print, twice. The first pass listed thirteen defect groups (Arabic number and unit order,
phone-width overflow, wide tables, code columns, colliding figure labels, empty caption cards, Greek
italics, print page breaks, a clipped Help control, weak dark-mode fills, layout jumps, weak step cues,
missing arrowheads). The second pass confirmed nine groups fixed outright and the rest partly, and found
one new high defect (an Arabic table showing "20 000" as "000 20") and five medium ones. Those went into
the last template round, which reports all twelve fixed; see "Final state" for what was verified afterwards.

## What is still open

- **Trigger tests were not run.** The headless `claude` login on this machine had expired. After
  `claude auth login`, run `python tools/trigger_run.py --dry-run`, then `--only direct:1 --runs 1`.
- **Density.** A few teaching slides still ran to 365 words in the round-3 lessons. The warning now counts
  background notes too and fires above 336 words; it has not been through a benchmark round since.
- **Question quality at volume.** About a third of checks only ask the learner to recognise a stated
  fact, and one cumulative item was guessable from option length. The reviewer brief now counts both.
- **One run per cell.** No repeat runs, so no variance estimate; treat single-fixture differences under
  about ten design points as noise. Two measured rows (structured main element, stepwise reveal) gave
  every lesson full marks, so they do not separate lessons yet.
- **No human study.** Readers and graders are models. Whether students learn more from the new lessons is
  untested.
- **Not in this round** (from the plan): colour-linking between text and drawing, extra callout types,
  the four example lessons have not been rewritten to the new arc (they build without errors).
- **Version.** `plugin.json` and `marketplace.json` still say 0.3.0; the changelog entry is under
  "Unreleased".

## Final state

Checked on the working tree after the last fix round:

| Check | Result |
|---|---|
| `python -m unittest discover tests` | 129 tests, all pass |
| `node tests/js/test_core.js`, `test_viz.js`, `test_ui.js` | all pass |
| `python tools/i18n_keys.py` | Arabic and German: 349 strings each, 0 missing, 0 unused |
| `python tools/build_examples.py` | exit 0, no errors |
| `python tools/trigger_overlap.py` | 6 of 6 indirect prompts share no content word |
| `ALS measure --mode both` on all nine lesson pages | eight pages clean in light and dark; the NLP example keeps one warning (a flow label drawn at 12 px, a data issue in that example) |
| Skill size | `SKILL.md` 9,889 characters (limit 9,900); five references, 62,623 characters, read on demand |

The last template round fixed the twelve defects left by the second visual review. Three of its after-shots
were checked by eye: the Arabic table shows "20 000" in order and on one line; the dark-mode figure is
dimmed and lists its numbered mark under the image; plot curves no longer run through tick numbers. The
other nine fixes rest on the template owner's own shots and the render check, not on a third independent
review.

After the round-3 grades, three last changes went in without a further benchmark run: the dense-slide
warning counts background notes and fires above 336 visible words; the reviewer checks that the opening
question's keyed answer agrees with what the lesson later teaches and counts recognition-only checks; a
lecture term kept for the exam gets one clause of explanation where it is named.

After the design re-grade, its recurring deductions went into the skill and the build, again without a
further benchmark run: a takeaway that repeats its title is a warning (`L-FN-4`, now by word overlap in
English, German and Arabic); a term used in the subtitle, the objectives or the opening question before
the slide that defines it is a warning (`L-TERM-4`); the lesson-design reference and the reviewer brief
ask for one claim per title, a table for comparisons and factors, a reason on every premise of an
argument, and a drawing that shows the contrast its title claims.

Example lessons build without errors. The NLP example prints the most warnings (four dense slides, three
unexplained terms), because the four older examples have not been rewritten to the new arc.

## Reproduce

```
python -m unittest discover tests
node tests/js/test_core.js && node tests/js/test_viz.js && node tests/js/test_ui.js
python tools/build_examples.py
python tools/trigger_overlap.py
python shared/scripts/als.py measure examples/showcase/gallery-lesson-all-layouts-1.html --mode both
python shared/scripts/als.py shot examples/showcase/gallery-lesson-all-layouts-1.html --slide all
python evals/lesson-bench/prepare_packet.py <lesson.json> <fixture> <packet-dir> --text <extracted.txt>
python evals/lesson-bench/design_metrics.py <lesson.json>
```

The process of generating a lesson is drawn as a flowchart in draw.io format:
[Lesson generation flowchart.html](Lesson%20generation%20flowchart.html) (the same diagram as a file:
[Lesson generation flowchart.drawio](Lesson%20generation%20flowchart.drawio)).

The benchmark lessons, packets and grades are in the session's scratch folder and are not part of the
repository; the tables above and the working notes carry their numbers.
