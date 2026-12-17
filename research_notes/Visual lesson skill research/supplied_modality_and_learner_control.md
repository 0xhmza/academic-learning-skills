# Supplied full texts: modality, learner control, CLT classics

Scope: full texts supplied after the report `reports/Visual lesson skill research.md` was written. Ten ids assigned:
A3_Reinwein_2012, A3_Tabbers_2004, A3_Lindow_2011, A3_Wang_2016, A9_Karich_2014, A9_Scheiter_Gerjets_2007,
C1_Kalyuga_2003, C1_Mayer_Moreno_2003, C1_Sweller_1998, B9_Future_Multimedia. Text was read from the pdftotext
extractions (`sources_text/<id>.txt`, "=== page N ===" markers); page numbers below are the journal page numbers
printed in the text where they exist, otherwise the PDF page ("p. N of PDF"). Line numbers ("report :N") refer to
the report as it stood when these notes were written.

Verdict keys: CONFIRMS, SHARPENS (corrected number or wording given), CONTRADICTS, NEW (not in the report).

---

## A3_Reinwein_2012

Reinwein, J. (2012). Does the modality effect exist? And if so, which modality effect? *Journal of Psycholinguistic
Research, 41*, 1–32. https://doi.org/10.1007/s10936-011-9180-4 (published online 12 Oct 2011).

### Identity check

Correct paper, full text (32 pages, including Table 1 of all included studies, Tables 2–4, funnel plot, references).
Table 1 (pp. 6–11) is scrambled by pdftotext; Tables 2–4 are readable enough to take numbers from (values matched
against the running text). Previously the report knew only the abstract figures (0.72 → 0.38 → 0.20).

### Key findings

- Sample: 86 between-subjects pairwise comparisons (subgroups), 50 studies, 3,222 participants; random-effects; Hedges'
  correction; only objective test measures (no subjective load ratings) (p. 13).
- Overall: d = 0.38, CI 0.27–0.50 (subgroups, mean of outcomes); 0.46 (subgroups, first outcome); 0.42 / 0.50 (study
  as unit). I² = 61–77 % (Table 2, p. 14). Trim-and-fill on the 0.38 estimate gives **d = 0.20, CI 0.07–0.32**
  (p. 23). Reinwein argues Ginns's 0.72 was inflated partly by an outcome-selection rule that preferred whichever
  measure was significant (p. 13).
- **Pace of presentation** (Table 3, p. 16; text p. 17): system-paced k = 43, **d = 0.59** (CI 0.44–0.74);
  self-paced k = 27, **d = 0.14** (CI −0.04 to 0.32, ns); Q = 14.53, p < .001. First-outcome variant: 0.70 vs 0.21
  (CI 0.00–0.41, p < .06). Ginns 2005 as quoted here: self-paced k = 7, d = −0.14 (CI −0.32 to 0.04); system-paced
  k = 31, d = 0.93 (p. 20).
- **Text length** (defined by listening time: short ≤ 10 min < long) (p. 17): short k = 43, d = 0.55 (0.39–0.70);
  long k = 42, d = 0.24 (0.08–0.39), still significant. Q = 7.78.
- **Pace × length** (Table 4, p. 21; text p. 20): self-paced short k = 5, d = 0.49 (reported CI −0.06 to 0.92 but
  p < .03, an internal inconsistency in the table); **self-paced long k = 22, d = 0.07 (−0.13 to 0.27, ns)**;
  system-paced short k = 36, d = 0.57; system-paced long k = 7, d = 0.73. The cells are badly unbalanced, and
  Reinwein says it is "not easy to say" whether pace or length is the critical variable, "it may be neither one"
  (p. 20).
- **Pace × visualisation** (Table 4): self-paced static k = 21, **d = 0.06 (ns)**; self-paced dynamic k = 5,
  **d = 0.56 (0.13–1.00, p < .01)**; system-paced static 0.39, dynamic 0.89. Overall static 0.23 vs dynamic 0.82
  (Table 3).
- **Verbal labels inside the picture** (Table 3; p. 18): modality effect smaller when the picture carries labels,
  0.26 vs 0.55; under self-pacing ns either way (0.10 with labels, 0.23 without).
- **Research group** (Table 3, p. 17; p. 19): Mayer et al. d = 0.93 (k = 15, all dynamic, mostly system-paced);
  Sweller et al. 0.60; Others 0.25 (k = 46); Tabbers et al. **−0.24** (k = 10; CI −0.48 to 0.01, p = .05). Under
  self-pacing, Tabbers et al. **d = −0.48 (k = 6, CI −0.69 to −0.26)**, i.e. a significant reverse effect, but all
  from one research group using one atypical material (a 4C/ID instructional-design course whose "pictures" are
  mostly words in boxes) (p. 22). "Others" under self-pacing: d = 0.28 (k = 18, p < .001), i.e. a small *positive*
  modality effect even when self-paced, outside the Tabbers group.
- Reinwein's own conclusion: "the impact of the moderator Pace of presentation on the modality effect rests on its
  covariance with other moderator variables, particularly Research group and Type of visualization" (p. 22). Age and
  decorative pictures were not significant moderators.
- Theoretical point (pp. 27–28): written words are also converted to phonological code in Baddeley's model, so a
  dual-channel account is doubtful; Reinwein favours a split-attention reading of the "modality" effect (reading
  forces back-and-forth eye movements between text and picture).

### Setting

Mixed. Most large effects come from short (≤ 10 min), system-paced, narrated animations (Mayer) or diagrams (Sweller).
Populations: primary, secondary, university/adult (51 of 86 comparisons university/adult; age not a significant
moderator). Mostly offline post-tests, many delayed only by minutes. Learner-paced on-screen text is the *comparison*
condition in this literature, not a treatment.

### Bearing on the report

- Report :11, "pooled modality effect falls from d = 0.72 to 0.38 to **0.20 after bias correction**" — CONFIRMS
  (previously abstract-only, now verified: p. 23). Note that 0.20 is the bias-corrected *overall* estimate, not a
  self-paced estimate; the report's sentence places it in a paragraph about self-pacing, which can be misread.
- Report :11, "a system-paced, short-text phenomenon" — SHARPENS. Under learner pacing the pooled modality effect
  is d = 0.14 (k = 27, ns); with long texts and learner pacing d = 0.07 (k = 22, ns); with static pictures and
  learner pacing d = 0.06 (k = 21, ns). But it is *not* simply short-text: long system-paced texts gave d = 0.73
  (k = 7) and self-paced *dynamic* material still gave d = 0.56 (k = 5). Reinwein explicitly warns that pace is
  confounded with research group and visualisation type. Suggested wording: "Under learner pacing the modality
  effect is near zero for static pictures (d = 0.06–0.14, ns) but persisted for animations in a few studies
  (d = 0.56, k = 5); pace is confounded with research group (Reinwein 2012)."
- Report :113 (reverse modality effect: single experiments vs a meta-analysis) — SHARPENS. A meta-analytic
  subgroup *does* show a significant reverse effect (Tabbers et al. self-paced, d = −0.48, k = 6), but from one lab
  and one atypical, word-heavy material; outside that group the self-paced effect is small and positive (0.28).
  "Vanishes on average under self-pacing" is correct for the pooled estimate; "reverses" holds only within one lab.
- Report :28 and the skill's "labels inside drawings" — NEW, supportive: a picture that carries its own verbal
  labels shrinks the advantage of narration (0.26 vs 0.55), consistent with Reinwein's split-attention reading.
  Labelled diagrams plus on-page text are the condition where narration matters least.
