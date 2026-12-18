# Visual components

Each component is a slide layout: a compact JSON spec in, a themed, stepped SVG out. Read the general
rules once, then only the section of the component you are using.

## Contents

- Shared fields
- Drawing rules
- Steps: builds accumulate
- Choosing the component
- `plot`: curves, data, guide lines
- `flow`: causes, sequences, transforms
- `grid`: matrices, tables of values
- `layers`: columns of connected units
- `tree`: hierarchies, recursion, decisions
- `bars`: quantities by category
- `figure`: the lecturer's own image with spotlights
- `diagram`: hand-written SVG

## Shared fields

Every component accepts `title`, `lead`, `explain`, `takeaway`, `bridge`, `intuition`, `steps`,
`captions` (one per step), `caption`, `focus`, `src`, `notes`, `more`, `level`, `id` and `alt`.
`alt` is one line on what the drawing shows and its point, for screen readers; without it the page
builds one from the title and captions.

Counting: what the learner sees is counted from 1 (generated ids such as `c1`, `b1`, `r1c1`, bars
`highlight`, code `highlight` lines); positions in a list you write count from 0 (`check.answer`, and
`captions[k]`, `feedback[k]` and `code.explain[k]` belong to step or option k+1).

## Drawing rules

- **Draw a `flow` when boxes and labelled arrows carry causes, sequences or transforms**: data changing
  shape, a pathway in the body, a feedback loop, a procedure whose branches lead to different outcomes.
  For a verbal procedure, use `steps` or `points`, since boxes that only restate prose give the reader
  nothing to check.
- **No edge crossings in `flow` and `tree`** (one or two at most when unavoidable), because crossings
  cost readers more than any other layout feature. Prefer straight edges, then the fewest bends.
- **Arrows only for one-way relations**, with one meaning for arrows per drawing (causes, or becomes,
  or sends data to); plain lines for symmetric links; boxes for groups or stages.
- **Bars for categories, lines for continuous variables; up means more; cycles run clockwise from
  12 o'clock**, since readers bring these conventions with them.
- **Quantities by position on a common axis** rather than by area or angle, which readers judge poorly.
- **Labels on the parts**: name rows, columns, nodes and curves inside the drawing (`rowLabels`,
  `colLabels`, node labels, curve `label`) so the reader does not match a legend by eye.
- **Cue the active element**: highlight it (`!id`, or `style: "accent"`) and name it in that step's
  caption; dimming the rest steers the eye but teaches little on its own.
- **Captions add**: what this step adds, in the figure's own labels, then the reason or consequence.
- **Every value is computed**, not estimated: grid cells, plotted points, bar heights (see
  `technical-fidelity.md` for lessons with numbers).
- **Maths in labels**: `"$\\sigma(z)$"`, `"$x_1$"`; KaTeX typesets them in place (not in a hand-written `diagram`). In right-to-left
  lessons drawings stay left to right, and labels may be in the lesson's language.

## Steps: builds accumulate

`steps` is a list of groups; each press reveals the next group. Omit `steps` to use the automatic
order given per component; `captions` still needs one entry per automatic step.

| Token | Effect |
|---|---|
| `"id"` | hidden until this step, then stays visible |
| `"!id"` | highlighted during this step only |

An id that no step names is visible from the start. Once shown, a part stays: the finished figure is
complete at the end, because frames that replace one another teach about as little as a single static
picture. Earlier parts turn muted and the current step is drawn in the accent colour. A `-id` token
removes nothing, so leave helpers you do not want in the final figure out of the drawing.
Reveal one logical component per step; a group of ids appears with a short stagger. `focus` is on by
default in Guided view; set `"focus": false` when the earlier context must stay at full strength. The
build rejects unknown ids and lists the valid ones.

Layout: a drawing wider than 520 units puts the slide's explanation under it rather than beside it, so
labels keep their size. The build's render check reports overlapping (`R-OVL-1`) and clipped
(`R-CLIP-1`) labels with a fix in data terms. `ALS shot <html> --slide 4` shows the finished slide at
its full height, `--step 2` a middle step, `--step each` one picture per step and `--window 390x844`
the phone layout; one call takes every slide quickly. A `code` line of up to about 95 characters fits;
a longer one moves the per-step explanation below the code, and the build's message gives the
measured limit.

## Choosing the component

| The idea needs | Component |
|---|---|
| a function, curve, decision boundary or scatter of data | `plot` |
| a matrix, table of values, sliding window or dynamic-programming table | `grid` |
| a causal pathway, process, pipeline or feedback loop | `flow` |
| a layered network of units | `layers` |
| a parse tree, call tree, decision tree or taxonomy | `tree` |
| quantities compared across categories | `bars` |
| a figure that cannot be redrawn faithfully (photo, dense plot, micrograph) | `figure` |
| geometry or a drawing no component covers | `diagram` (last resort) |

