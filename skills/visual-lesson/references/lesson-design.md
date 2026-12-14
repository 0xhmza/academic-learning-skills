# Lesson Design Reference

Self-paced visual lessons replace a live lecture. Unlike live talks (where minimal slides pair with spoken
narration), self-paced study benefits from permanent, structured text paired with stepped visuals:
learners can re-read, integrate equations with prose, and control pacing without transient audio overload.

## File Envelope

```json
{
  "als": "1", "kind": "lesson",
  "title": "…", "subtitle": "…", "module": "<id>", "subject": "…",
  "mode": "learn", "grounding": "bridged", "depth": "medium", "explain": "full", "lang": "en",
  "sources": [{ "id": "L3", "title": "Lecture 3", "file": "sources/L03.pdf" }],
  "macros": { "\\att": "\\operatorname{Attention}" },
  "slides": [ … ]
}
```

- `mode`: `"learn"` (default standalone teaching), `"revise"` (compact exam review), or `"present"`
  (live-talk deck). Presets eliminate broken combinations like `depth: "deep"` + `explain: "short"`.
- `grounding`: `"bridged"` (default when `strict_only=off`: `src` required on source slides, badged
  `bridge`/`intuition` allowed) or `"strict"` (`strict_only=on`: zero `bridge` or `grounded: false`).
- `macros`: LaTeX shorthands available across all math strings. **Every defined macro must be used in
  at least one slide** (unused macros fail the build).
- `lang`: interface + content language (`en`, `de`, `ar`, …). `ar`, `he`, `fa`, `ur` mirror RTL
  automatically while keeping maths, code, and drawings LTR.
- Rich text supports `**bold**`, `*italic*`, `` `code` ``, links, `- lists`, `$inline$`, `$$display$$`.
  Double backslashes in JSON (`"$\\frac{a}{b}$"`). Fields `math`, `formula`, `sym` take bare LaTeX
  without `$`.

## Slide Fields

| Field | Where it renders | How to write it (`learn` mode) |
|---|---|---|
| `title` | slide heading | **Assertion-Evidence headline**: one complete claim sentence, never a bare noun label |
| `lead` | directly under the heading (renders on `definition`, `quote`, `check`, `recall` too) | **Required on all teaching slides.** 1–2 sentences linking the previous slide to this claim |
| `explain` | side-by-side tutor panel (`ls-aside`) | **Required on all teaching slides** (except `text`, which uses `body`, and `code`, which uses `about`). Full sentences explaining *meaning*, *reason*, *connections*, and citing exact visual labels |
| `bridge` | side panel badged `beyond your notes` | Concise 1–3 sentence context for a term the handout names without defining (only when `strict_only=off`) |
| `intuition` | collapsible `Intuition` drawer (`I`) badged `tutor's own` | Everyday analogy or concrete mental picture — **strongly recommended on core prerequisites and toughest mechanisms** so a solo learner grasps *why* before memorizing symbols |
| `takeaway` | highlighted anchor bar revealed at closing `★ Summary` step in Guided mode | The one sentence to remember before advancing |
| `more` | on demand (key `E`) | Optional deeper derivation, worked edge case, or mathematical proof for curious readers — use on tough concepts so beginners stay uncluttered while advanced readers can go deeper |
| `notes` | on demand (key `N`) | Optional brief presenter cue — never hide essential teaching prose here |
| `src`, `level` | provenance badge, depth filter (`D`) | `src` cites source id + page/slide; optional `level: "medium"|"deep"` enables depth toggle in one file |

On `code`, `explain` is the array of per-step line comments and the overall prose goes in `about`.
On `check`, `explain` is the post-answer feedback explaining why the right choice holds and why distractors fail.

## Seven Research-Backed Principles

Every `learn`-mode lesson applies these seven evidence-backed principles:

1. **The Big Why, Structure & Prior Knowledge.** Open with a concrete motivating problem (why this idea
   exists) and a brief prior-knowledge activation prompt before formal machinery. Use `objectives` ("After
   this lesson you can…") and `section` signposts (for lessons > 10 slides) that reconnect to the arc.
2. **Assertion-Evidence Headlines.** State the takeaway claim in every content slide's `title`, backed
   by concrete visual/worked evidence rather than keyword lists.
   - *Bad:* `"Variability"` / `"Scaled Dot-Product"` / `"Eigenvalues"`
   - *Good:* `"One meaning can take many surface forms"` / `"Dividing by $\\sqrt{d_k}$ keeps softmax gradients alive"` / `"An eigenvector keeps its direction under $A$"`
3. **Spatial Contiguity (No Split-Attention).** Never dump an unlinked explanation column next to a
   silent SVG. Every stepped visual needs substantive per-step `captions` directly below the active
   highlight, and the adjacent `explain` prose must name the **exact node, axis, curve, or cell labels**
   shown in the drawing so the reader never hunts between columns.
4. **Concreteness Fading & Worked Examples.** Teach each core mechanism along three explicit stages:
   - **(a) Concrete case** with verbatim context/numbers (`steps` with `given`/`result`, `grid`, or `plot`);
   - **(b) Stripped schematic** mapping parts to roles (`formula` symbol-by-symbol, `flow`, `layers`, `tree`);
   - **(c) Formal definition/rule** (`definition` / `formula`) paired with a contrasting **`pitfall`** non-example.
5. **Coherence, Signaling & Segmenting.** Reveal one idea per slide and one logical step per `→` press
   in reasoning order (premises before conclusions). **Ban decorative word-box flowcharts** (e.g.
   `Read question → Inspect passage → Check support → Answer`): draw visuals only for real data, curves,
   matrices/grids, architectures, hierarchies, or causal/algorithmic mechanisms. **Never cram 3+ distinct
   mechanisms into one bullet or an unillustrated "kitchen-sink" outlook slide** — either give each major
   companion mechanism its own crisp visual/contrast or defer secondary subtopics to the handover.
6. **Interpolated Transfer Retrieval.** Insert a `check` or `recall` every 4–5 slides (and one before
   `summary`). Test **transfer** on a fresh case ("what happens if…?", "which case breaks…?") — never
   rote recall of "what slide 3 listed". **Every tested term must be explicitly defined on an earlier
   visible slide.** Keep MCQ options **comparable in length and specificity** — never make the right
   answer noticeably longer or more qualified than every distractor (`ALS build` warns on length giveaways).
7. **Expertise Reversal Calibration & Guided Pacing.** Default **Guided** mode reveals one component at a
   time with active-item spotlighting (earlier steps softly dimmed, hover lifts opacity) and holds the full
   `Explanation` + `Key point` until the closing `★ Summary` step (with `X`/`I`/`B` on-demand peek). Pressing
   `V` switches to **Study** view (everything visible side by side for reference/skimming) or **Present** view
   (assertions + visuals only for experienced revision or live delivery).

## Conceptual Fidelity & Mechanism Completeness

Passing structural gates is not enough if a lesson leaves subtle mental-model bugs or omits why a
mechanism is built the way it is. Check every technical/quantitative lesson against these five rules:

1. **Consistent notation, indices, and matrix conventions.** Pick **one** vector convention (row vs.
   column) and maintain it across diagrams, worked examples, and matrix equations — or write the
   transpose explicitly at the transition. Verify every arrow's source and target indices (e.g.,
   $x_i \xrightarrow{W_K} k_i$, never $x_i \xrightarrow{W_K} k_j$). Write explicit input-to-parameter
   matrix projections ($Q = X W_Q$, etc.) so shapes and parameter sharing across positions are obvious.
2. **Stage-boundary and simplification honesty.** Never smuggle multi-stage or future-context behavior
   into a single-stage example without stating the stage boundary (e.g., if a token's query depends on
   a later word, clarify that this requires a deeper layer after prior contextual mixing). Whenever a
   summary table simplifies complexity or drops a term (such as reporting only the core operation
   $O(n^2 d)$ without the $O(n d^2)$ linear projections, or time without $O(n^2)$ memory), state
   explicitly what is counted and what is omitted so numerical comparisons remain accurate.
3. **Verify every concrete number and count.** Recount word distances in quoted sentences, check exact
   coordinates of plotted points, distinguish variance of a single score from variance of a score gap
   ($s_1 - s_2$), and note per-head vs. full-model dimensions when citing realistic hyperparameters.
4. **Cover the five pillars of a core mechanism** (within the 10–18 slide scope, using concise prose or
   badged `bridge` blocks where appropriate):
   - **Design motivation / ablation ("Why this piece?"):** Explain what breaks if a component is removed
     or simplified (e.g., why separate $W_Q, W_K$ break symmetry instead of self-dominated $X X^\top$).
   - **Invariances, equivariances & constraints:** State structural blind spots (e.g., permutation
     equivariance → why positional encodings are mandatory) and active constraints (e.g., causal/padding
     masks, domain boundaries).
   - **Full-object view after a 1-slice trace:** After tracing one row/element numerically, show or
     interpret the full operator (e.g., full $n \times n$ matrix: rows sum to $1$, columns need not,
     asymmetric entries).
   - **Both compute and memory scaling** (plus how parameter count scales with input size).
   - **Executable `code` bridge** (for CS/ML/algorithmic lessons): 6–12 lines of NumPy/PyTorch/pseudocode
     with line-focused `highlight` + `explain[]` tying formulas directly to tensor shapes.