- Report :30 (autoplay turns the page system-paced) — NEW support, indirect: the modality penalty for written text
  appears mainly under system pacing (0.59 vs 0.14). A 4-second autoplay over on-page prose recreates exactly the
  condition where written text loses to narration. Strengthens the P1 template row (:192).
- Report :113 treatment ("Either reading supports on-page prose") — CONFIRMS.

---

## A3_Tabbers_2004

Tabbers, H. K., Martens, R. L., & van Merriënboer, J. J. G. (2004). Multimedia instructions and cognitive load
theory: Effects of modality and cueing. *British Journal of Educational Psychology, 74*, 71–81.
https://doi.org/10.1348/000709904322848824

### Identity check

Correct paper, full text (pp. 71–81, incl. Table 1 of means and SDs). Received 2001, revised 2002. Previously
known to the report only through a repository record / secondary mentions.

### Key findings

- Design: 2 (written vs spoken text) × 2 (no cue vs cue) between subjects; N = 111 second-year education students,
  University of Gent, aged 19–25, novices in the topic (p. 74). Groups: VN 30, VC 26, AN 27, AC 28.
- Material (p. 75) is strikingly close to the `visual-lesson` format: a linear website on the 4C/ID instructional
  design model; 11 diagrams in two worked examples plus a summary; **explanatory text split into fragments of one
  to four sentences shown one at a time**; forward and back arrows move to the next fragment while **the diagram
  stays the same**; in the cued versions **the diagram part the current fragment refers to turns bright red**.
  Audio fragments could be replayed. Learner-paced; up to 70 min (actual 48–58 min).
- Results (Table 1, p. 78; text p. 79):
  - Retention (0–50): written 32.8 (SD 5.2) vs spoken 29.4 (5.0), F(1,107) = 13.13, p < .01. Cohen's d ≈ 0.67 in
    favour of written text (my calculation from the reported means and SDs; the paper reports no effect size).
  - Transfer (0–40): written 21.9 (6.4) vs spoken 19.0 (5.9), F = 6.49, p < .05; d ≈ 0.47 (my calculation).
  - Cueing: retention 32.0 vs 30.3, F = 4.02, p < .05 (d ≈ 0.32, my calculation); **no effect on transfer**; no
    effect on mental effort.
  - Study time: written 47.9 min vs spoken 57.3 min (p < .001), partly from slow audio downloads.
  - Mental effort during instruction: 4.2 vs 3.8 (ns, p = .08); during the retention test written groups reported
    more effort (6.8 vs 6.1).
- Authors' explanation (p. 80): with learner pacing the reader has time to relate text to picture, and written text
  is easier to skim back and forth than speech; "visual-only instructions are the preferred format if the learner is
  in control". Alternative explanations they raise: procedural content, classroom noise, internet delays, length
  (> 1 h versus minutes in earlier studies). Pacing was **not manipulated**; the pacing explanation is a post hoc
  hypothesis.

### Setting

Learner-paced, on-screen text vs narration, university novices, non-technical procedural domain (instructional
design), classroom, about 1 h of study, immediate paper tests (retention MC, transfer design task with ICC .88
scoring).

### Bearing on the report

- Report :113 (reverse modality effect "found in individual experiments") — CONFIRMS, now from the full text, with
  sizes: written beat narrated by about d = 0.67 (retention) and 0.47 (transfer) under learner pacing. Caveat to add:
  pacing was not varied in this study, so it shows the reverse effect *under* learner pacing, not *because of* it.
- Report :11 "With no narrator, the page text is the narration" and the premise of full prose on the page —
  CONFIRMS with the closest-format evidence in this set: one-to-four-sentence fragments stepped by the learner
  beside a persistent diagram, written, did better than the same fragments narrated.
