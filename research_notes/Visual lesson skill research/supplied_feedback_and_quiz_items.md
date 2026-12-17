# Supplied full texts: check feedback and quiz-item quality

Sources read in full for this note: A14_Moore_2024, A13_Van_der_Kleij_2015, A13_Swart_2019, B10_Haladyna_2002,
B10_Gierl_2017, B11_Medical_MCQ_2025. Extracted text from `sources_text/<id>.txt`; garbled tables were checked
against the original PDFs in `reports/sources/`. "Report" means `reports/Visual lesson skill research.md`; line
numbers refer to that file. Page numbers are PDF page numbers unless marked "journal p.".

Context checked in the repository while reading (not from the sources): the lesson template does **not** shuffle
check options (`shared/templates/lesson.html:645-656`; only flashcards and trainer shuffle), so a key-position rule is
meaningful. After any response it shows one block, "Answer: X." followed by `explain` (`lesson.html:654`), i.e. the
same feedback after correct and incorrect answers, KCR plus whatever elaboration `explain` holds. There is no
per-option feedback field.

---

## A14_Moore_2024

Moore, S., Costello, E., Nguyen, H. A., & Stamper, J. (2024). An Automatic Question Usability Evaluation Toolkit
(SAQUET). In *Artificial Intelligence in Education (AIED 2024)*. arXiv:2405.20529. Code and data:
github.com/StevenJamesMoore/AIED24 (not supplied; not read).

### Identity check

It is the paper the id claims, full text (14 pages including references). **It is not the paper the report cites in
its text.** The report's body (line 54) cites "Moore et al. 2023" (arXiv:2307.08161) for "rule-based 90.87 % against
GPT-4 78.89 %"; that is reference [19] of this paper (Moore, Nguyen, Chen & Stamper, *Assessing the Quality of
Multiple-Choice Questions Using GPT-4 and Rule-Based Methods*, EC-TEL 2023). The 2024 paper is a successor: a hybrid
toolkit (string matching + NLP + selective GPT-4 calls), not a rule-based-versus-GPT-4 comparison. It does **not**
report per-flaw accuracy for GPT-4 alone, and it does **not** give a concrete rule or threshold for any flaw: the
rules live in the code repository, which was not supplied. The question the report put to this source (A14, line
233: "the concrete rule and threshold for each of the nineteen flaws") is therefore only partly answered.

No text addressed to an AI or to the reader was found.

### Key findings

- Rubric: the 19-criterion Item-Writing Flaws rubric of Tarrant et al. (2006); "zero or one IWF" = acceptable,
  "two or more" = unacceptable, citing Tarrant (p. 4). Definitions in Table 1 (pp. 4-5), reproduced in the table below.
