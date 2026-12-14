---
name: visual-lesson
description: Build a self-contained, animated, step-by-step HTML lesson from the student's own lecture slides or script so it can be studied without the lecturer. Use when a student wants a topic explained "visually", "step by step", "animated", "as a presentation", "slides", "walk me through the derivation", "show me how the algorithm works", wants lessons made from lecture slides or a script, or wants to switch lesson settings ("learn mode", "revise mode", "present mode", "strict only", "in Arabic"). Produces a themed, self-contained HTML lesson from JSON using a reusable template with assertion-evidence headlines, lead bridges, side-by-side prose explanations, labelled background bridges and analogies, progressive reveal, plots, grids, flows, trees, layers, bars, spotlighted lecture figures, line-by-line derivations, symbol-by-symbol formulas, code focus, transfer checks, study/present views, outline sidebar, RTL languages, and PDF print. Fail-closed build validation enforces standalone teaching quality.
---

# Visual lesson

A lesson is a compact JSON list of slides rendered by `shared/templates/lesson.html`. Write only the
JSON; `ALS build` validates pedagogical quality (fail-closed) and builds the self-contained HTML page.

**Toolkit.** `ALS` = `python "<this skill's base directory>/../../shared/scripts/als.py"`.
Before writing the first lesson in a session, read these three local references (all one level deep):
- `references/lesson-design.md` — presets, assertion-evidence, concreteness fading, layouts, checks.
- `references/grounding.md` — source citations, self-contained quoting, zero meta-reporting, tagged gap-bridging.
- `references/components.md` — visual components, spatial contiguity captions, anti-decorative-flowchart rule.

Do not read the HTML template, schema, or starter; `ALS new lesson --outline …` scaffolds valid
skeletons with every required teaching field in place.

## Standalone Study Beats Live-Talk Rules

The student studies this page alone, at their own pace. Unlike live talks (minimal text + spoken voice),
self-paced study requires permanent, structured prose on the page. Every teaching slide in `learn` mode
carries:

- **`title`**: a full-sentence claim (**Assertion-Evidence**), not a bare topic label.
- **`lead`**: 1–2 sentences bridging from the previous slide (renders on `definition`, `quote`, `check`, and `recall` too).
- **the main element**: concrete example, schematic visual, formal definition/formula, derivation, or comparison.
- **`explain`** (`about` on `code`, `body` on `text`): full-sentence tutor prose — what it means, why it holds, how to read exact labels in the visual, how it connects.
- **inline details**: `detail` on every `points` item, `why` on every mathematical `steps` row, substantive per-step `captions` directly beneath every stepped visual.
- **`takeaway`**: one anchor sentence to remember.

**Guided** mode (default) applies Mayer's Segmenting and Signaling principles: it reveals strictly one visual piece, bullet, or derivation step per press, softly dims previous elements so the active piece holds focus, shows per-step captions directly beneath visuals, and reveals the full `Explanation` and `Key point` (`takeaway`) on the closing `★ Summary` synthesis step (with on-demand peek keys `X` explanation, `I` intuition, `B` background). Press `V` to cycle **Guided → Study → Present** (**Study** shows everything side by side for reference/skimming; **Present** hides teaching prose for live speaking). Write for Guided + Study.

## Resolving the Grounding Paradox

University handouts are telegraphic — they expect a lecturer to fill spoken gaps. Stay faithful to the
course's notation, scope, and claims without stranding a solo reader (`references/grounding.md`):

1. **Self-contained quoting.** Whenever a slide analyses a passage, sentence, dataset, or problem from
   the material, show that exact excerpt verbatim on screen. Never debate unseen text.
