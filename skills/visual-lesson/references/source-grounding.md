# Source grounding for visual lessons

The single home of the grounding rules for this skill. Read it when strict_only is on, when the notes
use a term they never define, when sources conflict or look wrong, or when you need the citation and
coverage formats.

## Contents

- Why grounding comes first
- Quote first, then teach
- Follow the source's method
- Teach the subject, not the handout
- Gaps in the notes
- The lesson's own examples and numbers
- Coverage ledger
- Citations
- What the build checks
- Conflicts and errors in the source
- Interactive and unattended runs

## Why grounding comes first

University handouts are telegraphic: they expect a lecturer to fill the gaps aloud. The lesson has to
fill them without drifting from the course, because one wrong central rule undoes most of what a lesson
teaches, and generated lessons fail mostly by leaving content out or getting specifics wrong, not by
looking bad. Verified content and active teaching therefore share first priority.

## Quote first, then teach

1. Before writing a slide, copy the exact lines it rests on from the extracted text
   (`sources/text/<stem>.txt`, pages marked `=== <stem> p.N ===`).
2. Write the slide from those lines; a claim with no supporting line is either cut, marked as a
   badged `bridge` (strict_only off), or listed under "Left out or unclear".
3. When a slide analyses a passage, example sentence, dataset, theorem wording or problem statement,
   show it verbatim on the slide (`quote`, `given`, `example`, `body`) before discussing it, so the
   reader sees exactly what is being discussed.

## Follow the source's method

- Use the lecture's worked solution, its order of steps, its notation and its answer format when it has
  one, so what the student practises matches what they will be assessed on.
- When the source gives no solution, compute the final value first (in Python, for anything numeric)
  and write the explanation to reach it.
- Keep the lecturer's symbols and names even when another convention is more common; mention the
  common alternative once if it helps the student read other texts.