## `plot`: curves, data, guide lines

`axes: "edge"` puts the axes along the left and bottom; by default they go through 0 unless the data
would run through the tick numbers. Every curve gets its own colour, so do not rely on two curves
sharing a style.

```json
{ "layout": "plot", "id": "sigmoid",
  "title": "The sigmoid squashes any score $z$ into $(0, 1)$",
  "lead": "So a score of any size can be read as a probability.",
  "x": [-6, 6], "y": [0, 1], "xlabel": "$z$", "ylabel": "$\\sigma(z)$",
  "curves": [{ "id": "sig", "fn": "1/(1+exp(-x))", "label": "$\\sigma(z)$" }],
  "lines": [{ "y": 0.5, "label": "$0.5$" }], "points": [{ "at": [0, 0.5], "label": "$(0, 0.5)$" }],
  "captions": [
    "Score $z$ runs along the horizontal axis, probability $\\sigma(z)$ up the vertical axis.",
    "The curve $\\sigma(z)$ rises steeply near $z = 0$ and flattens towards $0$ and $1$.",
    "At $(0, 0.5)$ it crosses the $0.5$ guide: a zero score means even odds."
  ],
  "alt": "S-shaped curve of sigma of z from 0 to 1, crossing 0.5 at z = 0.",
  "explain": "Near $(0, 0.5)$ a small change in $z$ moves $\\sigma(z)$ noticeably; beyond $|z| > 4$ the curve is nearly flat, so its slope, and with it the gradient, is close to zero.",
  "src": "L4 p.9" }
```

- `curves[]`: `fn` (expression in `x`) or `data` (`[[x, y], …]`); `label`, `style`, `dash`, `from`, `to`.
  Functions: `exp log ln log2 log10 sin cos tan tanh sqrt abs sign floor ceil max min pow sigmoid relu
  step`; constants `pi`, `e`; operators `+ - * / ^`.
- `scatter[]`: `data`, `label`, `style`, `shape` (`"o"` or `"x"`).
- `lines[]`: `{ "x": v }` or `{ "y": v }` dashed guide with `label`. `points[]`: `at`, `label`.
  Labels of close points take opposite corners automatically; more than four labels at one spot
  still collide, so move a point or drop a label.
- `notes[]`: text annotations in the plot, `[{ "at": [x, y], "text": "…" }]`. Only on `plot` slides is
  `notes` a list; everywhere else it is the presenter-notes string.
- Options: `ticks: { "x": […], "y": […] }`, `grid: true`. The legend places itself in a free corner
  (`legend: "left"` tries the left corners first).
- `areas[]`: shaded regions (tails of a distribution, power and β regions), painted under the curves:
  `{ "from", "to", "curve": "<curve id>" (default the first curve) or "fn": "<expr>", "base": "<curve
  id>" (fill between two curves instead of down to the x-axis), "id" (default a1, a2…), "label",
  "tone": "accent" (default) | "accent2" | "good" | "bad" | "muted" }`. `from`/`to` are clamped to the
  x range. Put the area's value in the caption rather than `label` when the region is thin, since a
  label at the baseline collides with the tick labels.

A two-tailed p-value, shading both tails beyond the observed statistic:

```json
{ "layout": "plot", "id": "p-two-tailed",
  "title": "The p-value is the area in both tails beyond the observed $z$",
  "lead": "So a result counts as surprising when values at least this extreme are rare in either direction.",
  "x": [-4, 4], "y": [0, 0.45], "xlabel": "$z$", "ylabel": "density", "legend": "left",
  "curves": [{ "id": "null", "fn": "exp(-x^2/2)/sqrt(2*pi)", "label": "$H_0$: $N(0, 1)$" }],
  "areas": [{ "id": "hi", "from": 2.1, "to": 4, "tone": "bad" },
            { "id": "lo", "from": -4, "to": -2.1, "tone": "bad" }],
  "lines": [{ "x": 2.1, "label": "$z = 2.1$" }],
  "steps": [["axes"], ["null"], ["l1", "hi"], ["lo"]],
  "captions": [
    "Test statistic $z$ along the horizontal axis, density up the vertical axis.",
    "Under $H_0$ the statistic follows the standard normal curve $N(0, 1)$.",
    "The observed $z = 2.1$ cuts off an upper tail of area $0.0179$.",
    "A two-sided test adds the mirror tail below $z = -2.1$, so $p = 0.0357$."
  ],
  "calc": ["round(0.01786, 4) = 0.0179", "round(2 * 0.01786, 4) = 0.0357"],
  "alt": "Standard normal curve with both tails beyond plus and minus 2.1 shaded; p = 0.0357.",
  "explain": "The two shaded tails beyond $z = 2.1$ and $z = -2.1$ under $N(0, 1)$ together hold $0.0357$ of the area, so $p = 0.0357 < 0.05$: a result this extreme in either direction is rare if $H_0$ holds.",
  "takeaway": "Two-sided p-value: double the tail beyond the observed statistic.",
  "src": "S4 p.12" }
```
- Ids: `axes`; curves `c1, c2…`; scatter `s1…`; lines `l1…`; points `p1…`; notes `t1…`; areas
  `a1…`; or your `id`.
