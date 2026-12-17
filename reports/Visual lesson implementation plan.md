# Visual lesson redesign: implementation plan

Source of the changes: `reports/Visual lesson skill research 2.md`, section "Prioritized changes, grouped
by where they land". This file is the plan and the shared contract. Where this file and the report differ,
this file wins.

Branch: `visual-lesson-redesign`. Nothing is committed or pushed until the user asks.

## Goal

A student gives lecture material and gets a self-paced lesson that (1) contains nothing the source does
not support, with every page accounted for, (2) makes the learner guess, retrieve and explain instead of
only read, (3) is readable and operable by everyone, in light, dark and right-to-left, and (4) costs an
Opus-class model fewer tokens and build attempts than today.

## Phases

| # | Phase | Who | Done when |
|---|---|---|---|
| 1a | Validator, schema, CLI, starters, examples | Opus, high effort | `python -m unittest discover tests` passes; every example lesson builds |
| 1b | Lesson template, accessibility, shadcn components, Pomodoro | Opus, high effort | Node tests pass; no console errors on built examples |
| 1c | `SKILL.md`, references, command, trigger set | Opus, high effort | path and front-matter tests pass; SKILL.md shorter than today |
| 1d | Benchmark fixtures (tough lectures with answer keys) | Opus, high effort | 4 lecture PDFs extract cleanly; keys verified |
| 2a | Reconcile 1a–1c (field names, messages, strings) | orchestrator + the same agents | one vocabulary across code, schema, docs, skill |
| 2b | Gallery of every layout and state; render-and-measure gate | Opus, high effort | `ALS measure` reports zero errors on the gallery |
| 2c | Visual check of the gallery: light, dark, Arabic, narrow | Opus with the browser; orchestrator spot-checks | screenshots reviewed, defects fixed |
| 2d | Translations, example upkeep, mechanical sweeps | Sonnet | `python tools/i18n_keys.py` reports no gaps |
| 3 | Benchmark round 1: old skill against new skill, Opus generating | Opus generators, blind graders | scores and cost table written |
| 4 | Fix what the benchmark shows; re-run the affected fixtures | as needed | no P1 failure left; no metric worse than baseline |
| 5 | Model-tier and efficiency check (Opus, Sonnet, Haiku) | one run per tier | table of tokens, time, build attempts |
| 6 | Full tests, rebuilt examples, final report | orchestrator | `reports/Visual lesson redesign results.md` |

## File ownership in phase 1 (no two agents edit the same file)

- **1a** `shared/scripts/als.py`, `shared/scripts/als_lib/*.py` except `viz_ids.py`,
  `shared/schemas/lesson.schema.json`, `shared/schemas/common.md`, `shared/starters/lesson.json`,
  `shared/references/data-formats.md`, `shared/references/cli.md`, `tests/test_als.py`,
  `tools/audit_lesson.py`, `tools/build_examples.py`, `examples/*/lesson-*.json`.
- **1b** `shared/templates/*`, `shared/design-systems/*`, `shared/scripts/als_lib/viz_ids.py`,
  `tests/js/*`, `shared/references/design-systems.md`.
- **1c** `skills/visual-lesson/**`, `commands/als-lesson.md`, `evals/triggers.json`,
  `shared/references/grounding.md`, `shared/references/learning-science.md`, `CLAUDE.md`, `README.md`,
  `CHANGELOG.md`.
- **1d** `evals/lesson-bench/**` only.

An agent that needs a change in a file it does not own writes the request in its final report.

## Data contract (all new fields optional; existing lessons keep building)

### Envelope

| Field | Shape | Meaning |
|---|---|---|
| `coverage` | `[{ "source": "L3", "pages": "12-19", "skipped": [{ "pages": "14,17", "why": "agenda" }] }]` | The page range this lesson is responsible for. Every page in `pages` is cited by some slide's `src` for that source or listed in `skipped` with a reason. |
| `sources[].text` | string path | Optional path to the extracted text (`=== <stem> p.N ===` headers). Default lookup: `sources/text/<stem>.txt` beside the module, as `ALS extract --module` writes it. |
| `autoplaySec` | number | Honoured in `present` mode only. Ignored by the page, and a warning, in `learn` and `revise`. |

### Any slide

| Field | Shape | Meaning |
|---|---|---|
| `id` | `[a-z0-9-]+`, unique | Lets other slides refer to this one. |
| `resolves` | slide `id` | This slide states the answer to an opening question. The page shows the learner's saved guess beside it. |
| `alt` | string | One-line description of a visual for screen readers. When absent, the page builds one from `title` and `captions`. |

### `check` and `recall`

