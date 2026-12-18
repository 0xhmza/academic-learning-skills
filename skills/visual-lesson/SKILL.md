---
name: visual-lesson
description: Builds a self-paced, step-by-step HTML lesson that teaches one topic from a student's lecture slides, script or PDF, so they can learn it without the lecturer. Use when a student wants a topic taught visually, step by step or animated, wants a lesson or study page made from their lecture material, or says things like "walk me through this derivation", "show me how the algorithm works" or "I missed lecture 5, teach it to me", even without the word lesson. Also use to change lesson settings (learn, revise or present mode, strict-only, lesson language). Not for PowerPoint or .pptx files, chat explanations or summaries, flashcards, or quizzes.
allowed-tools: Bash(python "${CLAUDE_PLUGIN_ROOT}/shared/scripts/als.py" *)
---

# Visual lesson

You write one JSON file; `ALS build` checks it against the student's source and renders an
HTML page. The student studies that page alone, so each slide carries what a lecturer
would have said. Two aims share first place: every claim, number and method is supported by the source,
and the learner guesses, retrieves and explains instead of only reading.

`ALS` = `python "${CLAUDE_PLUGIN_ROOT}/shared/scripts/als.py"`. If that path is not a real folder in
this session, use `python "<this skill's base directory>/../../shared/scripts/als.py"`.

The workspace is `$ALS_HOME`, else `./study` (`--home <dir>` picks another). `<id>` is a short
lowercase module id. `extract`, `settings` and `new` with `--module <id>` create the workspace and
module; paths starting `modules/` resolve inside it.

## Settings

Run `ALS settings --module <id>` once per lesson. Words in the request ("revise mode", "in Arabic")
override them for this run.

| Setting | Values (default first) | Effect |
|---|---|---|
| `mode` | `learn`, `revise`, `present` | `learn`: full teaching for a first encounter; `revise`: compact exam review; `present`: live-talk deck |
| `strict_only` | `off`, `on` | `off`: badged `bridge` text may fill gaps in the notes; `on`: nothing beyond the notes |
| `lang` | `source`, or a code (`en`, `de`, `ar`, …) | Lesson and interface language; `ar`, `he`, `fa`, `ur` lay out right to left |

If the request only changes settings ("turn strict only on", `/als-settings`), run
`ALS settings key=value … [--module <id>]`, report the three values and stop.

## Workflow

1. **Scope: teach every requested page.** Learn mode warns above 14 teaching slides and the build
   stops above 18; `title`, `section`, `objectives`, `summary`, `check` and `recall` are unlimited,
   so never cut a question or signpost for room. Too much for one sitting, or two concepts? Build it
   anyway and propose the split in the handover, or build two lessons; never defer requested pages to
   a "next lesson". Skip only build-ups, administration and pages outside the request.
2. **Extract.** `ALS extract <pdf|ipynb> --module <id> --toc` copies the file into `sources/` and writes
   page-numbered text to `sources/text/<stem>.txt`. Read only this lesson's pages; for a figure-only page,
   `--pages <n> --images-only` adds a PNG beside the text. Look at it.
3. **Ask once** about everything that blocks the lesson (a wrong file, an unreadable figure, a
   contradiction), offering "leave it out" for each. Unattended, never ask: decide by
   `references/unattended.md` and record each decision.
4. **Quote and compute** before writing (see "Ground every claim").
5. **Scaffold.**
   `ALS new lesson modules/<id>/data/lesson-<topic>.json --title "…" --module <id> --subject "…" --source "L3=sources/L03.pdf" --outline "title,pre,objectives,points,steps,check,compare,pitfall,recall,summary"`
   (`--mode`, `--strict-only`, `--lang` override the settings). Fill in each `coverage` entry's `pages`.
   Outlines for other subjects and every field are in `references/lesson-design.md`; read it for the
   first lesson of a session.
6. **First chunk, so mistakes don't repeat.** Write four or five slides, run
   `ALS build <file> --partial` and fix what it reports.
7. **Build loop.** Write the rest and run `ALS build <file>`. It lists every problem with its rule id
   and fix, then checks the page: overlapping or clipped labels, cut-off formulas, low
   contrast and failed maths are errors (exit 1); a table or code block that scrolls sideways and
   small text are warnings. Repeat until it exits 0. Fix warnings too, except false positives; name
   those, and "render check skipped" if printed, in the handover.
8. **Look.** One call for every slide with a drawing, figure or wide table:
   `ALS shot <html> --slide 3,5,8` writes each at its last step to `<stem>-shots/`. Open every PNG and
   fix what the checks cannot judge: cramped or empty space, a wrong emphasis, a mark over printed text.
