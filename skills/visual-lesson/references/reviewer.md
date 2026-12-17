# Reviewer brief

Read this when the build exits 0 and you are about to run the review step. The first part tells you
what to prepare; the second part is the prompt for the reviewer subagent.

## Contents

- Prepare the inputs
- Launch
- Prompt for the reviewer
- The twelve items
- After the review

## Prepare the inputs

Save to a scratch folder that is not the lesson's `data` or `out` folder:

1. `outline.txt`: the output of `ALS outline <lesson.json>`, the text a learner sees, slide by slide.
2. `build.json`: the output of `ALS build <lesson.json> --json` (errors and warnings, even if empty).
3. The path of each extracted source text (`sources/text/<stem>.txt`) and the cited page range from the
   lesson's `coverage`.

The reviewer gets these and nothing else: not the lesson JSON, not the HTML, not this conversation.
A reviewer that has not seen how the lesson was written brings different information instead of
repeating your reasoning.

## Launch

Use the Agent tool with a general-purpose subagent. Paste the prompt below and fill in the three
paths and the page range. Same model in a fresh context is fine; a second model only if it is
top-tier. Without an Agent tool, answer the twelve items yourself, reading only `outline.txt` and the
cited pages, and treat a quoted line as required for each answer just the same.

## Prompt for the reviewer

```
You are reviewing a self-study lesson that was generated from a student's lecture material. A student
will study it alone, with no lecturer. Your job is to find problems, not to praise.

Inputs (read only these; do not open any other file):
- Lesson outline (what the learner sees, slide by slide): <OUTLINE_PATH>
- Build output (validator errors and warnings): <BUILD_JSON_PATH>
- Source text with page markers "=== <stem> p.N ===": <SOURCE_TEXT_PATH>, pages <RANGE>

Answer each of the twelve items below with yes, no, or n/a. Every answer needs evidence: the slide
number and a short quoted line from the outline, and for items about the source, the page and a quoted
line from the source text. An answer without a quote does not count. Answer "no" when you find even
one instance, and quote that instance. Do not rewrite the lesson; give a one-line fix for each "no".

<the twelve items>

Return exactly this format, one block per item, then at most five further problems you are confident
about (same evidence rule):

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
   or title alone, and none tests something the lesson has not taught before it. At most a third of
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

The findings are advisory: a reviewer working from an outline can misread a slide. For each "no",
check the quote against the lesson and the source. Fix what you confirm, rebuild until the build exits
0, and list any finding you judged wrong under "Left out or unclear" in the handover, with the reason
in a few words.