5. **Default-depth completeness.** Every `objectives` promise, `check`/`recall` prerequisite, `"line N"`
   reference, and `summary` anchor must be self-contained **at the lesson's default `depth`**.

## Layouts

| Layout | Key fields | One `→` press reveals | Best for |
|---|---|---|---|
| `title` | `title`, `subtitle`, `kicker` | – | opening hook & motivating promise |
| `objectives` | `points[]` | an objective | 2–4 concrete capabilities ("you can…") |
| `section` | `number`, `title`, `lead` | – | structural shift in lessons > 10 slides |
| `points` | `points[]` of `{text, detail}` | claim + its detail | structured argument (max 4–6 items; every item needs `detail` in `learn`) |
| `text` | `body` (paragraphs) | – | prose argument or verbatim passage analysis |
| `definition` | `lead`, `term`, `definition`, `example`, `kind` | the example | formal definitions, theorems (after concrete case) |
| `formula` | `formula`, `parts[]` (`{sym, means}`), `note` | a symbol part | central equation unpacked symbol by symbol |
| `steps` | `given`, `steps[]` (`{text, math, why, level}`), `result` | a row (earlier dim) | derivations, proofs, numerical worked examples |
| `table` | `columns[]`, `rows[][]`, `reveal: "all"` | a row | multi-attribute comparisons, complexity trade-offs |
| `compare` | `columns[]` of `{heading, text, points[]}` | a column | 2–3 confusable concepts side by side |
| `timeline` | `events[]` of `{when, what, detail}` | an event | historical or causal progression |
| `code` | `lang`, `code`, `highlight[][]`, `explain[]`, `about` | highlighted lines | algorithms linked directly to math/concepts |
| `quote` | `lead`, `quote`, `by`, `comment` | – | verbatim passage, dataset excerpt, or theorem wording |
| `pitfall` | `wrong`, `why`, `right` | mistake → why → fix | contrasting non-example or common misconception |
| `recall` | `lead`, `question`, `answer` | the answer | pretesting prediction or "why / what if" self-explanation |
| `check` | `lead`, `question`, `options[]`, `answer`, `explain` | answer + feedback | multiple-choice transfer check with diagnostic distractors |
| `summary` | `points[]` | a takeaway | closing synthesis tied back to `objectives` |
| `plot`, `flow`, `grid`, `layers`, `tree`, `bars`, `figure`, `diagram` | see `components.md` | a visual step + caption | real mathematical, quantitative, or architectural visuals |

## Fail-Closed Build Gates (`ALS build`)

`ALS build` exits non-zero if any of these fail (fix the JSON and rebuild):

| Gate | `learn` | `revise` | `present` |
|---|---|---|---|
| Max slides per lesson file | 18 (target 10–15) | 18 | 18 |
| Unused LaTeX `macros` | Hard error | Hard error | Hard error |
| Broken LaTeX (unwrapped `\cmd` or unpaired `$`) | Hard error | Hard error | Hard error |
| Banned meta-reporting phrases | Hard error | Hard error | – |
| `lead` on every teaching slide | Hard error | – | – |
| `explain` (`about` on `code`, `body` on `text`) | Hard error (>=15 words) | Hard error | – |
| Total explanation words per teaching slide | Hard error (>=45 words; aim 65–130) | Hard error (>=20 words) | – |
| Every `points` item has `detail` | Hard error | – | – |
| Every math `steps` row has `why` | Hard error | – | – |
| Visual `captions` match step count & non-empty | Hard error | Warn | Warn |
| Grid `rowLabels`/`colLabels` match matrix size | Hard error | Hard error | Hard error |
| `check` has non-empty `explain` feedback | Hard error | Hard error | – |
| `steps` `"line N"`/`"step N"` shifted by hidden `level` row | Hard error | Hard error | Hard error |
| Visible `objectives`/`summary`/`check`/`recall` citing hidden-depth-only term | Hard error | Hard error | – |
| Isolated `flow` node / giveaway-longest MCQ option | Warn | Warn | Warn / – |
| `src` on grounded slides (`bridged`/`strict`) | Hard error | Hard error | Hard error |
| `bridge` / `grounded: false` when `strict_only=on` | Hard error | Hard error | Hard error |