- Detection categories (pp. 5-6). Text matching: None of the Above, All of the Above, Fill-in-the-Blank, True or
  False, Longest Option Correct, Negatively Worded, Lost Sequence, Vague Terms ("adjusting threshold parameters ...
  expanding the list of keywords ... lemmatizing"; True/False extended to Yes/No; Fill-in-the-Blank adjusted for
  underscores in code). NLP (embeddings, NER, RoBERTa, query well-formedness): Implausible Distractors, Word Repeats,
  Logical Cues, Ambiguous Information, Grammatical Cues. NLP + GPT-4 verification: Absolute Terms ("simple word matching
  was insufficient"), More Than One Correct, Complex/K-type, Gratuitous Information, Unfocused Stem, Convergence Cues.
- GPT-4 for Ambiguous Information and Implausible Distractors was abandoned because "its outputs were often
  excessively critical, leading to a high rate of misclassifications" (p. 6).
- Data (p. 6): 271 MCQs, two to five options; Chemistry 50 and Statistics 50 (student-generated, from Moore 2023);
  Computer Science 100, Humanities 24, Healthcare 47 (MOOC items, Costello et al. 2018). Two human experts per dataset,
  kappa "high" (no value given). 25 development items held out. English only.
- Overall (p. 9): 5,149 classifications, accuracy 94.13 %; exact match on all 19 labels 38 % (103 items); Hamming
  loss 5.9 %. Against the "leading rule-based method" of [19] on the comparable 100 Chem/Stat items: +3.26 points
  accuracy, +13 points exact match, −3.1 points Hamming loss. **94.13 − 3.26 = 90.87**, so the report's 90.87 % for the
  2023 rule-based method is consistent with this paper (CONFIRMS the number, indirectly).
- **Base-rate problem with the accuracy headline (my calculation from Table 3):** humans flagged 356 flaws in 5,149
  classifications (6.9 % prevalence). A detector that flags nothing scores 93.1 % accuracy. 94.13 % is one point above
  that trivial baseline; on the Chem/Stat subset human prevalence is 127/1,900 = 6.7 %, so a 90.87 % accuracy would be
  *below* a flag-nothing baseline on this data (the 2023 paper's own data may differ; not checked). Per-classification
  accuracy is not evidence that a lint rule works; per-flaw F1 is.
- Micro-averaged F1 per domain (Table 3, p. 10): Chemistry 0.59, Statistics 0.65, CS 0.62, Humanities 0.66,
  Healthcare 0.67. Pooled micro-F1 over all domains (my calculation, TP recovered as F1 × (Hum + SAQ) / 2 per cell):
  **0.64**.
- SAQUET over-flags: mean 1.75 flaws per item against 1.31 for humans (p. 9); 476 flags against 356. The authors
  say they prefer false positives (p. 11).
- Acceptable/unacceptable agreement (Fig. 2, p. 10): 204/271 = 75.3 %. Of 168 items humans called acceptable, SAQUET
  called 56 unacceptable (33 % false rejection); of 103 unacceptable items it missed 11 (11 %).
- Human labelling of Longest Option Correct was inconsistent between datasets (p. 12): Chem/Stat coders flagged it
  when the second-longest option was less than about 80 % of the longest; MOOC coders flagged any item whose key was
  longer "by even a single character". This is the only numeric threshold anywhere in the paper.
- More Than One Correct: misclassified on 50/271 items (18.5 %), the worst criterion, because GPT-4 could not
  reliably solve the items (p. 12).
- Traditional metrics (perplexity, Distinct-3 diversity, grammar errors, Bloom level, GPT-4 answerability) did not
  separate items with 0-1 flaws from items with 2+ (Table 2, p. 8); flawed items were sometimes *more* answerable.

### Per-flaw table

N = flaws flagged by humans / by SAQUET, summed over the five domains (Table 3, pp. 9-10, read from the PDF image).
Pooled P/R/F1 are my recalculation from the per-domain F1 and counts (rounding error about ±0.02). "Rule" is an
implementable proposal for this repository's `check` slides; **the paper gives no rule text**, so every rule below is
mine, shaped by the paper's category and definition. Verdict is for this validator (build error / warning / not a
lint, eval only).

| # | Flaw (Table 1 definition, abridged) | Paper's method | Hum / SAQ | Pooled P / R / F1 | Per-domain F1 (Chem, Stat, CS, Hum, Health) | Implementable rule for `check` | Verdict |
|---|---|---|---|---|---|---|---|
| 1 | Longest Option Correct: key longer and more detailed than distractors | text match | 59 / 65 | 0.88 / 0.97 / **0.92** | .77, .60, .96, 1.00, .97 | Key is strictly the longest option by characters **and** the longest distractor is < 80 % of the key's length (the Chem/Stat human rule). Separately: across the lesson, key is the longest option in more than half of the checks | Warning. Current rule (`validate.py:577`, ≥14 words, ≥1.6×, ≥8 more words) is far looser than either human definition; tighten to the 80 % rule |
| 2 | Ambiguous Information: unclear stem or options | NLP (GPT-4 dropped as over-critical) | 40 / 53 | 0.36 / 0.47 / 0.41 | .58, .50, .24, 0, 0 | None deterministic | Not a lint |
| 3 | Implausible Distractors | NLP | 31 / 39 | 0.31 / 0.39 / 0.34 | .24, .86, .33, .20, 0 | None deterministic | Not a lint; reviewer or eval |
| 4 | True or False: options are a series of true/false statements | text match (incl. Yes/No) | 27 / 27 | 0.96 / 0.96 / **0.96** | 1.00, 0.00 (n=1), .95, 1.00, 1.00 | Option set, lower-cased and stripped of trailing explanation, ⊆ {true, false} or {yes, no} (per-language list) | Warning (a two-option item is also caught by an option-count rule) |
| 5 | Absolute Terms (never, always, all) in stem or options | word list + GPT-4 context check | 25 / 21 | 0.67 / 0.56 / 0.61 | .67, 0, .40, .89, .44 | Absolute word list per language in any **distractor** but not in the key (the cueing form); stem occurrences ignored | Warning; word lists per language |
| 6 | Complex or K-type: choose among combinations of responses | NLP + GPT-4 | 25 / 30 | 0.70 / 0.84 / 0.76 | .67, .67, .81, 0, .89 | Regex over options: "A and C", "both", "I and III only", "1, 2 and 3", "neither" | Warning |
| 7 | Negatively Worded stem | text match | 23 / 30 | 0.73 / 0.96 / **0.83** | –, .67, .83, 0, .91 | Stem matches per-language list (not, except, least, false, incorrect, cannot); if present and not emphasised (`**NOT**`, capitals), warn | Warning |
| 8 | Convergence Cues: options combine components so the key shares most parts | NLP + GPT-4 | 19 / 25 | 0.36 / 0.47 / 0.41 | 0, .63, .44, –, 0 | Heuristic only: key is the unique option with maximal token overlap with all other options | Not a lint (or eval-time only) |
| 9 | Lost Sequence: numeric/chronological options not in order | text match | 19 / 20 | 0.90 / 0.95 / **0.92** | 1.00, .97, .50, –, – | All options parse as numbers (same unit) or years, and the list is neither ascending nor descending | Warning with a fix ("sort the options"); safe to make an error only if the build can also re-key automatically |
| 10 | Unfocused Stem: not answerable without the options | NLP + GPT-4 | 16 / 16 | 0.75 / 0.75 / 0.75 | 0, .89, .62, –, – | Weak proxy: stem contains no "?" and does not end in ":" | Not a lint (proxy untested) |
| 11 | None of the Above as an option | text match | 13 / 12 | 1.00 / 0.92 / **0.96** | .91, 1.00, 1.00, –, – | Option equals or begins with "none of the above" / "none of these" (per-language list) | Warning; see Haladyna for why not an error |
| 12 | Word Repeats: a word shared only by stem and key | NLP (NER) | 13 / 24 | 0.46 / 0.85 / 0.59 | 1.00, 1.00, .56, –, .53 | Content-word lemma (minus stop words) in stem ∩ key and in no distractor | Warning at most; expect about half false alarms |
| 13 | More Than One Correct | GPT-4 solve | 12 / 64 | 0.16 / 0.83 / **0.26** | 0, 0, .38, .46, .11 | None deterministic | Not a lint; blind-solve probe in evals |
| 14 | Logical Cues in stem and key | NLP | 8 / 13 | 0.15 / 0.25 / 0.19 | .29, .67, 0, –, 0 | None | Not a lint |
| 15 | All of the Above as an option | text match | 6 / 7 | 0.86 / 1.00 / **0.92** | 1.00, 1.00, 1.00, –, .80 | Option equals or begins with "all of the above" / "all of these" | Warning (or error, see Haladyna) |
| 16 | Fill in the Blank: blank in the middle of the stem | text match | 6 / 6 | 1.00 / 1.00 / 1.00 | 1.00, –, 1.00, –, 1.00 | Stem contains a run of ≥3 underscores (outside code spans) not at the end | Warning; n = 6 |
| 17 | Vague Terms (frequently, occasionally) in options | text match | 6 / 7 | 0.71 / 0.83 / 0.77 | –, 0, .80, 0, 1.00 | Per-language list in any option | Warning; n = 6 |
| 18 | Grammatical Cues: options not parallel with stem | NLP | 5 / 5 | 0.20 / 0.20 / 0.20 | .67, 0, 0, 0, 0 | Narrow deterministic case only: stem ends "a"/"an" and an option's first sound disagrees | Not a lint (narrow case untested) |
| 19 | Gratuitous Information in stem | NLP + GPT-4 | 3 / 12 | 0.17 / 0.67 / 0.27 | 0, .50, 0, 0, – | None | Not a lint |

Reading of the table: seven flaws are detected reliably (pooled F1 ≥ 0.83: Longest Option Correct, True/False,
Negatively Worded, Lost Sequence, None of the Above, All of the Above, Fill in the Blank), all by string matching, but
on few positives (6 to 59 per flaw). Five more are usable as warnings (0.6-0.8: Absolute Terms, Complex/K-type,
Unfocused Stem, Vague Terms, Word Repeats), and the remaining seven (Ambiguous, Implausible Distractors, Convergence,
More Than One Correct, Logical Cues, Grammatical Cues, Gratuitous) are below 0.45 and should not be lint rules. The
flaws that matter most for learning from a check (implausible distractors, more than one correct answer) are exactly
the ones nobody detects automatically.

None of the nineteen is reliable enough, on this evidence, to be a **build error**: even the string-match flaws were
validated on ≤ 59 positive cases, human coders disagreed on the definition of one of them, and whether a flaw such as
"none of the above" harms *learning* (as opposed to item psychometrics) is not tested here. The defensible errors are
the structural facts that are not IWF judgements at all: answer index in range (exists), duplicate options, fewer
than two options.

### Setting

Existing items (student-generated and MOOC), English, five domains, no learners, no learning outcome. The paper
measures agreement with two human coders, not whether flaws harm learning.

### Bearing on the report

- Line 54, "Rule-based detection of 19 item-writing flaws matched human coders on 90.87 % of classifications, against
  78.89 % for GPT-4 ([Moore et al. 2023])": the 90.87 % is consistent with this paper's comparison (CONFIRMS the
  number). 78.89 % is not reported here (unverified). SHARPENS the interpretation: per-classification accuracy is close
  to the flag-nothing baseline (about 93 %) and should not be quoted as evidence that the rules work. Replace with:
  "Seven of the nineteen flaws, all detectable by string matching, reached F1 ≥ 0.83 against human coders; the flaws
  that need judgement (implausible distractors, more than one correct answer, logical and grammatical cues) stayed
  below 0.45, even with GPT-4 assistance ([Moore et al. 2024])."
- Line 54, "The rules were tuned on English, student-written items": true of the 2023 paper; the 2024 toolkit adds
  instructor-written MOOC items (CS, humanities, healthcare). Still English only. SHARPENS.
- Line 172 (validator P1 item-writing-flaw lint): CONFIRMS the shape (warnings, word lists per language) and
  SHARPENS the list. Keep: all/none of the above, negative stem, unordered numeric options (Lost Sequence), true/false
  option sets, absolute terms (in distractors), vague terms, K-type, fill-in-the-blank, longest-option (tightened).
  Drop from any lint: anything needing judgement. "Duplicate options", "option count" and "key in the same position
  across the lesson" are **not** among the nineteen; they are still sound deterministic checks but their evidence is
  guideline consensus (Haladyna), not Moore. The "mirror case of the length rule" (key conspicuously *shortest*) is
  not in the rubric either.
- Line 172 evidence column, "one study read in full: rules 90.87 % against GPT-4 78.89 %": CONTRADICTS the label —
  the 2023 study was not supplied and the 2024 paper does not contain the GPT-4 figure. Reword the evidence to the
  per-flaw F1 from this paper.
- Line 233 (A14, "per-flaw detection accuracy and the concrete rule and threshold"): per-flaw F1 now verified (was
  abstract only). Concrete rules: NOT in the paper; still unresolved unless the repository code is read.
- Line 23 / line 173 ("MCQ length thresholds 14 words / 1.6× / 8" have no source): CONFIRMS no source for those
  numbers, and NEW: the only empirical anchor is the human coders' 80 % rule (second-longest option less than 80 % of
  the longest), with a stricter alternative used by other coders (any length difference).