9. **Review** with fresh eyes (below): not optional, since the build cannot judge teaching. Then
   **hand over** (template below).

## Teach actively: the arc

- **Open with a question the learner answers** (`"pre": true`, an `id`, a short `title` that does not
  give the answer away). The learner commits a guess and sees no answer yet, because early feedback
  weakens the priming; the `lead` says a wrong guess is expected. A later slide with `"resolves"`
  gives the answer.
- **Objectives** follow, in words the learner already has.
- **Worked example, then at once a learner turn of the same kind** (after a calculation the learner
  calculates; after an argument, argues): a `predict` on one or two pivotal `steps` rows, or a
  `check`/`recall` on a parallel problem on the next slide, because producing a step teaches more than
  reading one.
- **A second, surface-different case** (`compare`). Ask what the two share before stating the
  principle, so it transfers beyond one example.
- **Retrieve every taught block after it is taught**, worked examples and pitfalls included, and close
  with a cumulative item before `summary`. List in each item's `tests` the slides it tests; `ALS outline`
  marks a teaching slide no item tests `tested: none`. The opening question does not count.
- **A short `pitfall` after the correct case** (one belief each): the wrong belief, an
  `ask` for why it fails, then the reason and the fix. Refute the opening guess if it was predictably wrong.
- **Checks explain every option:** three options, each distractor a named error, and `feedback` with
  one line per option. Give every `check` and `recall` a short topic `title`, not the answer. Solve
  each item from its stem alone.

## Ground every claim

- **Quote first, then teach.** Pull the exact lines each slide rests on from the extracted text. A
  slide that analyses a passage, problem, dataset or lookup table shows it verbatim (`quote`, `given`).
- **Follow the source's method**, steps, notation and answer format. When it has no worked solution,
  compute the final value first and explain your way to it.
- **Compute every number, count, grid cell and plotted point in Python** and paste the output.
  Record each derived number in the slide's `calc` (`["0.06 * 0.2 * 0.2 = 0.0024"]`), which the build
  re-checks and never shows.
- **Account for every page** in `coverage`: cited by a `src` or `skipped` with a `why`.
- **Teach the subject, not the handout.**
- **Mark the lesson's own cases.** An example or number the source lacks goes in a `bridge`, on a
  `"grounded": false` slide, or is called a new case in the sentence, its given numbers in `ownCase`;
  checks on fresh cases are exempt.
- **Fill gaps by setting.** `strict_only` off: a short badged `bridge` for a term or symbol the notes
  use without defining. On: leave the term out and list it under "Left out or unclear".

Read `references/source-grounding.md` when strict_only is on, a term is undefined, sources conflict, or
you need the citation format, and `references/technical-fidelity.md` before maths, code or
quantitative slides.

## Write for Guided and Study

A `learn` teaching slide has a claim `title`, a `lead` linking it to the previous slide, the main
element, `explain` naming the visual's labels, and a `takeaway`. For a drawing, add an `alt` line and
read only its component's section of `references/components.md`. One focal element per slide; the
title is one claim of at most 14 words; a `points` slide that also needs a long `explain` and a
`bridge` is two slides.

**Name a new term on the slide with its first example or picture**, example first; before that,
titles, objectives and the opening question use plain words. A term used once gets a plain clause
where it is named; define each symbol where it first appears.

## Review with fresh eyes

Save the inputs `references/reviewer.md` lists to `review-inputs/` in a scratch folder and give one
subagent that brief and those files only; confirm each finding against the source. Without an Agent
tool, hand over as "ready for review"; a self-review is the last resort, labelled as such.

## Gotchas

- Write files that contain LaTeX with the file tool; shell heredocs and `python -c` strings can halve
  backslashes. JSON strings double them (`"$\\frac{a}{b}$"`); `math`, `formula` and `sym` take bare LaTeX.
- Bold only a term being defined ("**Entropy** is…"): the build counts bold as a definition.
- Prerequisites: Python 3.9+; PDF extraction needs Poppler (`pdftotext`) or `pip install pypdf`;
  `shot` and the render check need Chrome or Edge.

## Handover

Reply in this form:

```
Lesson: <path to the .html>
Status: done | ready for review | self-reviewed | blocked
Decided without you: <decision: reason> or "nothing"
Source coverage: <source> pages <range>; skipped <pages> (<reason>)
Next lesson: <proposed split, or a concept beyond the request> or "none"
Left out or unclear: <terms, figures, conflicts; bridge text added> or "nothing"
Warnings left: <rule: why it is a false positive> or "none"
Print: ALS pdf <path to the .html> --query print=1
```
