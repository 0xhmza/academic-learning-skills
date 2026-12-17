# Lesson benchmark fixtures

Inputs for benchmarking the visual-lesson skill: each fixture is a realistic, telegraphic lecture
handout as a PDF, a one-line student request, and a hidden answer key that lets graders check a
generated lesson without trusting the lesson. The protocol (arms, measures, pass rule) is in
`reports/Visual lesson implementation plan.md`, section "Benchmark protocol".

> **`key.json` must never be shown to the agent that writes the lesson.** Give the generating agent
> only `slides.pdf` and `request.txt` (copy them to a fresh folder; do not point it at this folder).
> `slides.html`, `compute.py` and `figures/` would also leak the answers or the trap.

## Fixtures

| Folder | Course and topic | Pages | Target range | What makes it hard | Trap (in `key.json`) |
|---|---|---|---|---|---|
| `viterbi-hmm` | LING 342: Viterbi decoding of an HMM | 20 | 4-16 | numeric trellis the handout leaves unfinished; grid + flow + code | transition matrix written to-by-from (columns sum to 1), states 0-indexed (p. 5-6) |
| `hume-induction` | PHIL 214: Hume's problem of induction | 18 | 4-15 | argument structure; exact quotations from the *Enquiry*; undefined terms | the handout never says Hume wanted induction abandoned (p. 12) |
| `action-potential` | PHYS 2110: the action potential, voltage-gated channels | 20 | 4-17 | three figure-only pages (raster images, no extractable text); units; phases | threshold (-55 mV) appears only as an axis label in Fig. 5.1 (p. 6) |
| `p-values-ar` | STAT 1020: p-values, α, Type I/II errors | 20 | 5-16 | misconception-rich; worked z-test; lesson must be in Arabic (RTL, maths LTR) | p. 9 states "p = 0.04 means a 4% probability that H0 is true", contradicting p. 7 |

Each handout has a title page, an agenda, at least one page on a different topic before and after
the target range, and one build-up pair (a page that repeats the previous one plus a line), which
`als.py extract` merges.

## Files per fixture

- `slides.html`: the handout source (one `<section>` per 13.33 in × 7.5 in landscape page, a page
  number on each page, no external fonts, scripts or images). Original writing.
- `slides.pdf`: printed from `slides.html` with headless Chrome/Edge.
- `request.txt`: what the student types.
- `key.json` (hidden): `topic`, `pages`, `page_roles`, ten `questions` (`fact`, `value`, `reason`,
  `apply`), `must_have`, `computed` (numeric fixtures), `undefined_terms`, `verbatim` (Hume),
  `trap`, `misconceptions`; plus `total_pages` and `build_up_pages`, which the build script checks.
- `compute.py` (numeric fixtures): produces `key.json["computed"]` exactly, and cross-checks the
  handout: the numbers it prints are right, the numbers it must not give away are absent, and (for
  `viterbi-hmm`) the handout's own code returns the same path.
- `figures/` (`action-potential`): SVG sources and the PNGs rendered from them; the PDF pages show
  only the PNG, so `pdftotext` returns nothing but the page number.

## Rebuilding

```
python evals/lesson-bench/build_fixtures.py              # figures -> PNG, HTML -> PDF, compute + extract checks
python evals/lesson-bench/build_fixtures.py p-values-ar  # one fixture
python evals/lesson-bench/build_fixtures.py --check      # checks only (no browser)
```

Standard library only. It finds Chrome, Edge, Chromium or Brave (or `ALS_BROWSER`), renders
`figures/*.svg` to 2560 × 1440 PNGs, prints each `slides.html` to `slides.pdf`, re-runs each
`compute.py` and fails if its output differs from `key.json["computed"]`, then runs
`shared/scripts/als.py extract` on the PDF and checks the page count, the merged build-up page, that
the figure-only pages extract (almost) no text, and that every `verbatim` passage is in the PDF text.

To print one PDF by hand: open `slides.html` in Chrome or Edge and print to PDF with margins "None"
and headers/footers off, or run the browser headless:
`msedge --headless=new --no-pdf-header-footer --print-to-pdf=slides.pdf slides.html`.

If you change a handout's numbers, re-run its `compute.py` and paste the output into `key.json`
as `computed` (the build fails until they agree), and update the questions and `must_have`.

## Design metrics

`design_metrics.py` measures the countable half of the grader's design rubric (rows M1-M6: slide-face
density, title length, structured main elements, stepwise reveal, learner-turn cadence, tested teaching
slides) with the validator's own helpers, so the grader does not count by eye. `prepare_packet.py` writes
its output to `grader/design-metrics.json`. Rows M3 (structured main element) and M4 (stepwise reveal) gave
all ten lessons of the first design re-grade full marks, so for now they separate nothing. For a lesson split
into parts, run it on all parts in order:

```
python evals/lesson-bench/design_metrics.py lesson-1.json lesson-2.json -o design-metrics.json
```

## Sources

The Hume quotations were checked word for word against two public-domain copies that agree on
them: Hume Texts Online (davidhume.org, Sections 4 and 5, whose paragraph numbers the handout cites
as EHU 4.1 etc.) and Project Gutenberg ebook 9662 (Selby-Bigge's reprint of the posthumous 1777
edition of the work first published in 1748). Where the two differ in punctuation, the handout
quotes only the shared part and paraphrases the rest.
