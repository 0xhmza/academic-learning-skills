# `als.py` command reference

`ALS` below means `python "<plugin root>/shared/scripts/als.py"`. From a skill, the plugin root is two
levels above the skill's base directory (`<skill dir>/../..`). Add `--home <dir>` (before or after the
command) to use a workspace other than `$ALS_HOME` or `./study`.

- A relative path that starts with `modules/` and does not exist from the current folder is read inside the
  workspace, so `ALS new lesson modules/nlp/data/lesson-attn.json` writes into `<home>/modules/nlp/data/`
  (the absolute path written is printed). This applies to `new`, `build`, `validate`, `outline` and `extract`.
- `extract --module id`, `settings --module id` and `new … --module id` create the workspace and the module
  folders when missing and say so on stderr; no `init` or `module new` is needed first. The module's title is
  read from its id (`linear-algebra` → "Linear algebra", `cs101-nlp` → "CS101 NLP"; change it in `module.md`);
  nothing else (exam date, code) is filled in. A built lesson carries that title as `_moduleTitle` for the page.
- `extract --module id` also copies the PDF into `modules/<id>/sources/` (skipped when a file of that name is
  already there), so `--source L3=sources/<file>.pdf` and the lesson's `file` resolve.

## Workspace

| Command | Does |
|---|---|
| `ALS where` | Print the workspace path and whether it exists |
| `ALS init --name N --programme P --timezone TZ --languages "en, de" --goals "a; b"` | Create `profile.md`, `notes/`, `calendar/`, `modules/` |
| `ALS remember "text"` / `--avoid` | Append a dated bullet to `## Remember` / `## Avoid` in the profile |
| `ALS note "Title" "text"` (`-` for stdin) `--module id` | Save `notes/YYYY-MM-DD-title.md` |
| `ALS module new <id> --title T [--code C --term T --exam-date YYYY-MM-DD --subject S]` | Create a module folder |
| `ALS module list` | List modules |
| `ALS module log <id> --text "…"` | Append to the module's `## Log` |
| `ALS status` / `--json` | Due reviews, deadlines, weak topics, remembered preferences, next steps |
| `ALS dashboard` | Build `study/dashboard.html` |

## Producing material

