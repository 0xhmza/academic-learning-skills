# Technical fidelity: maths, code and quantitative claims

Read this before writing slides that carry derivations, worked numbers, plotted data, grids of values,
complexity claims or code. Models get the method and the logic wrong far more often than the arithmetic,
so the remedy is to follow the source's method and let Python do every calculation.

## Contents

- Compute every value in Python
- Record the computation in `calc`
- Follow the source's method
- Notation and indices
- Stages and simplifications
- Why each piece exists
- Checks on a worked example
- Subject notes

## Compute every value in Python

Every number on a slide (a worked result, a grid cell, a plotted coordinate, a bar height, a percentage)
comes from code you ran, pasted from its printed output. Round only for display, and round the same way
the source does. Keep the script in a scratch folder that is not the lesson's `data` or `out` folder.

```python
import math
scores = [[2.0, 0.4, 0.9], [0.1, 1.4, -0.2], [2.3, -0.5, 0.6]]
for row in scores:
    e = [math.exp(s) for s in row]
    w = [x / sum(e) for x in e]
    print([round(x, 2) for x in w], "row sum", round(sum(w), 6))
```

Check rounded values against the claim they support: if a caption says rows sum to 1, the displayed,
rounded row must still sum to 1 (adjust the last digit of the largest entry and say so, or show more
digits). For a plotted curve, compute the marked points from the same expression as `fn`.

## Record the computation in `calc`

calc allows numbers, `+ - * / ^ **`, parentheses, `pi`, `e`, and `sqrt exp log ln log2 log10 sin cos tan
tanh erf normcdf floor ceil abs min max round comb factorial`; both sides may be expressions (`2/6 = 1/3`,
`10^40 = 1e40`); a number on the right is compared to its printed precision.

`calc` is an optional list on any slide that makes "compute every number" checkable. It is never shown
to the learner.

```json
"calc": ["0.06 * 0.2 * 0.2 = 0.0024", "round(2 * 0.01786, 4) = 0.0357", "sqrt(1.96^2) = 1.96"]
```

- Each line is `"<expression> = <value>"`. Expressions use numbers, `+ - * /`, `**` or `^` for
  powers (`×`, `·` and `−` are read as `*`, `*` and `-`), parentheses, the functions `sqrt`, `log`, `ln`,
  `log10`, `exp`, `abs`, `min`, `max`, `round`, and the constants `pi` and `e`. `log` and `ln` are both
  the natural logarithm; use `log10` for base 10 and `log(x) / log(2)` for base 2. No variables.
- The build evaluates the left side and fails the line (`L-CALC-1`) when it is not valid arithmetic or
  does not give the right side. Write the right side exactly as the slide shows it, and wrap the left
  side in `round(…, n)` when the slide shows a rounded value.
- Values on the right count as computed for the number check (`L-SRC-4`) on that slide and every later
  slide, so put a line on the slide where a derived number first appears.
- The given numbers of the lesson's own case are inputs, not results: name the case and them in the
  slide's `ownCase`, one line that is never shown, and the number check accepts them on this slide
  and later ones. Never restate an input as a calc line (`2.9 = 2.9`); name it in `ownCase`. Values
  derived from the inputs still need a `steps` row or `calc`, and the slide's text still marks the
  case as the lesson's own:

  ```json
  "ownCase": "made-up logits 1.8, 2.9 and -0.4",
  "calc": ["round(exp(2.9) / (exp(1.8) + exp(2.9) + exp(-0.4)), 2) = 0.73"]
  ```
- Counts and complexity figures go through `calc` like any other number: how many multiplications,
  paths, comparisons or table cells (`"3 * 3 * 4 = 36"`), in explanations and check feedback as well
  as on teaching slides, because off-by-one counts are a common error.
- Numbers taken straight from the source need no line; the build finds them on the cited page. A
  cited page with almost no extractable text (a figure page) cannot be checked, and the build says so
  (`L-SRC-6`): say on the slide that a value is read off the figure, and never write a `calc` line
  that only restates it.

