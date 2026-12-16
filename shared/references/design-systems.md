# Design systems

Every page uses one design system in the spirit of shadcn/ui: `base.css` holds the component contract
(cards, buttons, inputs, tabs-style segmented controls, badges, alerts, menus, toasts, status bar) and
`theme.css` holds the tokens for light mode, dark mode (`[data-als-mode="dark"]`) and right-to-left
(`[dir="rtl"]`). Pages switch light/dark without rebuilding. Fonts (Geist, Geist Mono, IBM Plex Sans
Arabic) load from Google Fonts when online and fall back to system fonts offline.

| Token group | Values |
|---|---|
| Surfaces | `--bg` white / `#0a0a0a`, `--bg-elev` (cards), `--bg-sunken` (muted fills, hovers) |
| Text | `--text`, `--text-strong`, `--text-muted` (secondary copy), `--text-faint` (decoration only) |
| Lines | `--border`, `--border-strong` (inputs), `--ring` (focus) |
| Actions | `--primary` near-black / near-white for primary buttons, badges and progress |
| Highlights | `--accent` blue and `--accent-2` violet for diagrams, selection and links in data; `--good`, `--bad`, `--warn` with `-text` and `-soft` variants |
| Shape | `--radius` cards, `--radius-md` alerts and code, `--radius-sm` buttons and inputs, `--radius-chip` badges; `--shadow-xs`, `--shadow`, `--shadow-lg` |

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
| `d-muted` | secondary strokes (grid, guides) |
| `d-accent`, `d-accent2` | highlighted strokes |
| `d-good`, `d-bad` | correct / incorrect paths |
| `d-fill` | neutral filled shape (boxes) |
| `d-fill-accent` | highlighted filled shape |
| `d-solid-accent`, `d-solid-accent2`, `d-solid-line`, `d-solid-muted`, `d-solid-good`, `d-solid-bad` | solid fills: dots, bars, arrowheads in `<marker>` |
| `d-text`, `d-text-muted`, `d-text-accent` | labels (14px / 12px / 14px bold) |
| `d-halo` | added to a label: outline in the background colour, readable over lines |
| `ls-draw` | added to a `path` or `line`: it draws itself when its step arrives |

Arrowheads are built in: `marker-end="url(#als-arrow)"` (also `-accent`, `-accent2`, `-muted`, `-good`, `-bad`).

Rules for SVG: one `viewBox` (e.g. `0 0 600 320`), no fixed width/height, no scripts or event handlers
(stripped), stroke widths 1.5–3, labels ≥ 12px, every element to reveal gets an `id` referenced from the
slide's `steps`. Group parts that appear together in a `<g id="…">`.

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