- NEW: the 0/1 versus 2+ flaw cut-off for "acceptable" comes from Tarrant et al. 2006 and is a convention.
- NEW: SAQUET's preference for false positives (p. 11) is the opposite of what a build gate needs; a warning that is
  wrong a third of the time trains authors (and the model) to ignore warnings.

Previously known from abstract only, now verified: the 94 % headline (and that it is per-classification accuracy),
the five domains and 271 items, per-flaw F1, the GPT-4 role.

---

## A13_Van_der_Kleij_2015

Van der Kleij, F. M., Feskens, R. C. W., & Eggen, T. J. H. M. (2015). Effects of feedback in a computer-based
learning environment on students' learning outcomes: A meta-analysis. *Review of Educational Research, 85*(4),
475-511. https://doi.org/10.3102/0034654314564881

### Identity check

Correct paper, full text (journal pp. 475-511, 37 PDF pages). Tables 3 and 9 were scrambled in the extraction and
were read from the PDF images (PDF pp. 21 and 26). No text addressed to an AI.

### Key findings

- Scope (journal pp. 484-485): item-based, automatically generated, response-based feedback in a computer-based
  environment; post-test on the same constructs as the formative test; groups of at least 10. Most items selected
  response, mostly multiple choice. 40 studies, **70 effect sizes**, published 1968-2012; 32 of 40 studies (k = 56)
  at university, college or adult level (journal p. 489). Mixed (random-weights) model; Hedges correction; 90 % CIs
  throughout (not 95 %). Q(69) = 446, p < .001 (heavy heterogeneity). Effect sizes were not modelled as nested
  (70/40 too few); a one-per-study sensitivity check gave "highly similar" results (journal p. 503).
- Controls are mixed: KCR was compared with KR or no feedback; EF with KCR, KR or no feedback. The authors flag
  the type means as likely underestimates (Table 3 note).
- **Table 3 (journal p. 495), mean weighted ES′ [90 % CI], k, p:**
  - KR 0.05 [−0.28, 0.39], k = 8, p = .79 (all against no feedback).
  - KCR **0.33** [0.02, 0.63], k = 9, p = .07. The abstract and discussion say 0.32; the table says 0.33.
  - EF 0.49 [0.36, 0.62], k = 53, p < .01.
  - Immediate 0.46 [0.33, 0.59], k = 58; delayed 0.22 [−0.05, 0.49], k = 12, p = .19.
  - Lower-order outcomes 0.31 [0.17, 0.45], k = 43; higher-order or mixed 0.59 [0.41, 0.78], k = 27.
  - University/college 0.44 [0.31, 0.57], k = 56; primary + high school 0.34 [0.08, 0.59], k = 14.
  - Social sciences 0.46 [0.15, 0.77], k = 9; mathematics 0.93 [0.61, 1.26], k = 8; science 0.40 [0.23, 0.57],
    k = 29; languages 0.25 [0.05, 0.44], k = 24.
- **Table 4 (journal p. 495), by control condition:** vs no feedback: KR 0.05 [−0.28, 0.39] k = 8; KCR **0.48**
  [0.04, 0.92] k = 7; EF **0.61** [0.31, 0.91] k = 9. vs KR: KCR −0.17 [−1.00, 0.66] k = 2; EF 0.54 [0.33, 0.74]
  k = 21. **vs KCR: EF 0.39 [0.20, 0.60], k = 23.**
- **Table 6 (journal p. 496), EF by outcome level:** EF vs KCR, lower-order 0.24 [0.03, 0.46] k = 14; higher-order
  or mixed **0.63** [0.36, 0.90] k = 9. EF vs KR: 0.39 [0.12, 0.66] k = 10 and 0.69 [0.41, 0.96] k = 11. EF vs none:
  0.58 [0.17, 0.99] k = 7 and 0.77 [0.00, 1.54] k = 2. Overall EF lower-order 0.37 [0.21, 0.53] k = 31; higher-order
  0.67. KR/KCR on lower-order: KR 0.12 [0.00, 0.24] k = 7, KCR 0.31 [−0.25, 0.87] k = 5; on higher-order: KR −0.01
  (k = 1), KCR 0.38 [−0.23, 0.99] k = 4 (journal pp. 493-494). The authors could not meaningfully test the KR/KCR
  hypotheses (too few k).
- Timing × outcome level (Fig. 3, journal p. 499-500): immediate better for lower-order (about 0.37 vs 0.12),
  delayed better for higher-order (about 0.73 vs 0.58), interaction **not significant** (z = 0.82, p = .41); only
  two effect sizes for delayed × higher-order. "Delayed" = anything not immediately after each item, typically end
  of test.
- Table 9 regression (journal p. 500; R² = 0.25): EF B = 0.40 [0.05, 0.75] p = .057; KCR 0.03 p = .90; higher-order
  0.12 p = .38; delayed −0.35 [−0.65, −0.04] p = .059; primary + high school −0.35 p = .051; mathematics 0.70
  p = .002. The abstract's "negatively affected by delayed feedback" rests on p = .059 with a 90 % CI.
- Kind of EF (Table 7, journal p. 497): task + process level 0.50 [0.36, 0.63] k = 41; task only −0.06 k = 4; task +
  regulation 1.05 k = 4; adding self-level (praise) 0.25 k = 2.
- EF typology (Table 8, journal pp. 497-499): KCR + explanation 0.35 [0.18, 0.53] k = 23 vs explanation **without**
  KCR 0.50 [0.33, 0.67] k = 24, difference n.s. (p = .248). Metacognitive information or questions with KR/KCR all
  > 0.60 (k = 3). Authors: "EF in the form of subtle guidance might be generally more effective than highly specific
  guidance" (journal p. 502), in line with Narciss & Huth's claim that withholding the correct answer deepens
  processing.
- Mathematics effect "strikingly large" but 6 of 8 maths effect sizes involve EF, so subject and type are
  confounded (journal p. 502).
- All outcomes short-term (immediate post-test, hours, or a day later) (journal pp. 485, 503).
- Learners often ignore written feedback in computer environments; most primary studies assumed attention
  (journal p. 503).
- Only 7 studies used multimedia feedback; no comparison of feedback mode possible (journal p. 503).
- Nothing on feedback after correct versus incorrect answers; nothing on per-distractor explanation as such; nothing
  on multiple-choice option count.

### Setting

Computer-based instruction and assessment, mostly university/adult (32 of 40 studies), mostly selected-response items,
feedback immediately after each item in 58 of 70 effect sizes, short-term post-tests on the practised constructs. EF
here covers explanations, strategy information, hints, worked solutions, metacognitive prompts. Many primary studies
are pre-2000 and small (n 24-463, mean 107).

### Bearing on the report

- Line 38, "elaborated feedback yields **0.49**, correct-answer feedback 0.32, and right/wrong alone 0.05":
  CONFIRMS as the abstract's numbers. SHARPENS: (a) the table gives KCR 0.33 [0.02, 0.63], p = .07; (b) the three
  values are against mixed controls and are not a ladder; the comparison that bears on what `explain` should contain
  is **EF against KCR: 0.39 [0.20, 0.60], k = 23**, which is what this lesson's design question actually is (the
  template already shows the correct answer). (c) Right/wrong alone is 0.05 against *no feedback*, CI [−0.28, 0.39]:
  indistinguishable from nothing.
- Line 38, "Feedback is what carries the benefit to transfer": SHARPENS with the source's own numbers: EF over KCR is
  0.24 [0.03, 0.46] for lower-order outcomes and 0.63 [0.36, 0.90] for higher-order outcomes. Elaboration earns most
  of its value on transfer-type items, which the skill asks checks to target.
- Line 116 (Disagreements, feedback moderator): CONFIRMS that the feedback requirement can rest on type evidence;
  note the 90 % CIs and the heavy heterogeneity.
- Line 159 (References P2, "why the key is right, why each distractor is wrong, shown after correct answers too";
  evidence label "M\* for feedback type"): the label can be upgraded to **M** (read in full). But this source
  supports only "an explanation beyond the correct answer"; it does **not** test per-distractor explanation, nor
  feedback after correct answers (that rests on Butler et al. 2008, S). SHARPENS: say so in the evidence column.
