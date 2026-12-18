# Design systems

Every page uses one design system in the spirit of shadcn/ui: `base.css` holds the component contract
(cards, buttons, inputs, tabs-style segmented controls, badges, alerts, menus, toasts, status bar) and
`theme.css` holds the tokens for light mode, dark mode (`[data-als-mode="dark"]`) and right-to-left
(`[dir="rtl"]`). Pages switch light/dark without rebuilding. Fonts (Geist, Geist Mono, IBM Plex Sans
Arabic) load from Google Fonts when online and fall back to system fonts offline.

| Token group | Values |
|---|---|
| Surfaces | `--bg` white / `#0a0a0a`, `--bg-elev` (cards), `--bg-sunken` (muted fills, hovers) |
| Text | `--text`, `--text-strong`, `--text-muted` (secondary copy, ≥ 4.5:1 on every surface), `--text-faint` (decoration only: never words a learner must read) |
| Lines | `--border`, `--border-strong` (dividers), `--input` (field and switch borders, ≥ 3:1), `--ring` (focus outline, ≥ 3:1) |
| Actions | `--primary` near-black / near-white for primary buttons, badges and progress |
| Highlights | `--accent` blue and `--accent-2` violet for diagrams, selection and links in data; `--good` (bluish green), `--bad` (vermillion), `--warn` with `-text` and `-soft` variants |
| Overlay | `--overlay` behind modal dialogs |
| Shape | `--radius` cards, `--radius-md` alerts and code, `--radius-sm` buttons and inputs, `--radius-chip` badges; `--shadow-xs`, `--shadow`, `--shadow-lg` |

Contrast rules (computed against `--bg`, `--bg-elev`, `--bg-sunken`, `--accent-soft` and the `-soft` fills, in
both modes): body and secondary text ≥ 4.5:1; `--good`, `--bad`, `--accent` as strokes, icons and borders
≥ 3:1; green or red **words** use `--good-text` / `--bad-text`. Measured values:

| Token | Light | Dark |
|---|---|---|
| `--text-muted` | `#6b6b6b`: 5.33 on bg, 4.63 on accent-soft, 4.89 on sunken | `#a3a3a3`: 7.85 on bg, 7.11 on elev, 5.87 on accent-soft |
| `--good-text` | `#047857`: 5.48 on bg, 4.85 on good-soft | `#6ee7b7`: 12.99 on bg, 11.76 on elev |
| `--bad-text` | `#b93a0a`: 5.72 on bg, 5.12 on bad-soft | `#ff9466`: 9.13 on bg, 6.73 on bad-soft |
| `--good` / `--bad` (strokes) | `#059669` 3.77 / `#d9480f` 4.30 on bg | `#34d399` 10.30 / `#ff7a45` 7.66 on bg |
| `--ring` | `#737373`: 4.74 on bg | `#7a7a7a`: 4.61 on bg, 4.18 on elev |
| `--input` | `#8a8a8a`: 3.45 on bg | `#6b6b6b`: 3.72 on bg, 3.36 on elev |
| `--text-faint` | 2.52 on bg: decoration only | 4.18 on bg |
| `--accent-contrast` (text on `--accent`) | `#ffffff`: 5.17 on `#2563eb` | `#0f172a`: 4.85 on `#3b82f6` (white there is only 3.68) |
| `--accent-text` (accent words, marked labels) | `#1d4ed8` | `#93c5fd`; use it, not `--accent`, for words on `--accent-soft` (dark `--accent` is 4.0:1 there) |