| Command | Does |
|---|---|
| `ALS new <kind> <out.json> --title T --module id --subject S` | Copy a valid starter (deck, lesson, quiz, exam, sheet, events) |
| `ALS new lesson <out.json> … --outline "title,pre,points,steps,check,pitfall,summary" --source "L3=sources/L03.pdf" [--mode learn\|revise\|present --strict-only --lang de --subtitle S]` | Lesson skeleton with one slide per named layout; the envelope carries no `depth` or `explain` (the mode sets them) and no subtitle unless `--subtitle` is given; sourced slides get an empty `src` to fill in; `pre` is an opening guess (a check with `"pre": true`) and the first later `steps` slide gets `resolves`; each `--source` gets a `coverage` entry whose `pages` you fill in. `section` tokens are numbered in order and cost no budget; with more than 10 teaching tokens and no `section`, a one-line hint goes to stderr. Each `steps`/`pitfall` gets an id listed in the `tests` of the next check or recall. Mode, strict_only and lang default to `ALS settings` |
| `ALS settings [key=value …] [--module id] [--json]` | Show the 3 lesson settings that apply (module, then profile, then default); with `key=value`, save them to `profile.md` or the module's `module.md`. Keys: `mode` (`learn`/`revise`/`present`), `strict_only` (`off`/`on`), `lang` |
| `ALS extract <pdf\|ipynb…> [--module id \| -o dir] [--pages 1-20] [--images thin\|all] [--images-only] [--images-dir DIR] [--dpi N] [--toc] [--keep-builds] [--layout]` | Page-numbered text (`=== <name> p.N ===`) for citing; reports pages without text and merges build-up slides (a page whose whole text, numbers included, starts the next page's longer text; two pages with the same text are both kept, since what differs is in their images). With `--pages` and an existing text file, only those pages are replaced and the rest are kept. `--images` renders pages as PNG (`thin` = pages without text, `all` = every page of `--pages`), 1600 px on the long side unless `--dpi` sets the resolution; `--images-only` renders (default `all`) without touching the text; build-up pages get no image. `--images-dir DIR` writes the images there instead of beside the text: give each lesson its own folder, so parallel runs do not overwrite each other's files. Needs Poppler, `pypdf` or `pymupdf`. A Jupyter notebook (`.ipynb`, standard library only) gives one page per cell: markdown and code as text, saved outputs after `[output]` (images marked, not extracted); cite cell N as `p.N`; `--module` copies it like a PDF; no page images |
| `ALS pages <name-or-txt> <range> [--module id]` | Print only those pages of an extracted text, with their `=== <name> p.N ===` markers (`ALS pages slides-mlps-multilayer-FNNs 12-18 --module dl`): read the range a lesson covers, not the whole lecture. The name is the PDF's stem, looked up in `modules/<id>/sources/text`, then every module, then `extract/`; a path to the .txt also works. Pages merged as build-ups are named on stderr |
| `ALS validate <files…> [--json] [--partial] [--text-dir D]` | Schema + semantic checks (rules below). Folders and quoted globs (`"data/lesson-*.json"`) are expanded |
| `ALS build <files…> [-o out.html] [--no-due] [--json] [--partial] [--text-dir D]` | Validate, then build self-contained HTML. Files in `modules/<id>/data/` build to `modules/<id>/out/`. Folders and quoted globs are expanded. On success stdout is two lines: the absolute output path and the counts (`lesson: 15 slides, 3 checks, 2 warnings`); warning details go to stderr |
| `ALS outline <lesson.json> [--all]` | Read-only text view, one block per slide: layout, title, `src`, ids, `pre`/`resolves`/`tests` links, position in the retrieval sequence, `tested:` on each teaching slide (the later items whose `tests` name it, or `predict` for its own rows; `none` if nothing practises it), new terms, and the text visible at default depth (`--all` adds hidden slides and rows). For reviewing or grading a lesson without the page |
| `ALS anki <deck.json> [--format apkg\|anki-tsv\|quizlet\|csv] [-o out]` | Export a deck. `.apkg` needs `genanki`; falls back to Anki text import |
| `ALS pdf <page.html> [-o out.pdf] [--query "solutions=end"]` | Headless Chrome/Edge print. Query options: exam `solutions=off\|inline\|end`, `space=on\|off`; lesson and deck `print=1`; lesson `depth=brief\|medium\|deep`, `more=1` |
| `ALS measure <lesson.html> [--mode light\|dark\|both] [--view guided\|study\|present] [--window 1440x900] [--json] [--verbose]` | Render check of a built lesson (rules `R-*` below). Exit 1 on errors. `--verbose` also lists slides taller than the window (info, nothing to fix) |
| `ALS shot <lesson.html> [--slide 3\|3-5\|1,4\|all] [--step last\|all\|each\|K] [--mode light\|dark] [--view guided\|study\|present] [--window 1440x900] [--fixed] [-o DIR]` | PNGs 1280 wide (or `--window`) and as tall as the slide, one per slide (`--step each`: one per step; `--fixed`: the window height only); prints the paths |

## Render check: measure and shot

The validator reads the data; it cannot see the page. `ALS measure` opens a built lesson in a headless
Chrome, Edge, Chromium or Brave (the one `ALS pdf` finds; set `ALS_BROWSER` to choose), walks every slide at
every step in a 1280×800 window (`--window 1440x900` for another size), at the deepest depth, and reports what only the rendered page shows:
labels that overlap or leave the drawing, text below its contrast or size minimum (past steps included),
maths that failed to render, and a table or code box that scrolls sideways. A slide that is simply taller than
the window is not a finding (a self-paced page may scroll); `--verbose` lists those as info lines. Findings have the validator's shape (rule id,
slide, the step in `field`, found, why, fix) and the fix names data, not CSS. A finding seen in light mode is
not repeated for dark mode.

```
FAIL lesson-attn.html: 1 error(s), 1 warning(s)
  slide 4 "Three learned projections split X into Queries"
    E R-OVL-1 step 3 q>s / k>s "dot" over "dot": two labels in the drawing overlap. Fix: shorten the edge label, or give that edge a "curve" (or a node an "at") so the labels separate
render check: light: 18 slides, 62 steps checked at 1280x800 in 2.1 s
```

- `ALS build` runs the same check (light mode) after a lesson builds, when a browser is found, and adds its
  findings to the report; errors make the exit code 1 (the page is still written). `--no-measure` or
  `--partial` skips it. Without a browser it prints `render check skipped: …` and the build is unaffected;
  when the page does not finish the check, it is run once more before it is reported as
  `render check skipped after retry: …`.