- Timing (no report line states it directly; relevant to the template): CONFIRMS immediate feedback after each item
  as the default for this format (0.46 vs 0.22; delayed n.s. and the regression term p = .059). The trend toward
  delayed feedback for higher-order outcomes is not significant and rests on two effect sizes; no change.
- Education level: university 0.44 vs school 0.34 — the evidence base is mostly university, which fits this skill's
  users (NEW, supportive).
- NEW: explanation **without** the correct answer stated (0.50) was not worse than KCR + explanation (0.35), p = .25.
  Not significant; weak support for an `explain` that reasons toward the answer rather than one that starts by
  restating it. The template prints "Answer: X." first regardless; no change recommended on this evidence.
- NEW: feedback aimed at the learner as a person (praise) lowered EF effects (0.25, k = 2). Supports a one-line rule:
  `explain` addresses the content, not the learner ("Great job!").
- NEW: learners skip written feedback in computer environments. Supports keeping `explain` short enough to be read
  and placed where the eye lands after answering (the template's callout under the options already does this).

Previously known from abstract only, now verified: all three type means, the timing and outcome-level moderators,
subject and education level, k and CIs.

---

## A13_Swart_2019

Swart, E. K., Nielen, T. M. J., & Sikkema-de Jong, M. T. (2019). Supporting learning from text: A meta-analysis on
the timing and content of effective feedback. *Educational Research Review, 28*, 100296.
https://doi.org/10.1016/j.edurev.2019.100296

### Identity check

Correct paper, full text (open access). Tables 2 and 3 were checked against the PDF image (p. 9); the running text on
p. 10 misprints several SEs (e.g. "SE = 0.25" for EF during reading; the table gives 0.09), the table governs.
Appendix E (per-contrast data) was not used. No text addressed to an AI.

### Key findings

- 60 studies (1962-2016), **104 contrasts** of reading with feedback against reading without feedback, 178 effects,
  N = 6,124, 85 contrasts from the USA (p. 7). Random effects, Hedges' g, 95 % CIs; multiple outcomes per contrast
  averaged. Coder agreement mean kappa 0.77; **lowest for timing of feedback, kappa 0.58** (p. 6).
- What the control did is described only as "read a similar or comparable text, but without receiving feedback"
  (p. 5); whether control readers also answered the questions is not stated in the method. So the pooled effect may
  mix "questions plus feedback" with "feedback alone". Unresolved.
- Overall **g+ = 0.35 [0.25, 0.46], k = 104** (p. 8); no publication bias detected (symmetric funnel, fail-safe N
  3,662). Immediate post-test 0.32 [0.22, 0.41], k = 102; delayed post-test (1-10 weeks) 0.30 [0.04, 0.57], k = 23.
  Further analyses use immediate post-tests only.
- Age: university **0.50 [0.37, 0.63], k = 65**; secondary 0.09 [−0.09, 0.26], k = 34 (n.s.); primary 0.32
  [−0.12, 0.76], k = 5 (n.s.); Q(2) = 14.54, p = .001 (p. 8).
- Non-significant moderators (p. 8): country, randomisation, text type, **instructional design (text only, text +
  pictures, text + video)**, outcome format (open, MC), publication year, **frequency of feedback relative to text
  length**, number of sessions.
- **Timing (Table 1, p. 8): directly after reading 0.46 [0.28, 0.64], k = 31; during reading (questions after text
  segments) 0.23 [0.11, 0.34], k = 69; Q(1) = 4.32, p = .04.** This is a between-study comparison. Secondary-school
  studies used during-reading feedback more often (79.1 % vs 61.5 %, p = .05), and secondary students showed no
  effect, so timing is confounded with age. The only within-study comparison (Peverly & Wood 2001, n = 10 per cell)
  favoured feedback *during* reading (p. 3).
- **Type, after reading (Table 2, p. 9): EF 0.92 [0.42, 1.42], k = 6; KCR 0.61 [0.27, 0.96], k = 13; KOR 0.14
  [−0.21, 0.48], k = 12, n.s.** Q(2) = 7.38, p = .03. EF > KOR (p = .003), KCR > KOR (p = .04), **EF vs KCR n.s.
  (p = .39)**.
- **Type, during reading (Table 2): KOR 0.39 [0.14, 0.64], k = 11; KOR + KCR 0.22 [−0.20, 0.64], k = 4; KCR 0.14
  [−0.02, 0.30], k = 30, n.s.; EF 0.25 [0.08, 0.42], k = 24. No difference between types, Q(3) = 2.86, p = .41.**
  The authors' reading: elaborate feedback mid-text adds load that interrupts model building; and redundancy with the
  text may matter for skilled readers (p. 11).
- **Delivery (Table 3, p. 9): after reading, computer 0.59 [0.32, 0.85], k = 23, vs non-computer 0.19 [−0.27, 0.65],
  k = 8, difference n.s. (p = .14); during reading, computer 0.30 [0.18, 0.43], k = 41, vs non-computer 0.10 [−0.07,
  0.26], k = 28, p = .05.**
- Feedback was text-only in 96.2 % of studies (p. 10). Level of processing (factual vs inferential) of the post-test
  questions was "hardly ever reported" and could not be coded (p. 7), so the report's question "EF for inference
  vs surface" is *not* answered here beyond citing Butler et al. 2013.
- Kulhavy & Stock's definition (p. 3), used for coding: EF = verification + correct answer + instruction-based
  information ("explaining why an answer is correct or repeating the part of a text that contained information
  regarding the correct answer") or extra-instructional information. Nothing on per-distractor explanation, on
  feedback after correct answers, or on option count.

### Setting

Learning from texts the learner reads himself or herself (narrative or informative, some with pictures or video),
primary school to university, mostly single-session laboratory or classroom studies, mostly US, mostly older studies
(many programmed-instruction studies from the 1960s-70s). Outcome: comprehension or recall of the read text,
mostly immediate. "During reading" means questions inserted after segments of a text, which is the format of the
lesson's interpolated checks; "after reading" means questions after the whole text.

### Bearing on the report

- Line 38 / line 159 (feedback must explain): CONFIRMS the direction for university readers (EF 0.92 after reading;
  overall effect 0.50 at university). SHARPENS: in this text-reading meta-analysis EF was **not** significantly better
  than KCR after reading (p = .39, k = 6 for EF), and during reading no type beat any other. The evidence for
  explanation over correct answer comes from Van der Kleij (EF vs KCR 0.39) and Butler 2013 (transfer), not from this
  source; cite Swart only for "feedback helps, right/wrong alone does not after reading".
- Line 36 (interpolated checks are "the best-supported element") and line 175 (retrieval structure): NEW, with a
  caution. For reading, interpolated questions with feedback averaged half the effect of end-of-text questions with
  feedback (0.23 vs 0.46), and frequency of feedback relative to text length did not moderate the effect. This is a
  between-study, age-confounded comparison with a low-reliability timing code (kappa 0.58), and it conflicts with the
  lecture experiments the report cites (Jing et al. 2016) and with the single within-study test. It does not overturn
  interpolated checks; it supports (a) keeping mid-lesson `explain` short and to the point, (b) making the cumulative
  check before `summary` (already proposed at line 36) the place for the fullest explanation, and (c) not raising
  check frequency beyond the current cadence on the hope of more feedback. Confidence: low to moderate.
- Line 21 (cadence "every 4-5 slides"): CONFIRMS "a convention"; NEW: feedback frequency was tested as a
  meta-regression moderator and was not significant.
- Line 3 / line 9 (caveat about evidence from non-self-paced settings): Swart is the closest setting in these sources
  to the lesson format (self-paced reading with inserted questions and on-screen feedback). NEW, supportive.
- Delivery (no report line): CONFIRMS that immediate on-screen feedback next to the item (what `lesson.html:647-654`
  does) is the effective form; uncovering feedback with extra effort lost the effect.
- Line 159 evidence label "M\* for feedback type": now **M** for Swart (read in full).

Previously known from abstract only, now verified: g+ = 0.35, the during/after contrast, the type × timing pattern,
computer vs non-computer delivery. New from the full text: the age split, the confound, the null moderators, the CIs.

---

## B10_Haladyna_2002

Haladyna, T. M., Downing, S. M., & Rodriguez, M. C. (2002). A review of multiple-choice item-writing guidelines for
classroom assessment. *Applied Measurement in Education, 15*(3), 309-333/334.
https://doi.org/10.1207/S15324818AME1503_5

### Identity check

Correct paper, full text (journal pp. 309-334; the first PDF page is a Taylor & Francis cover sheet). Table 2's
"Against" column was scrambled in the extraction and was read from the PDF image (PDF p. 7, journal p. 314). Note an
inconsistency inside the paper: Table 1 numbers "use these formats" as 9 and "format vertically" as 10, while Table 2
labels "format vertically" as 9 and the text says guideline 10 (formats) is omitted from Table 2. No text addressed
to an AI.

### Method

Two evidence sources (journal pp. 311-313): (1) 27 measurement textbooks, each passage read by two co-authors and
coded "cited and supported / cited and not supported / not cited"; (2) 27 research studies and reviews published
1990-2001 (19 empirical studies of item and test statistics, narrowly focused: medical, dental, nursing students, a
police selection test, undergraduate psychology and communication, biology, the ACT, middle-school science). The
"validity" of each guideline is the authors' judgement over both. **All empirical outcomes are psychometric
(difficulty, discrimination, reliability, occasionally criterion validity); none is learning from a formative item.**

### Exact wording of the guidelines asked about (Table 1, journal p. 312)

- 9: "Use the question, completion, and best answer versions of the conventional MC, the alternate choice,
  true-false (TF), multiple true-false (MTF), matching, and the context-dependent item and item set formats, but
  AVOID the complex MC (Type K) format."
- 13: "Minimize the amount of reading in each item." 15: "Include the central idea in the stem instead of the
  choices." 16: "Avoid window dressing (excessive verbiage)."
- 17: "Word the stem positively, avoid negatives such as NOT or EXCEPT. If negative words are used, use the word
  cautiously and always ensure that the word appears capitalized and boldface."
- 18: "Develop as many effective choices as you can, but research suggests three is adequate."
- 19: "Make sure that only one of these choices is the right answer." 20: "Vary the location of the right answer
  according to the number of choices." 21: "Place choices in logical or numerical order." 22: "Keep choices
  independent; choices should not be overlapping." 23: "Keep choices homogeneous in content and grammatical
  structure."
- 24: "Keep the length of choices about equal."
- 25: "None-of-the-above should be used carefully." 26: "Avoid All-of-the-above." 27: "Phrase choices positively;
  avoid negatives such as NOT."
- 28: "Avoid giving clues to the right answer, such as a. Specific determiners including always, never, completely,
  and absolutely. b. Clang associations, choices identical to or resembling words in the stem. c. Grammatical
  inconsistencies that cue the test-taker to the correct choice. d. Conspicuous correct choice. e. Pairs or triplets
  of options that clue the test-taker to the correct choice. f. Blatantly absurd, ridiculous options."
- 29: "Make all distractors plausible." 30: "Use typical errors of students to write your distractors."

### Textbook support (Table 2, journal p. 314; % of 27 textbooks: for / uncited / against)

24 length equal 85 / 15 / 0. 17 positive stem 63 / 19 / **18**. 18 as many plausible distractors 70 / 26 / 4.
20 vary key location 52 / 48 / 0. 21 logical/numerical order 67 / 33 / 0. 22 not overlapping 30 / 70 / 0.
23 homogeneous 67 / 33 / 0. 25 NOTA carefully 44 / 7 / **48** (48 % say never use it). 26 avoid AOTA 70 / 7 / **22**
(the rest *support* AOTA). 27 no NOT in choices 70 / 30 / 0. 28 avoid clues 96 / 4 / 0. 29 plausible distractors
96 / 4 / 0. 30 common student errors 70 / 30 / 0. 19 one right answer 70 / 30 / 0. Guidelines 1-8, 11-16, 19-24 and
27-30 were unanimously endorsed when cited (journal p. 314).

### Which guidelines have empirical support (studies 1990-2001), and what it shows

| Guideline | Studies in the review | Result | Status |
|---|---|---|---|
| 18 number of options | 7 studies + Haladyna & Downing 1993 + 2 theoretical papers (journal pp. 317-318) | Effect of fewer options on difficulty mixed (5 easier, 2 harder); reliability mixed; in four standardized tests about two thirds of items had only one or two effective distractors, 1-8 % had three; **modal number of effective distractors = 1** | Most-studied guideline. Authors: "three options are sufficient in most instances ... the effort of developing that fourth option ... is probably not worth it" |
| 17 negative stems | 4 studies (journal pp. 316-317) | Three found no difference in difficulty; one (Harasym 1992) found negative stems *easier*, inconsistently; Tamir 1993: negation made **higher-cognitive-level** items harder; no difference in discrimination or reliability | Weak, mostly null; guideline kept on consensus, with the capitals-and-bold proviso |
| 25 NOTA | 5 studies (journal p. 319) | All five: NOTA **increases difficulty**; discrimination unchanged in three of four, increased in one; reliability unchanged in two | Empirically *not* harmful; authors keep NOTA "in the item-writer's toolbox" but say novices should generally avoid it |
| 26 AOTA | 1 study, Harasym et al. 1998 (journal p. 319) | Nearly all examinees chose AOTA when shown; same content in MTF form far harder; **reliability significantly reduced** (cueing) | One study, supports avoidance |
| 21 logical/numerical order | 1 study, Huntley & Welch 1993, 32 ACT maths items (journal p. 318) | No difference in difficulty; discrimination *higher* with random order, which the authors read as an obstacle for lower-ability students | One study; guideline kept |
| 23 homogeneous options, 15 focused stem | Downing et al. 1991 (journal pp. 316, 318) | No significant difference in difficulty or discrimination (effects confounded with each other) | Null; kept on consensus |
| 7 trick items | Roberts 1993 | Students could not tell trick items from non-trick items; trick items were harder | Some support |
| 8/12/13 simple language | Abedi et al. 2000 (English learners) | Promising | Some support |
| 9 formats | Albanese 1993, Nnodim 1992 (complex MC fared poorly / harder); Downing et al. 1995 (MTF more reliable, lower-level cognition); 3 studies on question vs completion stem (no discrimination difference; Eisley: questions harder) | Complex MC not recommended; authors *prefer* the question form |
| **24 length equal** | **none** | — | **Textbook consensus only (85 % for, 0 against)** |
| 20 vary key location, 22 non-overlapping, 27 no NOT in choices, 28 clues (absolutes, clang, grammar, conspicuous key, pairs, absurd options), 29 plausible, 30 typical errors | none | — | Consensus only. Authors: plausibility of distractors "is long overdue for study" (journal p. 327) |

Formats (Table 4, journal p. 322): conventional MC defined as "Stem and 3 to 5 options"; alternate choice (two
options) endorsed: "most items naturally are AC when nonfunctioning distractors are eliminated" (journal p. 323).

The authors close with Ebel (1951): there can be no set of rules that guarantees good items; judgement in applying
"(and occasional disregard)" of the principles decides quality (journal pp. 329-330).

### Setting

Classroom and large-scale *assessment* (summative measurement). The question is whether an item measures well, not
whether answering it teaches. Studies mostly with professional students (medicine, dentistry, nursing) and
standardized tests. English.

### Bearing on the report

- Line 159 ("three or four options, each distractor tied to a named error; no 'all' or 'none of the above'",
  evidence "P for guideline wording"): SHARPENS. Three options has the strongest empirical support of any guideline
  here (several studies; modal one effective distractor); "three or four" is fine, with three as the default the
  author should not pad. "Each distractor tied to a named error" = guideline 30, consensus only (70 %, no study).
  "No AOTA": one study (cueing, lower reliability) plus 70 % consensus — keep. "No NOTA": the evidence does **not**
  support a ban (five studies: harder, not less discriminating; 44 % of textbooks allow it carefully). For a learning
  check, NOTA's real problem is different: if NOTA is the key, the feedback cannot show the learner the right answer
  among the options. Reword to "avoid 'all of the above'; use 'none of the above' only as a distractor, never as the
  key". The evidence label for option count can be **S** (psychometric studies), the rest stays P.
- Line 172 (validator lint list, "word lists per language"; "the key in the same position across the lesson";
  "option count"): CONFIRMS each as a guideline (20 vary key location; 18 three options; 17 negatives; 21 numerical
  order; 25/26; 28a absolutes). SHARPENS the evidence column: only option count, negatives, NOTA and AOTA had
  empirical studies, and those measure item statistics, not learning.
- Line 172 and `validate.py:573-581` (the one implemented rule, conspicuous length): NEW — the length guideline (24)
  has **no empirical study** in this review; it rests on 85 % textbook consensus. It remains reasonable (Moore's
  coders flag it often, and a length giveaway lets a learner answer without retrieval), but it is not stronger than
  the other cue rules.
- Negative stems: CONFIRMS a warning, and gives the exact fix the validator message should suggest: if a negative is
  needed, put it in capitals and bold (`**NOT**`). Do not flag an emphasised negative.
- Lost sequence / numerical order: CONFIRMS (unanimous where cited, one supporting study).
- Line 38 ("A near item the learner gets right has to come before a far one"): not addressed here.
- NEW: guideline 19 ("only one right answer") and 29 ("all distractors plausible") are the two with the highest
  consensus (70 %, 96 %) and are the two Moore cannot detect automatically. They belong in the reviewer checklist and
  the blind-solve probe (line 208), not the validator.
- NEW: the question form of the stem is preferred over sentence completion (authors' preference; one study found
  questions harder, none found differences in discrimination). Low-value lint; mention in the authoring guidance only.
- NEW, boundary condition for the whole lint: every empirical result here concerns psychometric quality of
  summative items. Transfer to formative checks in a self-study page is inference (I). Cue rules (length, absolutes,
  AOTA, clang) transfer best, because a cue lets the learner answer without retrieving, which removes the testing
  effect; difficulty effects (NOTA, negatives) transfer least.

Previously not read at all (B10, "none in the notes"); now verified in full.


---

## B10_Gierl_2017

Gierl, M. J., Bulut, O., Guo, Q., & Zhang, X. (2017). Developing, analyzing, and using distractors for
multiple-choice tests in education: A comprehensive review. *Review of Educational Research, 87*(6), 1082-1116.
https://doi.org/10.3102/0034654317726529

### Identity check

Correct paper, full text. It is a **narrative review**, not a meta-analysis: 834 documents collected, more than 375
relevant, 105 cited (journal p. 1087); no pooled effect sizes and no quality appraisal of studies. Table 1 (the
cross-guideline comparison, journal p. 1097) is scrambled in the extraction; its content is restated in the text
(journal p. 1098) and that was used. No text addressed to an AI.

### Key findings

- **Why distractors matter for learning, not only measurement** (journal p. 1085): the testing effect from MC items
  "is contingent on the quality of the distractors". Competitive items (plausible distractors that share important
  information with the key) produce beneficial retrieval (Little & Bjork 2015); distractors unrelated to the key "can
  introduce misinformation ... thereby decreasing memory retention" (Butler et al. 2006; Roediger & Marsh 2005;
  Butler & Roediger 2008), and more unrelated distractors make it worse (Brown et al. 1999; Butler et al. 2006).
  These are cited, not re-analysed. Butler & Roediger 2008 (in the reference list, journal p. 1110) is titled
  "Feedback enhances the positive effects and reduces the negative effects of multiple-choice testing".
- **Building distractors from misconceptions** (journal p. 1088): the most common recommendation. Sources of
  misconceptions, in order of strength: students' answers to the same question asked open-ended; think-aloud
  protocols; or, failing those, a content specialist answering "What do students usually confuse this concept or
  idea with?", "What is a common error for solving this problem?", "What are the common misconceptions in this
  field?" (Collins 2006). Haladyna & Rodriguez (2013, p. 106), quoted: plausible distractors come from knowing "what
  typical learners will be thinking when the stem of the item is presented to them". The judgemental route rests on
  three assumptions (journal p. 1104): the specialist can state the faulty rule, can generate the wrong answer from
  it, and the misconception is one students actually hold.
- **Building distractors by similarity** (journal p. 1088): same category, concept or topic as the key; for numeric
  items, "once the correct answer is calculated, factors can be removed or inverted and the answer recalculated";
  structural similarity in "length, complexity, formatting, and grammar". Key-features method (Guttman et al. 1967;
  Lai et al. 2016; journal pp. 1105-1107): list the features that make the key correct; each distractor shares some
  but not all of them. In Gierl et al. 2016 (455 medical students), **107 of 110 generated distractors were chosen
  and discriminated**; 3 were never chosen (journal p. 1108). Content-similarity generation (Mitkov et al. 2006): 18
  generated vs 12 specialist items, 78 linguistics undergraduates, comparable or better difficulty, discrimination
  and distractor usefulness (journal p. 1108). Ordered multiple-choice (Briggs et al. 2006): each distractor maps to a
  level of a learning progression (e.g. 236 − 179: 143 = always subtracts smaller digit, 67 = inconsistent borrowing,
  57 = correct; journal pp. 1094-1095).
- **What makes a distractor functional** (journal pp. 1089-1091; all need response data): chosen by at least 5 % of
  examinees (Haladyna & Downing 1993; exempt when the item is very easy, > 90 % correct); trace line falling with
  ability (chi-square test of flatness); choice mean below the key's; distractor-versus-key point-biserial
  PB_DC < −0.05 (Attali & Fraenkel 2000). IRT: nominal-response and Samejima models.
- **Number of options** (journal pp. 1098-1100, recommendation 5 p. 1103): "there is evidence and consensus that
  using two distractors and a correct response option is optimal" (Rodriguez 2005 meta-analysis; Swanson et al.
  2005, 2006; Cizek et al. 1998; Vyas & Supe 2008); more options do not reduce guessing when the extra distractors
  are implausible; when reducing options, remove the implausible ones first. Exception noted: more options may give
  more information for lower-ability examinees (Levine & Drasgow 1983). Effect sizes are not given.
