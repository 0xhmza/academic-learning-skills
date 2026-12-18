# Lesson design

Read this when planning the first lesson of a session, choosing an outline, or writing a field you are
unsure of. The build reports every rule it enforces with its fix, so this file covers judgement.

**Contents:** Envelope · Slide fields · What the evidence supports, and how far · Content rules ·
`intuition`: optional, with a fixed shape · `check` items and feedback · `pitfall`: a three-part
refutation · "Meet the parts" slide · Layouts · Subject patterns and outlines · Depth · Before and after

## Envelope

```json
{
  "als": "1", "kind": "lesson",
  "title": "Eigenvalues and eigenvectors", "module": "la2", "subject": "Linear algebra",
  "mode": "learn", "grounding": "bridged", "lang": "en",
  "sources": [{ "id": "L7", "title": "Lecture 7", "file": "sources/L07.pdf" }],
  "coverage": [{ "source": "L7", "pages": "3-11", "skipped": [{ "pages": "4", "why": "agenda" }] }],
  "macros": { "\\R": "\\mathbb{R}" },
  "slides": []
}
```

- `mode` and `grounding` come from the scaffold: `grounding` is `"strict"` when strict_only is on and
  `"bridged"` otherwise. Leave out the older `depth` and `explain` keys; the mode sets them.
- `coverage`: the page range this lesson is responsible for; each page is cited by a slide's `src` or
  listed in `skipped` with a reason, so omissions are visible.
- `sources[].text`: optional path to the extracted text; by default the build looks for
  `sources/text/<stem>.txt` beside the module, as `ALS extract --module` writes it.
- `macros`: shorthands for expressions repeated three or more times; each must be used on a slide.
- `lang`: `ar`, `he`, `fa`, `ur` lay the page out right to left; maths, code and drawings stay left to right.
  Write a unit inside the maths (`$\sigma = 6\,\text{mL}$`), not after it, so the line's direction
  cannot separate it from its number.
- `autoplaySec`: seconds per step for unattended playback; honoured only in `present` mode (Present view).
- Rich text: `**bold**`, `*italic*`, `` `code` ``, links, `- lists`, `$inline$`, `$$display$$`. JSON
  doubles backslashes (`"$\\frac{a}{b}$"`); `math`, `formula` and `sym` take bare LaTeX.

## Slide fields

| Field | Where it shows | How to write it in `learn` |
|---|---|---|
| `title` | heading | the claim as one sentence ("An eigenvector keeps its direction under $A$"), not a topic label. On `check` and `recall`: a short topic name that does not give the answer away; it shows only in the outline and slide list. On `quote` and `definition` it is the visible heading |
| `lead` | under the heading | one or two sentences linking the previous slide to this claim with a connective |
| `explain` | tutor panel beside the visual | meaning, reason and connections, naming the labels shown (`about` on `code`, `body` on `text`) |
| `takeaway` | anchor line at the end of the slide | the consequence or the thing to remember, never the title's claim again, which the reader has just read |
| `bridge` | side panel, badged "beyond your notes" | one to three sentences defining a term the notes use without defining (strict_only off only) |
| `intuition` | drawer, badged "tutor's own" | optional analogy in the shape below |
| `more` | on demand | a deeper derivation or edge case for curious readers |
| `notes` | on demand | presenter cues as one string; essential prose belongs on the slide. On `plot` slides `notes` is instead the list of figure annotations (`components.md`) |
| `src` | provenance badge | source id plus locator, e.g. `"L7 p.5"` |
| `level` | depth filter | `"deep"` hides an optional extension at default depth |
| `id` | not shown | `[a-z0-9-]+`, unique; lets `resolves` and `tests` refer to the slide |
| `resolves` | the saved opening guess beside the answer | id of the `pre` question this slide answers |
| `alt` | screen readers | one line on what the visual shows and its point |
| `calc` | never shown | `"<expression> = <value>"` lines the build re-evaluates, for every derived number (`technical-fidelity.md`) |

Per layout: `pre` and `tests` on `check` and `recall`; `feedback` on `check`; `predict` on `steps` rows;
`ask` on `pitfall`. On `code`, `explain` is the list of per-step line comments and `about` the prose.

## What the evidence supports, and how far

Most of these effects were measured in narrated, system-paced lessons and are smaller when the learner
sets the pace, so treat them as defaults. Stepping, captions and cues pay off where parts interact
(mechanisms, derivations, multi-part diagrams); for simple material their benefit fades, so a short
definition or list can appear in one or two steps.