Never show state by colour alone: a chosen option also gets an icon and words ("Your answer", "Correct
answer"), a past step is muted in colour, not faded with opacity.

## Components (shadcn/ui new-york shapes, plain CSS)

| shadcn component | Classes in `base.css` |
|---|---|
| Button | `als-btn` + `--primary`, `--outline`, `--ghost`, `--good`, `--bad`, `--warn`, `--sm`, `als-iconbtn` |
| Badge | `als-chip` (+ `--accent`, `--good`, `--bad`, `--warn`) |
| Card | `als-card` |
| Input, Textarea, Select, Label | `als-input`, `als-select`, `als-textarea` (grows with its text), `als-label`, `als-field`, `als-field-hint` |
| Switch | `als-switch` (a `button` with `role="switch"` and `aria-checked`), `als-switch-row`; built by `ALS.switchEl()` |
| Popover | `als-popover`, `als-popover-title`, `als-popover-desc` |
| Dialog | `als-dialog` on a native `<dialog>` (`-head`, `-title`, `-desc`); `als-keys` lists shortcuts |
| Tooltip | `als-tooltip`; give any control `data-tip="…"` (shown on hover after a delay and on keyboard focus) |
| Progress | `als-progress` |
| Separator | `als-sep`, `als-sep--v` |
| Kbd | `als-kbd` |
| Tabs / Toggle group | `als-seg` (segmented control), `als-toggle-group` + `als-toggle` (`aria-pressed`) |
| Alert | `als-callout` (+ `--info`, `--good`, `--bad`, `--warn`, `--neutral`), `als-callout-title`, `als-callout-desc` |
| Dropdown menu | `als-menu`, `als-menu-panel`, `als-menu-item` |
| Toast (sonner) | `ALS.toast()` |

Every focusable control shows a 2px `--ring` outline on keyboard focus. No React, Tailwind or other
dependency: the classes reproduce the shapes and states only.

## Pomodoro and keyboard settings (every lesson, flashcard and trainer page)

- The status bar has a Pomodoro button (key `M`): 25-minute focus rounds, 5-minute short breaks, a 15-minute
  long break after 4 rounds; lengths are editable. It stays off until started. The running state is an end
  time in `localStorage` (`als:pomo`), so it continues across the pages of a module. When a phase ends a quiet
  notice appears (`aria-live="polite"`, sound off by default). Hidden in print and in Present view.
- `?` opens the help dialog. Its **Single-key shortcuts** switch (stored as `als:keys`) turns off every
  letter, digit and punctuation shortcut (WCAG 2.1.4); arrows, Space, Enter, Page Up/Down, Home, End and
  Escape always work. Pages list their keys in `ALS.helpKeys` and extra settings in `ALS.helpSections`.

There are no per-subject themes and no theme picker. To change the look, edit the tokens in `theme.css`;
change `base.css` only for component shapes.

## Diagram colours (lesson `diagram` slides)

Prefer the ready-made visual components (`plot`, `flow`, `grid`, `layers`, `tree`, `bars`, `figure`:
`skills/visual-lesson/references/components.md`); they already follow the tokens. SVG drawn by hand for a
lesson should use these classes instead of hard-coded colours, so it follows the tokens and
dark mode:

| Class | Use |
|---|---|
| `d-line` | main strokes (axes, outlines) |
| `d-muted` | secondary strokes (grid, guides), drawn in `--text-muted` |
| `d-accent`, `d-accent2` | highlighted strokes |
| `d-good`, `d-bad` | correct / incorrect paths |
| `d-fill` | neutral filled shape (boxes) |
| `d-fill-accent` | highlighted filled shape |
| `d-solid-accent`, `d-solid-accent2`, `d-solid-line`, `d-solid-muted`, `d-solid-good`, `d-solid-bad` | solid fills: dots, bars, arrowheads in `<marker>` |
| `d-text`, `d-text-muted`, `d-text-accent` | labels (14px; accent is bold) |
| `d-halo` | added to a label: outline in the background colour, readable over lines |
| `ls-draw` | added to a `path` or `line`: it draws itself when its step arrives |

Arrowheads are built in: `marker-end="url(#als-arrow)"` (also `-accent`, `-accent2`, `-muted`, `-good`, `-bad`).

Rules for SVG: one `viewBox` (e.g. `0 0 600 320`), no fixed width/height, no scripts or event handlers
(stripped), stroke widths 1.5–3, labels ≥ 14px in viewBox units, every element to reveal gets an `id`
referenced from the slide's `steps`. Group parts that appear together in a `<g id="…">`. Leave room for
text spacing and Arabic glyphs (about 8px per character at 14px); labels use `unicode-bidi: plaintext`.

Steps accumulate: once shown, an element stays. Earlier steps turn muted (`--text-muted`), the current step
is drawn in `--accent` with a soft glow. A `-id` token in `steps` no longer hides an element; `!id` marks
it. Wide drawings (viewBox wider than 520) put the slide's explanation under the drawing, not beside it,
so labels are not scaled below 14px. The page gives every drawing `role="img"`, a `<title>`, and a
`<desc>`; the ready-made components also get a screen-reader list or table (`ALS.viz.altHtml`).

### Component geometry worth knowing (`viz.js`)

- **plot `areas[]`**: `{ curve, base, fn, from, to, id, label, tone }`. Fills between a curve (`curve`, a
  curve id, default the first curve; or `fn`, an expression) and the x-axis, or between two curves with
  `base` (a curve id). `from`/`to` are clamped to the x range. Ids default to `a1`, `a2`…; `tone` is
  `accent` (default), `accent2`, `good`, `bad` or `muted`. Areas are painted under the curves; as auto steps
  each area is its own step after the curves. The text alternative names them ("Shaded area: …, under …,
  from 0 to 2"). Classes `d-area d-area-<tone>`. The `label` goes inside the region at its roomiest spot when a
  label-sized box fits there clear of the tick labels; otherwise above the region with a short leader
  (`d-muted` line), clear of the curve. It is never drawn on the axis or over tick labels.
- **plot and bars `ylabel`**: drawn in its own band above the plot area, clear of the top tick label.
- **flow `at: [col, row]`**: a node with `at` sits in that column and row even when it is alone in its
  column; rows may be fractional (`0.5` centres a node between rows 0 and 1). Nodes without `at` fill the free
  rows of their column. A labelled edge between two nodes of one column widens the row gap to fit its label;
  an edge label to the next column widens that column gap (to the whole label, up to 120, or to its longest
  word, up to 170, since a longer label wraps).
- **flow `"shape": "cycle"`** (3 or more nodes): nodes on an ellipse (a circle for 3 nodes), clockwise from
  12 o'clock in the order given, edges bowed outwards; it widens with the widest box and the longest edge
  label and is about 0.55 as tall as wide. A cycle never wraps into rows, however long its labels.
- **flow back edges** (`e.back`, or the reverse of an edge already drawn) that span more than one layer, would
  cross a box, or (in `"dir": "down"`) go to the layer just above, are routed around the boxes in a lane:
  below or above the row (right or left of the column in `dir: down`), on the side where the path meets no box
  and both ends are the outermost of their layers; an end that is not outermost leaves through the gap between
  layers. Each lane's label sits beyond the outermost lane on its side. The viewBox grows to hold routed edges
  and labels, and may start at a negative coordinate. A back edge whose bow would pass through a box, and an
  authored `curve` that meets a box at every size on both sides, are routed the same way.
- **feedback loops in a long row**: a left-to-right flow with a back edge whose row would be wider than 800
  runs top to bottom instead of wrapping (wrapping would send the loop across the rows). Two loops that share
  a node then take one lane each, one on each side.
- **flow edges never pass through a box** that is not one of their ends: an edge that would is bowed to the
  other side, then further (up to 230 units), until it clears. The render check reports what is left
  (`R-OVL-1`, "edge a → b crosses c"), also for hand-drawn diagrams whose groups use `id="a>b"`.
- **plot legend**: placed after everything else, in the first corner of the plot area where it covers no
  curve, point or label (top right, top left, bottom right, bottom left; `"legend": "left"` starts on the
  left). When every corner is taken it goes in a band above the plot (one row if it fits), so the plot never
  gets wider.
- **flow edge `curve`**: the size of the bow, in viewBox units (the control point's offset from the edge's
  midpoint; the visible bulge is about half). Positive bows away from the nearest other box, negative towards
  it; `curve: 0` is straight. A bow that would still meet a box is deepened (up to 170), then tried on the
  other side.
- **flow edge labels** are placed after every edge is drawn, clear of every box, every edge and the labels
  placed before them: along the edge (middle, then 0.4/0.6, 0.3/0.7, 0.2/0.8), above or below a flat edge,
  beside a steep one, whole or wrapped at 140, 100 or 70 units (only at spaces outside `$…$`, so a formula is
  typeset whole on one line). When no spot is clear, the one with the least in its way (a box or label counts
  far more than a line). The render check reports a label over a node box (`R-OVL-1`, `"… over node c"`).
  A flow's `<svg>` carries `data-dir="down|right"` (the direction used, automatic or authored), so a
  small-label warning names the right remedy: a top-to-bottom flow scaled to the screen height is reported in
  units tall, not wide.
- **figure height**: a drawing (`.ls-svg svg`, figure image) gets the height left once the slide's heading
  (kicker, title, step dots, lead) and its caption stack are on screen (`--ls-fig-max`, set per slide by
  `fitFigure` in `lesson.html`; print keeps 56vh). Floor: 0.97 of the viewBox height (labels stay at about
  13.6px or more), never more than 56vh. When the floor does not fit and the drawing is narrow enough, the
  caption stack moves beside it (`.ls-diagram.is-side-cap`, caption column at least 260px). Long explanation
  prose sits beside or below and is what scrolls.
- **display maths** never scrolls: a formula wider than its box is scaled down to 80 %; if that is not
  enough it is set as a breakable line (`\displaystyle`, breaks after `=`, `+` and other operators, centred,
  class `is-wrapped`); only a part that cannot break shrinks further, to half size. `R-OVF-1` (error) is left
  for a formula that is still cut off. Inline maths never breaks inside a line unless it is wider than its
  column (`.may-break`), and a unit right after it stays with it.
- **answer fields** (predict rows, pitfall `ask`, "My guess", the opening question): one line high when empty
  (40 px) and growing with the text up to 15rem; the label is the placeholder and the accessible name. The
  opening question keeps its visible note; the general "not graded" note is read out and shown on hover.
- **figure mark chips** show the mark's `label` outside its box, so they never cover what it marks: just above
  the top edge, flush with its start; just below when there is no room above (within the image, off other
  chips and boxes); then the same at the end edge; only then inside the box (top, then bottom). A chip shows its
  number if no spot is free (the label stays in the caption and the tooltip). A label is rich inline text, so
  `"$w^*$"` is typeset (chips are placed again once the maths library has loaded).
- **render check and images**: the check measures one slide at a time, after every image on it has loaded and
  decoded on the element itself and two frames have laid it out; an image that never loads is `L-IMG-1` and its
  chips are not measured. It runs at exactly 1280×800 (a DevTools session; the summary line names the size, and
  a run at another size says so).
- **figure key**: a chip that can only show its number gets a line under the figure ("2 axon hillock"),
  shown while its mark is on screen (all lines on paper).
- **dark mode figures**: a lecturer image sits on `--bg-sunken` and is dimmed (`brightness(.8)`), so a white or
  cream image does not glare; print is unchanged.
- **grouped numbers** ("20 000"): the groups are joined by a narrow no-break space (U+202F) everywhere (text,
  tables, drawing labels), so the number never wraps and stays one left-to-right run on an Arabic page. A
  one-letter Arabic prefix written onto a number or Latin run ("و+67 mV") gets a thin space.
- **ions next to quotes**: guillemets, low quotes and Arabic punctuation are peeled off a token before the
  automatic maths looks at it, so «Na⁺» stays upright text.
- **plots**: tick numbers use the interface font (`d-tick`); curves are masked where a tick number sits; a
  point label takes the corner round its point with the least in the way (the edge, tick numbers and labels
  already placed for earlier points count most, then another point's dot, a curve under its halo least), so
  two close points label opposite corners; the y-axis title sits above the top of its axis. Axes go through 0
  unless a curve, point or scatter mark would run through that axis's tick numbers, then that axis moves to the
  edge (`"axes": "zero" | "edge"` decides it); the tick number where the other axis crosses is left out. Every
  curve gets its own colour (an authored style that repeats moves on to an unused colour). The render check
  reports a curve or point that still runs through a tick number (`R-OVL-1`).
- **grids**: a column label gets its typeset width plus a gap (maths adds the space around `=`, `+` …); a number
  cell is shown in its shortest form, a string as written (`"0.240"`), and `heat` reads numeric strings. Labels
  side by side with no gap are `R-OVL-1` (`"… touches …"`).
- **layers**: units grow to hold their labels (radius 15 up to 30, rows and columns spaced to match), so
  `"$x_1 = 1$"` fits; a longer label spills out of its circle and the render check reports it (`R-OVL-1`,
  `"… spills out of L2"`, for any label written inside its own node's circle or box).
- **bars**: a positive value is at least 4 units tall, so a highlighted small bar is visible.
- **flow steps**: an edge back to a node shown earlier (a feedback loop) appears one step after its source (on
  the last step when the source is last), where the text usually turns to it.
- **raw TeX** left in visible text (a `$…$` pair, half a formula such as `$f_{out}(1`, or a command such as
  `\alpha` outside the dollars), in prose or drawing labels, is `R-MATH-1`; code and typeset maths are skipped.
  Text inside `"svg"` is never typeset, so there it asks for Unicode.
- **automatic maths** leaves a letter before a number ("A 255 × 255 image": only `255 × 255` is maths) and a
  lone middle dot between tags ("B-LOC · O · O") as text; a middle dot in an equation (`w · x + b > 0`) is still
  maths. Automatic maths carries the class `als-math-auto`, and the render check reports one that holds an
  article or a capitalised word (`R-MATH-1`).
- **inline code** is set at 0.94 em of the text around it; the size rule judges that text, which the lesson can
  change, not the code.
- **drawing labels** render the caption marks `**bold**`, `*italic*` and `_italic_` (as tspans); hand-drawn
  SVG text gets the same number grouping and right-to-left isolation as generated labels.
- **Present view** closes the outline while it is on (not remembered; it comes back on leaving) and, from
  1100 px, sets type at 112.5 % (the status-bar text zoom still overrides it).
- **print**: the key point is placed after the last block of the slide body, which is laid out as block flow on
  paper, and never starts a page on its own (`break-before: avoid`).
- **code with an explanation** sits beside it (1.5 : 1) from 900 px; when a line would not fit, the explanation
  moves below and the code takes the full width (`.ls-code.is-stacked`). Checked each time the slide is drawn,
  whenever the code box changes width (window, panels, view; a `ResizeObserver`) and when the fonts have
  loaded. About 96 characters fit at 1280×800 and 102 at 1440×900; `R-OVF-1` for code gives the longest line's
  length and how many characters fit.
- **render check and pictures** (`ALS measure`, `ALS shot`) drive one headless Edge or Chrome over the
  DevTools protocol (`als_lib/cdp.py`): an exact viewport, a fresh browser context per page (empty storage),
  and a wait for the page's own done markers (the `als-measure` result, `data-als-ready`, `data-als-need-h`)
  instead of a virtual-time budget, so a busy machine slows the check but does not cut it short. If the
  protocol cannot start, both fall back to one `--dump-dom` / `--screenshot` run per page.

### Index conventions (behaviour as built; one rule to state in the skill)

**Counting a learner sees is 1-based; positions in a list the author wrote are 0-based.**

| Field | Base | Note |
|---|---|---|
| `check.answer` | 0 | index into `options` (0 = first option, shown as A) |
| `check.feedback[k]`, `explain_steps[k]`, `captions[k]`, `code.explain[k]` | 0 | positional: item k belongs to option k / step k+1 |
| `bars.highlight` | **1** | bar numbers, matching the bar ids `b1`, `b2`…; `[4]` marks the fourth bar |
| `code.highlight` | 1 | line numbers of the code, one list per step |
| generated part ids | 1 | plot `c1` `a1` `s1` `l1` `p1` `t1`, bars `b1`, layers `L1`/`E1`, tree `n1`, grid `r1c1`, `row1` |
| figure `marks` | (order) | chips that cannot show their label show the 1-based mark number |
| URL `?slide=`, `&step=` | 1 | numbered as in the data file |

## Render check, deep links and screenshots

A built lesson accepts URL options: `?slide=N` (1-based, numbered as in the data file; hidden-depth slides
switch the page to `deep`), `&step=K|last|all`, `&view=guided|study|present`, `&mode=light|dark` (not stored),
`&still=1` (animations jump to their end state, no toasts or tooltips) and `?measure=1`. With `measure=1`
the page waits for maths and fonts, switches to the deepest depth, walks every slide at every step in the
window it has, and appends `<script type="application/json" id="als-measure">` with
`{"done", "slides", "viewport", "mode", "view", "math", "steps", "findings": [{rule, severity, slide, step,
title, field, found, why, fix}], "ms"}`. `ALS measure` and `ALS shot` (`shared/references/cli.md`) drive
this in a headless browser. The rule ids (`R-OVF-1`, `R-OVL-1`, `R-CLIP-1`, `R-CON-1`, `R-FNT-1`,
`R-MATH-1`) and their severities live in `MRULES` in `lesson.html` and must match `findings.RULES`
(a test checks this). Contrast is computed against the real composited background (card, filled shapes
under the label, halos), for past steps too; size minima are body 18 px, other content text 16 px,
drawing labels 14 px, UI chips exempt.

Slides taller than the window are not findings: the page emits them with severity `info` (the title, drawing
and current caption cannot be on screen together; a check's question and options; main content more than
250 px over), and `ALS measure --verbose` lists them; `ALS build` never prints them. When the browser stops
before the page writes its result, `measure` runs it once more with a longer virtual-time budget (60 s, then
180 s) before reporting the check as skipped. On a deep link the page also sets `data-als-need-h` on `<html>`:
the window height that shows the whole slide, which `ALS shot` uses so a picture is as tall as the slide.

## Changing the look

1. Edit the tokens in `shared/design-systems/theme.css`, in both the light block and the
   `[data-als-mode="dark"]` block.
2. Run `python -m unittest discover tests`; a test checks every token is defined in both modes.
3. Rebuild the showcase (`python tools/build_examples.py`) and look at it in light, dark and Arabic.

## Right-to-left, scrollbars and the status bar

- `theme.css` has a `[dir="rtl"]` block with the Arabic font. Layout CSS uses logical
  properties, so pages mirror automatically; maths, code and diagrams stay left-to-right.
- Scrollbars use the token colours (`base.css`). Display formulas scale to fit instead of scrolling.
- `--status-bg` colours the status bar. Hideable regions are tagged with `ALS.panel(id, node)`.