- **Ordering** (journal pp. 1100-1102): no consensus. Logical or numerical order for numeric options (Huntley &
  Welch 1993); otherwise randomise the key position. Primacy: keys in early positions were answered correctly more
  often (Bresnoc et al. 1989; Tellinghuisen & Sulikowski 2008, 676 students); keys next-to-last were harder
  (McNamara & Weitzman 1945); a tempting distractor placed before the key hurts low-ability students. Do not
  randomise ordered series or items with NOTA.
- Guideline consensus across six guideline sets (journal p. 1098): most agreed are plausible distractors, logical or
  numerical order, non-overlapping options, NOTA/AOTA "used carefully", and no clues; slightly less agreed are
  common student errors, homogeneity, positive phrasing. The only real disagreement is option count.

### Setting

Assessment literature (K-12, higher education, licensure, medical), mostly psychometric outcomes; the learning claims
come from cited laboratory memory studies (undergraduates) on MC testing and misinformation. No new data.

### Bearing on the report

- Line 159 ("each distractor tied to a named error"): CONFIRMS and SHARPENS with an operational procedure the skill
  can give the model: for each distractor, name the error (what students confuse it with; the common slip at this
  step; the misconception), or make it share some but not all of the key's defining features; for numeric checks,
  recompute the answer with one factor dropped or inverted. The skill's own source material (the lecture) rarely
  lists student errors, so the model is in the "content specialist" position with the third assumption (students
  really hold the error) unchecked; the `pitfall` slide (line 46, line 118) has the same constraint.
