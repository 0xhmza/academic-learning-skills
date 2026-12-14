# Visual Components

Each component is a slide layout: a compact JSON spec in, a themed, animated SVG out. Every component
accepts `title`, `lead`, `explain`, `takeaway`, `bridge`, `intuition`, `steps`, `captions` (one per
step), `caption`, `focus`, `src`, `notes`, `more`, and `level`.

## Spatial Contiguity & Anti-Decoration Contract (`learn` mode)

1. **Every visual earns its place.** Draw a visual only when it shows **real data, a mathematical curve,
   a matrix/grid trace, an architecture/network, a hierarchy/tree, a source figure, or a genuine causal /
   algorithmic mechanism**.
2. **Ban decorative word-box flowcharts.** Never draw a generic 3–4 box `flow` that just rephrases prose
   steps (e.g. `Read question → Inspect passage → Check support → Answer`). Use `steps` or `points` for
   verbal procedures; use `flow` only when boxes and labelled edges carry real data shapes, transforms,
   feedback loops, or architectural pathways (e.g. `Input $x$ --($W_1$)--> ReLU $h$ --($W_2$)--> Output $\hat y$`).
3. **Tight spatial contiguity (enforced by `ALS build`).**
   - Provide **one substantive per-step caption** in `captions[]` matching the step count — it renders in
     a highlighted callout directly beneath the active SVG highlight.
   - Write `explain` citing the **exact node, axis, curve, bar, or cell labels** visible on the drawing
     so the reader never hunts between columns.
4. **Math labels inside drawings.** Write `"$\\sigma(z)$"`, `"$x_1$"`, `"$\\hat y$"` — KaTeX typesets
   them in place. Plain numbers use the maths font automatically. In RTL lessons, drawings remain LTR
   while text labels may be in Arabic/Hebrew/etc.

## Choosing the Component

| The concept shows or requires | Component |
|---|---|
| a function, curve, saturation, decision boundary, or scatter data | `plot` |
| a matrix, attention score table, image patch, sliding window, DP table | `grid` |
| a real architecture, tensor pipeline, feedback loop, or causal pathway | `flow` |
| a layered network of units | `layers` |
| a parse tree, recursion call tree, decision tree, or taxonomy | `tree` |
| quantitative metrics compared side by side | `bars` |
| a figure that cannot be redrawn faithfully (photo, dense plot, screenshot) | `figure` with page PNG + spotlights |
| geometric vectors or custom drawing no component covers | `diagram` (hand-written SVG, last resort) |

## Steps

`steps` is a list of groups; each `→` press reveals the next group. Omit `steps` to use the automatic
order listed below (your `captions[]` length must still match the auto step count).

| Token | Effect |
|---|---|
| `"id"` | hidden until this step, then stays visible |
| `"-id"` | removed from this step on |
| `"!id"` | highlighted during this step only (visibility unchanged) |

`"focus"` is enabled automatically in Guided mode so earlier diagram elements softly dim while the active
step stands out (set `"focus": false` only if dimming hurts readability). Prefer **one logical component per
step** rather than dumping 3+ unrelated IDs in one press; multi-ID groups cascade smoothly with a short
stagger. `grid` auto-steps grid-by-grid (multi-grid, with operators grouped cleanly) or row-by-row (single
grid) when `steps` is omitted. `ALS build` fails on unknown ids and prints all valid ids.

## `plot`: curves, data, and guide lines

```json
{ "layout": "plot", "title": "The sigmoid squashes any score $z$ into $(0, 1)$",
  "lead": "Watch how extreme scores flatten out while scores near zero stay steep.",
  "x": [-6, 6], "y": [0, 1], "xlabel": "$z$", "ylabel": "$\\sigma(z)$",
  "curves": [{ "id": "sig", "fn": "1/(1+exp(-x))", "label": "$\\sigma(z)$" }],
  "lines": [{ "y": 0.5, "label": "$0.5$" }], "points": [{ "at": [0, 0.5], "label": "$(0, 0.5)$" }],
  "captions": [
    "Set up score $z$ on the horizontal axis and probability $\\sigma(z)$ on the vertical axis.",
    "Trace $\\sigma(z)$: it rises steeply near $z=0$ and flattens near $0$ and $1$ in the tails.",
    "At $(0, 0.5)$ the curve crosses the dashed $0.5$ guide: zero score means equal odds."
  ],
  "explain": "Follow the $\\sigma(z)$ curve from left to right. Near $(0, 0.5)$ a small change in $z$ shifts the probability noticeably, but past $|z|>4$ the curve flattens against $0$ or $1$, causing gradients to vanish." }
```