### Before vs. After (Same Source Slide)

**Before (fails build — topic label, bare bullets, meta-reporting, no explanation):**
```json
{ "layout": "points", "title": "Eigenvalues",
  "points": ["Av = λv", "v ≠ 0", "det(A − λI) = 0"],
  "explain": "The lecture slide lists the eigenvalue equations.", "src": "L7 s.5" }
```

**After (passes every gate — claim headline, lead bridge, per-point details, direct tutor prose, takeaway):**
```json
{ "layout": "points",
  "title": "An eigenvector keeps its direction under $A$",
  "lead": "Most vectors rotate when you multiply them by a matrix. The rare vectors that stay on their own line reveal how the matrix behaves overall.",
  "points": [
    { "text": "$A\\mathbf v = \\lambda\\mathbf v$",
      "detail": "Multiplying $\\mathbf v$ by $A$ returns the same direction scaled by the scalar $\\lambda$, turning a matrix action into ordinary multiplication." },
    { "text": "$\\mathbf v \\neq \\mathbf 0$",
      "detail": "You exclude the zero vector because $A\\mathbf 0 = \\lambda\\mathbf 0$ holds trivially for every $\\lambda$ and tells you nothing about $A$." },
    { "text": "$\\det(A - \\lambda I) = 0$",
      "detail": "Rewriting the definition as $(A - \\lambda I)\\mathbf v = \\mathbf 0$ shows a non-zero $\\mathbf v$ exists only when $A - \\lambda I$ is singular." }
  ],
  "explain": "Read the three lines as one logical chain. Start from the scaling equation, rule out the trivial zero solution, and rearrange into a homogeneous system. In practice you never guess eigenvectors first: you solve $\\det(A - \\lambda I) = 0$ for the scalars $\\lambda$, then substitute each $\\lambda$ back to find its directions $\\mathbf v$.",
  "takeaway": "Find eigenvalues from $\\det(A - \\lambda I) = 0$, then find eigenvectors from $(A - \\lambda I)\\mathbf v = \\mathbf 0$.",
  "src": "L7 s.5" }
```

## Subject Patterns

- **Maths / physics:** motivating problem → `objectives` → concrete case (`steps` or `plot`/`diagram`) → `definition` → `formula` parts → derivation (`steps` with `why`) → `pitfall` → transfer `check` → `summary`.
- **CS / ML / NLP:** motivating concrete example (verbatim input/sentence) → `objectives` → trace on numbers (`grid` or `plot`) → architecture/mechanism (`flow`/`layers`) → `formula` parts → `code` with line focus & `about` → `pitfall` → `compare`/`table` → transfer `check` → `summary`.
- **Biology / medicine:** motivating clinical/biological puzzle → `objectives` → structure (`figure` with marks or `diagram`) → process (`flow`/`timeline`) → normal vs. pathology (`compare`) → `pitfall` → transfer `check`.
- **Philosophy / literature / history:** motivating question → `objectives` → verbatim passage (`quote`) → close reading (`text`) → argument reconstruction (`steps`) → objection & reply (`compare`) → transfer `check`.
- **Economics / law:** concrete case (`quote`/`text`) → `objectives` → mechanism (`plot` of curves or `tree` decision rule) → `definition` → worked application (`steps`) → `pitfall` → transfer `check`.

## Depth Tagging & Token Economy

- Optionally tag 1–3 truly self-contained bonus slides (historical outlook, optional comparison, extra
  worked case) with `"level": "deep"` so readers can toggle depth with key `D`. **Default-depth
  completeness rule:** **never** tag a prerequisite slide, a derivation step cited by `"line N"` or by
  a later slide, or any concept promised by `objectives` / recapped in `summary` as `"level": "deep"`.
  `ALS build` fails closed if a hidden `level` row shifts cited line numbers or if visible
  `objectives`/`summary`/`check`/`recall` reference a term introduced only on a hidden slide.
- `ALS pdf <out.html> --query print=1` automatically prints every depth level (everything revealed) unless
  an explicit `depth=` query parameter (e.g. `print=1&depth=medium`) is passed.
- Keep each lesson file ≤ 18 slides total.
- Scaffold with `ALS new lesson --outline …`; read extracted `.txt` pages, not whole PDFs; prefer
  built-in components over hand-written SVG; define `macros` only for expressions repeated 3+ times.