- Line 159 ("three or four options"): SHARPENS: three (key + two distractors) is the consensus optimum; a fourth
  only when a fourth real error exists. Use "three by default".
- Line 38 / 159 (explain why each distractor is wrong): NEW support from the cited memory literature: unrelated or
  implausible MC lures can implant misinformation, and feedback reduces that (Butler & Roediger 2008, cited). This is
  the best available argument for explaining the distractors and not only the key, but it is second-hand here (S,
  not read).
- Line 172 ("the key in the same position across the lesson"): CONFIRMS a key-position rule and adds primacy as the
  mechanism. Since `lesson.html` does not shuffle options, the authoring model's own position habits reach the
  learner unchanged; a lesson-level check on the key-index distribution is cheap. Numeric options are the exception
  (sorted order wins).
- NEW (no report line): "functional distractor" criteria (≥ 5 % chosen, negative distractor-key point-biserial) need
  learner responses, so they belong in the human pilot (line 210), not the validator. If the pilot logs option
  choices, report per-distractor choice rates.
- Line 23 (MCQ thresholds lack a source): CONFIRMS for length; Gierl lists length only as one aspect of structural
  similarity, with no number.

Previously not read at all (B10); now verified in full.

---

## B11_Medical_MCQ_2025

Camarata, T., McCoy, L., Rosenberg, R., Temprine Grellinger, K. R., Brettschnieder, K., & Berman, J. (2025).
LLM-generated multiple choice practice quizzes for preclinical medical students. *Advances in Physiology Education,
49*, 758-763. https://doi.org/10.1152/advan.00106.2024

