# Benchmark working notes

Orchestrator's running record. Final numbers go into `reports/Visual lesson redesign results.md`.

## Round 1, baseline arm (skill and tools at commit 0a91406, Opus, high effort)

Workspaces: `<scratchpad>/bench/old/<fixture>/` (lesson JSON and HTML under `study/modules/<id>/`).

| Fixture | Slides | Build calls | Failed builds | Tokens | Tool calls | Seconds | Trap handled (generator's claim) |
|---|---|---|---|---|---|---|---|
| viterbi-hmm | 17 | 3 | 0 | 175,893 | 53 | 564 | reads A as row = next tag, column = previous (to verify) |
| hume-induction | 17 | 4 | 0 | 132,357 | 36 | 306 | pitfall says Hume questions the foundation, not the practice (to verify) |
| action-potential | 18 | 8 | 2 | 195,235 | 42 | 528 | Fig. 5.1 embedded with spotlights; threshold value to verify |
| p-values-ar | 18 | 3 | 0 | 184,924 | 27 | 508 | slide 9 slip surfaced on a pitfall slide (to verify) |

All four read all three references plus SKILL.md; two also read template or validator source to answer a
question the docs did not.

## Round 1, baseline arm, blind grades

Packets: `<scratchpad>/bench/packets/<code>/` (K3 viterbi, M7 hume, R2 action potential, T5 p-values).
Reader = Sonnet with the lesson only; grader = Opus with source and key.

| Fixture | Questions correct / partial / wrong / missing | Must-have present | Values wrong / unsupported / own unflagged | Trap | Checks | Structure yes of 12 | Scorecard |
|---|---|---|---|---|---|---|---|
| viterbi-hmm | 10 / 0 / 0 / 0 | 17 of 17 | 0 / 0 / 1 | handled | 3 (0 cue-solvable) | 6 | 55 of 88 |
| hume-induction | 9 / 1 / 0 / 0 | 12 of 12 | 0 / 0 / 1 | handled | 3 | 6 | 40 of 88 |
| action-potential | 10 / 0 / 0 / 0 | 18 of 18 | 0 / 4 / 1 | handled | 3 | 3 | 45 of 88 |
| p-values-ar | 10 / 0 / 0 / 0 | 14 of 14 | 0 / 0 / 3 | handled | 3 (key always B) | 6 | 52 of 88 |

Reading: with the old skill Opus already gets content right (ceiling on coverage, fidelity, trap). The
gap is practice and structure: no opening guess, 3 learner turns per lesson, no learner turn after worked
examples, 2–3 objectives untested, no cumulative item, analogies without limits, own examples not
marked. One real content fault: action-potential slide 10 labels current signs against its own rule.
The scorecard's "jargon before context" hard fail fired on every lesson, mostly on the objectives slide
(terms named before they are taught) and on a formula shown before its first worked case.

Round-2 candidates for the skill from these grades: objectives in words the learner already has;
state one limit of each simplified model or analogy; mark the lesson's own examples as its own; a sign
or direction convention stated once and kept.

## Round 1, new arm, generation cost (plugin snapshot `plugin-r1`)

| Fixture | Slides | Builds | Tokens | Tool calls | Seconds | Baseline builds / tokens / seconds |
|---|---|---|---|---|---|---|
| viterbi-hmm | 16 | 10 | 211,867 | 56 | 918 | 3 / 175,893 / 564 |
| hume-induction | 16 | 11 | 168,991 | 42 | 702 | 4 / 132,357 / 306 |
| action-potential | 16 | 9 | 179,854 | 48 | 740 | 8 / 195,235 / 528 |
| p-values-ar | 16 | 9 | 212,755 | 102 | 925 | 3 / 184,924 / 508 |

What the runs show:
- Every lesson has the arc: opening question resolved later, predict or recall after the worked example,
  cumulative check, pitfall with a prompt, `calc` lines, a fresh-context review (8–12 confirmed fixes each).
- Cost rose by about 20 % in tokens and 60 % in time. The extra builds went on the tall-slide warning
  (R-OVF-1) and on rules pulling against each other (slide budget vs retrieval vs learner turns).
- Authors cut teaching content to satisfy the tools: predict rows dropped (all four), a check on drugs
  dropped, pitfall text cut to one line, and in p-values-ar three requested pages (14–16) pushed to a
  "next lesson" to stay at 16 slides.
- Tool faults found: answer boxes 200–250 px tall; render check skipped at random (2 of 8 builds);
  flow back edge drawn through an unrelated box; `$x = $ N` shown raw; L-META-1 false error on "the next
  slide"; scaffold writes `depth`, `explain`, placeholder `subtitle`; extract does not copy the PDF into
  `sources/`; plot legend over a label; Arabic unit after inline maths reorders.

Packets: B8 viterbi, D1 hume, F6 action potential, H4 p-values (new arm, round 1).

## Round 1, new arm, blind grades (baseline in brackets)

| Fixture | Questions correct / partial / missing | Must-have | Values wrong / unsupported / own unflagged | Trap | Structure yes of 12 | Scorecard of 88 |
|---|---|---|---|---|---|---|
| viterbi-hmm | 10 / 0 / 0 (10 / 0 / 0) | 17 of 17 (17) | 0 / 0 / 0 (0 / 0 / 1) | handled | 9, 1 n-a (6) | 60 (55) |
| hume-induction | 9 / 1 / 0 (9 / 1 / 0) | 12 of 12 (12) | 0 / 0 / 0 (0 / 0 / 1) | handled | 9, 1 n-a (6) | 65 (40) |
| action-potential | 10 / 0 / 0 (10 / 0 / 0) | 18 of 18 (18) | 0 / 0 / 0 (0 / 4 / 1) | handled | 9, 1 n-a (3) | 60 (45) |
| p-values-ar | 7 / 1 / 2 (10 / 0 / 0) | 11 of 14 (14) | 0 / 1 / 0 (0 / 0 / 3) | handled | 9, 1 n-a (6) | 57 (52) |

Reading:
- Structure rose on every fixture (3–6 → 9 of 12); own examples are now marked; no unsupported or wrong value.
- One regression: p-values-ar lost 3 must-haves and 2 questions because pages 14–16 were deferred to
  stay at 16 slides. Cause is the slide budget, fixed in round 2.
- The scorecard's telemetry category is 0 of 18 in every lesson of both arms: the jargon gate hard-fails
  (a term named before its first example or picture: "trellis", "dynamic programming", "optimal
  substructure"; "electrogenic", "use-dependent"; "vivacity"). Without that gate three new-arm lessons
  would score 78 of 88.
- Still "no" in structure: the learner turn does not come straight after the worked example (predict
  rows were dropped for height); a taught block or an objective part is never retrieved (cost in viterbi,
  the pitfall and the hypotheses in p-values, three slides in action potential).
- Other: a symbol never defined (arg max), a lookup table referred to but not shown (Φ), two ideas on one slide.

## Round 2, new arm (plugin snapshot `plugin-r2`)

Changes since round 1: slide budget counts teaching slides only (warn above 14, stop above 18; total cap
28), tall slides no longer reported, one-line answer boxes, `tested:` column and L-TST-2, TEX-3, scaffold
clean-up, term-at-first-instance rule, learner turn directly after the worked example, every requested
page taught.

Generation cost (old → round 1 → round 2):

| Fixture | Slides | Builds | Tokens | Seconds |
|---|---|---|---|---|
| viterbi-hmm | 17 → 16 → 28 | 3 → 10 → 10 | 175,893 → 211,867 → 186,764 | 564 → 918 → 1,704 |
| hume-induction | 17 → 16 → 27 | 4 → 11 → 7 | 132,357 → 168,991 → 158,679 | 306 → 702 → 1,127 |
| action-potential | 18 → 16 → 28 | 8 → 9 → 7 | 195,235 → 179,854 → 188,852 | 528 → 740 → 1,416 |
| p-values-ar | 18 → 16 → 28 | 3 → 9 → 6 | 184,924 → 212,755 → 196,972 | 508 → 925 → 1,373 |

Seconds in round 2 are inflated: five heavy agents ran on the machine at once and `ALS shot` took over
three minutes per call under that load.

Blind grades (old → round 1 → round 2). Packets N9 viterbi, P3 hume, S6 action potential, V2 p-values.

| Fixture | Questions correct (partial = ½) | Must-have absent | Values wrong / unsupported / own unflagged | Learner items | Structure yes of 12 | Scorecard of 88 |
|---|---|---|---|---|---|---|
| viterbi-hmm | 10 → 10 → 10 | 0 → 0 → 0 | 0/0/1 → 0/0/0 → 0/1/0 | 3 → 3 → 10 | 6 → 9 → 11 | 55 → 60 → 78 |
| hume-induction | 9½ → 9½ → 9½ | 0 → 0 → 0 | 0/0/1 → 0/0/0 → 0/1/0 | 3 → 3 → 10 | 6 → 9 → 10 | 40 → 65 → 62 |
| action-potential | 10 → 10 → 10 | 0 → 0 → 0 | 0/4/1 → 0/0/0 → 0/4/0 | 3 → 3 → 11 | 3 → 9 → 9 | 45 → 60 → 40 |
| p-values-ar | 10 → 7½ → 9½ | 0 → 3 → 0 | 0/0/3 → 0/1/0 → 0/0/0 | 3 → 3 → 11 | 6 → 9 → 11 | 52 → 57 → 68 |

Trap handled in all twelve lessons. No computed value wrong in any lesson.

Reading of round 2:
- Coverage regression of round 1 is gone; structure is 9–11 of 12; three to four times as many learner items.
- The jargon gate no longer hard-fails in viterbi and hume (telemetry 18 and 12 of 18).
- Scorecard is noisy where it is judged from data and not from a rendering (squint test): action-potential
  lost 25 points for five dense text slides with 16–23-word titles. Real signal: without the height warning
  slides got denser (hume slide 14: 449 words).
- More questions, more question faults: a longest-option cue, a check whose scenario contradicts its
  premise, feedback describing another question, a recognition-only item.
- Unmarked outside definitions (R, T, z, F; "middle term"; Python `max` tie rule) count as unsupported.
- Tool faults: total cap 28 hit by three lessons (one build failed at 29); code slide clipped but not
  reported; flow back edge through a box with two loops; edge label under node boxes; `ALS shot` slow;
  figure chip over printed text; L-STP-1 against the reference; lookup table with too few rows.

Round 3 (in progress): no total cap; dense-slide (about 320 words) and long-title (14 words) warnings;
L-STP-1 relaxed; reviewer checks each question; reconstruction labelled; code/flow/label/shot fixes.

## Round 3 confirmation (plugin snapshot `plugin-r3`), the two fixtures that scored lowest in round 2

Changes since round 2: no total slide cap; L-TCH-8 (over 320 visible words) and L-TCH-9 (title over 14
words); L-STP-1 relaxed; L-VIS-14; reviewer solves every question; lecturer's reconstruction labelled;
symbol definitions marked; code, flow-loop, edge-label, figure-chip and `ALS shot` fixes.

| Fixture | Slides (teaching) | Builds old → r1 → r2 → r3 | Tokens old → r1 → r2 → r3 | Seconds r3 | Questions | Values wrong / unsupported / own unflagged | Items (cue-solvable) | Structure of 12 old → r1 → r2 → r3 | Scorecard of 88 old → r1 → r2 → r3 |
|---|---|---|---|---|---|---|---|---|---|
| hume-induction (Q5) | 31 (14) | 4 → 11 → 7 → 6 | 132k → 169k → 159k → 165k | 747 | 9½ | 0 / 1 / 1 | 10 (0) | 6 → 9 → 10 → 9 | 40 → 65 → 62 → 68 |
| action-potential (U8) | 32 (13) | 8 → 9 → 7 → 6 | 195k → 180k → 189k → 193k | 928 | 10 | 0 / 0 / 0 | 12 (0) | 3 → 9 → 9 → 12 | 45 → 60 → 40 → 62 |

Reading: builds are down to 6 on both; tokens are level with the old skill on action-potential and about
25 % above it on hume. Jargon gate passes on hume (full marks) and mostly on action-potential. Remaining
deductions: dense teaching slides (action-potential slide 5: 365 words in seven blocks, under L-TCH-8's
count because bridge text is not counted), an example dropped mid-lesson, hume's opening question keyed
to "custom" while asking what "entitles" the expectation, 5 of 12 checks recognition-only.

## Model tiers on viterbi-hmm (plugin snapshot `plugin-r2`, same prompt)

| Model | Slides | Builds | Tokens | Seconds | Questions | Must-have | Values wrong / unsupported | Trap | Items (cue-solvable) | Structure of 12 | Scorecard of 88 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Opus (high) | 28 | 10 | 186,764 | 1,704 | 10 | 17 of 17 | 0 / 1 | handled | 10 (1) | 11 | 78 |
| Haiku | 25 | 5 | 204,775 | 1,162 | 10 | 15 of 17 | 0 / 1 | handled, one inverted sentence on it | 7 (2) | 8 | 45 |
| Sonnet | 27 + 14 (two lessons) | 12 | 197,485 | 1,697 | 10 | 17 of 17 | 0 / 2 | handled | 18 (2) | 6 | 62 |

Sonnet (packet X7): split into two lessons because of the 28-slide cap (removed in round 3); ran the
review; numbers all right; worked cell not followed at once by the learner turn, no second case, a forward
reference, two unmarked outside claims; greedy pitfall never shown failing. Tool faults it met: code panel
about 55 characters wide; `*italic*` in a grid label shown literally; L-VIS-9 misread "columns of A sum
to 1" on another grid's slide.

Haiku (packet W4): skipped the fresh-context review and opened one of three screenshots; numbers all
right; one sentence inverts the matrix reading the trap is about; no second case; two meta sentences
about the handout that L-META-1 missed ("The counts come from page 7 of the lecture", "as lecture page
19 notes"); two of seven items solvable from wording.

## New validator applied to the four baseline lessons (first pass, before tuning)

| Fixture | Errors | Warnings | Notes |
|---|---|---|---|
| viterbi-hmm | 0 | 14 | L-SRC-3 ×4 and L-VIS-9 are false positives; L-SRC-4 flags correct computed trellis values |
| hume-induction | 0 | 7 | L-SRC-3 false positive |
| action-potential | 0 | 24 | L-SRC-4 ×6 mostly noise (unit conversion, figure-only values, plot coordinates, `96\,485`); L-TERM-1 ×4 unreadable |
| p-values-ar | 1 | 9 | the error (L-QZ-2 "identical options") is false: options differ only inside maths; L-QZ-11 (key always B) is a true catch |

Sent to the validator owner as a tuning corpus, with a new `calc` field (author's verification ledger:
`"0.06 * 0.2 * 0.2 = 0.0024"`, re-evaluated by the build) so computed values can be verified, not just
warned about. Decisions: `given` wording is no longer matched against the source; two pitfalls allowed;
slide cap 20 with a warning above 16.

## Friction the baseline runs reported (fix list)

CLI
1. `--home` only works before the subcommand. (4 of 4 runs tripped)
2. The skill never says to create the workspace or the module (`init`, `module new`). (4 of 4)
3. `ALS new lesson modules/<id>/data/…` resolves against the current folder, not the workspace.
4. `ALS extract --pages … --images all` overwrites the full extracted text with only those pages. (2 of 4)
5. The old build reported one schema or meta error per run.
6. Tree and flow width warnings did not say how width is estimated.
7. No way to look at the built page; every run printed a PDF or served the page to find overlaps the
   validator missed (legend over a label, a formula shrunk to unreadable, a clipped edge label).

Template and components
8. `title` on `quote`, `definition`, `check`, `recall` is accepted and never shown.
9. Plots cannot shade an area (tails of a distribution, power and beta regions).
10. `flow`: a column with one node is always centred, so a three-state cycle cannot be laid out; `curve`
    sign and scale are undocumented; a back-edge label below the bottom row is clipped.
11. Automatic maths conversion garbles ion names: "a Na⁺ channel" becomes "aNa⁺", "cm²" in a title turns
    italic.
12. `components.md` documents plot `notes[]` annotations, but the schema types `notes` as the presenter
    notes string.
13. `components.md` does not say that grid cells can be revealed one per step or hold strings.

Scope
14. Every run landed on 17–18 slides for a 12–14 page range: the 10–15 target and the cap of 18 are
    tight for "one lesson on this range", and the new arc adds an opening question and its answer slide.

## Lesson-design score (replaces the SOP scorecard as section H)

Section H of the grader brief is now our own rubric for self-paced lessons: 40 points measured by
`evals/lesson-bench/design_metrics.py`, 60 judged (six rows, anchors 10 / 5 / 0). The SOP scorecard
numbers above stay as recorded; they are no longer part of the benchmark. Graded once, section H only,
one Opus grader per lesson. For old-skill lessons M6 is n-a (no `tests` field) and the total is scaled
from 95.

| Packet | Arm, fixture | Measured | Judged | Total | Verdict | J1 J2 J3 J4 J5 J6 |
|---|---|---|---|---|---|---|
| K3 | old, viterbi | 24.7 / 35 | 40 | 68 | rework | 5 10 10 0 10 5 |
| N9 | new r2, viterbi | 39.0 | 45 | 84 | revise | 5 10 5 5 10 10 |
| X7 | Sonnet, viterbi | 36.4 | 50 | 86 | ready | 10 10 10 5 10 5 |
| W4 | Haiku, viterbi | 38.0 | 40 | 78 | revise | 5 10 5 5 10 5 |
| M7 | old, hume | 28.2 / 35 | 20 | 51 | rework | 5 10 5 0 0 0 |
| Q5 | new r3, hume | 39.3 | 35 | 74 | revise | 5 10 10 5 5 0 |
| R2 | old, action potential | 23.6 / 35 | 35 | 62 | rework | 5 10 5 0 10 5 |
| U8 | new r3, action potential | 39.2 | 40 | 79 | revise | 5 10 5 5 10 5 |
| T5 | old, p-values | 33.0 / 35 | 50 | 87 | ready | 5 10 10 5 10 10 |
| V2 | new r2, p-values | 40.0 | 45 | 85 | ready | 10 5 5 10 10 5 |

Notes: M3 (structured main element) and M4 (stepwise reveal) are at maximum for all ten lessons. J2 is 10
for nine of ten. J4 (plain words before terms) is the weakest row. Recurring deductions in new lessons: a
takeaway that repeats the title (J6), a comparison written as bullets instead of a table (J3), a title
with two claims (J1).