| Field | Shape | Meaning |
|---|---|---|
| `pre` | `true` | Opening question. The learner commits a guess (option, or typed text for `recall`); the page stores it and shows no right or wrong, no `explain`, no `answer`. Needs `id`, and exactly one later slide with `resolves` pointing at it. Does not count as retrieval practice. |
| `tests` | `["slide-id", …]` | Slides whose content this item tests. Each must come earlier and be visible at default depth. |
| `feedback` (`check`) | `[string, …]`, one per option | Why that option is right or wrong. Shown for the chosen option and for the key, after correct answers too. `explain` stays as the overall explanation. |

`recall` (not `pre`) shows an ungraded "My guess" text field before the reveal. No new data.

### `steps`

A row may carry `predict` (string): the question the learner answers, in an ungraded field, before that
row's `math` and `why` appear. The answer and reason show at once on the next press.

### `pitfall`

Existing `wrong`, `why`, `right`. New optional `ask` (string): asked after `wrong` is shown and flagged as
not right, before `why` appears. Order on the page: wrong belief, an explicit "This is not right" label,
`ask` with a guess field, `why`, `right`.

## Validator contract

- Every message: rule id, slide number and title, the offending words, a one-clause reason, a one-line
  valid example. Grouped by slide. Errors exit non-zero; warnings go to stderr.
- `ALS build --json` and `ALS validate --json` print `{ "errors": [...], "warnings": [...] }` with
  `rule`, `slide`, `title`, `field`, `found`, `why`, `fix`.
- `ALS build --partial` skips whole-lesson rules (slide count, summary present, coverage, retrieval
  spacing) so a first chunk of slides can be checked early.
- `ALS outline <file>` prints a read-only text view per slide (layout, title, `src`, visible text,
  retrieval position), for the reviewer and for graders.
- `ALS measure <html>` (phase 2b) drives the browser that `ALS pdf` uses and reports overflow, overlap,
  off-frame elements, contrast and font sizes from the DOM.
- Rule changes: the report's Validator table. Word floors become a warning for near-empty slides only.
  Structural quiz faults are errors; style faults are warnings. Grounding is checked against extracted
  text when it can be found; when it cannot, one warning says how to produce it.

## Template contract

The report's Lesson template table, plus:

- **Components follow shadcn/ui** (https://github.com/shadcn-ui/ui, "new-york" style): button, badge,
  card, input, switch, popover, progress, separator, tooltip, kbd, toggle group. Plain CSS in `base.css`
  on `theme.css` tokens; no framework, no hard-coded colours, logical properties only.
- **Pomodoro** in `core.js`, mounted on lesson, flashcards and trainer pages (not exam, not dashboard):
  a small status-bar control showing the remaining time; a popover with start, pause, reset and editable
  lengths (25 min focus, 5 min break, 15 min long break after 4 rounds); state stored as an end timestamp
  so it survives moving between pages; a quiet, non-blocking notice and an `aria-live="polite"` message
  when a phase ends; sound off by default; hidden in print and in Present view; never covers or locks
  content; off until the learner starts it. On a lesson page the break notice adds one line: "Before the
  break, say the last key point from memory."
- **Single-key shortcuts** can be switched off (persisted); the Pomodoro key respects the switch.

## Benchmark protocol (phases 3–5)

Fixtures in `evals/lesson-bench/fixtures/<name>/`: a telegraphic lecture PDF, a hidden `key.json` (ten
source-written questions with answers, the facts and numbers a lesson must carry, the terms the handout
leaves undefined, one planted trap), and a one-line student request.

For each fixture, a fresh Opus agent gets the request, the PDF and one plugin copy (old = commit
`0a91406`, new = working tree) and nothing else. Measured per run:

| Measure | How |
|---|---|
| First-attempt build pass, build attempts | the agent's transcript and its own log |
| Tokens, tool calls, wall time | the agent run's usage figures |
| Validator errors and warnings on the final file | the new validator, applied to both arms |
| Coverage and omissions | key questions answered from the lesson text alone by a grader that never sees the source |
| Value fidelity | every number and symbol in the lesson traced to the source or to a shown computation |
| Check quality | each `check` blind-solved from stem and options alone (a solvable item is a flaw) |
| Teaching structure | the reviewer's twelve yes/no items, each with a quoted line |
| Slide-design scorecard | the QA scorecard from the user's slide-design document, scored blind to the arm |
| Render | `ALS measure` errors |

Graders do not know which arm produced a lesson. A round passes when the new arm is at least as good on
every measure and better on coverage, value fidelity and cost. Anything worse is a finding to fix.

## Not in this round

- Colour-linking formula parts to diagram elements, callout leader lines, and a restricted `verify`
  evaluator (report P3, large): designed for, not built.
- A human study with a delayed post-test. The benchmark here measures the lesson, not learning.
- Trigger tests on every model tier run through real sessions: the trigger set is restructured and a
  runner is written; running it at scale is a separate, billed step.
