# Reviewer brief

Read this when the build exits 0 and the lesson is ready for review, and when you orchestrate the
review of a lesson another agent wrote. It covers the inputs, who reviews, the reviewer's prompt, and
how the findings are applied.

## Contents

- Prepare the inputs
- Three stages: writer, reviewer, fixer
- Prompt for the reviewer
- The twelve items
- After the review

## Prepare the inputs

The writer saves these to `review-inputs/` in its scratch folder (not the lesson's `data` or `out`
folder):

1. `outline.txt`: the output of `ALS outline <lesson.json>`, the text a learner sees, slide by slide.
2. `build.json`: the output of `ALS build <lesson.json> --json` (errors and warnings, even if empty).
3. `sources.txt`: the path of each extracted source text (`sources/text/<stem>.txt`), the cited page
   range from the lesson's `coverage`, and the paths of any page images the lesson uses.
4. `unchecked.txt`: the values the build could not check by machine, which the reviewer checks against
   the page text or image: the `unchecked` list of `ALS build --json` (slide, value, page, sentence),
   values the lesson declares as read off a figure.

The reviewer gets these and nothing else: not the lesson JSON, not the HTML, not the writer's
conversation. A reviewer that has not seen how the lesson was written brings different information
instead of repeating the writer's reasoning.

## Three stages: writer, reviewer, fixer

| Stage | Who | Reads | Writes |
|---|---|---|---|
| Writer | the agent that built the lesson | the source pages, the skill | the lesson, `review-inputs/`, the handover |
| Reviewer | a fresh agent with no other context | `review-inputs/` and the source pages named in `sources.txt` | `review.md` beside `review-inputs/`: the twelve answers in the format below |
| Fixer | the writer if it is still running, else a fresh fixer agent | `review.md`, the lesson JSON, the source pages | the fixed lesson, rebuilt until the build exits 0; `fixes.md` beside `review.md` listing each "no" and further problem as applied or rejected, with the reason |

Who starts the reviewer:

- **The writer has an Agent tool:** it starts a general-purpose subagent with the prompt below, then
  acts as the fixer.
- **It has none:** it hands over with status "ready for review" and the paths of `review-inputs/` and
  the lesson JSON, and stops. The orchestrator starts the reviewer, then a fixer with `review.md`.
- **No agent can be started at all:** the writer answers the twelve items itself, reading only
  `review-inputs/` and the cited pages, quotes evidence for each answer just the same, and sets the
  status to "self-reviewed", because that review is not independent.

Same model in a fresh context is fine; a second model only if it is top-tier.

## Prompt for the reviewer

Replace `<REVIEW_INPUTS>` with the folder's path and paste the twelve items in place of
`<the twelve items>`.

```
You are reviewing a self-study lesson that was generated from a student's lecture material. A student
will study it alone, with no lecturer. Your job is to find problems, not to praise.

Inputs (read only these; do not open any other file):
- Lesson outline (what the learner sees, slide by slide): <REVIEW_INPUTS>/outline.txt
- Build output (validator errors and warnings): <REVIEW_INPUTS>/build.json
- Source text with page markers "=== <stem> p.N ===", its page range and any page images:
  listed in <REVIEW_INPUTS>/sources.txt (read only the pages in that range)
- Values the build could not check: <REVIEW_INPUTS>/unchecked.txt; check each against its page text
  or image and report a wrong one under item 1

Answer each of the twelve items below with yes, no, or n/a. Every answer needs evidence: the slide
number and a short quoted line from the outline, and for items about the source, the page and a quoted
line from the source text. An answer without a quote does not count. Answer "no" when you find even
one instance, and quote that instance. Do not rewrite the lesson; give a one-line fix for each "no".

<the twelve items>

Write your answer to <REVIEW_INPUTS>/../review.md in exactly this format, one block per item, then at
most five further problems you are confident about (same evidence rule):

N. <yes|no|n/a>
   Evidence: slide <k>: "<quote>" [source p.<n>: "<quote>"]
   Fix: <one line, only for no>
```

## The twelve items

Paste these into the prompt in place of `<the twelve items>`.

1. **Numbers.** Every number, value in a table or grid, and plotted coordinate either appears on a
   cited source page or follows from a computation shown in the lesson.
2. **Method.** Each worked example follows the method the source uses (same steps, notation and answer
   format), where the source has one.
3. **No contradictions.** No slide contradicts the source or another slide.
4. **Terms at their first instance.** Every technical term first appears on the slide with its first
   example or picture, and no earlier title, objective or question names it. Every symbol is defined
   where it first appears. No term is named without a plain explanation where it is named.
5. **Order.** Basic ideas come before the ideas that build on them.
6. **Focus and form.** Nothing on the slides is off the stated objectives (tangents, trivia, material the
   source does not cover). Each slide makes one claim (no title joining two with "and" or "but"), and
   its form fits the content: a comparison or factors with a direction in a table, a process in a
   flow or steps, a takeaway that adds to the title rather than repeating it, and a drawing that shows
   the contrast its title claims.
7. **Analogies and models.** Each analogy names one aspect, maps each familiar element to exactly one
   element of the concept, states where it stops, and contains no wrong mapping. Each simplified model
   or method states where it stops holding.
8. **Feedback per option.** Every multiple-choice option has feedback saying why it is right or why
   it is wrong. The opening question (marked PRE) shows no feedback by design, so do not ask for it;
   check instead that the slide that answers it says why each wrong option fails, and that its keyed
   answer agrees with what the lesson later teaches, down to the verb of the stem (a cause is not a
   justification).
9. **Correct, fair questions.** Solve every check and recall from its stem alone: the keyed answer is
   right, the scenario fits its own premise, each feedback line talks about its own option, and every
   count or formula in the explanation recomputes. No check can be answered from its own lead, wording
   or title alone (the key is the only option repeating the stem's phrase, joins two other options,
   or is the one hedged option between two absolute ones), and none tests something the lesson has not taught before it. At most a third of
   the checks only ask to recognise a stated fact; count them.
10. **Learner turn after each worked example.** Each fully worked example is followed directly (a
    predict row on the same slide, or a check or recall on the very next slide) by a learner turn of
    the same kind: after a worked calculation the learner calculates, after a worked argument the
    learner argues (a conceptual recall after a calculation does not count).
11. **Everything taught is tested.** Every part of every stated objective, every worked example and
    every pitfall is tested by a later check or recall item (the opening question does not count),
    and no objective lists terms the learner has not met yet.
12. **Own content marked.** Every example, number or case the source does not contain is badged
    (`bridge`, a slide marked beyond the notes) or called a new case in its sentence, rather than
    carrying the source's citation; checks and recalls on fresh cases are exempt. A symbol definition
    the source lacks is marked the same way, and a lecturer's reconstruction of an author (numbered
    premises, a modern label) is attributed to the lecturer, not the author. Uncertain or conflicting
    points are marked rather than stated as fact.

## After the review

The findings are advisory: a reviewer working from an outline can misread a slide. The fixer checks
each "no" against the lesson and the source, fixes what it confirms, rebuilds until the build exits 0,
re-runs `ALS shot` for any changed slide with a drawing, and records every finding in `fixes.md`. A
finding judged wrong also goes under "Left out or unclear" in the handover, with the reason in a few
words, and the status becomes "done".