1. **Question and purpose first.** The opening question (see the arc in `SKILL.md`) and `objectives`
   tell the learner what to look for; `section` slides signpost lessons longer than about ten slides.
2. **Claim headlines.** The title states what the slide shows, so a reader skimming titles gets the
   argument. Topic label: "Eigenvalues". Claim: "An eigenvector keeps its direction under $A$".
3. **Words next to what they describe.** Captions sit under the visual and `explain` names its labels,
   so the reader does not hunt between columns.
4. **Start from a representation the learner can read.** Concrete and formal share labels on the same
   slide, and every labelled part of the concrete case reappears in the formal step. Leave out
   decorative detail. In the sciences, treat observation, model and symbol as complementary views.
   Formal first is fine when the notation is already familiar.
5. **Keep to the objective.** Optional depth goes in `more` or `bridge` and stays relevant, because
   print expands every drawer and tangents cost as much on a self-paced page as in a lecture.
6. **Retrieval after each chunk: a near item first, then a new case**, because transfer builds on
   first getting the near case right.
7. **The learner sets the pace; the lesson sets order and default depth.** Full support is the
   default; views that show less are the learner's choice.

## Content rules

- **Captions add.** Name what this step adds in a short clause using the figure's labels, then the
  reason or consequence; the whole-figure description belongs in `alt`, since restating a figure the
  reader can already see costs reading time.
- **`lead` links** with a connective ("Because…", "So…", "But…"), since explicit links carry much of
  what makes an explanation easy to follow.
- **`why` goes on rows where a principle is applied**, not on routine algebra: a `steps` slide with
  maths needs at least one such row, not a `why` on every row. Turn one or two of them per derivation
  into a `predict`, since producing the reason teaches more than reading it. In an argument every
  premise row says where it comes from or why it holds, since an unsupported premise cannot be judged.
- **A `predict` row takes two presses.** First the learner sees the row's `text`, the `predict` prompt
  and a one-line answer field; the next press reveals `math` and `why`. So `text` sets up the step
  without its result, `predict` asks, and `math` or `why` (at least one) is the answer: "Multiply the
  three local derivatives: the result is −0.0168" leaks it; "Multiply the three local derivatives",
  with $-0.0168$ in `math`, does not.
- **`compare` asks what changes together and why**, and states the principle after the comparison.
- **Prompts ask for something the learner can do on the page** (predict, choose, explain), rather than
  "imagine this, then look at the figure".
- **`points` use full sentences**, about four items, each `detail` adding a reason or an example.
- **Objectives say what the learner will be able to do, in words they already have**, because a row
  of new terms ("TTX, lidocaine, TEA, hyperkalaemia") means nothing before they are taught. Write
  "predict how blocking one channel changes the spike", not "explain TTX, TEA and lidocaine"; "fill in
  the table of best scores and remember where each came from", not "fill every cell of the trellis with
  its back-pointer". The term may follow in brackets once it has been taught. Each
  part of each objective is tested by a later item whose `tests` lists the slide that teaches it; the
  opening question does not count, and the build cannot check the match, so check it yourself.