- When the source restates or simplifies an author (a numbered reconstruction such as premises
  P1–P5, a modern label), say whose wording it is ("your lecturer's reconstruction of Hume's
  argument", not "Hume's argument") and keep the author's own words in a `quote`.

## Teach the subject, not the handout

Write in the second person and the present tense about the subject itself. Sentences that report what
the material says, shows or omits fail the build, because they leave the reader with a description of
a document instead of an explanation. Pointers inside the lesson ("as the next slide shows", "the curve
from the worked example") are fine: only sentences about the handout count as reporting. The build
catches the common wordings, not all of them: "the lecture runs one pass on a tiny network", "the
notebook prints the mapping" and "read off the architecture figure" (a figure the lesson does not
show) are the same fault. Name the thing itself ("this network", "the model's class mapping"), and
show or redraw any figure a step depends on.

| Reports on the handout | Teaches the subject |
|---|---|
| "The motivation slide mentions that language is ambiguous." | "One sentence can carry two meanings, depending on how you group its words." |
| "The slides name Cohen's kappa but do not give its formula." | Teach chance-corrected agreement directly; put a one-sentence definition of $\kappa$ in a `bridge` (or leave it out under strict_only). |
| "As quoted on the slide, the source example shows…" | "Compare 'I ate pizza with friends' with 'I ate pizza with olives': …" |

## Gaps in the notes

When the notes use a term, symbol or result without explaining it:

- **strict_only off** (envelope `"grounding": "bridged"`): every slide built on the course cites `src`.
  Fill the gap with the smallest badged addition that makes the cited page intelligible:
  - `bridge` on any slide: one to three sentences, shown under "Background" with the badge "beyond
    your notes";
  - `intuition`: an analogy in the shape given in `lesson-design.md`, badged "tutor's own";
  - `"grounded": false` on a whole slide, rarely: only when a full prerequisite slide is needed; it is
    badged and exempt from `src`.
  Additions explain; they do not add course claims, exam policies or new notation. A standard
  definition of a symbol the notes leave undefined ($R$, $T$, $F$, $V_m$) is a gap-fill too: put it in a
  `bridge`, or mark it in its clause ("a standard definition, not in your notes").
- **strict_only on** (envelope `"grounding": "strict"`): the build rejects `bridge` and
  `"grounded": false`. Explaining what the cited page already states (its meaning, its reasons, how to
  read a formula or graph, the algebra between two printed lines) is still expected. A term the notes
  never explain is left out of the slides and listed under "Left out or unclear" in the handover.

## The lesson's own examples and numbers

An example, number, estimate or case that the source does not contain (a second case invented for a
comparison, an illustrative value, a made-up dataset) is the lesson's own, even on a slide whose other
content cites the source. A `src` on that slide would tell the student the course says it. Mark it in
one of three ways:

- in badged `bridge` text (strict_only off);
- on a slide with `"grounded": false` when the whole slide is the new case (strict_only off);
- in the sentence itself, in either setting: "A new case, not from your notes: a 3 kg ball…".

Mark a case once, in the sentence that introduces it; later slides call it by name ("the 3 kg
ball"), because a repeated "not from your notes" reads as talk about the handout.

`check` and `recall` items on fresh cases are exempt: a practice question is expected to be new.
Name the case and its given numbers in the slide's `ownCase` (`"ownCase": "made-up logits 1.8, 2.9
and -0.4"`): one line, never shown, that lets the number check accept those inputs on this slide and
later ones. Every value derived from them still needs a `steps` row or a `calc` line, and the slide's
text still marks the case as the lesson's own. Numbers in a sentence that marks a new case ("a new
case", "not from your notes", "made-up", "hypothetical") count as its inputs up to a consequence word
("so", "which gives"); "Take H = 2 …" alone is not a marker. Never restate an input as a calc line
(`2.9 = 2.9`); name it in `ownCase`.

## Coverage ledger

The envelope's `coverage` names the page range the lesson is responsible for, per source:

```json
"coverage": [
  { "source": "L3", "pages": "12-19", "skipped": [{ "pages": "14,17", "why": "agenda and exercise sheet" }] }
]
```

- Every page in `pages` is cited by at least one slide's `src` for that source, or listed in `skipped`
  with a reason. A page that is neither fails the build, so omissions surface before the student finds
  them.
- `ALS new lesson --source …` writes one entry per source with `"pages": ""`; the build rejects an
  empty range, so fill it in before the first build.
- Good reasons to skip: agenda, title or repeat slides, build-up slides that a later page shows
  complete, administrative notes, pages outside the request. Never skip a requested content page to
  stay under a slide count: build it and propose a split in the handover, or build two lessons whose
  `pages` together cover the range.
- Spread attention across the range: the build warns when cited pages cluster at the end, a common
  bias in generated summaries.

## Citations

List each source in `sources` and cite with `"src": "<id> <locator>"`:

- PDF page: `"L3 p.12"`, a range `"L3 p.12-14"`, several sources `"L3 p.5; T p.88"`.
- Slide numbers printed on the slides (`"L3 s.12"`) only when they match the PDF pages; otherwise use
  the PDF page, which is what the extracted text and the checks use.
- Script or textbook: `"Script p.44"`, `"T ch.4 p.88"`.
- A Jupyter notebook is extracted the same way (`ALS extract <file>.ipynb --module <id>`): one page per
  cell, with code and saved outputs, so cite cell N as `p.N`.
- Cite every content slide; `title`, `section`, `summary` and `"grounded": false` slides need no `src`.
- Locators, quotes and DOIs come only from the material in front of you; when a locator is unknown,
  leave it out rather than guess.

## What the build checks

When it finds the extracted text, `ALS build` resolves every `src` locator to a real page, fuzzy-matches
each `quote` against the cited pages and shows the nearest match when one fails, and warns on numbers
that appear on none of the cited pages and come from no computation shown in a `steps` row or a `calc`
line. A cited page with almost no text (a figure page) cannot be checked for numbers (`L-SRC-6`);
`--images-only` renders it at 1600 px on the long side, readable for figures, so no other rendering is
needed.
When the extracted text's file name differs from the PDF named in `sources[].file`, name it in
`sources[].text`, or the build may guess or miss it.
When it cannot find the text, one `L-SRC-0` warning says how to produce it; `ALS extract <pdf> --module
<id>` puts the text where the build looks.
A number you computed yourself goes in a `steps` row or the slide's `calc`, so the check can trace it.

## Conflicts and errors in the source

If two sources disagree, or a line looks wrong (a sign error, a mislabelled axis), say so on the slide
in one sentence ("the lecture labels this overfitting; the textbook term is degradation"), cite both
locations, and teach the version the course uses for assessment when that is
clear. Report the conflict under "Left out or unclear".

## Interactive and unattended runs

- **Interactive:** read the relevant pages first, collect everything that blocks the lesson (wrong file
  or version, a figure unreadable even as a PNG, contradictory formulas) and ask once with concrete
  options, with "leave it out" among them. Settings already resolved by `ALS settings` are not asked.
- **Unattended, or "don't ask":** apply the gap rule for the current strict_only setting, avoid
  placeholders and dangling references, and record every decision in the handover.