- `curves[]`: `fn` (expression in `x`) or `data` (`[[x, y], …]`); `label`, `style`, `dash`, `from`, `to`.
  Functions: `exp log ln log2 log10 sin cos tan tanh sqrt abs sign floor ceil max min pow sigmoid relu step`;
  constants `pi`, `e`; operators `+ - * / ^`.
- `scatter[]`: `data`, `label`, `style`, `shape` (`"o"` or `"x"`).
- `lines[]`: `{ "x": v }` or `{ "y": v }` dashed guide with `label`. `points[]`: `at`, `label`.
  `notes[]`: `at`, `text`. Options: `ticks: { "x": […], "y": […] }`, `grid: true`, `legend: "left"`.
- Ids: `axes`; curves `c1, c2…`; scatter `s1…`; lines `l1…`; points `p1…`; notes `t1…`; or your `id`.
- Auto steps: `axes`, each curve, each scatter set, then lines/points/notes together (`1 + curves + scatter + (1 if annotations)`).
- Styles everywhere: `accent`, `accent2`, `good`, `bad`, `muted`, `line`.

## `flow`: real architectures, pipelines, and causal pathways

```json
{ "layout": "flow", "title": "Two linear layers with ReLU transform $x$ into $\\hat y$",
  "lead": "Follow how shapes and activations change across each block.",
  "dir": "right",
  "nodes": ["x: Input $x$", { "id": "h", "label": "Hidden $h$", "sub": "ReLU", "style": "accent" }, "y: Output $\\hat y$"],
  "edges": ["x>h: $W_1$", "h>y: $W_2$"],
  "captions": [
    "Feed the input vector into Input $x$.",
    "Multiply by $W_1$ and apply ReLU inside Hidden $h$.",
    "Project Hidden $h$ through $W_2$ to produce Output $\\hat y$."
  ],
  "explain": "Each arrow carries a matrix multiplication: $W_1$ maps Input $x$ into Hidden $h$, where ReLU zeros negative entries, and $W_2$ combines those active features into Output $\\hat y$." }
```

- Node: `"id: Label"` or `{ id, label, sub, style: "accent"|"accent2"|"good"|"bad", shape: "box"|"pill"|"circle", at: [col, row] }`.
- Edge: `"a>b"`, `"a>b: label"`, chain `"a>b>c"`, `["a", "b", "label"]`, or `{ from, to, label, style, curve }`.
  Back edges and multi-column skip edges that would cross an intermediate box curve automatically; set
  `curve` (positive/negative px) to steer residual or skip paths manually. Columns size to their widest
  node so multi-stage horizontal pipelines stay compact.
- `dir`: `"right"` (default) or `"down"`. Ids: node ids and `a>b`. Auto steps: one node per step (`len(nodes)`).
- **Pipeline & index integrity:**
  - Complete the dataflow end to end instead of leaving an active branch dangling mid-computation (for
    example, route Value $v$ into the final weighted-sum output rather than stopping at the score box).
  - Verify mathematical index consistency across every arrow ($x_i \xrightarrow{W_K} k_i$, never
    $x_i \xrightarrow{W_K} k_j$; show generic $x \to q,k,v$ or separate inputs $x_i, x_j$ when pairing two tokens).
  - Keep zero isolated nodes (`ALS build` warns on nodes with no edges).
  - **Never** use `flow` for generic word summaries without real transforms, variables, or causal mechanisms.

## `grid`: matrices, attention weights, windows, DP tables