- Auto steps: `axes`, each curve, then each area, each scatter set, then lines, points and notes together.
- Styles everywhere: `accent`, `accent2`, `good`, `bad`, `muted`, `line`.

## `flow`: causes, sequences, transforms

A worked example from biology, a feedback loop whose arrows each mean "causes":

```json
{ "layout": "flow", "id": "glucose-loop",
  "title": "Insulin closes a negative feedback loop on blood glucose",
  "lead": "After a meal blood glucose rises, so the body releases a signal that undoes the rise.",
  "shape": "cycle",
  "nodes": ["g: Blood glucose", "b: β-cells", "i: Insulin", { "id": "t", "label": "Glucose uptake", "sub": "liver, muscle", "style": "accent" }],
  "edges": ["g>b: rise detected", "b>i: secrete", "i>t: stimulates", "t>g: lowers"],
  "captions": [
    "Blood glucose rises after a meal.",
    "The β-cells of the pancreas detect the rise.",
    "They secrete insulin into the blood.",
    "Insulin makes liver and muscle take up glucose, which lowers blood glucose and closes the loop."
  ],
  "alt": "Cycle: blood glucose rise, beta-cells, insulin, glucose uptake, which lowers blood glucose.",
  "explain": "Follow the loop from Blood glucose round to Glucose uptake and back. The last arrow, lowers, points against the first change, which is what makes the loop negative feedback: the response shrinks the signal that started it.",
  "src": "B2 p.14" }
```

- Node: `"id: Label"` or `{ id, label, sub, style, shape: "box"|"pill"|"circle", at: [col, row] }`.
  `at` is honoured even for a node alone in its column, and rows may be fractional (`0.5` centres a
  node between rows 0 and 1); nodes without `at` fill the free rows of their column.
- Edge: `"a>b"`, `"a>b: label"`, chain `"a>b>c"`, `["a", "b", "label"]`, or `{ from, to, label, style,
  curve }`. Edges and edge labels are placed clear of boxes automatically, back edges with the label
  beside the route; set `curve` only when the build reports "edge a → b crosses c". It is the size of
  the bow in viewBox units: positive bows away from the nearest box, negative towards it, `0` is
  straight. Wide flows without `at` wrap onto balanced rows; a left-to-right flow with a feedback loop
  that would be wider than the slide runs top to bottom instead.
- `"shape": "cycle"` (3 or more nodes) puts the nodes on a circle clockwise from 12 o'clock in the
  order given, edges bowed outwards: use it for state cycles and feedback loops.
- `dir`: `"right"` (default) or `"down"`. Ids: node ids and `a>b`. Auto steps: one node per step,
  with its incoming edges; a feedback (back) edge appears one step after its source node, or on the
  last step when its source is last, so its caption goes there. The number of steps stays the node count.
- Complete the path end to end, so every node is reached and no branch stops halfway; the build warns
  on nodes with no edges.
- Keep indices consistent across arrows: an edge from $x_i$ leads to $k_i$, not $k_j$.
- An edge label wraps only at spaces outside `$…$`, so a formula stays whole: keep maths in an edge
  label short (`$W_Q$`, `$\times 2$`) and put a longer formula in the caption.

## `grid`: matrices, tables of values

Write numbers whose trailing zeros matter as strings (`"0.240"`); numbers are shown in their shortest form.

```json
{ "layout": "grid", "id": "attn-weights",
  "title": "Row-wise softmax turns scores into weights that sum to 1 along each row",
  "lead": "Read each row as one token's distribution over all keys.",
  "label": "Attention weights $A$",
  "rowLabels": ["animal", "street", "it"], "colLabels": ["animal", "street", "it"],
  "heat": true,
  "cells": [[0.62, 0.14, 0.24], [0.18, 0.68, 0.14], [0.77, 0.05, 0.18]],
  "steps": [["grid"], ["!row3", "!r3c1"], ["!col1"]],
  "captions": [
    "Each row $i$ shows how token $i$ spreads its attention over the three columns; every row sums to $1$.",
    "Row \"it\" puts $0.77$ on column \"animal\", so its output leans towards that value vector.",
    "Column \"animal\" sums to $1.57$: rows are distributions, columns are not."
  ],
  "alt": "3 by 3 heat grid of attention weights; row it puts 0.77 on animal.",
  "explain": "Compare row \"it\" with row \"animal\": \"it\" puts $0.77$ on \"animal\", while \"animal\" puts only $0.24$ on \"it\", so the weights are not symmetric.",
  "src": "L5 p.21" }
```