- Report :28 (cueing robust, "holds under learner pacing") — SHARPENS. In this closest-format study, highlighting
  the referenced diagram part in red (the same mechanism as the skill's active-step cue) raised retention only
  (d ≈ 0.32) and did nothing for transfer; the authors call it "a weak cueing effect". Cite as: cueing of the
  active diagram part helps recall, transfer gain not shown.
- Report :26 / :71 / :193 (one piece per press) — NEW, partial: the fragment size that worked here was one to four
  sentences per press, not one clause or one element per press. There was no condition with smaller fragments, so
  this is an existence proof that 1–4 sentences per step is workable, not an optimum.
- Report :30 (Guided default, dimming) — no bearing: there was no dimming of earlier fragments (earlier text was
  replaced, not dimmed).

---

## A3_Lindow_2011

Lindow, S., Fuchs, H. M., Fürstenberg, A., Kleber, J., Schweppe, J., & Rummer, R. (2011). On the robustness of the
modality effect: Attempting to replicate a basic finding. *Zeitschrift für Pädagogische Psychologie, 25*(4),
231–243. https://doi.org/10.1024/1010-0652/a000049

### Identity check

This is the paper the report guessed at (:222, "an unverified 2011 'double replication failure' … possibly Lindow et
al."). The attribution is now confirmed: two failed replications of Moreno & Mayer (1999), in a special issue on
the modality effect. The id says "(German)"; the article itself is **in English** (only the title translation and
the Zusammenfassung are German). Full text pp. 231–241 read; the reference list pages were not needed.

### Key findings

- Exp. 1 (pp. 234–237): N = 215 Erfurt undergraduates (analysed: 167 low-prior-knowledge, as in the original);
  2 (spoken vs written) × 2 (animation present vs absent) × 2 (single sentences vs 3–4-sentence blocks), German
  translation of the lightning lesson (16 texts, 275 words), **entirely system-paced** sequential text-then-animation
  (312 s), written text shown for the duration of its spoken version. Open-ended retention (max 19) and four transfer
  questions; inter-rater r = .96 / .80.
  - Replication cells (single sentences + animation): written ≥ spoken, retention g = 0.40 (p = .20), transfer
    g = 0.46 (p = .14), both in the *reverse* direction (pp. 236–237).
  - Across all cells a small, significant **reverse** main effect of modality: retention F(1,159) = 7.19, p = .01,
    η² = .043; transfer F = 3.96, p = .05, η² = .024. No modality × length and no modality × animation interaction
    (all F < 1). Animations helped (η² ≈ .04–.05). Text length had no effect.
- Exp. 2 (pp. 238–239): N = 50 (analysed 42), simultaneous presentation, written text appearing under the animation
  at the speech rate (system-paced). Retention g = 0.08, transfer g = 0.26, both slightly favouring written text, ns.
  Pooled replication cells of both experiments: retention g = 0.24, transfer g = 0.35 for written over spoken, ns
  (footnote 5, p. 240).
- Re-analysis of Ginns (2005) 39 between-subject effects (pp. 240–241): funnel asymmetry; trim-and-fill adds 13
  effects and lowers the estimate to **g = 0.388, 95 % CI 0.157–0.620** (−47 %). Unpublished studies g = 0.239 (CI
  −0.18 to 0.66) vs published g = 0.888. JEP-published 0.987 vs other journals 0.738 (ns). Also documents Ginns's
  significance-dependent outcome selection.
- Authors' possible boundary conditions (p. 239): translation (other failures in the special issue also used
  translated material), higher share of high-prior-knowledge students excluded (22 % vs 8 %).

### Setting

System-paced, short (≈ 2–5 min), narrated vs on-screen text, university students (German), science explanation
(lightning), immediate tests. This is the *classic* setting where the modality effect is supposed to be strongest.

### Bearing on the report

- Report :11, "The advantage of spoken over written words is a system-paced, short-text phenomenon" — SHARPENS
  (weakens the positive half). Even in the exact system-paced, short-text paradigm that produced the effect, two
  pre-registered-power replications found no advantage for narration and a small reverse effect. Better wording:
  "The advantage of spoken words is confined to short, system-paced lessons, and even there it failed two close
  replications (Lindow et al. 2011)."
- Report :113 (reverse modality effect) — SHARPENS: a reverse effect also appears under *system* pacing in this
  replication (η² ≈ .02–.04, i.e. roughly d ≈ 0.3–0.4), so reversal is not tied to learner pacing alone.
- Report :222 (A3 row: unverified attribution) — CONFIRMS the attribution; can now be cited properly.
- Report :11 bias-correction sentence — NEW corroboration: an independent trim-and-fill on Ginns's own data halves
  0.72 to 0.39, consistent with Reinwein's 0.20 on a larger set.
- Text length: Lindow's 1-sentence vs 3–4-sentence manipulation had **no** effect and no interaction. For the skill
  this means nothing in the modality literature supports a words-per-step ceiling (CONFIRMS report :13).

---

## A3_Wang_2016

Wang, F., Xie, H., & Li, H. (2016). Visual text or narration? Meta-analysis of the modality effect in multimedia
learning (in Chinese, English abstract). *Advances in Psychological Science, 24*(3), 335–350.
https://doi.org/10.3724/SP.J.1042.2016.00335

### Identity check

**Not a full text.** The supplied file (`reports/sources/A3_Wang_2016.html`, extracted to `A3_Wang_2016.txt`) is the
journal's English landing page: title, authors, affiliations, dates, English abstract, and a list of unrelated
"related articles". No methods, tables or moderator breakdowns. It is the right paper (title, volume, pages and DOI
match the report's A3 row, which gave only the URL). Note the DOI, which the report lacks:
10.3724/SP.J.1042.2016.00335.

### Key findings (abstract only)

- 91 empirical studies; retention: 94 independent effects, 8,088 participants; transfer: 83 effects, 6,664
  participants.
- Overall narration advantage: **d = 0.24 (retention), 0.25 (transfer)**.
- Significant moderators: pace, dynamism of pictures, duration of materials. Effect "occurred mainly" under
  system-paced presentation (d = 0.43 retention, 0.44 transfer), dynamic pictures (0.50, 0.59) and short materials
  (0.38, 0.33).
- "All of the results didn't reveal a reverse modality effect." The abstract gives **no estimate for the self-paced,
  static or long subgroups**, so it does not say whether those are zero, small positive or negative, nor how
  "short" was defined. Whether the authors corrected for publication bias is not stated.
- The authors read the result as support for CTML; this is their interpretation of a d ≈ 0.25 overall effect.

### Setting

Mixed (meta-analysis). Cannot be determined from the abstract.

### Bearing on the report

- Report :113 ("A 91-study meta-analysis reports no reverse effect … snippet") — CONFIRMS the wording but it remains
  abstract-only. The claim "no reverse effect" most likely means the learner-paced / long / static subgroup estimates
  were not significantly negative; it does not establish a positive effect there. Still unresolved without the
  Chinese full text.
- Report :11 — SHARPENS with a third pooled estimate: d ≈ 0.24–0.25 overall (uncorrected), system-paced ≈ 0.43–0.44.
  Three independent syntheses (Reinwein 0.38 → 0.20 corrected; Lindow's re-analysis of Ginns 0.39 corrected; Wang
  0.24–0.25) converge on a small overall narration advantage, concentrated in system-paced, dynamic, short material.
- Report :222 (A3 row) — should cite the DOI and mark this as "abstract only (full text in Chinese not obtained)".

---

## A9_Karich_2014

Karich, A. C., Burns, M. K., & Maki, K. E. (2014). Updated meta-analysis of learner control within educational
technology. *Review of Educational Research, 84*(3), 392–410. https://doi.org/10.3102/0034654314526064

### Identity check

Correct paper, full text (pp. 392–410). Tables 2 and 3 are scrambled in the text extraction; I read them from the
PDF images (pp. 402–403). Previously the report knew it only through an Education Week news item ("as reported",
report :30).

### Key findings

- Scope (pp. 396–397): published, peer-reviewed, English, group-design studies 1996–2012 that used technology for
  instruction and described which aspects were learner- vs program-controlled. 526 hits → 85 eligible → **18
  studies**, 3,618 students, 29 (text also says 34) outcomes; four Tukey outliers removed → **k = 25** effects.
  One coder, 40 % double-coded (95 % agreement on control coding).
- Statistic: **median** Hedges' g per category with 95 % CI (not a weighted random-effects mean); no heterogeneity
  statistics, no moderator tests; fail-safe N only.
- Overall (Table 2, p. 402): **median g = 0.05, 95 % CI −0.09 to 0.19**.
- By component (Table 2): studies are split by whether each component was learner- or program-controlled, so these
  are *median effects of studies in which that component was learner-controlled*, not direct tests of that component:
  - Pacing learner-controlled k = 21, g = 0.05 (−0.11 to 0.21); pacing program-controlled k = 4, g = 0.17 (−0.07 to
    0.41).
  - Sequence LC k = 15, g = 0.16 (−0.02 to 0.34); PC k = 10, g = 0.02.
  - Practice LC k = 12, g = 0.15 (−0.09 to 0.39); PC k = 13, 0.05.
  - Review LC k = 14, g = 0.17 (−0.03 to 0.37); PC k = 7, 0.00.
  - Time LC k = 4, g = −0.05 (−0.56 to 0.46).
  All CIs include zero; the authors conclude "there does not seem to be an advantage to giving the learner control
  over any particular instructional component" (pp. 403–404).
- **No "amount of guidance" category exists** in the coding (the five are pacing, time, sequence, practice items,
  review amount). The question the report attached to this source (control over pace versus amount of guidance)
  cannot be answered from it.
- Moderators (Table 3, p. 403): **College k = 14, median g = 0.07 (−0.13 to 0.27)**; K–12 k = 6, 0.13; across
  grades k = 2, 0.27. Format: tutorial k = 16, 0.00 (−0.16 to 0.16); comprehensive programs k = 6, **0.46 (0.17 to
  0.75)**. Outcome: behavioural (motivation, time on task, self-efficacy) k = 7, 0.19 (−0.12 to 0.50); academic
  achievement k = 16, **0.00 (−0.14 to 0.14)**. Social studies/history k = 2, 0.42 (only non-zero subject).
- Authors' reading (p. 406): learner control "may enhance engagement, but may not increase student skills";
  "learner control can likely be ruled out as a potential causal mechanism" for the benefits of educational
  technology (p. 405).
- Limitations acknowledged: published studies only; no data on struggling vs typical learners; session duration not
  coded (p. 405).

### Setting

Mixed: school, home and lab; mostly tutorials; 14 of 25 effects from college students; mostly immediate achievement
tests; content and modality not coded. Not about stepping through slides.

### Bearing on the report

- Report :30, "Giving learners control averages about zero benefit (g = 0.05) ([Karich et al. 2014, as
  reported])" — CONFIRMS the number, now verified from the full text (Table 2). Sharpen the wording: "median g =
  0.05 (95 % CI −0.09 to 0.19), k = 25 effects from 18 studies; for college students g = 0.07 (−0.13 to 0.27); for
  academic outcomes g = 0.00". Drop "as reported" and the news-site link.