```json
{ "layout": "grid", "title": "Row-wise softmax turns raw scores into an asymmetric $3\\times 3$ weight matrix",
  "lead": "Read each row as one token's probability distribution over all keys — rows sum to $1$, columns do not.",
  "label": "Attention weights $A = \\operatorname{softmax}(QK^\\top/\\sqrt{d_k})$",
  "rowLabels": ["animal", "street", "it"],
  "colLabels": ["animal", "street", "it"],
  "heat": true,
  "cells": [[0.62, 0.14, 0.24], [0.18, 0.68, 0.14], [0.77, 0.05, 0.18]],
  "steps": [["grid"], ["!row3", "!r3c1"], ["!col1"]],
  "captions": [
    "Every row $i$ shows how token $i$ distributes $100\\%$ of its attention across the three columns.",
    "Row 3 (\"it\") places $0.77$ on column 1 (\"animal\"), pulling its output strongly toward $v_1$.",
    "Column 1 sums to $1.57 \\neq 1$: rows are normalized probability distributions, while columns reflect how often a key is chosen."
  ],
  "explain": "Inspect the labelled rows (`animal`, `street`, `it`) and columns (`animal`, `street`, `it`). Row 3 puts $0.77$ on `animal`, whereas Row 1 puts only $0.24$ on `it`, proving attention weights are asymmetric." }
```

- Single grid: `cells` at top level (`r1c1`, `row2`, `col3`, `r1c1:r2c2`, whole `grid`), plus optional
  `label`, `rowLabels`, `colLabels`, and `heat: true`.
- Multiple grids: `grids[]` with `id`, `cells`, `label`, `op`, `style`, `rowLabels`, `colLabels`, `heat`;
  ids prefixed (`in.r1c1`, `in.row2`, `in.r1c1:r2c2`, `in`).
- **`rowLabels` & `colLabels`:** Always label rows and columns directly inside the SVG whenever cells
  represent named tokens, variables, states, or classes (so readers never hunt between cells and captions).
  `ALS build` fails if `rowLabels` or `colLabels` length mismatches the matrix dimensions.
- **`heat: true`:** Adds theme-aware intensity shading behind numeric cells (accent for positive values,
  bad for negative values; automatically clears during `!` step emphasis). Ideal for attention weights,
  probability tables, similarity matrices, and confusion matrices.
- `null` leaves a cell empty. Rows and columns are 1-indexed.
- No auto steps: always provide explicit `steps` with `!` highlights and matching `captions[]`.

## `layers`: columns of fully connected units

- `layers[]`: number or `{ n, label, sub, style, nodes: ["$x_1$", "$x_2$", …] }`. More than `max` (6) draws `⋮`.
- Ids: `L1, L2…` and `E1, E2…`. Auto steps: layer by layer (`len(layers)`).

## `tree`: hierarchies, recursion, parse trees

- `root`: `"label"`, `["label", child, …]`, or `{ label, id, sub, style, children }`. `shape`: `box`, `pill`, `circle`.
- Ids: `n1, n2…` (pre-order) unless `id` given; edges `parent>child`. Auto steps: level by level (`depth + 1`).

## `bars`: quantitative comparisons

- `labels[]`, `values[]`, `unit`, `highlight` (1-indexed), `max`, `ylabel`.
- Ids: `axes`, `b1, b2…`. Auto steps: `axes`, then bar by bar (`1 + len(values)`).

## `figure`: lecturer's original image with spotlights

- `image`: path relative to the lesson JSON (png, jpg, gif, webp, svg); embedded at build time.
  Render PDF pages with `ALS extract <pdf> --pages 14 --images all --dpi 80` and inspect the PNG first.
- `marks[]`: percentage boxes `{ x, y, w, h, text, label }`. Each mark requires explanatory `text` in `learn` mode.

## `diagram`: hand-written SVG (last resort)

- Colour classes (never hard-code colours): strokes `d-line`, `d-muted`, `d-accent`, `d-accent2`, `d-good`,
  `d-bad`; fills `d-fill`, `d-fill-accent`; solids `d-solid-accent`, `d-solid-accent2`, `d-solid-line`,
  `d-solid-muted`, `d-solid-good`, `d-solid-bad`; text `d-text`, `d-text-muted`, `d-text-accent`;
  `d-halo` outlines text over lines.
- Built-in arrowheads: `marker-end="url(#als-arrow)"` (or `-accent`, `-accent2`, `-muted`, `-good`, `-bad`).
- `ls-draw` on `path`/`line` animates line drawing when revealed.
- One `viewBox`, no width/height, no scripts, stroke widths 1.5–3, labels 12–16px, ≤ 25 elements, group
  stepped parts in `<g id="…">`, and pair `steps` 1-to-1 with `captions`.