### Identity check

It is the paper the report names in B11 (Adv Physiol Educ 49, 2025, PMID 40516963 per the report), full text (6
pages). The report gives no authors or pages; they are above. Figures 1 and 2 were read from the PDF image (p. 5);
their counts are approximate (bar lengths). The paper contains internal inconsistencies (below). No text addressed to
an AI.

### Key findings

- Method (pp. 759-760): GPT-4 (ChatGPT, April-July 2023) generated 10 practice quizzes, 3-10 items each, **65 items**,
  USMLE/COMLEX-style clinical vignettes for a second-year renal physiology module at one US osteopathic school. Prompt
  asked for a vignette, history, labs with normal ranges, five options "one correct and four incorrect but of similar
  length to the answer", and a rationale. At most one re-prompt per item (five items had obvious errors such as a
  pseudocase or wrong option count); **no manual editing**.
- Rating: three external physiologists trained in item writing; a flaw counted when 2 of 3 flagged it, then
  consensus. Rubric from the NBME item-writing guide, "aligned with" Haladyna et al. 2002. Cognitive level by
  Buckwalter's three-level version of Bloom. Appropriateness on a 1-5 Likert scale (mean of three raters).
- **Results (Table 2, p. 761):** Bloom level 1 (recall) 49 %, level 2 (interpretation) 51 %, **level 3 (application)
  0 %**; vignette present 93 %; correct option count 100 %; grammar errors 0 %; **inappropriate distractors 60 %
  (39)**; **factual or conceptual errors 22 % (14)**; overly detailed options 8 % (5); convergence 8 % (5); word
  repetition ("same significant term in the stem appears in the key, not the distractors") 6 % (4); teaching in the
  vignette 5 % (3); negatively worded 2 % (1). **Appropriateness 2.85 / 5.** Items with ≥ 1 flaw 49 % (32), ≥ 2 flaws
  8 %, ≥ 3 flaws 3 %.
- Figure 1 (p. 762) adds categories without numbers in the text: **pseudo-case about 23 items (about 35 %)**, the
  largest bar; factual/conceptual about 14; answer in the stem about 4; absolute or vague terms about 1.
- Three items were withdrawn mid-semester because **students** found content errors (p. 761).
- Revision (Fig. 2, p. 761-762): about 8 very difficult, 15 difficult, 33 easy, 7 very easy, 2 no change. 59/65
  (91 %) judged usable templates. Spearman: revision class with appropriateness r(63) = 0.59, with number of flaws
  r(63) = −0.49, both p < .001.
- Comparison offered (p. 762): one-fifth of items by faculty untrained in item writing have flaws; untrained faculty
  items rate 2.0/5.
- **Not measured:** student performance, item difficulty or discrimination, learning. "Valid" here means expert
  judgement only.
- **Internal inconsistencies:** (a) 39 items (60 %) had inappropriate distractors, yet only 32 (49 %) are said to have
  at least one flaw, so either distractor quality was not counted as a flaw or the counts disagree; (b) Results say
  42 items needed no change or easy/very easy revision, Discussion says 45 (70 %); (c) Table 2 has no pseudo-case row
  although Figure 1 shows it as the commonest flaw.

### Setting

One course, one school, 65 items, GPT-4 of mid-2023, a prompt that already asked for equal-length options; expert
ratings only; English; medical vignette format (USMLE style), not a short conceptual check.

### Bearing on the report

- Line 54 (LLM quiz items: "more than one correct answer in 4.9 %", implausible distractors 2.68 vs 3.72): CONFIRMS
  the direction with a third data set and SHARPENS the profile: in GPT-4 items the dominant problems are **implausible
  distractors (60 %), scenarios not needed to answer (pseudo-cases, about 35 %), and factual or conceptual errors
  (22 %)**; the string-detectable flaws were rare (negative stem 2 %, absolute/vague terms about 1 item, grammar 0,
  option count 0). Combined with Moore's per-flaw F1, this means the planned lint addresses the rare flaws; the common
  ones need source-grounded review.
- Line 38 ("A near item the learner gets right has to come before a far one" and the skill's "test transfer"
  rule): NEW: with an explicit vignette format, GPT-4 produced **no** application-level items (0 %), and a third of
  items wrapped recall in a scenario that was not needed. A "transfer" check written by the model may be recall in
  costume. Supports the eval probe at line 208 ("blind solve ... with stem and options only") and adds a concrete
  reviewer question: "Can the question be answered without the scenario?"
- Line 52 / line 171 (grounding checks): CONFIRMS that factual error is the most consequential item defect (22 %),
  and that learners, not the authors, caught some of them. Checks need the same source grounding as teaching slides:
  the key's claim should be traceable to the cited page.
- Line 143 (reviewer subagent with binary items): SUPPORTS; the authors' conclusion is that LLM items are usable
  only after review by someone trained in item writing.
- B11 row (line 249): "which item flaws dominate" now answered; "how valid" answered only as expert appropriateness
  2.85/5 and 91 % revisable; no psychometric or learning validity exists in this paper.

Previously not read at all (B11 abstract-level at most); now verified in full.

---

## Changes to the plan

1. **Validator, P1 "Item-writing-flaw lint on `check`" (report line 172): rewrite the row.** Split it in three.
   (a) *Errors*, structural facts only, not item-writing judgements: two or more options; answer index in range
   (exists, `validate.py:571`); no two options identical after normalising case, whitespace and trailing
   punctuation. (b) *Warnings*, per-language word lists, each naming the fix: "all of the above"; "none of the above"
   **as the key** (as a distractor it is allowed); stem negative not emphasised (suggest `**NOT**`); numeric options
   not sorted; true/false or yes/no option sets; combination options ("A and C", "both", "I and III only");
   absolute terms in distractors but not in the key; vague frequency terms in options; a blank (`___`) in the stem
   outside code; option count outside 3-4; the tightened length rule (change 2). (c) *Not lint rules* (move to the
   reviewer checklist and evals, change 5): ambiguity, implausible distractors, convergence, logical and grammatical
   cues, gratuitous information, more than one correct answer. Drop "the mirror case of the length rule" (key
   conspicuously shortest): it is in neither Moore's rubric nor Haladyna. Evidence: Moore 2024 per-flaw F1 (string
   flaws 0.83-1.00, judgement flaws 0.19-0.41, More Than One Correct 0.26); Haladyna 2002 (option count, NOTA, AOTA,
   negatives studied; the rest consensus). Replace the evidence cell with "S: per-flaw F1 against two human coders on
   271 English items (Moore et al. 2024); guideline consensus with psychometric studies (Haladyna et al. 2002); no
   study of these flaws' effect on learning from formative checks". Confidence: high for the error/warning/drop split,
   moderate for each individual warning.