- Single grid: `cells` at the top level; ids `r1c1`, `row2`, `col3`, `r1c1:r2c2`, `grid`; optional
  `label`, `rowLabels`, `colLabels`, `heat: true` (shading by value, positive in accent, negative in
  the bad colour).
- Cells hold numbers or short strings (`"∞"`, `"NN"`, `"←"`, `"$x_1$"`); `heat` shades only the
  numbers, and `null` leaves a cell empty. Name a cell by its index pair in text as `S[2,2]`.
- To fill a table one cell per step (dynamic programming, a Viterbi trellis), name single cells in
  successive steps, e.g. `"steps": [["r1c1"], ["r1c2"], ["r2c1"], ["r2c2", "!r1c1"]]`; cells no step
  names show from the start, so the frame and given values are there before the first press.
- Several grids: `grids[]` with `id`, `cells`, `label`, `op`, `style`, `rowLabels`, `colLabels`,
  `heat`; ids are prefixed (`in.r1c1`, `in.row2`, `in`).
- Label rows and columns whenever they stand for named tokens, variables, states or classes; the build
  checks that label counts match the matrix.
- Auto steps: grid by grid for several grids, row by row for one; give explicit `steps` with `!`
  highlights when the point is a particular cell, row or column.

## `layers`: columns of connected units

- `layers[]`: a number, or `{ n, label, sub, style, nodes: ["$x_1$", "$x_2$", …] }`; more than six
  units draw `⋮`. A unit label of about six characters fits (`$x_1 = 1$`); a longer one is
  reported as spilling out of its node, so longer values go in the caption or `explain`.
- Ids: `L1, L2…` and `E1, E2…`. Auto steps: layer by layer.

## `tree`: hierarchies, recursion, decisions

- `root`: `"label"`, `["label", child, …]`, or `{ label, id, sub, style, children }`. `shape`: `box`,
  `pill`, `circle`.
- Ids: `n1, n2…` in pre-order unless `id` is given; edges `parent>child`. Auto steps: level by level.

## `bars`: quantities by category

- `labels[]`, `values[]`, `unit`, `max`, `ylabel`; `highlight` is a list of bar numbers (`[2]` marks
  the second bar).
- Ids: `axes`, `b1, b2…`. Auto steps: `axes`, then bar by bar.

## `figure`: the lecturer's own image with spotlights

- `image`: path relative to the lesson JSON (png, jpg, gif, webp, svg), embedded at build time.
  `ALS extract <pdf> --module <id> --pages 14 --images-only` renders the page beside the extracted text
  without changing it, so from `modules/<id>/data/` the path is `../sources/text/<stem>-p014.png`.
  Look at it before placing marks.
- `marks[]`: percentage boxes `{ x, y, w, h, text, label }`; in `learn` each mark carries `text`
  explaining that region.
- `captions[0]` describes the whole figure and `captions[k]` belongs to mark k; a missing caption
  shows no card.
- A mark's label sits outside its box (above, else below); a mark with no room for it shows its number,
  listed in a key under the figure. After `ALS shot`, check that no label covers text printed in the
  image, a formula or an axis label, and move the mark (`x`, `y`) or shorten its label if it does,
  since the render check cannot read the picture.
- Mark labels may hold maths (`$w^*$`); it is typeset in the chip and the key.

## `diagram`: hand-written SVG

For geometry or a drawing no component covers.

- Colour classes, since colours come from the theme: strokes `d-line`, `d-muted`, `d-accent`,
  `d-accent2`, `d-good`, `d-bad`; fills `d-fill`, `d-fill-accent`; solids `d-solid-accent`,
  `d-solid-accent2`, `d-solid-line`, `d-solid-muted`, `d-solid-good`, `d-solid-bad`; text `d-text`,
  `d-text-muted`, `d-text-accent`; `d-halo` outlines text drawn over lines.
- Text inside the `svg` is drawn as written, never typeset: use Unicode (x₁, α); `$…$` there is
  reported as an error.
- Arrowheads: `marker-end="url(#als-arrow)"` (or `-accent`, `-accent2`, `-muted`, `-good`, `-bad`).
- `ls-draw` on a `path` or `line` animates the stroke when it appears.
- One `viewBox` with no width or height, no scripts, stepped parts grouped in `<g id="…">`, and one
  caption per step. Conventions that keep drawings legible: stroke widths 1.5–3, labels at least 14
  units in the viewBox (about 8 units per character), about 25 elements at most.
