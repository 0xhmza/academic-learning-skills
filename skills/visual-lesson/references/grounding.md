# Grounding Reference for Visual Lessons

A visual lesson must stay faithful to the lecturer's course while still teaching clearly to a student
reading alone. Avoid the **Grounding Paradox** — where fear of adding context produces vague, defensive
summaries of the PDF instead of actual teaching.

## The Three Grounding Rules

### 1. Self-Contained Quoting
Whenever a slide analyses a passage, example sentence, dataset excerpt, theorem wording, or problem
statement from the course material, **put that exact excerpt on screen** (in `quote`, `given`, `lead`,
`example`, or `body`) before discussing or questioning it.
- **Bad:** Asking what makes the "1937 treaty" SQuAD question unanswerable without ever showing the
  passage or the question.
- **Good:** Show the passage and question verbatim on screen first, then walk through why the passage
  contradicts or lacks support for the asked span.

### 2. Zero Meta-Reporting
Teach the subject directly in second person ("you", present tense). Never narrate what the handout does
or does not say. `ALS build` rejects meta-reporting phrases as hard errors.

| Banned meta-reporting | Direct teaching replacement |
|---|---|
| *"The motivation slide mentions that language is ambiguous."* | *"One sentence can carry two completely different meanings depending on how you group its words."* |
| *"The slides name Cohen's kappa and Krippendorff's alpha to motivate annotation quality. They do not specify their formulas."* | Teach the core idea of chance-corrected agreement directly, and put a concise 1–2 sentence definition of Cohen's $\kappa$ inside a badged `bridge` block (or omit the unnamed metrics if `strict_only=on`). |
| *"As quoted on the slide, the source example shows…"* | *"Look at the sentence 'I ate pizza with friends' versus 'I ate pizza with olives': …"* |

### 3. Tagged Gap-Bridging (`strict_only=off` vs `strict_only=on`)
Handouts are telegraphic by design — they often drop a term or metric name with no definition.

- **Default (`strict_only=off`, envelope `"grounding": "bridged"`):**
  - Every course-based content slide **must** carry `src` citing the material (`"L3 s.12"`).
  - Never invent course claims, exam policies, or alternative notation; keep the lecturer's symbols and
    definitions verbatim.
  - When a slide names a concept the material does not define, bridge the gap cleanly using:
    - **`bridge`** (on any slide): renders in the side panel under **Background** with the badge
      `beyond your notes`. Keep it brief (1–3 sentences) and strictly focused on making the cited slide
      intelligible to a first-time learner.
    - **`intuition`** (on any slide): renders under **Intuition** with the badge `tutor's own` for an
      everyday analogy or mental picture.
    - **`"grounded": false`** (whole slide, rare): only if a full prerequisite slide is needed; badged
      `beyond your notes` and exempt from `src`.
- **Strict-only (`strict_only=on`, envelope `"grounding": "strict"`):**
  - `ALS build` rejects both `bridge` and `grounded: false`.
  - Explaining *what the cited page already states* (meaning, reasons, how to read a formula/graph,
    mechanical algebra between two printed lines) is always allowed and required.
  - If a handout lists an undefined term and you cannot ask the student, **omit that term** from the
    slides rather than writing meta-reporting, and list it under **Left out or unclear** in the handover.

## Citation Format

List every source in the envelope's `sources` array:

```json
"sources": [
  { "id": "L3", "title": "Lecture 3: Self-Attention", "file": "sources/L03.pdf" }
]
```

Cite on every content slide (all slides except `title`, `section`, `summary`, and `grounded: false`
slides) with `"src": "<id> <locator>"`:
- Slides: `"L3 s.12"` or `"L3 s.12-14"`
- Script / textbook pages: `"Script p.44"` or `"T ch.4 p.88"`
- Combined pages: `"L3 s.5; T p.88"`
- Never fabricate page numbers, DOIs, URLs, or quotes. If two sources conflict or a line looks erroneous,
  surface the discrepancy clearly and cite both.

## Interactive vs. Unattended Runs

- **Interactive session:** Read all relevant pages first, collect blocking ambiguities (wrong file/version,
  unreadable figure even after inspecting PNG, contradictory formulas), and ask once with concrete
  options — always including "leave it out". Do not ask about settings already resolved by `ALS settings`.
- **Unattended / batch run (or user says "don't ask"):** Never stall or emit broken placeholders. Apply
  Rule 3 (badged `bridge` when `strict_only=off`, or clean omission + handover note when `strict_only=on`).