- `ALS measure` and `ALS shot` start the browser once per call and drive it over the DevTools protocol (an
  exact window, fresh storage per page); they wait for the page to say it is done, so a busy machine makes
  them slower but not wrong. If that cannot start, they fall back to one browser run per page or picture.
- `ALS shot` is how to look at a slide: `ALS shot out/lesson-attn.html --slide 4` writes
  `lesson-attn-shots/lesson-attn-s04-light.png` (the slide at its last step). `--step 2` shows step 2,
  `--step all` one picture with every step revealed at once, and `--step each` one picture per step
  (`lesson-attn-s04-step-1-light.png`, `-step-2-`, …). Slides are numbered as in the data file, hidden-depth
  slides included. The picture grows to the slide's full height; `--fixed` keeps the 800 px window.
- The page itself accepts the same options as a URL, for a browser you drive yourself:
  `lesson.html?slide=4&step=2&mode=dark&view=present&still=1` (`still=1` turns off motion and toasts).
- Without network access the maths library cannot load: maths is then not checked (said in the output).

## Calendar and progress

| Command | Does |
|---|---|
| `ALS ics <events.json> [-o out.ics]` | Write an RFC 5545 calendar (alarms, all-day deadlines, floating times without a tz database) |
| `ALS ics-import <file-or-URL> [--map "LABEL=module-id"] [--module id] [--since YYYY-MM-DD]` | Merge an `.ics` feed (e.g. Moodle export) into `calendar/events.json`, classifying deadlines and exams. URLs are never printed |
| `ALS progress import <results.json…> [--module id]` | Apply results exported from flashcard/trainer pages (idempotent) |
| `ALS due [--module id] [--within N] [-v] [--json]` | List items due for review |
| `ALS progress show` | Dump `progress.json` |

Exit code is non-zero on any error; read the message and fix the data rather than retrying blindly.

## Validation output

Errors block the build; warnings never do. Each finding has a stable rule id, where it is (slide number
and title), the offending words, a one-clause reason and a one-line fix:

```
FAIL lesson-attn.json: 1 error(s), 2 warning(s)
  slide 7 "Transfer check: predict how a deeper contextual query …"
    E L-QZ-1 answer "7": index 7 is out of range for 4 options (counting from 0). Fix: "answer": 3
warnings for lesson-attn.json:
  lesson
    W L-COV-2 coverage: no page ledger, so omitted pages go unnoticed. Fix: "coverage": [{"source": "L5", "pages": "1-12", "skipped": [{"pages": "2", "why": "agenda"}]}]
  slide 16 "A Transformer block wraps Multi-Head Attention with an …"
    W L-TERM-2 "MLP": an acronym needs its expansion at first use. Fix: write the full name once: 'full name (MLP)'
```

The status line and errors go to stdout, grouped by slide; warnings go to stderr. With `--json` the command
prints one object per file (a list for several files): `{"file", "ok", "out" (build only), "slides",
"errors": [...], "warnings": [...]}`. `slides` maps each slide number with a finding to its title once; each
finding is one line `{"rule", "slide", "field", "found", "why", "fix"}` carrying only the fields it has
(`slide` is 1-based, `null` for the lesson as a whole). `"unchecked": [{"slide", "value", "page", "sentence"}]`
lists the values the lesson says it read off a figure (`L-SRC-6`, info): the validator cannot check them, so a
reviewer confirms each against the page image; without `--json` they are listed after the warnings and counted
as "unchecked value(s)", not as warnings. Hand this output to a reviewer as it is.

Slide numbers in every message are positions in the data file's `slides` list (1-based), the same as the
outline's `[N]`; with `deep` slides in a lesson they can differ from the page's numbering at the default depth.
`ALS measure`, `ALS shot` and `ALS build` resolve a `modules/<id>/…` path against the workspace (`--home`) the
same way.

- All schema errors and all semantic errors are reported in one run; slides with schema errors are still
  checked by the semantic rules where possible.
- `--partial` skips the whole-lesson rules (marked *whole-lesson* below: slide cap, unused macros, coverage,
  opening questions without their answering slide, retrieval spacing, key position, pitfall count), so a
  first chunk of a long lesson can be built and checked before the rest is written.