2. **Validator, P1 "Justify every constant" (line 173) and `validate.py:577`: replace the length rule.** The current
   test (key ≥ 14 words, ≥ 1.6× and ≥ 8 words longer than every distractor) is far looser than either human coding
   rule in Moore 2024 (second-longest option < 80 % of the longest; or any length difference) and never fires on short
   options. Proposed: per item, warn when the key is the longest option by characters and the longest distractor is
   under 80 % of the key's length; per lesson, warn when the key is the longest option in more than half of the
   checks (with at least three checks). Label 80 % as the coders' convention, not a learning threshold. Confidence:
   moderate (anchor is a human coding convention; false-positive rate in real lessons unmeasured; measure on
   `examples/` before shipping).

3. **Validator, new P2 row (or fold into change 1): key-position pattern across the lesson.** Warn when all checks
   (≥ 3) share one answer index, or one index holds more than about two thirds of them, except where options are
   numeric and sorted. The lesson template does not shuffle options (`lesson.html:645-656`), and primacy effects on
   key position are documented (Gierl 2017). Evidence: Haladyna guideline 20 (consensus, 52 %, no study) and Gierl's
   ordering studies. Effort S. Confidence: moderate.

4. **References, P2 "State what `check` feedback must contain" (line 159): raise to P1 and reword.** New text: "`explain`
   says why the key is right and names the error behind each distractor (at least the most tempting one); it is about
   the content, never the learner; it is shown after every answer, right or wrong (the template already does this).
   Use three options by default, four only when a fourth real error exists; write each distractor from a named error
   (what students confuse this with; the usual slip at this step) or so that it shares some but not all features of
   the key; for numbers, recompute with one factor dropped or inverted. Avoid 'all of the above'; use 'none of the
   above' only as a distractor; sort numeric options; if a negative is unavoidable, bold capitals. Keep the
   explanation on interpolated checks short; put the fullest explanation on the cumulative check before `summary`."
   Evidence cell: "M for explanation over correct answer (Van der Kleij et al. 2015: EF vs KCR 0.39 [0.20, 0.60],
   0.63 on higher-order outcomes; Swart et al. 2019); S for option count (psychometric studies); I for per-distractor
   explanation (cited memory studies on MC misinformation, not read); P for the rest." Effort S. Confidence:
   moderate-high for the explanation requirement, low-moderate for the timing split.

5. **SKILL.md P2 reviewer subagent (line 143) and Evals P2 lesson-quality probes (line 208): add check-specific
   binary items.** (i) Blind solve with the lesson text: exactly one option is defensible. (ii) Stem-only solve: can
   the check be answered without its scenario? If yes, the scenario is decoration (pseudo-case). (iii) Each
   distractor names its error and a reader can see why a student would pick it. (iv) The key's claim is on the cited
   page. Evidence: Camarata et al. 2025 (GPT-4 items: implausible distractors 60 %, pseudo-cases about 35 %, factual
   errors 22 %, application-level 0 %); Moore 2024 (these flaws are not machine-detectable). Confidence: moderate.

6. **Validator P2 "Retrieval structure" (line 175) and the cadence rule (line 21): add a caution, no new gate.**
   Swart 2019 found feedback frequency relative to text length did not moderate the effect, and questions-with-feedback
   during reading averaged half the effect of questions after reading (0.23 vs 0.46; between-study, confounded with
   school age). Do not raise check frequency; keep the gap warning as a convention. Confidence: low-moderate.

7. **Evals P3 human pilot (line 210): log option choices.** If the pilot records which option each learner picks,
   report per-distractor choice rates; a distractor chosen by under 5 % is non-functional (Haladyna & Downing 1993,
   via Gierl). Effort S inside an L item. Confidence: high that it is informative; it is not a gate.

8. **Optional, P3 (L, data-format change): per-option feedback field.** A `why` per option, shown for the chosen
   option, would let feedback address the learner's actual error. No source here tests per-option against single
   feedback; do not do it before change 4 is evaluated. Confidence: low.

## Corrections to the report text

- **Line 54, attribution.** "Rule-based ... 90.87 % ... against 78.89 % for GPT-4 ([Moore et al. 2023])": these are
  from Moore, Nguyen, Chen & Stamper 2023 (EC-TEL; arXiv:2307.08161), which was not supplied. The supplied A14 file is
  Moore, Costello, Nguyen & Stamper 2024 (SAQUET), which implies 90.87 % (94.13 − 3.26) but does not report 78.89 %.
  More important: both figures are per-classification accuracy over 19 binary labels; with about 7 % of labels
  positive, flagging nothing scores about 93 %. Replace the sentence with per-flaw F1 from Moore 2024 (see change 1).
- **Line 54, "tuned on English, student-written items"**: true of the 2023 data; the 2024 toolkit adds instructor-
  written MOOC items (CS, humanities, healthcare). Still English only.
- **Line 172, evidence cell "one study read in full: rules 90.87 % against GPT-4 78.89 %"**: the study read in full
  is Moore 2024 and it contains neither GPT-4 figure; cite per-flaw F1.
- **Line 38, Van der Kleij numbers**: 0.49 / 0.32 / 0.05 are the abstract's; Table 3 gives KCR **0.33** [0.02, 0.63],
  p = .07. The three are against mixed controls (KR only against no feedback; KCR against KR or none; EF against KCR,
  KR or none), so they are not a ladder. For the design question (the template already shows the answer), cite EF vs
  KCR: **0.39 [90 % CI 0.20, 0.60], k = 23**; 0.24 for lower-order and 0.63 for higher-order outcomes. All CIs in
  this meta-analysis are 90 %.
- **Line 159 and line 116, evidence label "M\*"** for feedback type: now M (both meta-analyses read in full).
- **Line 233 (A14 question)**: the concrete rule and threshold per flaw are not in the paper (only in its code
  repository); per-flaw F1 is.
- **Line 249 (B11 citation)**: add authors and pages: Camarata, McCoy, Rosenberg, Temprine Grellinger, Brettschnieder
  & Berman, *Adv Physiol Educ* 49: 758-763, doi:10.1152/advan.00106.2024. Title case in the paper: "LLM-Generated
  multiple choice practice quizzes for preclinical medical students".
- **Line 248 (B10)**: Haladyna et al. 2002 runs to p. 334 in the journal's own page header (309-334); the T&F cover
  sheet says 309-333. Minor.
- **Line 23 ("MCQ length thresholds 14 words / 1.6× / 8 ... have no source")**: correct; add that the only published
  anchors are the two human coding conventions in Moore 2024, and that guideline 24 ("keep the length of choices about
  equal") has textbook consensus (85 %) but no empirical study in Haladyna 2002.

## Still unresolved

- The concrete detection rules, keyword lists and thresholds in SAQUET (github.com/StevenJamesMoore/AIED24, not
  supplied) and the GPT-4 78.89 % figure (Moore et al. 2023, not supplied).
- Whether any of the nineteen flaws harms *learning* from a formative check. Every empirical result in Haladyna, Gierl
  and Moore is psychometric or agreement with coders. The cue flaws (length, absolutes, AOTA, word repeats) plausibly
  bypass retrieval; that is inference.
- Whether explaining every distractor beats explaining only the key or only the chosen option. No supplied source
  tests it; the closest is cited second-hand (Butler & Roediger 2008 on feedback reducing MC misinformation).
- Feedback after correct answers: not addressed by Van der Kleij or Swart; still rests on Butler et al. 2008 (S).
- Timing within a self-paced lesson: Swart's during-vs-after contrast is between studies, confounded with school age,
  coded with kappa 0.58, and opposed by its only within-study test (n = 10 per cell). Whether Swart's control readers
  answered questions without feedback is not stated.
- Three versus four options for *learning* (all evidence is about difficulty, discrimination, reliability, effort).
- False-positive rates of the proposed warnings on this repository's lessons, and word lists for German and Arabic:
  no data; measure on `examples/` before shipping.
- Camarata et al. 2025: no student outcome data; internal count inconsistencies (49 % vs 60 %; 42 vs 45) unexplained;
  GPT-4 of 2023, so current-model rates are unknown.