- **Name a term where its first instance is.** A new term first appears on the slide that shows its
  first example or picture: the example first, then the name ("this table of best scores is a
  **trellis**"). Until then the subtitle, title, objectives, opening question and earlier slides use
  plain words ("a table of best scores"), not the name. A recursion is named ("dynamic programming", "optimal
  substructure") after the first worked cell, not before it. A term the lesson will not use again is
  explained in passing in plain words or left out; a term the lecture uses and the exam may ask for
  ("delayed rectifier") is kept, with one plain clause of explanation where it is named. A term with
  no example at all ("use-dependent") needs one or goes; a term named once and never explained fails.
- **Define each term and symbol at first use**, next to what it refers to, on a `definition` slide or
  in a defining sentence with the term in bold ("**Entropy** is…", "this is called **entropy**"). A
  symbol or operator ($\arg\max$, $\Phi$) is read out in words where it first appears. The build reads
  bold as "defined here", so bold is not for emphasising jargon that is not being defined.
- **One focal element per slide.** Questions do not count against the slide budget, so there is no
  reason to merge two ideas (a cost and a space bound) onto one slide. The title is one claim of at
  most 14 words, not two joined by "and" or "but": the second claim is the next slide or the
  takeaway. A slide whose visible text, its `bridge` and `takeaway` included, passes about 320 words
  is split, or its side detail moves into `more`; a `points` slide that also needs a long `explain`
  and a `bridge` is two slides. The build warns on both lengths.
- **The drawing shows the claim's contrast itself**: both states, or a step that moves the line, not
  only the starting state with the change in the text (a plot for "smaller α raises β" draws both α).
- **A table the learner looks values up in is on the page**: show it, or quote the rows the lesson
  needs (`table` or `given`), rather than telling the reader to use a $\Phi$ table they cannot see.
  The rows shown cover every value any slide or question uses, plus one neighbour on each side.
- **The learner turn follows the worked example directly and is of the same kind**: a `predict` row
  on that slide or a `check`/`recall` on the very next slide, not after another teaching slide. After
  a worked calculation the learner calculates; after a worked argument the learner argues, rather
  than recalling a concept. A `predict` answer box is
  one line, so it costs no height.
- **Every teaching slide is tested later.** Before the final build, list each teaching slide and the
  item whose `tests` names it; every worked example and every `pitfall` must be on that list (a check
  on the misconception the pitfall refutes). `ALS outline` prints `tested: …` on each teaching slide
  (`tested: none` when no item tests it), and the build warns (`L-TST-2`) on an untested pitfall or
  worked example.
- **A text-only slide is fine** for definitions, quotations and proofs.
- **Digits:** European digits in maths, code and plots, and one digit family across the lesson. A
  space may separate thousands ("20 000"); the page keeps such a number on one line and in order in
  Arabic.
- **Sub-goal labels** (short headings over groups of steps) are optional.

## `intuition`: optional, with a fixed shape

Add an analogy only where it clearly helps, because generated analogies often contain a wrong mapping,
and an incomplete one can plant a misconception while raising confidence. The reviewer checks each one.

- One aspect of the concept, named.
- Each element of the familiar situation maps to exactly one element of the concept.
- One sentence on where the analogy stops.
- Shown beside the explanation, not in place of it.
- Followed by an item on a part the analogy does not cover.

> "An eigenvector is like the axle of a spinning wheel, for one aspect only: which direction survives.
> The wheel is the matrix $A$; the axle is the eigenvector $\mathbf v$; how far the axle is pushed along
> itself is $\lambda$. It stops there: a wheel only rotates, while $A$ can also stretch, shear or flip."

## `check` items and feedback

- **Three options by default** (the key and two distractors); four when a fourth common error exists.
  Each distractor is an error students actually make, named in its feedback.
- **`feedback`**: one string per option, in option order: why the key is right, and for each
  distractor the error it reflects and why it fails. The page shows the chosen option's and the key's
  feedback, after correct answers too. `explain` stays as the overall explanation.
- "None of the above" only as a distractor; no "all of the above".
- Keep the key no longer than every distractor, put numeric options in order, and vary the key's position.
- Test what was taught, near case first; list the taught slides in `tests`. The item is not
  answerable from its own `lead` or wording. Three cues give a key away to a learner who knows
  nothing: the key is the only option that repeats the stem's own phrase, the key joins two other
  options ("both shrink and zero"), or the key is the one hedged option between two absolute ones.
  Give every distractor the same share of the stem's words and the same degree of certainty.
- **Mostly application.** At most a third of the checks only ask the learner to recognise a fact a
  slide stated; the rest apply the idea to a case not shown before.
- **Keep the running example to the end.** When a later check needs different numbers, change the
  numbers of the same case (the 8 mM patient at 12 mM) rather than switching to an unrelated one, so
  each item builds on what the learner already pictures.
- Exceptions: a `pre` item shows no feedback; a `predict` row reveals the answer and the reason at once,
  so use it only where the learner has a basis to predict.

```json
{ "layout": "check", "id": "ev-check-1", "tests": ["ev-def"], "title": "Spotting an eigenvector",
  "lead": "Apply the definition to a matrix you have not seen.",
  "question": "For $A = \\begin{pmatrix} 2 & 0 \\\\ 0 & 3 \\end{pmatrix}$, which vector is an eigenvector?",
  "options": ["$(1, 1)$", "$(0, 1)$", "$(0, 0)$"],
  "answer": 1,
  "feedback": [
    "$A(1,1) = (2,3)$ is not a multiple of $(1,1)$: equal scaling in every direction is assumed.",
    "$A(0,1) = (0,3) = 3\\,(0,1)$: the direction is kept and scaled by $\\lambda = 3$.",
    "$A\\mathbf 0 = \\lambda\\mathbf 0$ for every $\\lambda$: the zero vector is excluded by definition."
  ],
  "explain": "Multiply each candidate by $A$ and ask whether the result lies on the same line.",
  "src": "L7 p.5" }
```

## `pitfall`: a three-part refutation

One discrete belief, placed after the correct case, so the learner already holds the right model.

1. `wrong`: the belief in one sentence, as a student would say it. The page labels it as not right.
2. `ask`: why does it fail? The learner answers before the reason appears.
3. `why` then `right`: the reason, and the correct statement.

Show the wrong belief failing on a concrete case, where following it gives a different answer from
the right rule; a case on which both agree refutes nothing. If the source's example cannot show the
difference, use a new case and mark it as the lesson's own.

Keep it short: one belief per pitfall and at most two per lesson. Where the opening guess was
predictably wrong, refute that guess.

```json
{ "layout": "pitfall", "id": "heavier-faster",
  "title": "Mass does not set the speed of a falling ball",
  "lead": "So the opening guess, that the heavier ball wins, can now be tested against $a = F/m$.",
  "wrong": "The 2 kg ball lands first because heavier objects fall faster.",
  "ask": "Twice the mass means twice the pull. Why does it not mean twice the acceleration?",
  "why": "Twice the mass also needs twice the force for the same acceleration, so $a = F/m = g$ for both.",
  "right": "Without air resistance both balls fall with $g \\approx 9.81\\,\\mathrm{m/s^2}$ and land together.",
  "explain": "The belief feels right because a heavier ball is pulled harder. The pull and the resistance to speeding up both grow with mass, so they cancel in $a = F/m$. Air resistance is what makes a feather slow, not its small mass.",
  "src": "P2 p.6" }
```

## "Meet the parts" slide

Before a mechanism with about four or more new interacting parts or symbols, one short slide names each
part and what it does on its own (`formula` with `parts`, or `points`), so the mechanism slide can focus
on how they interact. It helps novices on high-interactivity material; keep it at default depth and
skip it when the parts are already familiar.

## Layouts

Choose the form from the content's shape, since the form tells the reader how to read it: two things
compared on the same attributes go in a `table` or `compare`; factors with a direction and a reason go
in a `table` (factor, direction, why); a process goes in `flow` or `steps`. Bullets are for parallel
points that are none of these.

| Layout | Key fields | One press reveals | Use for |
|---|---|---|---|
| `title` | `title`, `subtitle`, `kicker` | – | opening |
| `objectives` | `points[]` | all at once | two to four capabilities ("you can…") |
| `section` | `number`, `title`, `lead` | – | a new part of a longer lesson |
| `points` | `points[]` of `{text, detail}` | a point with its detail (up to four short points without `detail` appear at once) | a structured argument |
| `text` | `body` | – | prose argument, close reading |
| `definition` | `term`, `definition`, `example`, `kind` | the example | definitions, theorems |
| `formula` | `formula`, `parts[]` of `{sym, means}`, `note` | a symbol | an equation unpacked symbol by symbol |
| `steps` | `given`, `steps[]` of `{text, math, why, predict, level}`, `result` | a row | derivations, proofs, worked examples |
| `table` | `columns[]`, `rows[][]` | a row | multi-attribute comparisons |
| `compare` | `columns[]` of `{heading, text, points[]}` | a column | two or three cases side by side |
| `timeline` | `events[]` of `{when, what, detail}` | an event | historical or causal order |
| `code` | `lang`, `code`, `highlight[][]`, `explain[]`, `about` | highlighted lines | algorithms tied to the maths |
| `quote` | `quote`, `by`, `comment` | – | a verbatim passage or theorem wording |
| `pitfall` | `wrong`, `ask`, `why`, `right` | the next part | one refuted misconception |
| `recall` | `question`, `answer`, `pre`, `tests` | the answer | opening guess, "why" or "what if" |
| `check` | `question`, `options[]`, `answer`, `feedback[]`, `explain`, `pre`, `tests` | answer and feedback | multiple choice with explained options |
| `summary` | `points[]` | all at once | closing synthesis, after the cumulative item |
| `plot`, `flow`, `grid`, `layers`, `tree`, `bars`, `figure`, `diagram` | see `components.md` | a visual step and caption | drawings |

## Subject patterns and outlines

Pass the outline to `ALS new lesson --outline`. The token `pre` writes the opening question (a `check`
with `"pre": true` and an `id`); the first `steps` slide after it, else the next teaching slide, gets
`"resolves"`. Move `resolves` by hand if another slide answers the question. To open with a free-text
guess instead, change the `pre` slide's layout to `recall` with `question` and `answer`. The page-header
`subtitle` and the title slide come before the question, so they must not answer it either.

| Subject | Arc | `--outline` |
|---|---|---|
| Maths, physics | question → objectives → worked example → learner turn → definition, formula → second case → pitfall → cumulative check | `title,pre,objectives,steps,check,definition,formula,compare,pitfall,check,summary` |
| Computing, algorithms | question on a small input → objectives → trace on numbers → mechanism → code → second input → pitfall → check | `title,pre,objectives,grid,recall,flow,code,compare,pitfall,check,summary` |
| Biology, medicine | puzzle → objectives → structure → process → normal against pathology → pitfall → check | `title,pre,objectives,figure,flow,check,compare,pitfall,check,summary` |
| Humanities, law | question on a passage → objectives → verbatim passage → close reading → argument → objection and reply → check | `title,pre,objectives,quote,text,steps,check,compare,pitfall,check,summary` |
| Economics | question on a case → objectives → case → model (curves) → definition → worked application → check | `title,pre,objectives,quote,plot,definition,steps,recall,compare,pitfall,check,summary` |

**Quantitative lessons** (maths, physics, statistics, economics, algorithms): work one concrete case
with numbers first, then state the general formula or recursion in the same labels. Introduce its
symbols one or two at a time on that case, rather than several new terms in one formula before any
example. In the outlines above, the first `steps`, `grid` or `plot` is that case.

**Humanities lessons**: when the handout restates or simplifies an author (a numbered premise list
P1–P5, a modern label), say whose wording it is ("your lecturer's reconstruction of Hume") and keep
the author's own words in a `quote`, so the learner does not cite the reconstruction as the original.

**Scope.** These outlines hold five or six teaching slides; a full lesson usually lands at 10–14. Only
teaching slides count: learn mode warns above 14 and the build stops above 18. `title`, `section`,
`objectives`, `summary`, `check` and `recall` are unlimited, so never drop a question or a `section`
slide to make room. Teach every page the student asked for. When the range holds two concepts (say, the
definition of a test and then its power) or more than one sitting, build all of it and propose the split
in the handover, or build two lessons that together cover the range; never mark requested pages
`skipped` to stay under a count. Skip only build-ups, administration and pages outside the request.

## Depth

- `"level": "deep"` marks one to three self-contained extensions (history, an optional proof, an extra
  case). Prerequisites, derivation rows cited by number, and anything an objective, check or summary
  relies on stay at default depth; the build reports a dependency on a hidden slide.
- `ALS pdf <out.html> --query print=1` prints every level with all steps shown; add `&depth=medium` for
  a filtered handout.

## Before and after

Before (a topic label, bare bullets, sentences about the handout):

```json
{ "layout": "points", "title": "Eigenvalues",
  "points": ["Av = λv", "v ≠ 0", "det(A − λI) = 0"],
  "explain": "The lecture slide lists the eigenvalue equations.", "src": "L7 p.5" }
```

After (a claim, a linking lead, details that give reasons, direct teaching, a takeaway):

```json
{ "layout": "points", "id": "ev-def",
  "title": "An eigenvector keeps its direction under $A$",
  "lead": "Most vectors turn when you multiply them by a matrix, so the few that do not reveal how the matrix acts.",
  "points": [
    { "text": "$A\\mathbf v = \\lambda\\mathbf v$",
      "detail": "Multiplying $\\mathbf v$ by $A$ returns the same direction scaled by $\\lambda$." },
    { "text": "$\\mathbf v \\neq \\mathbf 0$",
      "detail": "The zero vector satisfies the equation for every $\\lambda$, so it tells you nothing about $A$." },
    { "text": "$\\det(A - \\lambda I) = 0$",
      "detail": "Rewriting as $(A - \\lambda I)\\mathbf v = \\mathbf 0$ shows a non-zero $\\mathbf v$ exists only when $A - \\lambda I$ is singular." }
  ],
  "explain": "Read the three lines as one chain: the scaling equation, the excluded zero vector, and the homogeneous system. In practice you solve $\\det(A - \\lambda I) = 0$ for $\\lambda$ first, then substitute each $\\lambda$ to find its directions $\\mathbf v$.",
  "takeaway": "Find eigenvalues from $\\det(A - \\lambda I) = 0$, then eigenvectors from $(A - \\lambda I)\\mathbf v = \\mathbf 0$.",
  "src": "L7 p.5" }
```