- `--text-dir D` (repeatable) adds folders with extracted text. Without it the validator looks for the
  file named in `sources[].text`, then `sources/text/<stem>.txt` beside the module, where `<stem>` is the
  source's file name (or its id). When no text is found it prints one `L-SRC-0` warning and skips the
  `L-SRC` checks; slides with `"grounded": false` and `bridge`/`intuition` text are never checked against
  the source.

### Rule ids

E = error (blocks the build), W = warning. Lesson rules start with `L-`; most teaching rules apply in
`learn` (and some in `revise`), not in `present`.

| Rule | Sev | Meaning |
|---|---|---|
| `JSON` | E | the file is not valid JSON |
| `SCHEMA` | E | the data does not match the JSON Schema for its kind |
| `TEX-1` | W | LaTeX command outside $…$ (an error in lessons) |
| `TEX-2` | W | unpaired $ swallows the text after it (an error in lessons) |
| `TEX-3` | W | a space just inside $…$ keeps the maths from rendering (an error in lessons) |
| `D-1` | E | deck: two cards share an id |
| `D-2` | E | deck: cloze card without a {{c1::…}} marker |
| `D-3` | W | deck: card front longer than 400 characters |
| `Q-1` | E | quiz: two questions share an id |
| `Q-2` | E | quiz: answer index out of range |
| `Q-3` | E | quiz: cloze blanks and markers do not match |
| `Q-4` | W | quiz: numeric question without tolerance |
| `Q-5` | W | quiz: question without explanation or worked solution |
| `X-1` | E | exam: two questions share an id |
| `EV-1` | E | events: start is not an ISO date |
| `L-ENV-1` | E | contradictory legacy settings (depth deep with explain short) |
| `L-ENV-2` | W | autoplaySec is only honoured in present mode |
| `L-SCOPE-1` | E | more than 18 teaching slides at default depth; questions, title, section, objectives and summary do not count and have no limit (whole-lesson) |
| `L-SCOPE-2` | W | more than 14 teaching slides at default depth in learn mode; questions, title, section, objectives and summary do not count and have no limit (whole-lesson) |
| `L-MAC-1` | E | a LaTeX macro is defined but never used (whole-lesson) |
| `L-GND-1` | E | grounded lesson without a sources list |
| `L-GND-2` | E | grounded: false in a strict lesson |
| `L-GND-3` | E | bridge in a strict lesson |
| `L-GND-4` | E | grounded slide without src |
| `L-GND-5` | W | src does not start with a listed source id |
| `L-SRC-0` | W | no extracted text found, so grounding cannot be verified (once per lesson) |
| `L-SRC-1` | E | src cites a page that is not in the extracted text (a warning when the text file was guessed) |
| `L-SRC-2` | W | quote not found on the cited pages (nearest match shown) |
| `L-SRC-4` | W | numbers appear nowhere on the cited pages and no shown computation (steps, calc) produces them. Not flagged: the inputs of the lesson's own case, i.e. numbers in the sentence that marks it ("A new case, not from your notes: …", up to a consequence word such as "so"; en, de, ar), the rest of a `given` that marks it, and the numbers of the slide's `ownCase` line (these count on later slides too); `bridge`, `intuition` and `"grounded": false` slides; index pairs after a name (`S[2,2]`, `A(1,3)`); a pair of whole numbers in brackets in maths (`$(1,1)$`); a version glued to a name ('Sonnet-3.5', 'Gemini 1.5') when the cited page has the same name and number. Page text that splits thousands ('60, 000') matches '60 000' and '60000' |
| `L-SRC-5` | W | the only extracted text in reach was used for the lesson's one source; name it in sources[].text |
| `L-SRC-6` | I | values the slide says it reads off a figure are not machine-checked: a sentence saying so ("read off the figure on p.6: …", "read from the plot", "the figure's σ", "shown in the screenshot"; German "abgelesen", "aus der Abbildung"; Arabic "نقرأ من الشكل"), up to a consequence word, or a `figure` slide whose `image` is the rendered page it cites (`…-p006.png`). Listed under `unchecked`, carried to later slides; values derived from them still need calc. A warning (W) when a cited page has almost no extractable text (a figure page) and the slide uses its numbers without saying they are read off it |
| `L-CALC-1` | E | a calc line is not valid arithmetic, or its left side does not give its right side. Both sides may be expressions (`2/6 = 1/3`, `2^10 = 1024`, `10^40 = 1e40`); a number on the right is compared to its printed precision, an expression to 1e-9. Allowed: numbers, `+ - * / ^ **`, parentheses, `pi`, `e`, and `sqrt exp log ln log2 log10 sin cos tan tanh erf normcdf floor ceil abs min max round comb factorial` (`round(x, n)`; `normcdf` = standard normal CDF; `comb`, `factorial` take whole numbers up to 1000) |
| `L-COV-1` | E | a declared page is neither cited by any slide nor listed as skipped (whole-lesson) |
| `L-COV-2` | W | source-based learn/revise lesson without a coverage ledger (whole-lesson) |
| `L-COV-3` | W | cited pages cluster at the end of the declared range: more than 60 % of citations in its last third, with at least 9 open pages and 4 citing slides (whole-lesson) |
| `L-COV-4` | E | coverage entry names an unknown source or an unreadable or out-of-range page list |
| `L-ID-1` | E | two slides share an id |
| `L-PRE-1` | E | pre question needs an id and exactly one later slide that resolves it |
| `L-PRE-2` | E | resolves names no earlier pre question |
| `L-PRE-3` | E | the slide that resolves a pre question is hidden at default depth |
| `L-PRE-4` | E | pre is only allowed on check and recall slides |
| `L-PRE-5` | W | the slide that answers an opening question shares no content word with one of its wrong options (an option of short words only is compared by its words of three letters or more, not verbatim) |
| `L-TST-1` | E | tests names a slide that is unknown, later, or hidden at default depth |
| `L-TST-2` | W | a pitfall or worked example (steps with a result) is never practised: no later item lists it in tests and no row has predict (whole-lesson; only when the lesson has checks or tests) |
| `L-QZ-1` | E | answer index out of range |
| `L-QZ-2` | E | two options are identical |
| `L-QZ-3` | E | 'all of the above' as an option |
| `L-QZ-4` | E | 'none of the above' as the key |
| `L-QZ-5` | E | feedback needs one entry per option |
| `L-QZ-6` | E | check without explain (learn and revise) |
| `L-QZ-7` | W | the key is the longest option and the next longest is under 80 % of it |
| `L-QZ-8` | W | negative stem without emphasis |
| `L-QZ-9` | W | absolute term (always, never) in an option |
| `L-QZ-10` | W | numeric options are not in order |
| `L-QZ-11` | W | the key sits in the same position in every check (whole-lesson) |
| `L-QZ-12` | W | check or recall without a short title (the outline then shows the whole question) |
| `L-PIT-1` | W | pitfall comes before any slide that teaches the correct case |
| `L-PIT-2` | W | more than two pitfalls; keep each to one belief (whole-lesson) |
| `L-PIT-3` | W | pitfall ask without why (nothing to reveal after the guess) |
| `L-STP-1` | W | a steps slide has rows with maths but no why on any of them (learn) |
| `L-STP-2` | E | prose names a step number that is hidden or renumbered at default depth |
| `L-STP-3` | W | a steps row with `predict` has neither `math` nor `why`: the learner sees `text` and the prompt first, and the next press reveals nothing; put the row's result in `math` or `why` (learn, revise) |
| `L-TCH-1` | E | teaching slide without lead (learn) |
| `L-TCH-2` | E | teaching slide without explain / body / about (learn and revise) |
| `L-TCH-3` | E | points item without detail (learn) |
| `L-TCH-4` | W | near-empty slide: almost no explanation |
| `L-TCH-5` | W | one-word title; a claim headline says more |
| `L-TCH-6` | W | more than 6 points, or a point longer than 220 characters |
| `L-TCH-7` | E | code slide: explain must be the list of per-step comments; prose goes in about |
| `L-TCH-8` | W | more than 336 words visible on a teaching slide's face at default depth without a click: bridge, intuition, given and takeaway count; more, notes, calc, alt, feedback and hidden answers do not (learn, revise) |
| `L-TCH-9` | W | a teaching slide title longer than 14 words outside maths |
| `L-FN-1` | W | explain names fewer than two labels that are in the visual |
| `L-FN-2` | W | a step's why repeats its text or math |
| `L-FN-3` | W | lead repeats the previous takeaway or this slide's title |
| `L-FN-4` | W | takeaway repeats the title: a near-copy of it, or at least 80 % of its content words (maths and markup stripped, stop words and words of three letters or fewer dropped, English plurals singular, cut to five letters) in the title, or at most two new while more are shared than new; state the consequence or the point to remember (learn, revise) |
| `L-RET-1` | W | more than 6 teaching slides in a row without check or recall (whole-lesson) |
| `L-RET-2` | W | no check or recall before the summary (whole-lesson) |
| `L-RET-3` | W | a computed worked example (steps with math) is followed by a new idea before any learner turn (whole-lesson) |
| `L-TERM-1` | W | a term is used two or more slides before the slide that defines it (a word inside an acronym's written-out name, 'Recall-Oriented Understudy … (ROUGE)', is not a use) |
| `L-TERM-2` | W | an acronym is used without its expansion ('full name (GPT-3)' and 'GPT-3 (Generative Pre-trained Transformer 3)' both count) |
| `L-TERM-3` | E | a visible objectives/summary/check uses a term introduced only on a hidden slide |
| `L-TERM-4` | W | the title slide's subtitle, the objectives or an opening (`pre`) question or its options use a term that a later slide defines (a definition slide's term, or a bolded term in a defining sentence); the lesson title is exempt, and a term in brackets after plain words passes (learn, revise) |
| `L-META-1` | E | narrates the source with a reporting verb ('the lecture mentions…'); a sentence stating a conflict or an error in the material (an error word, or two documents set against each other: "the lecture labels this overfitting; the exercise sheet calls it underfitting") is allowed, for L-META-2 too |
| `L-META-2` | W | refers to the source document instead of teaching ('the slide', 'on page 3', 'in the lecture', "the lecture's table"); allowed: pointers inside the lesson ('the next slide', 'the slide about the choice of tau'), "the lecture's figure", and a sentence saying a value is read off a figure |
| `L-VIS-1` | E | a step names an id that is not in the visual |
| `L-VIS-2` | E | captions do not match the steps (an error in learn, else a warning) |
| `L-VIS-3` | E | component data problem (ids, labels, expressions) |
| `L-VIS-4` | W | flow node without any edge |
| `L-VIS-5` | W | figure likely too wide or tall for the frame |
| `L-VIS-6` | W | flow edges cross after layout |
| `L-VIS-7` | E | plotted point, note or guide line outside the declared axes |
| `L-VIS-8` | E | highlight index or line out of range |
| `L-VIS-9` | W | a sentence says the rows (or columns) of a heat grid sum to 1, but one does not (the sentence names the grid, or the slide has one grid and the sentence names no other matrix) |
| `L-VIS-10` | E | diagram svg must start with <svg |
| `L-VIS-11` | W | scripts and event handlers are stripped from diagrams |
| `L-VIS-12` | E | figure mark leaves the image, or a learn-mode figure lacks explanatory text |
| `L-VIS-13` | W | a '-id' step token does nothing: steps accumulate, so a part cannot be removed |
| `L-VIS-14` | W | figure captions are neither one per mark nor one for the figure plus one per mark |
| `L-TAB-1` | E | table row has the wrong number of cells |
| `L-IMG-1` | E | figure image file missing or of an unsupported type (build), or it did not load in the browser (render check) |
| `L-IMG-2` | W | figure image larger than 1.5 MB (build only) |
| `R-OVF-1` | W | a table or code box scrolls sideways, or the page itself is wider than the window (an error when a display formula is cut off even after it wraps at its operators and shrinks to half size). Slides taller than the window are info only (`ALS measure --verbose`), never a warning |
| `R-OVL-1` | E | two labels in a drawing overlap; a label lies over a node's box or spills out of its own node (found text "… spills out of <node>"); or an edge passes through the box of a node that is not one of its ends |
| `R-CLIP-1` | E | a drawing's label or mark reaches outside its viewBox |
| `R-CON-1` | E | text below 4.5:1 (3:1 large) or a meaningful stroke below 3:1 against its real background, past steps included |
| `R-FNT-1` | W | rendered text below the minimum: body 18 px, other content 16 px, diagram labels 14 px |
| `R-MATH-1` | E | a maths expression failed to render, or raw TeX is left in visible text, in prose or a drawing label (a `$…$` pair, half a formula, or a command outside dollars) |
