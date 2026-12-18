# Unattended runs

Read this when no person can answer during the run: the request says the run is unattended, batch or
for a course, or the lesson is being written by an agent that an orchestrator started. Every step of
the workflow still runs; only asking changes, because an agent that waits for an answer stalls the
whole batch.

## Contents

- Decide, never ask
- Defaults for what blocks a lesson
- Review with fresh eyes
- Course runs
- Handover status

## Decide, never ask

Where an attended run would ask (step 3 of the workflow), decide by the defaults below, carry on, and
record each decision in the handover under "Decided without you" with its reason in one line. A case
the defaults do not cover gets the choice that keeps the most requested pages taught and marks the
rest on the slide; record it the same way.

## Defaults for what blocks a lesson

| Situation | Decision |
|---|---|
| The task's range uses printed slide numbers that differ from the PDF pages | Map the range by content (find the slides by their titles and text), and cite PDF pages, which the build checks |
| The range overlaps a neighbouring lesson | Teach the overlap only as framing (a `lead` or one short slide), not as new material, and name the neighbouring lesson |
| The lecture states a wrong value or formula | Teach the correct one, say on the slide in one sentence that the lecture's value differs, and cite both the lecture page and the source of the correct value |
| A figure is unreadable, even as a page image | Say so on the slide and teach from the text on that page; list the figure under "Left out or unclear" |
| The task's title or subtitle names terms before they are taught, or answers the opening question | Keep the topic; write the title and subtitle in plain words (the term follows on the slide that shows its first example) |
| The source file is missing or is the wrong lecture | Build nothing for that source; report it under "Left out or unclear" and set the status to "blocked" |

## Values read off a figure

A value read off a figure on the cited page is not computed: say so in its sentence ("read off the figure on p.6: …", "read from the plot", "shown in the screenshot"; German "aus der Abbildung abgelesen"; Arabic "نقرأ من الشكل"), or show that page itself on a `figure` slide citing it. The build lists each such value under `unchecked` (L-SRC-6, info) instead of accepting it; values derived from them still need `calc`. Copy the `unchecked` list from `ALS build --json` into `review-inputs/unchecked.txt`.

## Review with fresh eyes

The review is the only step that judges teaching, and a writer reviewing its own lesson repeats its own
reasoning. Run it in one of these ways, in this order:

1. With an Agent tool: start the reviewer yourself, as `reviewer.md` describes, then apply its findings.
2. Without one: save `review-inputs/`, hand over with status "ready for review", and stop. The
   orchestrator runs a separate reviewer agent and then a fixer (or sends the findings back to you);
   `reviewer.md` lists what each stage reads and writes.
3. Only when no agent can be started at all: review the lesson yourself from `review-inputs/` alone and
   label it "self-review" in the handover, so the orchestrator knows the review was not independent.

## Course runs

Read only your range: `ALS pages <pdf stem> <a-b> --module <id>` prints those pages with their markers.
Read the neighbouring pages only for context, and teach nothing in a sibling lesson's range.
Task ranges given as printed slide numbers are mapped to PDF pages by content; cite PDF pages.
The orchestrator's pipeline (writer, reviewer, fixer per lesson) is `tools/workflows/course-lessons.js`.

## Handover status

The handover template in `SKILL.md` has a `Status` line and a "Decided without you" line:

- `done`: reviewed by a fresh agent and its confirmed findings applied;
- `ready for review`: built and checked, waiting for the reviewer; also give the paths of
  `review-inputs/` and the lesson JSON, which the orchestrator passes to the reviewer and the fixer;
- `self-reviewed`: no agent could be started, so the writer reviewed its own lesson;
- `blocked`: a source is missing or wrong, so nothing was built for it.

"Decided without you" lists each default applied, one `decision: reason` pair per decision.