2. **Zero meta-reporting.** Teach directly in second person ("you"). Never narrate the PDF ("the slide
   mentions…", "the slides name… without specifying…", "source example"). The build rejects meta-reporting.
3. **Tagged gap-bridging.** When a handout names a term or metric without explaining it:
   - Default (`strict_only=off`, `grounding: "bridged"`): cite `src` on every source slide and add a
     concise, badged `bridge` (`beyond your notes`) micro-explanation or `intuition` (`tutor's own`)
     analogy so a novice actually understands the term while seeing clearly what came beyond the notes.
   - Strict-only (`strict_only=on`, `grounding: "strict"`): never use `bridge` or `grounded: false`.
     Ask if interactive; in unattended runs, omit the unexplained term from the slides and list it under
     **Left out or unclear** in the handover.

## Three Presets (No Option Overload)

Run `ALS settings --module <id>` first. The student's wording in the request overrides saved settings
for that run only.

| Setting | Values (default first) | Effect |
|---|---|---|
| `lesson_mode` (`mode`) | `learn`, `revise`, `present` | **`learn`**: full standalone teaching (45+ words/slide, `lead` + `explain` + `detail` + `takeaway`, concreteness fading, checks every 4–5 slides, 10–15 slides). **`revise`**: compact exam review (20+ words/slide, frequent checks). **`present`**: live-talk deck (opens in Present view, prose floors off). |
| `lesson_strict_only` (`strict_only`) | `off`, `on` | **`off`**: source-cited (`bridged`) with badged `bridge`/`intuition` gap-fills. **`on`**: strict-only (`strict`), zero `bridge`/`grounded: false`. |
| `lesson_lang` (`lang`) | `source`, or code (`en`, `de`, `ar`, …) | Lesson text and interface language (`ar`/`he`/`fa`/`ur` mirror RTL automatically). |

**Settings mode** (`/als-settings`, "switch to revise mode", "turn strict only on"): run
`ALS settings [mode=… strict_only=… lang=…] [--module <id>]`, report the 3 active values, and stop.
Build nothing.

## Scope & Workflow

1. **Settings & single-idea scope.** Run `ALS settings --module <id>`. One lesson file = **one core
   concept (10–15 slides; hard cap 18)**. Split multi-concept lectures into separate lessons, list the
   planned lessons with their page ranges, and build the first one.
2. **Extract text cheaply.** `ALS extract <pdf> --module <id> --toc` writes page-numbered text and flags
   figure-only pages. Read only the `.txt` pages for this topic; render figure-only pages with
   `ALS extract <pdf> --pages <n> --images thin` and inspect the PNGs before referencing them.
3. **Clarify only blocking ambiguities.** If interactive and a file choice, unreadable figure, or
   contradiction blocks the lesson, collect all open points and ask once (always offering "leave it out").
   In unattended/batch runs, never emit dangling references or meta-reporting — bridge with a badged
   `bridge` (if `strict_only=off`) or omit and log under handover.
4. **Plan the arc before scaffolding.** For `learn` mode:
   - **Motivate & Activate**: concrete motivating problem + brief prior-knowledge prompt + `objectives`.
   - **Concreteness Fading**: concrete worked example (verbatim context) → stripped schematic visual →
     formal `definition`/`formula` → contrasting `pitfall`.
   - **Interpolated Transfer Checks**: a `check` or `recall` every 4–5 slides testing *transfer* on a
     fresh case using only concepts defined on earlier slides.
   - **Integrate**: `summary` tied back to the opening objectives.
5. **Scaffold.** `ALS new lesson modules/<id>/data/lesson-<topic>.json --title "…" --module <id> --subject "…" --source "L3=sources/L03.pdf" --outline "title,objectives,points,grid,definition,formula,steps,plot,pitfall,check,summary"` (add `--mode revise|present`, `--strict-only`, `--lang ar` as needed).
6. **Write the slides.** Replace skeleton placeholders slide by slide. Keep every LaTeX expression inside
   `$…$` (doubled backslashes in JSON: `"$\\frac{a}{b}$"`; bare LaTeX in `math`, `formula`, `sym`), and
   only define `macros` that are actually used in slides. Keep one consistent vector/matrix convention and
   valid indices across diagrams and equations. Choose components from `references/components.md` (use
   `rowLabels`/`colLabels` and `heat: true` on labeled matrices/weight grids; complete end-to-end `flow`
   pipelines; never draw decorative word-box flowcharts). For CS/ML/algorithmic lessons, include a short
   `code` slide bridging formulas to executable lines.
7. **Build (fail-closed gate).** Run `ALS build modules/<id>/data/lesson-<topic>.json`. The validator
   exits non-zero on: missing `lead`, missing `explain`/`about`, thin slides (`< 45` words in `learn`),
   bare `points` without `detail`, missing visual captions or step mismatches, mismatched grid
   `rowLabels`/`colLabels`, banned meta-reporting, unused `macros`, broken LaTeX, missing `src`,
   `> 18` slides, `steps` line/step references shifted by hidden `level` rows, or visible
   `objectives`/`summary`/`check`/`recall` citing terms introduced only on hidden deeper slides. It also
   warns on isolated `flow` nodes and giveaway-longest MCQ options. Fix every error and warning until exit
   code is `0` cleanly.
8. **Blind 5-check audit (pretend you do not have the PDF).** Read your JSON/HTML alone and verify:
   - **(a) Default-depth & prerequisite closure:** Can every `objectives` item, `check`, `recall`,
     `summary` anchor, and `"line N"` / `"step N"` reference be satisfied **at default depth** strictly
     from earlier visible slides? Never tag prerequisite slides or cited derivation steps as `level: "deep"`.
   - **(b) Conceptual, mathematical & notation fidelity:** Verify every concrete count, coordinate, and
     calculation on your own examples; keep one consistent vector/matrix convention and valid indices
     across diagrams and equations; never smuggle multi-stage or future-context effects into a single-step
     example without naming the stage boundary; state what simplified complexity/asymptotic formulas omit
     (e.g., projection costs alongside core ops, memory alongside compute).
   - **(c) Core mechanism completeness & depth:** Explain *why* each structural component exists (what breaks if
     simplified or removed), key invariances/equivariances and constraints (e.g., order-blindness,
     masking, boundary conditions, parameter sharing), full-object behavior after a 1-row concrete trace,
     pair tough or foundational mechanisms with an illuminating `intuition` analogy (badged `tutor's own`)
     and optional `more` deep-dive derivations (`E`), and — for CS/ML/algorithmic lessons — bridge equations
     to a concise `code` slide.
   - **(d) Visual quality, single-component pacing & spatial contiguity:** Does every visual show real data,
     math, architecture, or mechanism (no decorative word-box flows, no dangling unused branches), reveal
     **one logical component per step** (avoid bundling 3+ unrelated elements into one step), label matrix
     rows/columns directly (`rowLabels`/`colLabels`/`heat`), and pair step-linked `captions` with
     label-matched `explain`?
   - **(e) Assessment balance & slide focus:** Do `check` MCQs test transfer with balanced-length options
     (no giveaway longest choice) and diagnostic distractors? Does every bullet and slide avoid cramming
     3+ distinct mechanisms into one unillustrated list?
   Fix any failure and rebuild.
9. **Hand over** the output HTML path; keyboard controls (`→`/`Space` next, `←` back, `V` guided/study/present,
   `X` peek explanation, `I` intuition drawer, `B` background drawer, `A` all at once, `D` depth, `E` more
   detail, `T` outline, `Z` focus, `O` overview, `F` fullscreen);
   **source coverage** (pages used, pages skipped and why); and **left out or unclear** (including any
   badged `bridge` gap-fills added). PDF handout: `ALS pdf <out.html> --query print=1` (prints every depth
   level with all steps revealed; add `&depth=medium` or `&depth=brief` only if a filtered handout is wanted).
