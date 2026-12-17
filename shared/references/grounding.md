# Grounding: tie material to the student's sources

Study material is most useful when it matches what the lecturer actually taught and is easy to check.

## Rules

1. **Prefer the student's material.** If `modules/<id>/sources/` or the conversation contains lecture
   slides, notes or a textbook chapter, base content on them. Read the relevant pages first.
2. **Cite with `src`.** Each card, question, slide or block derived from a source gets
   `"src": "<source id> <locator>"`, e.g. `"L3 p.12"` (PDF page), `"L3 s.12"` (slide number, when it
   matches the PDF page), `"T ch.4 p.88"` (textbook page),
   `"N 2026-11-03"` (student note). Source ids are listed in the data file's `sources` array and in
   `module.md`.
3. **Flag additions.** Content Claude adds from general knowledge gets `"grounded": false` (or `bridge` /
   `intuition` on a lesson slide). Use it to bridge undefined handout terms or add helpful context, never
   to override the lecturer. Visual lessons default to `bridged` grounding (`lesson_strict_only: off`:
   source slides still cite `src`, while badged `bridge`/`intuition` fills gaps); setting
   `lesson_strict_only: on` (`grounding: "strict"`) rejects both `bridge` and `grounded: false`, and an
   undefined term is left out and reported instead. Lessons also declare the pages they cover
   (`coverage`) and the build checks locators, quotes and numbers against the extracted text.
4. **Terminology and notation follow the course.** Use the lecturer's symbols (e.g. `T` vs `A` for a
   linear map), language and naming, even when another convention is more common. Mention the common
   alternative once if it helps the student read other texts.
5. **Numbers are computed.** Values in worked examples, tables and plots come from the source or from
   a calculation that was actually run, following the source's method when it has one.
6. **Conflicts are surfaced.** If sources disagree, or the material looks wrong, say so briefly and
   cite both.
7. **No fabricated references.** Never invent page numbers, DOIs, URLs, ISBNs or quotes. When a
   locator is unknown, omit it rather than guess.

## Links and recommendations (resources skill)

- A link is shown only after it has been fetched in this session and the page matches the title.
  Mark items "unverified" otherwise, or leave them out.
- For books and papers, give author, title, year and (if known) edition. Prefer open-access versions
  (publisher OA, arXiv, institutional repositories, OpenStax, Project Gutenberg) when they exist.
- For videos, give channel, title, length, and the specific timestamp range that is relevant.
