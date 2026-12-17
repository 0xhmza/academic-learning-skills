"""Layout skeletons for `als.py new lesson --outline ...`.

Every teaching layout includes the required Study-view fields (`lead`, `explain`/`about`, per-point
`detail`, step `why`, visual `captions`, `takeaway`, `src`) and the learner turns (`predict` on a step
row, per-option `feedback` on a check, `ask` on a pitfall), so a scaffolded file guides the author to
satisfy every gate from the start. The token `pre` adds an opening guess (a check with `"pre": true`);
the first `steps` slide after it (else the next teaching slide) gets `resolves` pointing at it.
"""
from __future__ import annotations

import copy

LAYOUTS: dict[str, dict] = {
    "title": {
        "layout": "title",
        "title": "Lesson title",
        "subtitle": "Concrete motivating question or promise of what you will understand",
        "kicker": "Module · Week N",
    },
    "objectives": {
        "layout": "objectives",
        "title": "After this lesson you can",
        "points": [
            "explain the core concept and why it matters in your own words",
            "apply the formal rule to a concrete case and spot common pitfalls",
        ],
        "src": "",
    },
    "section": {
        "layout": "section",
        "number": 1,
        "title": "Part title as a clear signposted shift",
        "lead": "One sentence linking what you just learned to what this part solves.",
    },
    "points": {
        "layout": "points",
        "title": "Write a full-sentence claim headline here",
        "lead": "One or two sentences connecting the previous slide to the claim you are proving now.",
        "points": [
            {
                "text": "First concrete claim",
                "detail": "Explain what this claim means and why it holds in plain language.",
            },
            {
                "text": "Second connected claim",
                "detail": "Explain how this follows from the first claim or what goes wrong without it.",
            },
        ],
        "explain": "Write what a lecturer would say aloud while this slide is up: unpack the mechanism, connect the points to your running example, and address the reader directly as 'you'.",
        "takeaway": "One sentence to remember from this slide.",
        "src": "",
    },
    "text": {
        "layout": "text",
        "title": "Write a full-sentence claim headline here",
        "lead": "One or two sentences framing why this passage or argument matters now.",
        "body": "Two or three short paragraphs unpacking the argument in full sentences. Quote any referenced passage or case verbatim so every claim stands completely on its own.\n\nBold each **key term** when it first appears and connect every step back to the motivating problem.",
        "takeaway": "The conclusion of the passage in one sentence.",
        "src": "",
    },
    "definition": {
        "layout": "definition",
        "lead": "Connect the concrete example you just walked through to the formal name you are defining now.",
        "kind": "Definition",
        "term": "Term name",
        "definition": "Precise formal definition in the course's notation and terminology.",
        "example": "A concrete worked example from the material showing the definition in action.",
        "explain": "Unpack the definition in plain language: explain what each condition does, why it is required, and what fails if you drop it.",
        "intuition": "Optional everyday analogy or mental picture (shown with a tutor's own badge).",
        "takeaway": "One-line operational rule for recognising or applying this term.",
        "src": "",
    },
    "formula": {
        "layout": "formula",
        "title": "State what the formula computes as a full-sentence claim",
        "lead": "Bridge from the schematic or example to the compact symbolic form below.",
        "formula": "\\hat y = \\sigma(w^\\top x + b)",
        "parts": [
            {"sym": "x", "means": "input feature vector"},
            {"sym": "w,\\ b", "means": "learned weights and bias"},
            {"sym": "\\sigma", "means": "activation mapping the score to $(0, 1)$"},
        ],
        "explain": "Read the whole equation aloud in words, explain how each symbol affects the output when it grows or shrinks, and tie it back to the concrete example.",
        "takeaway": "One sentence capturing what the equation measures or transforms.",
        "src": "",
    },
    "steps": {
        "layout": "steps",
        "title": "State what this derivation or worked example establishes",
        "calc": [],  # optional, hidden: "<arithmetic> = <value>" for every computed number, checked by ALS validate
        "lead": "State the goal and the core strategy before revealing the first line.",
        "given": "State the exact starting inputs or assumptions from the material.",
        "steps": [
            {"text": "First step", "math": "a = b", "why": "state the rule used and why it applies here"},
            {"text": "Second step", "predict": "Ask what the learner expects this step to give before it is shown.",
             "math": "b = c", "why": "explain how this follows from line 1"},
        ],
        "result": "State the final result and what it means for the concrete case.",
        "explain": "Explain the logic tying the steps together, highlight the pivotal step where learners usually get stuck, and interpret the final result.",
        "takeaway": "The general pattern or rule demonstrated by this walkthrough.",
        "src": "",
    },
    "plot": {
        "layout": "plot",
        "title": "State the exact relationship or trend the curve proves",
        "lead": "Explain what input varies along the horizontal axis and what question this graph answers.",
        "x": [-6, 6],
        "y": [0, 1],
        "xlabel": "$z$",
        "ylabel": "$\\sigma(z)$",
        "curves": [{"id": "sig", "fn": "1/(1+exp(-x))", "label": "$\\sigma(z)$"}],
        "lines": [{"y": 0.5, "label": "$0.5$"}],
        "points": [{"at": [0, 0.5], "label": "$(0, 0.5)$"}],
        "steps": [["axes"], ["sig"], ["l1", "p1"]],
        "captions": [
            "Set up the horizontal score axis $z$ and vertical probability axis $\\sigma(z)$.",
            "Trace the curve $\\sigma(z)$: it saturates near $0$ for large negative $z$ and near $1$ for large positive $z$.",
            "Pinpoint $(0, 0.5)$ on the dashed $0.5$ guide: zero score means equal odds.",
        ],
        "explain": "Walk through the plot using its exact labels ($z$, $\\sigma(z)$, and $(0, 0.5)$): explain why the curve bends where it does and what that shape means for computation.",
        "takeaway": "The single geometric insight to take from the graph.",
        "src": "",
    },
    "flow": {
        "layout": "flow",
        "title": "State the real architecture or causal mechanism shown below",
        "lead": "Explain what enters this mechanism and what transformation it performs (never use flow for generic word boxes).",
        "nodes": [
            "x: Input $x$",
            {"id": "h", "label": "Hidden $h$", "sub": "ReLU", "style": "accent"},
            "y: Output $\\hat y$",
        ],
        "edges": ["x>h: $W_1$", "h>y: $W_2$"],
        "captions": [
            "Feed the input vector $x$ into the first linear projection.",
            "Multiply by $W_1$ and apply ReLU at Hidden $h$ to introduce nonlinearity.",
            "Multiply by $W_2$ to produce the final prediction Output $\\hat y$.",
        ],
        "explain": "Explain how data or causality flows across the exact labelled nodes (Input $x$, Hidden $h$, Output $\\hat y$) and edges ($W_1$, $W_2$), and why each stage is necessary.",
        "takeaway": "What this architecture or causal chain achieves end to end.",
        "src": "",
    },
    "grid": {
        "layout": "grid",
        "title": "State the matrix or table operation traced below",
        "calc": [],  # optional, hidden: "<arithmetic> = <value>" for every computed number, checked by ALS validate
        "lead": "Explain what the rows and columns represent before stepping through the highlighted cells.",
        "grids": [
            {"id": "in", "label": "input", "rowLabels": ["r1", "r2", "r3"], "colLabels": ["c1", "c2", "c3"], "cells": [[1, 2, 0], [0, 1, 3], [2, 1, 0]]},
            {"id": "k", "label": "kernel", "op": "∗", "cells": [[1, 0], [0, 1]]},
            {"id": "out", "label": "output", "op": "=", "rowLabels": ["r1", "r2"], "colLabels": ["c1", "c2"], "cells": [[2, 5], [1, 1]]},
        ],
        "steps": [
            ["in", "k"],
            ["out", "!in.r1c1:r2c2", "!out.r1c1"],
            ["!in.r1c2:r2c3", "!out.r1c2"],
        ],
        "captions": [
            "Align the $2\\times 2$ kernel with the $3\\times 3$ input grid.",
            "Multiply the highlighted top-left window elementwise by the kernel and sum ($1\\cdot 1 + 2\\cdot 0 + 0\\cdot 0 + 1\\cdot 1 = 2$) into cell $(1,1)$.",
            "Shift the window one column right to compute $2\\cdot 1 + 0\\cdot 0 + 1\\cdot 0 + 3\\cdot 1 = 5$ in cell $(1,2)$.",
        ],
        "explain": "Connect the highlighted cells in input, kernel, and output to the underlying mathematical rule so you can reproduce any cell on your own.",
        "takeaway": "One sentence summarising how each output entry is computed.",
        "src": "",
    },
    "layers": {
        "layout": "layers",
        "title": "State what each layer representation transforms",
        "lead": "Orient the reader to the input dimension, hidden representation, and output units.",
        "layers": [
            {"n": 3, "label": "Input"},
            {"n": 4, "label": "Hidden", "style": "accent"},
            {"n": 1, "label": "Output"},
        ],
        "captions": [
            "Start with three raw features in the Input layer.",
            "Project them densely into four Hidden units that combine features.",
            "Combine the hidden activations into one scalar Output unit.",
        ],
        "explain": "Walk from Input through Hidden to Output using the exact layer names and explain why the intermediate hidden width changes representational capacity.",
        "takeaway": "Why stacked layers outperform a single direct mapping.",
        "src": "",
    },
    "tree": {
        "layout": "tree",
        "title": "State the hierarchy or recursion structure illustrated below",
        "lead": "Explain the branching rule that splits the root into subcases.",
        "root": ["Root", ["Left", "Leaf A", "Leaf B"], "Right"],
        "captions": [
            "Begin at Root, the top-level case or call.",
            "Split Root into its Left and Right subproblems.",
            "Expand Left into base cases Leaf A and Leaf B.",
        ],
        "explain": "Refer explicitly to Root, Left, Right, Leaf A, and Leaf B to show how the branching rule works and where recursion or classification terminates.",
        "takeaway": "The structural rule that determines every split in the tree.",
        "src": "",
    },
    "bars": {
        "layout": "bars",
        "title": "State the quantitative comparison the bars reveal",
        "lead": "Introduce the metric and conditions being compared across the bars.",
        "labels": ["A", "B", "C"],
        "values": [12, 30, 21],
        "unit": "%",
        "highlight": [2],
        "captions": [
            "Compare all three conditions on the same vertical percentage scale.",
            "Condition A sits lowest at $12\\%$.",
            "Condition B peaks at $30\\%$, highlighted as the highest result.",
            "Condition C falls between them at $21\\%$.",
        ],
        "explain": "Interpret the gap between A ($12\\%$), B ($30\\%$), and C ($21\\%$) and explain the causal mechanism that makes B stand out.",
        "takeaway": "What the quantitative comparison establishes for choosing a method.",
        "src": "",
    },
    "table": {
        "layout": "table",
        "title": "State the trade-off or classification this table resolves",
        "calc": [],  # optional, hidden: "<arithmetic> = <value>" for every computed number, checked by ALS validate
        "lead": "Tell the reader which dimensions are being compared across the columns before walking through each row.",
        "columns": ["Method", "Cost", "Use when"],
        "rows": [
            ["Method A", "$O(n)$", "data is already sorted"],
            ["Method B", "$O(n^2)$", "input size is tiny and simplicity matters"],
        ],
        "explain": "Walk across the rows and explain why the asymptotic cost changes with input structure and how to pick cleanly between Method A and Method B in practice.",
        "takeaway": "The decision rule for selecting the right row.",
        "src": "",
    },
    "diagram": {
        "layout": "diagram",
        "title": "State the geometric or structural claim this drawing shows",
        "lead": "Introduce the visual elements before stepping through the custom diagram.",
        "svg": "<svg viewBox='0 0 400 200' xmlns='http://www.w3.org/2000/svg'><g id='axes'><line class='d-line' x1='40' y1='170' x2='380' y2='170'/><line class='d-line' x1='40' y1='170' x2='40' y2='20'/></g><path id='curve' class='d-accent ls-draw' stroke-width='3' d='M40 170 Q 210 -40 380 170'/><g id='label'><line class='d-muted' x1='290' y1='40' x2='222' y2='62' marker-end='url(#als-arrow-muted)'/><circle class='d-solid-accent' cx='210' cy='65' r='5'/><text class='d-text' x='296' y='40'>maximum</text></g></svg>",
        "steps": [["axes"], ["curve"], ["label"]],
        "captions": [
            "Establish the coordinate axes first.",
            "Trace the concave curve rising to a peak and falling symmetrically.",
            "Spot the maximum point where the tangent becomes horizontal.",
        ],
        "explain": "Explain the diagram using its exact labels (axes, curve, maximum) and connect the horizontal tangent at the peak to the zero-derivative condition.",
        "takeaway": "At a smooth interior maximum, the slope drops to zero.",
        "src": "",
    },
    "figure": {
        "layout": "figure",
        "title": "State what the original figure demonstrates",
        "lead": "Orient the reader to the overall layout of the figure before spotlighting its regions.",
        "image": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==",
        "alt": "Figure from the course material",
        "caption": "Overview of the original figure before inspecting each region.",
        "marks": [
            {"x": 10, "y": 15, "w": 35, "h": 30, "text": "Explain what the first spotlighted region does."},
            {"x": 55, "y": 50, "w": 35, "h": 35, "text": "Explain how the second region transforms or responds to the first."},
        ],
        "explain": "Tie both spotlighted regions together so the reader understands how the whole figure works as one connected system.",
        "takeaway": "The main structural lesson captured in this figure.",
        "src": "",
    },
    "code": {
        "layout": "code",
        "title": "State what this code computes and why it is structured this way",
        "lead": "Link the mathematical definition to the executable lines below.",
        "lang": "python",
        "code": "def square(x):\n    return x * x\n\nprint(square(3))",
        "highlight": [[1, 2], [4]],
        "explain": [
            "Define `square(x)` to return the product $x \\cdot x$.",
            "Evaluate `square(3)` to print $9$.",
        ],
        "about": "Walk through how the implementation mirrors the formula, highlight any numerical or indexing detail to watch out for, and explain what output you get.",
        "takeaway": "One sentence linking the implementation back to the concept.",
        "src": "",
    },
    "compare": {
        "layout": "compare",
        "title": "State the key contrast separating these two concepts",
        "lead": "Explain why learners often confuse these two concepts and what dimension cleanly separates them.",
        "columns": [
            {
                "heading": "Concept A",
                "text": "One-sentence summary of Concept A.",
                "points": [
                    {"text": "Defining property of A", "detail": "Why this property matters in practice."},
                    {"text": "When A applies", "detail": "Concrete condition or example where A works."},
                ],
            },
            {
                "heading": "Concept B",
                "text": "One-sentence summary of Concept B.",
                "points": [
                    {"text": "Defining property of B", "detail": "How this differs directly from A."},
                    {"text": "When B applies", "detail": "Concrete condition or example where B wins."},
                ],
            },
        ],
        "explain": "Synthesise the side-by-side contrast: explain the single decision test you can use to tell Concept A from Concept B on an unseen case.",
        "takeaway": "The crisp rule separating A from B.",
        "src": "",
    },
    "timeline": {
        "layout": "timeline",
        "title": "State the progression or historical shift shown here",
        "lead": "Explain what problem drove this sequence of developments.",
        "events": [
            {"when": "Stage 1", "what": "Earlier approach", "detail": "What it solved and what limitation remained."},
            {"when": "Stage 2", "what": "Next breakthrough", "detail": "How it overcame the earlier limitation."},
        ],
        "explain": "Connect the stages causally so the reader sees why each milestone emerged from the bottleneck left by the previous one.",
        "takeaway": "The overarching arc connecting these milestones.",
        "src": "",
    },
    "quote": {
        "layout": "quote",
        "lead": "Explain why this exact wording matters before unpacking the quotation.",
        "quote": "Include the exact verbatim excerpt, passage, or primary statement here so the reader never hunts for missing context.",
        "by": "Author, *Work* (year)",
        "comment": "Pinpoint the pivotal phrase in the quotation.",
        "explain": "Unpack the quotation clause by clause in plain language and explain why this exact phrasing matters for the reasoning that follows.",
        "takeaway": "The operational meaning of the quoted statement.",
        "src": "",
    },
    "pitfall": {
        "layout": "pitfall",
        "title": "State the specific misconception to avoid as a claim",
        "lead": "Now that you know the rule, watch out for the exact trap that breaks it on real problems.",
        "wrong": "State the tempting but incorrect reasoning clearly.",
        "ask": "Ask the learner why this reasoning fails before the reason is shown.",
        "why": "Explain the exact mechanism or counterexample that makes it fail.",
        "right": "State the correct procedure or reasoning to use instead.",
        "explain": "Show how to spot this trap early when solving an exam or real-world case, and why the correction fixes the root cause.",
        "takeaway": "One short sanity check that prevents this mistake.",
        "src": "",
    },
    "recall": {
        "layout": "recall",
        "title": "Name the idea being recalled",
        "lead": "Pause and test your understanding before moving to the next idea.",
        "question": "Ask a 'why' or 'what happens if' question on a concept explicitly defined on an earlier slide.",
        "answer": "Give a clear, self-contained explanation connecting the answer back to the earlier concept.",
        "src": "",
    },
    "check": {
        "layout": "check",
        "title": "Name the case being checked",
        "lead": "Apply what you just learned to a fresh case before continuing.",
        "question": "Pose a transfer question testing concepts defined earlier (never ask for rote recall of a handout).",
        "options": ["Plausible distractor A", "Correct answer B", "Plausible distractor C"],
        "answer": 1,
        "feedback": [
            "Name the error that leads to A and why it fails.",
            "Say why B holds.",
            "Name the error that leads to C and why it fails.",
        ],
        "explain": "Explain why B is right and name the exact misconception behind distractors A and C.",
        "src": "",
    },
    "pre": {
        "layout": "check",
        "pre": True,
        "id": "pre-1",
        "title": "Name the question, not its answer",
        "lead": "Commit to a guess before any explanation. A wrong guess is expected and helps the answer stick.",
        "question": "Ask one answerable question about the running example that the lesson answers later.",
        "options": ["Tempting wrong guess A", "Correct answer B", "Tempting wrong guess C"],
        "answer": 1,
        "src": "",
    },
    "summary": {
        "layout": "summary",
        "title": "What to take away",
        "points": [
            "First core takeaway tied back to the opening objectives.",
            "Second core takeaway tying the concrete example to the formal rule.",
        ],
    },
}