- Report :147 (P2: starting view and depth from stated familiarity; evidence "M\* for learner control") — SHARPENS.
  Evidence label for the learner-control part becomes M (read in full), but the content supports only "adding
  control does not raise achievement", not "self-selected depth harms". It neither supports nor refutes setting the
  default from stated familiarity (prior knowledge is not a moderator here). Learner control over review amount and
  practice choice had the *highest* (still ns) medians (0.15–0.17); control over pace the lowest (0.05).
- Report :228 (A9 row, "effect of control over pace against control over amount of guidance; the university
  subgroup") — partly settled: university subgroup g = 0.07, ns; pace g = 0.05, ns. "Amount of guidance" was not
  coded and remains unresolved by this source.
- Report :30 "The Guided default is right" — consistent (NEW support, weak): since giving control does not improve
  achievement, a program-controlled default with optional controls costs nothing on average. Note behavioural
  outcomes (engagement) trend positive (0.19, ns), which is an argument for *keeping* the optional controls rather
  than removing them.
- Methodological caution (NEW): medians of a small, unweighted set with one coder; treat as weak M.

---

## A9_Scheiter_Gerjets_2007

Scheiter, K., & Gerjets, P. (2007). Learner control in hypermedia environments. *Educational Psychology Review, 19*,
285–307. https://doi.org/10.1007/s10648-007-9046-3

### Identity check

Correct paper, full text (pp. 285–307 incl. references). It is a **narrative review with no meta-analysis and no
pooled effect sizes**; the report's A9 row (:228) grouped it with Karich as if it could supply "effect of control
over pace against control over amount of guidance". It cannot supply numbers.

### Key findings

- Taxonomy (p. 287): learner control = **sequencing** (order), **selection / content control** (which content),
  **representation control** (e.g. verbal or pictorial format), plus **pacing** as "a basic level of learner control"
  that "is not limited to hypermedia" and is common in linear multimedia. The review is about the first three.
- Reviews to 2007 "have yet failed to show that learner control in hypermedia environments consistently yields these
  envisioned outcomes" (p. 289).
- Costs of control (pp. 289–292): disorientation, distraction, and cognitive overload from navigation decisions.
  Zhu (1999, as cited): **more links → worse learning; amount of information per node had no reliable effect**
  (p. 290). Niederhauser et al. (2000, as cited): heavy use of compare/contrast links inhibited learning (p. 292).
- Learner characteristics (pp. 292–296): control widens the gap between strong and weak students ("Matthew
  effect"); low-prior-knowledge learners navigate worse, process more superficially, learn less, and benefit from
  "additional support and pre-structured paths" and hierarchical overviews; high-prior-knowledge learners need no
  extra support (Chen et al. 2006, as cited, p. 293). Salmeron et al. (2005, as cited): low-prior-knowledge readers
  learned more in a high-coherence reading order, high-prior-knowledge readers in a low-coherence order (p. 294).
  Young (1996, as cited): under learner control, learners with weak self-regulation did worse; under system control,
  no difference (p. 295). Clark & Mayer's (2003) "learner-control principle" — high control only for high prior
  knowledge or strong metacognitive skills — is cited approvingly (p. 293).
- Elaboration theory (p. 298): an opening overview ("epitome") then hierarchical elaboration helps learners make
  informed selections.
- Conclusion (pp. 301–302): minimise usability problems, especially for novices; learners need high prior knowledge,
  self-regulation, motivation to benefit from control.

### Setting

Hypertext/hypermedia (non-linear navigation), mostly classroom and lab, mixed ages; outcome studies cited only
qualitatively. Not about linear, stepped, learner-paced lessons; pacing is explicitly set aside as the basic form.

### Bearing on the report

- Report :30 / :147 ("The Guided default is right"; starting view from stated familiarity) — CONFIRMS
  qualitatively and SHARPENS the reason: the documented harms of learner control come from control over
  *sequence, selection and representation*, not over pace. A linear lesson with learner pacing (the skill's model)
  sits at the low-risk end. Controls that let a novice hide content (depth drawers off, Study view, skipping) are
  "selection/representation control" and are the kind the review says novices use poorly. Suggested rewording for
  :147: "Pace is the learner's; sequence and default depth are the designer's. Offer content-reducing views
  (fewer drawers, compact view) as opt-in, and default novices to the full, pre-structured path."
- Report :228 (A9 question "how many toggles to expose") — NEW, weak (single cited study, S): more navigation
  choices worsened learning (Zhu 1999, as cited); node size did not matter. Supports exposing few controls and not
  using words-per-node limits. Evidence strength is a secondary citation in a narrative review (P/S), not M.
- Report :67 (map with pillars re-shown) — NEW, weak support: overviews and hierarchical structure help
  low-prior-knowledge learners in non-linear material (narrative review, as cited).
- Report :112 (does prior knowledge moderate design?) — consistent with the "yes" side for *control* (not for
  multimedia design principles).
- Evidence label: this source should be labelled narrative review (S/P), not M or M\*.

---

## C1_Kalyuga_2003

Kalyuga, S., Ayres, P., Chandler, P., & Sweller, J. (2003). The expertise reversal effect. *Educational
Psychologist, 38*(1), 23–31. https://doi.org/10.1207/S15326985EP3801_4

### Identity check

Correct paper, full text (pp. 23–31 incl. references). A narrative review of mostly the authors' own experiments; it
reports **no effect sizes** and no pooled estimates.

### Key findings (what the paper actually claims)

- Definition (p. 24): a design that includes guidance is better than one without it for **novice learners** but worse
  for **more experienced learners**; the effect is about **learners'** expertise interacting with instructional
  formats. Mechanism: guidance that duplicates an experienced learner's schemas is "redundant" and costs working
  memory to cross-reference, "even if a learner recognizes the instructional materials to be redundant and so
  decides to ignore that information" (p. 24).
- Evidence reviewed (pp. 24–28):
  - Split-attention → redundancy: integrated text-in-diagram helped novice electrical trainees; experienced trainees
    did better with the diagram alone and reported less effort (Kalyuga et al. 1998). Same with explanatory notes for
    readers of different language competence (Yeung et al. 1998).
  - Text coherence: added explanations helped low-knowledge readers; high-knowledge readers did best with the
    original, minimally coherent text (McNamara et al. 1996), reinterpreted as redundancy.
  - Modality → redundancy: narrated explanations of a diagram helped novices; after further training the same
    learners did better with the diagram alone (Kalyuga et al. 2000).
  - Worked examples → problem solving: examples best for novices; with experience problem solving became superior
    (Kalyuga et al. 2001); guidance fading (Renkl) recommended as the application.
  - Isolated → interacting elements (Pollock et al. 2002): presenting parts in isolation first, then the full
    interacting material, helped novices; the advantage **disappeared** (no reversal) for experienced learners. Mayer
    & Chandler (2001), as cited: letting novices click through an animation segment by segment on first viewing,
    before a continuous showing, improved transfer.
  - Imagination effect (Cooper et al. 2001): imagining procedures helped more knowledgeable students and **hurt
    novices** compared with studying worked examples (p. 28).
- Conclusion (p. 29): "instructional design should be tailored to the level of experience of intended learners."
  How expertise is assessed or by whom is not specified; in the experiments it was manipulated by training or
  measured by tests, not self-reported or self-selected.
- **Nothing in the paper concerns experts evaluating or reviewing instructional materials**, or experts' judgments of
  clarity. The SOP's use ("domain experts … sparse, jargon-heavy slides … look deceptively clear to an expert") is not
  in the source; the closest idea (experts chunk interacting elements into one schema, p. 28) is about experts *as
  learners*.

### Setting

Mostly Sweller-lab experiments: technical trade training (electrical, machinery, mechanical), spreadsheets,
databases; system-paced and paper formats; some multi-session designs that raise expertise by training.

### Bearing on the report

- Report :82 (SOP row 17: "Expertise reversal concerns learners … The reviewer bias is expert blind spot") — CONFIRMS,
  now from the full text (previously a repository record). Verdict "Adopt the practice, fix the citation" stands.
- Report :30, "Calling a manual `V` toggle 'Expertise Reversal Calibration' overstates it" — CONFIRMS. The paper's
  prescription is designer tailoring to assessed expertise; no learner-chosen toggle was tested. The report's
  alternative (set the starting view from what the student says they know) is closer to the source but still
  untested: self-report of familiarity is not how expertise was measured.
- Report :3 and :140 ("turn some provided explanation into learner activity") — SHARPENS with a boundary condition:
  activity that requires holding interacting elements in mind without a schema (imagining, unguided problem solving)
  **hurt novices** in this line of work, and examples-then-fading is the recommended order. The report's P1 planning
  change already puts the completion item *after* a worked example; keep it that way and do not make an opening
  pre-question or a faded step precede any worked example on a high-interactivity mechanism.
- Report :164 (P3 "meet the parts" slide) — CONFIRMS direction: isolated-elements-first helped novices (Pollock et
  al. 2002, as reviewed), with no harm but no benefit for experienced learners. Evidence remains S (one lab,
  system-paced). A skippable slide is consistent with the finding that the benefit vanishes with expertise.
- Report :11 / :13 (full prose on the page) — SHARPENS with a boundary: added explanatory text and coherence help
  low-knowledge readers but become redundant for knowledgeable ones (Kalyuga 1998; McNamara 1996, as reviewed). Full
  prose is right for the skill's target reader (a student who missed or did not follow the lecture); it supports
  keeping a reduced view for revision, not removing prose by default.
- Report :26 (stepping) — NEW, weak support: Mayer & Chandler (2001), as cited, found segment-by-segment learner
  clicking through an animation helped novices. Secondary citation only.

---

## C1_Mayer_Moreno_2003

Mayer, R. E., & Moreno, R. (2003). Nine ways to reduce cognitive load in multimedia learning. *Educational
Psychologist, 38*(1), 43–52. https://doi.org/10.1207/S15326985EP3801_6

### Identity check

Correct paper, full text (pp. 43–52). Table 3 (p. 46) is scrambled in extraction but the effect sizes and study
counts are also stated in the running text, which I used. A summary of the authors' own 12-year UCSB programme; all
effect sizes are **median d on problem-solving transfer** over the lab's own experiments.

### Key findings

Table 3 (p. 46) and text (pp. 45–50). All but segmenting used **narrated animations** (lightning, brakes, pumps,
lift, respiration), short, mostly system-paced, college students, immediate transfer tests.

| Method → effect | Studies | Median d (transfer) | Pacing / format as described |
|---|---|---|---|
| Off-loading → modality | 6 | 1.17 | narration vs on-screen text with animation; system-paced |
| Segmenting | **1** (Mayer & Chandler 2001, Exp. 2) | 1.36 | **learner-controlled**: 16 segments, "one or two sentences of narration and approximately 8 to 10 sec of animation", CONTINUE button; segmented group "had more study time" |
| Pretraining | 3 (Mayer, Mathias & Wetzell 2002) | 1.00 | short pretraining on **names and behaviours** of components before a narrated animation (brakes, pumps) |
| Weeding → coherence | 5 | 0.90 | removing background music or narrated video clips of irrelevant material |
| Signaling | **1** (Mautone & Mayer 2001, Exp. 3) | 0.74 | 4-min narrated animation on lift: stressed key words in speech, red/blue arrows, **an outline and headings, and a map showing which of three parts was current** |
| Aligning → spatial contiguity | **1** (Moreno & Mayer 1999, Exp. 1) | 0.48 | on-screen text integrated in the animation vs separated |
| Eliminating redundancy | 3 | 0.69 | narration vs narration + identical on-screen text, *with* animation |
| Synchronizing → temporal contiguity | 8 | 1.30 | narration with animation vs successive |
| Individualizing → spatial ability | 2 | 1.13 | interaction, high-spatial learners benefit |

Further statements that matter:
- Segmenting is confounded with time and interactivity; the authors write that "further research is needed to
  determine the separate effects of segmenting and interactivity, such as comparing … built-in or user-controlled
  breaks" (p. 47). The paper calls segmenting, signaling and aligning "a single preliminary study" each that needs
  replication (p. 51).
- Pretraining is defined as "a specific sequencing strategy in which components are presented before a causal system
  is presented" (pp. 47–48): names *and behaviours* of the parts, first.
- Redundancy has a stated boundary: "When no animation is presented, students learn better from a presentation of
  concurrent narration and on-screen text … than from a narration-only presentation" (Moreno & Mayer 2002) (p. 49).
- Temporal contiguity has a stated boundary: the effect "is eliminated when the successive presentation is broken
  down into bite-size segments that alternate between a few seconds of narration and a few seconds of corresponding
  animation" (p. 50).
- Element interactivity is not discussed in this paper (that is Sweller's construct; see C1_Sweller_1998).
- The authors list as open whether the principles apply to "online courses that require many hours of
  participation" (p. 50).

### Setting

Narrated, short, mostly system-paced animations; college students (UCSB); immediate transfer tests; own-lab
materials (Reinwein shows Mayer-lab modality studies at d = 0.93 against 0.25 for other labs). Only segmenting was
learner-paced, and that study confounds segmenting with extra time.

### Bearing on the report

- Report :9, "Mayer's own tallies (median d of 0.7 to 1.3) come mostly from short, narrated, system-paced lessons
  with immediate tests" — CONFIRMS for the 2003 tally (range 0.48–1.36; transfer only). Note three of the nine
  rest on one experiment each.
- Report :71 (SOP row 6, "The citation is to the wrong paper") — CONTRADICTS as worded. The SOP cites Mayer & Moreno
  (2003) for progressive diffing "(Segmenting and Signaling)", and the paper does treat both. What the paper does not
  support is the SOP's operationalisation: its segment was **one or two narrated sentences plus 8–10 s of animation
  per click**, not "exactly one new element per slide", and its signaling was arrows, spoken emphasis, headings and a
  section map, not greying out earlier components. The genuinely wrong citation in that SOP passage is the next
  sentence, Chandler & Sweller (1991) for element interactivity (the fact-check note's item 10). Suggested wording:
  "Stepwise build and cueing supported (M, narrated). The cited Mayer & Moreno (2003) tested one-to-two-sentence
  segments and arrows/headings, not one element per slide or greying; the element-interactivity citation (Chandler &
  Sweller 1991) is the wrong paper — use Sweller et al. (1998) or Sweller & Chandler (1994)."
- Report :68 (SOP row 3, weeding) — the SOP's citation of Mayer & Moreno (2003) for cutting extraneous material is
  **correct** (weeding/coherence, 5 studies, d = 0.90). The report's row does not say otherwise; add "citation
  correct" for completeness.
- Report :79 / :119 (pre-training = names and characteristics of parts first) — CONFIRMS from the full text: names
  and behaviours of components before the causal system; 3 experiments, median d = 1.00, narrated and system-paced.
  Mayer & Moreno do **not** test pre-training under learner pacing.
- Report :67 (map re-shown with the current pillar highlighted) — SHARPENS: the single signaling experiment used
  exactly this kind of device ("a map showing which of three parts of the lesson was being presented", plus outline
  and headings) together with arrows and vocal stress, d = 0.74 (one study, narrated). The component effects were
  not separated.
- Report :26 / :193 (segmenting; one piece per press) — SHARPENS: the only learner-paced segmenting study used
  segments of **one or two sentences** with 8–10 s of animation (16 segments for the lightning lesson), and the
  segmented group had more study time. This is an anchor for "one to two sentences or one component per step", not
  for one element or one clause per press.
- Report :80 / :86 (redundancy concerns identical spoken and written text) — CONFIRMS, with the boundary that without
  a concurrent animation, text plus narration beat narration alone (Moreno & Mayer 2002, as reported). Nothing here
  supports keeping prose off the page in a narrator-less lesson.
- Report :164 (P3 "meet the parts") — SHARPENS evidence label: pre-training effect is d = 1.00 over 3 own-lab,
  narrated, system-paced experiments; untested with learner pacing in this source.
- NEW (template, step text vs visual): temporal contiguity costs disappear when text and picture alternate in
  bite-size pieces (p. 50); the skill's caption-per-step design is in the safe zone even when text and drawing
  change on different presses.

---

## C1_Sweller_1998

Sweller, J., van Merriënboer, J. J. G., & Paas, F. G. W. C. (1998). Cognitive architecture and instructional
design. *Educational Psychology Review, 10*(3), 251–296. https://doi.org/10.1023/A:1022193728205 (DOI not printed in
the extracted text; given from the journal's standard scheme, verify before citing)

### Identity check

Correct paper, full text (pp. 251–296 incl. references). Narrative theory review; no pooled effect sizes.

### Key findings

- Element interactivity is **defined and developed here** (pp. 259–262): intrinsic load depends on how many elements
  must be processed simultaneously; low-interactivity material (vocabulary, symbols) can be learned serially;
  high-interactivity material (grammar, algebraic transformations) cannot. "Element interactivity can be determined
  only by counting the number of interacting elements with which people at a particular level of expertise are likely
  to deal" (p. 261); target-group analysis is "essential" (p. 262). Working memory holds about seven elements, but
  "probably only … two or three" when they must be processed rather than held (p. 252).
- Intrinsic, extraneous and germane load; extraneous load matters mainly when intrinsic load is high (p. 263–264).
- Effects reviewed with experiments (pp. 270–289): goal-free; **worked example** (annotate examples "with what they are
  supposed to illustrate", p. 274); **completion problems** ("a bridge between worked examples and conventional
  problems"; no difference from worked examples in a short study, better in a ten-lesson course, pp. 275–277);
  split-attention; modality; redundancy; variability.
- Boundary conditions stated by the authors:
  - Split-attention, redundancy and modality effects appear **only with high element interactivity**; "split-attention,
    redundancy, and the use of single- rather than dual-modality materials do not have appreciable negative
    consequences under conditions of low element interactivity" (p. 291; Tindall-Ford et al. 1997, Sweller & Chandler
    1994, as reviewed on pp. 280–283).
  - Modality: "there is no empirical evidence nor theoretical reasons for supposing that dual mode presentation is
    effective except under split-attention conditions" (p. 291).
  - Redundancy depends on expertise: text essential for novices (integrate it), redundant for experienced learners
    (remove it); "ideal instructional designs may be heavily dependent on instructors accurately assessing their
    students' levels of expertise" (p. 285).
  - Variability helps transfer only when extraneous load is low (worked examples, not conventional problems; Paas &
    van Merriënboer 1994a) (p. 288). A plain simple-to-complex ordering "neither decreases extraneous cognitive load
    nor increases germane cognitive load" except under very high intrinsic load (p. 289).
- **Not in the paper:** segmenting, pre-training and signaling are not discussed at all (searched; the only "signal" is
  heart-rate spectral analysis). Pacing (learner vs system) is not discussed. Isolated-elements comes later (Pollock et
  al. 2002, covered in Kalyuga et al. 2003).

### Setting

Review of mostly Sweller- and van Merriënboer-lab experiments, many paper-based (geometry, kinematics, electrical
engineering, programming), secondary and tertiary students and apprentices. Pacing is rarely reported.

### Bearing on the report

- Report :9, "design and validation effort belongs on high-interactivity slides … not uniformly on every slide" —
  CONFIRMS and strengthens: the primary CLT source states that split-attention, redundancy and modality costs vanish
  with low element interactivity. The report bases this on Noetel et al.'s complexity moderator (0.70 vs 0.20); add
  Sweller et al. (1998, p. 291) as the theoretical source.
- Report :71 (SOP row 6, "never a full architecture … high element interactivity overwhelms novice working memory",
  cited to Chandler & Sweller 1991) — CONFIRMS that the right citation for element interactivity is this paper (or
  Sweller & Chandler 1994). The SOP's own line 12 citation of Sweller et al. (1998) for "cognitive overload" is
  appropriate.
- Report :69 / :140 (second, surface-different case compared with the first) — SHARPENS: variability of examples aids
  transfer when the examples themselves are worked (low extraneous load) and hurts nothing then; with conventional
  problem solving it gave no benefit (Paas & van Merriënboer 1994a, as reviewed). Supports the report's order: worked
  running example first, varied case later.
- Report :140 / :160 (faded last steps, sub-goal labels) — CONFIRMS direction: completion problems reduce extraneous
  load and work as a bridge (several studies, programming and statistics, as reviewed); annotating worked examples
  with what they illustrate is recommended. Not tested with self-paced HTML.
- Report :20 (`why` on every maths row; provided explanations) — NEW boundary: the review warns that redundant
  re-description (text that merely restates a self-explanatory diagram) harms learning (Chandler & Sweller 1991, as
  reviewed), and that whether text is redundant depends on the learner's expertise. This supports the report's
  function test "`why` is not a near-copy of `text`/`math`" and the caption rule "add the reason, do not restate the
  drawing" (:28, :160).
- Report :23 ("about four items per level is a face-validity rule") — NEW, weak anchor: "two or three" elements can be
  *processed* at once (p. 252, citing Miller and general working-memory work). Still not a design rule for list length.
- Report :113 / :11 — NEW: CLT's own position limits the modality effect to split-attention conditions; with labels
  integrated in the drawing (the skill's design), the theoretical case for narration is weakest.
- Question in the brief, "what Sweller et al. 1998 say about segmenting, pre-training, signaling": nothing; the report
  should not cite this paper for any of the three.

---

## B9_Future_Multimedia

Mayer, R. E. (n.d., most likely 2022). The future of multimedia learning. Online at
edtechbooks.org/jaid_11_4/the_future_of_multim (the path suggests *Journal of Applied Instructional Design* 11(4);
year and issue are not printed in the supplied file — verify).

### Identity check

The supplied `B9_Future_Multimedia.docx` is the full essay (title, author, five "criticism/response" sections, a
future-directions section, references). It is a short **rebuttal essay** to Hinderliter (2021), not a review with new
analyses. It is what the report's B9 row (:247) names as "'The Future of Multimedia Learning' (HTTP 403)"; it is
**not** any of the other B9 items (Mayer 2021 book, Cambridge Handbook, Fiorella & Mayer 2015/2016). The extracted
text has heavy blank-line padding from the HTML/DOCX conversion; no content is missing.

### Key findings

- Table 1, "Multimedia Learning Principles Adapted from Mayer (2021)": **median d** and positive tests / all tests
  (own lab, mostly). Selected rows:

| Principle (Mayer's wording) | Median d | Tests positive |
|---|---|---|
| Coherence | 0.86 | 18 of 19 |
| Signaling ("cues … that highlight the organization of the essential material") | 0.69 | 15 of 16 |
| Redundancy ("do not learn better when printed text is added to graphics and narration") | 0.10 | 8 of 12 |
| Spatial contiguity | 0.82 | 9 of 9 |
| Temporal contiguity | 1.31 | 8 of 8 |
| Segmenting ("user-paced segments rather than … a continuous unit") | 0.67 | 7 of 7 |
| Pretraining ("names and characteristics of the main concepts") | 0.78 | 10 of 10 |
| Modality | 1.00 | 18 of 19 |
| Multimedia | 1.35 | 13 of 13 |
| Personalization | 1.00 | 13 of 15 |
| Generative activity ("guided in carrying out generative learning activities") | 0.71 | 37 of 44 |
| Image | 0.20 | 4 of 7 |
| Immersion | −0.10 | 6 of 9 |

- **Stated boundary conditions, all for modality only**: "the modality principle does not apply when there are words
  but no graphics … or when the lesson is self-paced, consistent with Tabbers et al. (2004)"; it "is predicted to be
  diminished or eliminated when the demands on working memory are low—such as when the lesson is slow-paced or
  self-paced, the material is simple, or the learners have sufficient prior knowledge." Across 76 studies by many labs
  (Fiorella & Mayer 2022, as cited) the median modality effect was **d = 0.65**.
- "The principles listed in Table 1 should not be considered as rigid rules to be applied in all situations."
- Mayer concedes most research has not targeted learners with impairments, low language proficiency or
  non-neurotypical learners, and calls for authentic classroom/online venues, embedded tests, and process measures.
- **No boundary condition is stated in this essay for coherence, redundancy, temporal contiguity, segmenting or
  pre-training under learner pacing.** No pacing breakdowns are given for any principle except modality.

### Setting

Summary of Mayer-lab experiments (mostly short, narrated, college students, immediate tests), plus one cross-lab
modality tally (76 studies). Not a source on learner-paced on-screen text beyond the modality remark.

### Bearing on the report

- Report :9, "Mayer's own tallies (median d of 0.7 to 1.3)" — CONFIRMS and SHARPENS: the current tally ranges 0.67
  (segmenting) to 1.35 (multimedia) for the positive principles, with redundancy 0.10 and image 0.20. The report's
  attribution of the learner-pacing boundary for "coherence, redundancy, temporal contiguity and pre-training" (:9,
  citing a 2023 UNH handout) is **not** supported by this essay, which states a pacing boundary for modality only.
  The multimedia note (`multimedia_learning_evidence.md:24`) quotes those boundaries from the full text of the 2023
  handout, so the report's sentence stands on that source; just do not cite this essay for it.
- Report :11 / :113 (modality is a system-paced phenomenon) — CONFIRMS from Mayer himself: modality "does not apply
  … when the lesson is self-paced" and is diminished with simple material or prior knowledge. This is the strongest
  single statement supporting the skill's premise of full prose on the page, from the principle's originator.
  Note the tension with the cross-lab median d = 0.65 he quotes (versus 0.20–0.39 after bias correction in Reinwein
  and Lindow); the 0.65 is an uncorrected median.
- Report :26 (segmenting d = 0.32/0.36 from Rey et al. 2019) — SHARPENS: Mayer's own tally is d = 0.67 (7 of 7),
  defined as **user-paced segments vs continuous**; the meta-analytic estimate is about half. Use Rey for planning.
- Report :28 (signaling d = 0.38 to g = 0.53) — Mayer's own median d = 0.69 (15 of 16), defined as cues to the
  *organisation* of essential material. Add as the upper, own-lab bound; not a pacing-specific estimate.
- Report :119 / :164 (pre-training "median d = 0.78 (own-lab tally, narrated)") — CONFIRMS the number (0.78, 10 of
  10). The "may not apply under learner control by Mayer's own statement" (:164) is **not** in this essay; it comes
  from the 2023 handout (quoted in `multimedia_learning_evidence.md:24`).
- Report :34ff. (generative activity) — NEW support: guided generative activities, median d = 0.71 over 44 tests, 37
  positive (own-lab tally). Consistent with the report's second main change.
- Report :247 (B9) — this item is now read; it settles the modality boundary but none of the per-principle chapter
  boundaries (transient information, signaling, split-attention) the B9 row asked for.

---

## Notes on the source files

- No supplied file contained text addressed to an AI or instructions to a reader. Publisher download stamps (Wiley,
  Hogrefe, with institution and date) appear in the Tabbers and Lindow PDFs; they are not content.
- Files that are not what the id suggests: **A3_Wang_2016** is the journal's English abstract page only, not the
  article. **A3_Lindow_2011** is marked "(German)" in the brief but the article is in English with a German abstract.
  **A9_Scheiter_Gerjets_2007** is a narrative review without effect sizes. **B9_Future_Multimedia** is Mayer's short
  rebuttal to Hinderliter (2021), not a handbook chapter.
- Effect sizes for Tabbers et al. (2004) are my own calculations from their Table 1 means and SDs (pooled SD, no
  small-sample correction); the paper reports only F tests.

---

## Changes to the plan

1. **Template, P1 "Take autoplay out of `learn` and `revise`" (:192) — keep P1, strengthen the evidence cell.** Add:
   "On-screen text loses to narration mainly when the system sets the pace (modality d = 0.59 system-paced vs 0.14
   learner-paced, Reinwein 2012, M); a timed advance over on-page prose recreates that condition, with no narration to
   compensate." Confidence: moderate (the pace moderator is confounded with research group, but the direction is
   consistent across Ginns, Reinwein, Wang and Mayer's own boundary statement).
2. **`SKILL.md`/`lesson-design.md` stepping rule (:19 table row; template P2 at :193) — reword the default grain.**
   Replace "one logical component per step" alone with "one logical component, or one to two sentences, per press".
   Evidence: the only learner-paced segmenting experiment in Mayer & Moreno (2003) used 16 segments of "one or two
   sentences" plus 8–10 s of animation (d = 1.36, one study, extra study time confounded); Tabbers et al. (2004) used
   one-to-four-sentence learner-stepped fragments beside a fixed diagram and written text worked well. Keep P2.
   Confidence: moderate for "no finer than this is needed"; nothing shows finer steps hurt.
3. **`SKILL.md` P2 "Set the starting view and depth from the student's stated familiarity" (:147) — keep P2, reword
   and relabel.** New wording: "Pace belongs to the learner; order and default depth belong to the lesson. Default
   novices to the full Guided path; offer content-reducing views (Study, closed drawers) as opt-in for revision or for
   students who say they know the topic." Evidence: learner control adds nothing to achievement (Karich 2014, median
   g = 0.05, college 0.07, academic outcomes 0.00; now M, read in full); the documented harms of control concern
   sequence, selection and representation, and fall on low-prior-knowledge learners (Scheiter & Gerjets 2007,
   narrative review, S/P); added text is essential for novices and redundant for experts (Kalyuga et al. 2003,
   Sweller et al. 1998, S). Confidence: moderate.
4. **Do not add controls; consider exposing fewer.** NEW P3 line under the template: count the single-key commands
   and toggles shown in Guided; hide those that reduce or reorder content behind a menu. Evidence: weak (more links →
   worse learning, Zhu 1999 as cited by Scheiter & Gerjets; learner control g ≈ 0). Confidence: low; do only with the
   transcript/usability check in the evals.
5. **`SKILL.md` P1 planning change (:140) — add one ordering constraint.** "On a high-interactivity mechanism, the
   faded step, completion item or 'imagine/predict the next state' prompt comes after a worked example of the same
   kind, not before it; an opening pre-question asks for a committed guess and is answered later." Evidence: imagining
   procedures and unguided problem solving helped experienced learners and hurt novices (Kalyuga et al. 2003);
   completion problems work as a bridge from worked examples (Sweller et al. 1998); guided generative activity median
   d = 0.71 in Mayer's tally (37 of 44 tests). Keep P1. Confidence: moderate (lab evidence, novices, mostly technical
   domains).
6. **References P1 "Reframe Seven Research-Backed Principles" (:157) — add the element-interactivity boundary.**
   One sentence in `lesson-design.md`: "Layout principles (contiguity, redundancy, cueing) matter on slides where
   several new elements must be understood together; on definitions, short lists and objectives they make little
   difference." Evidence: Sweller et al. (1998, p. 291) and Noetel's complexity moderator (already cited). Keep P1.
   Confidence: high for the direction.
7. **Template P3 colour-linking (:197) — keep P3, add evidence.** Tabbers et al. (2004), the experiment closest to
   this lesson format, found highlighting the referenced diagram part in red raised retention (d ≈ 0.32) but not
   transfer. This argues against promoting colour-linking above P3. Confidence: moderate.
8. **References P3 "meet the parts" (:164) — keep P3 and skippable; relabel evidence.** Pre-training: d = 1.00 over 3
   own-lab narrated experiments (Mayer & Moreno 2003); 0.78, 10 of 10 tests (Mayer 2021 tally); isolated-elements
   benefit disappears for experienced learners (Pollock et al. 2002, via Kalyuga 2003). Still untested with learner
   pacing and on-screen text. Confidence: unchanged.
9. **Sources table: move A9 out of Tier A, and shrink A3 (:222, :228).** Karich, Reinwein, Tabbers and Lindow are
   now read in full; Scheiter & Gerjets cannot give effect sizes. Remaining in A3: Wang et al. 2016 full text (Chinese),
   Ginns 2005, Schüler et al. 2013. The "control over amount of guidance" question in A9 is not answered by either A9
   source; reassign it to the expertise-reversal evidence already read (Tetzlaff et al. 2025). Move C1 items Kalyuga
   2003, Mayer & Moreno 2003 and Sweller et al. 1998 to "verified". Confidence: high.
10. **No change** to the central premise (prose on the page) or to the word-ceiling rejection: all four modality
    sources and Mayer's own essay point the same way, and Lindow found no text-length effect. Confidence: high.

## Corrections to the report text

- **:30** "Giving learners control averages about zero benefit (g = 0.05) ([Karich et al. 2014, as reported](edweek
  link))" → "median g = 0.05 (95 % CI −0.09 to 0.19; 25 effects, 18 studies; college students 0.07, academic outcomes
  0.00) ([Karich et al. 2014](https://doi.org/10.3102/0034654314526064))". Drop "as reported" and the news link.
- **:11** "the pooled modality effect falls from d = 0.72 to 0.38 to 0.20 after bias correction" is correct but is the
  overall estimate. Add the pacing numbers it implies: "learner-paced d = 0.14 (ns, k = 27) against system-paced 0.59
  (k = 43); learner-paced long texts 0.07; but learner-paced animations still 0.56 (k = 5), and pace is confounded with
  research group (Reinwein 2012)."
- **:11** "studies that fail to find it differ mainly in giving learners control (de Jong 2010)" → add "although two
  exact replications of a system-paced Mayer lesson also failed, with a small advantage for written text (Lindow et
  al. 2011)."
- **:71** (SOP row 6) "The citation is to the wrong paper" → "Mayer & Moreno (2003) does cover segmenting and
  signaling, but its segments were one or two narrated sentences per click and its cues were arrows, headings and a
  section map, not one element per slide or greying out. The element-interactivity citation that follows (Chandler &
  Sweller 1991) is the wrong paper; use Sweller et al. (1998) or Sweller & Chandler (1994)."
- **:68** (SOP row 3) can add "SOP citation (Mayer & Moreno 2003, weeding) is correct: 5 studies, median d = 0.90".
- **:113** Reverse-modality row: replace "(Wang et al. 2016, snippet)" with "(Wang et al. 2016, abstract only;
  https://doi.org/10.3724/SP.J.1042.2016.00335; overall d = 0.24 retention, 0.25 transfer)" and add the meta-analytic
  subgroup: "Reinwein (2012) finds a significant reverse effect only in one lab's learner-paced studies (Tabbers et
  al., d = −0.48, k = 6); Tabbers et al. (2004): written beat spoken by about d = 0.67 retention, 0.47 transfer
  (computed from their means)."
- **:222** "an unverified 2011 'double replication failure' … possibly Lindow et al. … attribution from memory" →
  confirmed: Lindow, Fuchs, Fürstenberg, Kleber, Schweppe & Rummer (2011), *Zeitschrift für Pädagogische Psychologie,
  25*(4), 231–243, https://doi.org/10.1024/1010-0652/a000049 (English-language article).
- **:228** A9: Scheiter & Gerjets (2007) is a narrative review; it cannot supply "effect of control over pace against
  control over amount of guidance". Karich codes pacing, time, sequence, practice and review, not guidance.
- **:147** evidence label "M\* for learner control" → "M (Karich, read in full) for 'no benefit'; S/P for harm to
  novices from content control".
- **:28** If Mayer's tally is cited for signaling, note that the 0.69 (15 of 16) in his 2022 essay is the verbal-cue
  row; the 2023 handout gives 0.70 (26 of 28) overall. Neither is a learner-paced estimate.
- **:9** No error, but do not cite "The Future of Multimedia Learning" for the coherence/redundancy/temporal
  contiguity/pre-training pacing boundaries; that essay states a pacing boundary for modality only.

## Still unresolved

- Wang et al. (2016): self-paced, static and long-material subgroup estimates and whether any bias correction was
  done. Only the Chinese full text can settle whether "no reverse effect" means zero or a small positive effect.
- Whether pace itself, or research group and material, drives the modality moderator (Reinwein's own caution). No
  supplied study manipulated pace and modality together.
- Control over **amount of guidance** (depth drawers, Study vs Guided) versus control over pace: no supplied source
  measures it. Karich did not code it; Scheiter & Gerjets only review hypermedia navigation qualitatively.
- No supplied source tests a learner-triggered cumulative build against the full figure shown at once, or dimming of
  earlier steps. Tabbers et al. (2004) is the nearest format (fixed diagram, moving highlight, stepped text) and
  compared only modality and cue presence.
- Segmenting, pre-training and signaling with learner-paced **on-screen text** (no narration): none of the supplied
  sources tests them; Mayer & Moreno's evidence is narrated and mostly system-paced, Sweller et al. (1998) does not
  discuss them.
- Bibliographic details to verify before formal citation: DOI of Sweller et al. (1998) (not printed in the supplied
  text); year and issue of Mayer's "The Future of Multimedia Learning" (URL suggests JAID 11(4), likely 2022).
- Ginns (2005) and Schüler, Scheiter & Gerjets (2013) remain unread (not in this assignment).