## Follow the source's method

- Use the lecture's worked solution when there is one: its steps, its order, its notation and its
  answer format (exact fraction or decimal, units, significant figures).
- Without a worked solution, compute the final value first, then write the steps that reach it, and
  check each intermediate value in code too.
- A numerical claim not on the cited page appears with its computation in a `steps` slide, so the
  build and the reader can trace it.

## Notation and indices

- Pick one convention (row or column vectors, index from 0 or 1, units) and keep it across drawings,
  worked examples and equations; when the source switches, state the transpose or conversion at the
  slide where it happens.
- Check every arrow and subscript: an edge from $x_i$ through $W_K$ leads to $k_i$, not $k_j$; a sum
  over $j$ has $j$ in its body.
- Write the input-to-parameter step explicitly where shapes matter ($Q = XW_Q$), so shapes and shared
  parameters are visible.
- Symbols on the drawing, in the formula and in the caption are the same symbols.
- **Sign and direction conventions:** state the convention once, on the slide that first needs it
  (inward current negative, clockwise positive, up is $+y$), then re-check every later label, arrow and
  sign against it before the final build; a later slide that silently flips it teaches the opposite.

## Stages and simplifications

- Keep stages apart: an example inside one step of a process shows only what that step can know; when
  an effect needs a later stage, say where that stage begins.
- When a formula or table simplifies (drops a term, keeps only the dominant cost, assumes a limit),
  say what is counted and what is left out, so later comparisons stay correct.
- State the assumptions a result needs (independence, small angles, ceteris paribus, no friction) on
  the slide that uses the result.
- **Every simplified model or method gets one sentence on where it stops holding**, on the slide that
  uses it: "the z-test needs a known population standard deviation, or a large sample; with a small
  sample and an estimated one, use the t-test", "the ideal-gas law fails at high pressure". Take the
  limit from the source; when the notes give none and strict_only is off, put it in a `bridge`.

## Why each piece exists

For the central mechanism of the lesson, cover what the source supports of these five, in prose or in
a badged `bridge` where the notes are silent and strict_only is off:

1. **Purpose of each part**: what breaks if it is removed or simplified.
2. **Invariances and constraints**: what the mechanism cannot see or must respect (symmetries,
   conservation laws, boundary conditions, masking, domain limits).
3. **The whole object after a one-slice trace**: after tracing one row, element or case by hand, show
   or describe the full result and its properties.
4. **Cost and scale**: how time, memory, parameters or physical quantities grow with the input, with
   units or orders of magnitude.
5. **A bridge to code** for algorithmic lessons: a short `code` slide (often 6–12 lines) whose
   highlighted lines map to the formula's symbols and the shapes involved.

## Checks on a worked example

- Substitute the result back into the original equation or condition.
- Check units and dimensions on both sides.
- Check limiting cases (zero, one, very large) against what the source or the plot shows.
- Check sums and totals the caption claims (probabilities to 1, percentages to 100, balances to zero).
- Distinguish quantities that are easy to swap: per-head and full-model sizes, variance of a value and
  of a difference, mean and median, marginal and average.

## Subject notes

- **Machine learning:** say whether a complexity figure includes the projections ($O(nd^2)$) as well
  as the core operation ($O(n^2 d)$), and memory as well as time; separate learned weights from inputs;
  note permutation behaviour and the masks in force; after one attention row, show the full $n \times n$
  matrix (rows sum to 1, columns need not, entries not symmetric).
- **Physics and engineering:** carry units through every row; state sign conventions and the reference
  frame; give the regime where an approximation holds.
- **Statistics:** name the estimator and its assumptions; keep sample and population quantities apart;
  report intervals and tests in the course's format.
- **Economics:** name what is held constant; keep movements along a curve apart from shifts of it;
  label axes with quantity and price as the course does.
- **Chemistry and biology:** balance equations and check charges; keep amounts, concentrations and
  rates apart; give the conditions (temperature, pH) a value depends on.