def slide_for(layout: str) -> dict:
    if layout not in LAYOUTS:
        raise ValueError(f"unknown layout {layout!r} in --outline; choose from {', '.join(LAYOUTS)}")
    return copy.deepcopy(LAYOUTS[layout])


NO_SRC = ("title", "section", "summary")
NOT_TEACHING = ("title", "section", "objectives", "summary", "check", "recall", "pre")
# An outline with more teaching slides than this and no section gets a hint to group them. Convention.
SECTION_HINT = 10


def section_hint(names: list[str]) -> str:
    """One line for a long outline without sections (sections do not count against the slide budget)."""
    teaching = sum(1 for n in names if n not in NOT_TEACHING)
    if teaching > SECTION_HINT and "section" not in names:
        return (f"hint: {teaching} teaching slides and no section; add 'section' tokens at the natural breaks "
                "(sections do not count against the slide budget)")
    return ""


def outline_slides(names: list[str]) -> list[dict]:
    """Skeleton slides for an --outline list; 'pre' questions get ids and a resolving slide."""
    slides = []
    n_pre = n_section = 0
    for name in names:
        slide = slide_for(name)
        if name == "section":  # sections cost no budget: number them in order
            n_section += 1
            slide["number"] = n_section
        for key in ("notes", "more", "level"):
            slide.pop(key, None)
        if name not in NO_SRC:
            slide["src"] = ""  # must be filled in: grounded lessons fail validation without it
        if name == "pre":
            n_pre += 1
            slide["id"] = f"pre-{n_pre}"
        slides.append(slide)
    for i, (name, slide) in enumerate(zip(names, slides)):
        if name != "pre":
            continue
        later = [j for j in range(i + 1, len(names)) if names[j] not in NOT_TEACHING and "resolves" not in slides[j]]
        target = next((j for j in later if names[j] == "steps"), later[0] if later else None)
        if target is not None:
            slides[target]["resolves"] = slide["id"]
    # a pitfall or worked example is practised by the next check or recall: give it an id and link it in `tests`
    count = {"pitfall": 0, "steps": 0}
    for i, name in enumerate(names):
        if name not in count:
            continue
        nxt = next((j for j in range(i + 1, len(names)) if names[j] in ("check", "recall")), None)
        if nxt is None:
            continue  # nothing after it practises it; the validator says so (L-TST-2)
        count[name] += 1
        slides[i]["id"] = f"{'worked' if name == 'steps' else 'pitfall'}-{count[name]}"
        slides[nxt].setdefault("tests", []).append(slides[i]["id"])
    return slides
