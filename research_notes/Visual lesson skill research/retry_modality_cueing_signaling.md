# Retry: modality, cueing and signaling sources (seven papers)

Purpose: second attempt to find lawful open copies of seven papers that earlier attempts could not open, and
extract findings relevant to self-paced, step-by-step on-screen lessons (no narrator; learner presses a key
to reveal each step; past steps dimmed; full prose on the page).

Date of retrieval: 2026-12-16. Rules followed: only publisher OA, author/repository manuscripts, theses,
preprints, PMC; no shadow libraries; no bot-check or paywall circumvention.

General access notes:

- OpenAlex (api.openalex.org, queried by DOI) lists all seven as `oa_status: closed`, with no repository
  full text. Only Jamet et al. (2008) has extra locations: a HAL record (hal-04596474, which the HAL API
  shows is a metadata-only "notice" with no file) and two CiteSeerX entries (CiteSeerX returned HTTP 429
  and redirected to the Wayback Machine).
- core.ac.uk download URLs return a Cloudflare "Just a moment..." challenge (HTTP 403); not bypassed.
- hal.science record pages return an Anubis bot-check page; not bypassed. The HAL search API works.
- publikationen.uni-tuebingen.de timed out (connect ETIMEDOUT) on first attempts.

---

## 1. Ginns (2005), meta-analysis of the modality effect

**Citation.** Ginns, P. (2005). Meta-analysis of the modality effect. *Learning and Instruction, 15*(4),
313–331. doi:10.1016/j.learninstruc.2005.07.001

**Status: PARTIAL.** I did not get the full text. I read the abstract (ERIC record EJ723937 via the ERIC API)
and secondary sources that report the paper's numbers:

- Wang, F., Xie, H., & Li, W. (2016). [Visual single channel or audiovisual dual channel? A meta-analysis of
  the modality effect]. *Advances in Psychological Science, 24*(3), 335–350 (in Chinese with an English
  abstract). This is an open-access PDF from the journal, which I read in full:
  https://journal.psych.ac.cn/xlkxjz/EN/article/downloadArticleFile.do?attachType=PDF&id=3446
  (landing page https://journal.psych.ac.cn/xlkxjz/EN/Y2016/V24/I3/335).
- Mayer, R. E. (2014). Research-based principles for designing multimedia instruction, in *Handbook of
  Research on Educational Communications and Technology*. I read the PDF posted on a university course
  site: https://eddl.tru.ca/wp-content/uploads/2020/01/mayer-multimedia-instruction.pdf (p. 392).
- Reinwein (2012), the PubMed abstract (PMID 21989625, via NCBI E-utilities).

Routes that failed:

- ScienceDirect: 403 for automated fetches.
- OpenAlex and Semantic Scholar: listed as closed, with no repository copy.
- Crossref: no abstract; the only link is the Elsevier text-mining API, which needs a key.
- academia.edu (author upload 1400894): 403.
- ResearchGate: 403.
- Search of Sydney eScholarship: no hit.
- inspire.acu.edu.au summary page: read, but it is only a summary.
- Canterbury thesis that cites the paper: 403.

**Findings** (the source of each number is in brackets):

- **Scope** [abstract, ERIC]: 43 independent effects, 39 between-subjects and 4 within-subjects designs. The
  hypothesised moderators were supported: level of element interactivity, pacing of presentation, and some
  fields of study. The abstract stresses "the strong observed modality effect under system-paced
  conditions".
- **Overall effect** d = 0.72 [Wang et al. 2016, p. 336; Reinwein 2012 abstract; Mayer 2014, p. 392]. Mayer
  describes it as based on 39 between-subjects comparisons favouring spoken over printed words.
- **By pacing:** system-paced d = 0.93, learner-paced d = −0.14 [Wang et al. 2016, p. 337, citing Ginns].
  This is a reversal, though small, under learner pacing.
- **By outcome:** transfer d = 0.76 (n = 25 effects); retention d = 0.01, not significant (n = 6 effects)
  [Wang et al. 2016, pp. 336 and 344, citing Ginns]. Wang et al. argue that Ginns's rule of choosing one
  outcome per study (preferring transfer) inflated the transfer effect.
- **By element interactivity:** I did not verify any numbers. The abstract says the moderator was
  supported, and Mayer (2014, p. 392) states that the effect "may be stronger when the material is complex
  (Ginns, 2005)". A search snippet attributed "high d = 0.72 vs low d = 0.10" to an academia.edu page that
  looked machine-generated. **Unverified; do not cite.**
- **Updated estimates from later meta-analyses** (useful context):
  - Wang et al. (2016), 91 studies, random effects (Table 2): retention d = 0.24 (k = 94, N = 8,088),
    transfer d = 0.25 (k = 83, N = 6,664).
  - By pacing (Table 4):
    - Retention: learner-paced d = −0.07 [−0.17, 0.03], k = 37; system-paced d = 0.43 [0.26, 0.60],
      k = 57; QB(1) = 25.56.
    - Transfer: learner-paced d = 0.01 [−0.13, 0.14], k = 38; system-paced d = 0.44, k = 45;
      QB(1) = 12.20.
  - By picture type (Table 4): static pictures, retention d = 0.12, transfer d = 0.08; dynamic pictures,
    retention d = 0.50, transfer d = 0.59.
  - By material length (Table 4):
    - Retention: long materials d = −0.01, short d = 0.38.
    - Transfer: long d = 0.09, short d = 0.33.
  - Reinwein (2012), 86 effects: d = 0.38, falling to d = 0.20 after trim-and-fill correction for
    publication bias.
  - Mayer (2014, p. 392): median d = 0.88 across 35 experiments from his lab and others, but no effect when
    "the pace of the lesson was slow and under learner control (Tabbers, Martens, & van Merriënboer, 2004)".

**Setting.** The studies mostly compare narration plus a picture with on-screen text plus a picture. The
modality advantage depends on system pacing, where the learner cannot re-read and on-screen text competes
with the picture for the eyes.

**What it implies:**

- **On-page prose instead of narration:** supported for a self-paced design. Under learner pacing the
  modality advantage is about zero: Ginns d = −0.14 as reported by Wang; Wang's own estimates are retention
  d = −0.07 and transfer d = 0.01. The narration advantage also fades with long materials. A self-paced,
  key-press lesson with written prose gives up little or nothing.
- **One diagram piece per key press:** indirect support. Pacing is the learner's, which is exactly the
  condition under which written text is not penalised. Keep each step's prose short and next to its piece
  of the diagram, so that seeing and reading do not compete (a split-attention concern, not a modality one).
- **Dimming or colour-cueing the active step:** Mayer (2014, p. 392) lists "the relevant portion of the
  graphic is highlighted (Jeung et al., 1997)" as a condition that strengthens the benefit of words with
  graphics. Highlighting the active step helps the learner find the matching part of the picture.
- **Removing elements from a figure:** this paper offers no direct evidence.

---

## 2. Schüler, Scheiter & Gerjets (2013): Is spoken text always better?

**Citation.** Schüler, A., Scheiter, K., & Gerjets, P. (2013). Is spoken text always better? Investigating the
modality and redundancy effect with longer text presentation. *Computers in Human Behavior, 29*(4),
1590–1601. doi:10.1016/j.chb.2013.01.047

**Status: PARTIAL.** I did not get the full text. What I did read:

- **Abstract content:** search-engine renderings of the ScienceDirect abstract, plus the Semantic Scholar
  TLDR. I could not open ScienceDirect itself (403).
- **Tübingen University Bibliography record** 10900/39328, read through the Wayback Machine because the
  live server timed out:
  http://web.archive.org/web/20251209205936/https://publikationen.uni-tuebingen.de/xmlui/handle/10900/39328?show=full
  It is metadata only, with `dc.rights = closedAccess` and no file.
- **The same group's precursor conference paper, read in full** (open, ISLS repository): Schüler, Scheiter,
  Gerjets & Rummer (2008), "The Modality Effect in Multimedia Learning: Theoretical and Empirical
  Limitations", ICLS 2008, https://repository.isls.org/bitstream/1/3169/1/311-318.pdf. Its Experiment 2
  tests the same question (longer text × pacing) with a smaller sample.
- **Effect sizes for the 2013 paper as coded in Wang et al. (2016)**, Table 1 (open PDF; see paper 1).

Routes that failed:

- ScienceDirect: 403.
- OpenAlex and Semantic Scholar: closed, no abstract.
- Tübingen repository: no file, closed access.
- IWM person page (iwm-tuebingen.de/en/iwm/persons/aschueler): lists only the DOI, no PDF.
- datalearner page: 404.
- Turku thesis that cites the paper: 403.

**Findings:**

- **Design** [abstract via search snippets; not read on the publisher page]:
  - Experiment 1: 2 × 2 between subjects, animation (yes/no) × text modality (written/spoken), N = 81.
  - Experiment 2: 2 × 3, pacing (system/learner) × text modality (written, spoken, or both, i.e. the
    redundancy condition), N = 122.
  - Texts were longer than in typical modality studies.
- **Results** [abstract via snippets]:
  - Experiment 1: text modality did not influence learning outcomes. Animations helped transfer.
  - Experiment 2: modality again had no influence, under both learner and system pacing. Spoken text lost
    its advantage, but the effect did not reverse. The authors read this as support for the
    auditory-recency explanation.
  - Log files: learners with written text under learner pacing replayed text segments more often, and
    replaying correlated positively with learning outcomes. The authors read this as partial support for the
    text-processing explanation (written text allows strategic re-reading).
  - Redundancy (written plus spoken): the snippets say nothing about it beyond "no modality influence", so
    the redundancy result is unverified.
- **Effect sizes** [Wang et al. 2016, Table 1, pp. 341–342; positive d favours spoken text]:
  - "Schüler, Scheiter, & Gerjets, 2013", system-paced, N = 82: retention d = 0.06 [−0.37, 0.49], transfer
    d = 0.24 [−0.20, 0.67].
  - "Schüler et al., 2013", learner-paced, N = 40: retention d = 0.31 [−0.31, 0.93], transfer d = 0.20
    [−0.43, 0.82].
  - All confidence intervals include zero. The two Ns add up to 122, which matches Experiment 2.
- **Precursor ICLS 2008, Experiment 2** [full text read, p. 2-316/2-317, Table 2]:
  - Design: N = 74 students, 2 × 2 (auditory/visual text × system/learner pacing). Six animations on
    mitosis, about six sentences of text per picture. Written text was placed below the animation.
  - Learner pacing used back and forward buttons. System pacing advanced automatically.
  - No significant main effect of modality on multiple-choice recall (F < 1), open recall (F(1,70) = 2.47,
    p = .12) or transfer (F(1,70) = 1.27, p = .26). No effect of pacing and no interaction.
  - Percent scores, system-paced auditory vs visual: transfer 41.88 vs 34.72. Learner-paced auditory vs
    visual: transfer 38.83 vs 36.69.
  - The authors' reading: with longer, complex texts the modality principle does not hold even with system
    pacing, because spoken text is transient. Also, being able to re-read does not mean learners actually
    do.

**Setting.** University students in Tübingen, animations with multi-sentence texts. Both system-paced and
learner-paced versions; in the learner-paced version the learner moved between segments with buttons.

**What it implies:**

- **On-page prose instead of narration:** supported. With multi-sentence explanations per step, spoken text
  had no advantage, under either pacing. Written text can be re-read, and re-reading went with better
  learning when learners controlled the pace. This fits a lesson that shows full prose and lets the learner
  move back and forth.
- **One diagram piece per key press:** consistent with this paper. The learner-paced versions were
  segment-by-segment with forward and back controls. The lesson should keep a working "back" key and make
  re-reading earlier steps easy, since replay frequency predicted learning.
- **Dimming or colour-cueing the active step:** this paper offers no direct evidence. If dimming is used,
  past steps should stay legible enough to re-read, because re-reading helped.
- **Removing elements from a figure:** this paper offers no direct evidence.

---

## 4. Imhof, Scheiter, Edelmann & Gerjets (2012), temporal and spatial aspects of presenting visualizations

(Paper 3, Jamet et al., is written up below; it took longer.)

**Citation.** Imhof, B., Scheiter, K., Edelmann, J., & Gerjets, P. (2012). How temporal and spatial aspects of
presenting visualizations affect learning about locomotion patterns. *Learning and Instruction, 22*(3),
193–205. doi:10.1016/j.learninstruc.2011.10.006

**Status: PARTIAL, but the core data were read in full.**

- **Journal abstract:** read through the ERIC API (EJ955370).
- **Same two studies, read in full:** an open conference version on eScholarship (University of California).
  Imhof, B., Scheiter, K., Gerjets, P., & Edelmann, J. (2010). The role of dynamic visualizations and
  spatial layout of static visualizations for learning how to classify locomotion patterns. *Proceedings
  of the Annual Meeting of the Cognitive Science Society, 32*, pp. 2039–2044.
  https://escholarship.org/uc/item/5jk3c9np (PDF: https://escholarship.org/content/qt5jk3c9np/qt5jk3c9np.pdf,
  fetched with WebFetch).
  - It reports Study 1a and Study 1b, each N = 75. These match the journal's Study 1 and Study 2: same
    Ns, conditions and conclusions as the journal abstract. The journal version may contain extra analyses
    I have not seen.
- **Routes that failed for the journal article:**
  - ScienceDirect: 403.
  - OpenAlex and Semantic Scholar: closed.
  - Tübingen bibliography record 10900/51664: metadata only.
  - Imhof's Tübingen dissertation (handle 10900/37111): "closed access, no files" according to a search
    snippet.
  - The related CogSci 2009 paper (qt6cx287p0): eScholarship's CloudFront refused the plain download.
  - An attempt to fetch that 2009 PDF through the Wayback Machine was stopped by this session's
    permission system, and I did not pursue it.

**Findings** (all from the CogSci 2010 full text unless marked):

- **Task:** learn to classify four fish locomotion patterns, a highly perceptual task, then recognise them
  in real underwater videos. 28 items, split by expert ratings into low (8), intermediate (11) and high (9)
  difficulty.
- **Study 1a conditions** (N = 75, n = 25 per group):
  - Dynamic: a looping animation, 72 s per pattern.
  - Static-sequential: nine key-frame pictures shown one after another at the same position, each for 4 s,
    twice through. **Later pictures replaced earlier ones; the sequence was not cumulative.**
  - Static-simultaneous-rows: the same nine pictures all visible for 72 s, in two rows that match the
    swimming direction, at half size.
  - All conditions were **system-paced and narrated**, with identical narration.
- **Study 1a results** (Table 1, adjusted % correct, SE in brackets):

  | Difficulty | Dynamic | Static-sequential | Static-simultaneous (rows) |
  |---|---|---|---|
  | Low | 92.65 (3.90) | 84.58 (3.88) | 86.43 (3.93) |
  | Intermediate | 87.83 (4.33) | 71.85 (4.30) | 74.30 (4.36) |
  | High | 71.80 (4.57) | 72.67 (4.55) | 74.36 (4.61) |

  - Overall effect of format F = 2.28, p = .04. The format effect appeared only for intermediate items
    (F = 4.00, p = .02).
  - The authors report that dynamic beat static-sequential but not static-simultaneous-rows. Descriptively,
    simultaneous-rows was only about 2.5 points above sequential on intermediate items.
- **Study 1b** (N = 75): the same 72-s permanent static displays, arranged as columns, a 3 × 3 matrix or a
  circle, compared with the Study 1a dynamic group (Table 2, intermediate items):

  | Columns | Matrices | Circles | Dynamic |
  |---|---|---|---|
  | 70.26 | 63.65 | 66.90 | 88.36 |

  - Dynamic beat all three layouts on intermediate items (F = 6.41, p = .001), and beat matrices on low
    items.
  - Authors' conclusion: permanent visibility alone is not enough. Static frames match animation only when
    their layout follows reading order and the direction of motion (rows).
- **Spatial ability** (MRT and PFT) predicted performance but did not moderate the format effect. The
  ability-as-compensator hypothesis was not supported.
- **Journal abstract (ERIC):** "dynamic visualizations are better suited than most, but not all static
  visualization formats ... effort should be invested into the design of static-simultaneous
  visualizations."

**Setting.** University students; system-paced; narrated; a perceptual and kinematic task (recognising
continuous motion), not a conceptual or causal explanation.

**What it implies:**

- **On-page prose instead of narration:** this paper offers no direct evidence; narration was the same in
  every condition.
- **One diagram piece per key press:** the closest evidence is a warning. Showing frames one at a time,
  each replacing the last, was the weakest format. A step-by-step build should be cumulative, keeping
  earlier pieces on screen (dimmed, not removed), so that learners can compare across steps. Where the
  order of steps carries meaning, lay the pieces out along a reading or motion direction rather than in an
  arbitrary grid.
- **Dimming or colour-cueing the active step:** the authors suggest cueing (de Koning et al., 2009) as a
  way to strengthen static-simultaneous displays, but they did not test it.
- **Removing elements from a figure:** the replace-each-frame condition underperformed. Removing earlier
  elements forces learners to hold them in memory to compare them (the authors cite Paas et al., 2007). So
  avoid removing elements, except perhaps ones that are truly finished and no longer needed for
  comparison. This is an inference: the study was system-paced, with 4-s frames.

---

## 5. Boucheix & Schneider (2009), static and animated presentations of a mechanical system

**Citation.** Boucheix, J.-M., & Schneider, E. (2009). Static and animated presentations in learning dynamic
mechanical systems. *Learning and Instruction, 19*(2), 112–127. doi:10.1016/j.learninstruc.2008.03.004

**Status: FULL TEXT READ.**

- **Copy used:** the published PDF posted on the authors' laboratory website (LEAD, Université de
  Bourgogne / CNRS):
  https://lead.ube.fr/wp-content/uploads/2023/09/000192-static-and-animated-presentations-in-learning-dynamic-mechanical-systems.pdf
- **Other copy found but not used:** a course-materials copy at
  https://tecfa.unige.ch/tecfa/teaching/methodo/BoucheixSchneider2009.pdf. I preferred the authors' lab
  copy.
- **Related source:** Emmanuel Schneider's 2007 Dijon thesis (supervised by Boucheix), listed in theses.fr
  (id s11206), contains this work. I found no online copy.
- **Secondary coding:** Berney & Bétrancourt (2016) code this study as "Schneider (2007) expe 1".
- Page numbers below are journal pages.

**Findings:**

- **Experiment 1** (N = 62 psychology undergraduates, no prior knowledge of pulleys; pp. 117–121):
  - Material: an eight-paragraph **written** explanatory text (French) about a three-pulley system, with one
    of four illustrations:
    1. a single static frame;
    2. five integrated sequential static frames, all on one screen, showing the five main steps;
    3. the same five frames shown one at a time, each mouse click replacing the previous one ("sequential
       independent");
    4. an animation.
  - **Pacing was the learner's:** unlimited study time, and frames or the animation had to be gone through
    at least three times. There was no narration.
  - Configuration and local-kinematics recall did not differ by condition.
  - **Functional mental model** (the deep, "runnable" understanding), ANCOVA: condition F(3,57) = 3.62,
    p = .018, partial η² = .16.
    - Integrated frames beat the single frame (d = 1.01).
    - Integrated frames beat one-at-a-time frames (F(1,57) = 9.47, p = .003, d = 0.99).
    - Animation vs one-at-a-time frames: marginal, p = .06, d = 0.50.
    - Animation vs single frame: not significant.
  - Mean functional-model score, Table 1 (I read the row order as high ability, low ability, total, which
    fits the text):

    | Learners | Single frame | Integrated frames | One-at-a-time frames | Animation |
    |---|---|---|---|---|
    | All | 42.97 | 61.60 | 41.17 | 52.50 |
    | Low ability | 30.36 | 58.33 | 31.25 | 46.87 |

  - Ability × condition interaction: F(3,58) = 3.10, p = .03. Condition had no effect for high-ability
    learners; for low-ability learners, integrated frames and animation were best.
  - Study time did not explain the effect (Table 2: 185–213 s; time was not a significant covariate).
  - The authors' explanation (p. 121 and p. 124): when each new frame replaced the previous one, this
    "perceptual discontinuity" disrupted retaining the previous micro-step while processing the next, and
    understanding fell to single-frame level. The integrated display "allowed direct visual comparisons
    between the micro-steps". They add that the size of the discontinuity effect may depend on how quickly
    learners move through the frames.
- **Experiment 2** (N = 45; pp. 121–124): animation with three levels of control.
  - Non-controllable: 8.5 s run.
  - Partly controllable: five fixed micro-steps, one click per step, so segmented, step-by-step animation.
  - Fully controllable: drag the rope, choosing direction and speed.
  - Results:
    - No effect of control level on local kinematics or the functional mental model.
    - Configuration was better with partial (d = 1.09) and full control (d = 0.89) than with no control.
    - Ability × presentation interaction on the functional model, controlling for study time: F(2,38) = 3.51,
      p = .04. Low-ability learners did better with the controllable versions: functional model 62.50
      (partial) and 57.81 (full) vs 42.85 (none), from Table 3 as I read it. High-ability learners did worse
      with control (42.86 and 37.50 vs 51.78).
    - Study time was the strong covariate (F = 13.33, p < .001). The partly controllable, step-by-step
      version produced the longest study (247 s vs 155 s).
  - Authors: control by itself was "not a powerful factor"; its benefit for low-ability learners came
    through more study time. They raise an expertise-reversal reading.

**Setting.** French university students; written text on screen (no narration); self-paced; a mechanical
system; three outcome levels.

**What it implies:**

- **On-page prose instead of narration:** consistent. All conditions used on-screen written text under
  learner pacing, and integrated static frames reached or exceeded the animation.
- **One diagram piece per key press:** strongly supports a **cumulative** build and argues against a
  **replacing** one. Five step frames visible together produced much better causal understanding (d ≈ 1.0)
  than the same five frames shown one at a time with each replacing the last. A key-press reveal that
  keeps earlier steps on screen preserves this benefit. A slideshow that swaps one figure for the next
  loses it. Step-wise click control of an animation (Experiment 2, "partly controllable") helped
  low-ability learners but slightly hurt high-ability ones. This suggests keeping a "show all" or "skip
  ahead" option for advanced learners.
- **Dimming or colour-cueing the active step:** not tested. Dimming past steps keeps the comparison across
  steps that drove the benefit, as long as dimmed steps stay legible. Hiding them would recreate the
  weak condition.
- **Removing elements from a figure:** direct evidence against removing earlier steps. Removing the
  previous frame on each click cut deep understanding to the single-frame level (41.17 vs 61.60).

---

## 6. Schneider, Beege, Nebel & Rey (2018), meta-analysis of signaling

**Citation.** Schneider, S., Beege, M., Nebel, S., & Rey, G. D. (2018). A meta-analysis of how signaling
affects learning with media. *Educational Research Review, 23*, 1–24. doi:10.1016/j.edurev.2017.11.001

**Status: PARTIAL**, but the moderator table was obtained in full from a secondary source.

- **Abstract numbers:** from search-engine renderings of the publisher abstract. I could not open
  ScienceDirect itself (403).
- **Full moderator table and summary:** a German research summary that reproduces the paper's moderator
  table: Wiesbeck, A. B., Knogler, M., & CHU Research Group (2018). *Gestaltung von Lernmaterial: Wie
  Hervorhebungen den Lernerfolg beeinflussen*. Clearing House Unterricht (TU München), Kurzreview 22, CC
  BY-ND 4.0.
  https://www.clearinghouse.edu.tum.de/wp-content/uploads/2018/12/CHU_KR-22_-Schneider_2017_Lernmaterial_Hervorhebungen.pdf
  - I read it in full and rebuilt its Table 1 from the word positions in the PDF. I did not check it
    against the original paper.
- **Routes that failed:**
  - ScienceDirect: 403.
  - OpenAlex and Semantic Scholar: closed.
  - ERIC: not indexed.
  - LearnTechLib page: empty to automated fetch.
  - ResearchGate (including a 2017 working version, "A Meta-Analytic Review of Signaling Effects on
    Cognition and Learning"): 403.
  - Search of Qucosa / TU Chemnitz: no hit.

**Findings:**

- **Scope** [abstract via snippets; CHU p. 2]:
  - 103 studies, N = 12,201, studies from 1970–2016.
  - 139 retention comparisons and 70 transfer comparisons.
  - About 14% of participants were secondary-school students; most studies were laboratory studies.
- **Main effects** [abstract via snippets; confirmed by CHU pp. 1–2]:
  - **Retention g = 0.53** [0.42, 0.64].
  - **Transfer g = 0.33** [0.22, 0.43].
  - So 0.53 is retention and 0.33 is transfer.
  - Also, from CHU p. 2: cognitive load reduced (g = 0.25); motivation up (g = 0.13); learning time longer
    (g = 0.30); signaled areas looked at longer (eye tracking, g = 0.39).
- **Moderators** [CHU Table 1, pp. 3–4; k = retention/transfer comparisons; * = significant]:

  | Moderator | Level | k (R/T) | g retention | g transfer |
  |---|---|---|---|---|
  | Pacing | system-paced (learner cannot influence) | 57/37 | 0.57* | 0.38* |
  | Pacing | learner-paced (start, pause, repeat) | 76/29 | 0.53* | 0.30* |
  | Pacing | mixed | 6/4 | 0.24 | 0.05 |
  | Prior knowledge | low (< half on pretest) | 37/22 | 0.42* | 0.39* |
  | Prior knowledge | high (> half on pretest) | 20/16 | 0.67* | 0.55* |
  | Where the signal is | in text | 66/13 | 0.68* | 0.48* |
  | Where the signal is | in picture | 70/55 | 0.68* | 0.48* |
  | Where the signal is | mixed | 3/2 | 0.87* | 0.39 |
  | Text signal type | structuring (headings, bold) | 57/9 | 0.71* | 0.35* |
  | Text signal type | picture reference (text points to picture, e.g. arrow) | 5/2 | 0.38 | 0.27* |
  | Text signal type | colour (coloured underline or print) | 2/0 | 0.70 | n/a |
  | Text signal type | intonation (spoken emphasis) | 2/2 | 0.43 | 0.70* |
  | Text signal type | mixed | 3/2 | 1.01* | 0.29 |
  | Picture signal type | signposts / arrows or pedagogical agents | 19/12 | 0.33* | 0.21 |
  | Picture signal type | **colour** (colour highlight of part of picture) | 18/16 | **0.44*** | **0.39*** |
  | Picture signal type | labels | 6/4 | 0.32 | 0.38 |
  | Picture signal type | **flashing** | 3/3 | **−0.56** | **−0.47** |
  | Picture signal type | **spotlight** (light circle on part of picture) | 7/7 | 0.17 | 0.29 |
  | Picture signal type | graphic (e.g. concept maps) | 4/3 | 0.32 | 0.32 |
  | Picture signal type | mixed | 16/12 | 0.77* | 0.48* |
  | Duration of signal | permanent | 84/27 | 0.58* | 0.31* |
  | Duration of signal | temporary (e.g. in video or animation) | 53/38 | 0.46* | 0.35* |
  | Age | primary | 7/7 | 0.19 | 0.21 |
  | Age | secondary | 19/8 | 0.34* | 0.32* |
  | Age | university | 108/52 | 0.60* | 0.32* |
  | Age | adults | 4/2 | 0.50 | −0.04 |
  | Subject | mathematics | 9/9 | 0.08 | −0.03 |
  | Subject | biology | 32/22 | 0.35* | 0.38* |
  | Subject | physics | 36/23 | 0.43* | 0.44* |

  CHU's reading (p. 2): for transfer, the type of picture signal matters. Colour works; arrows or
  signposts, labels, spotlights and graphic signals were not significant; flashing harms transfer. Signals
  work in all subjects except mathematics. The authors reported no other significant moderators. Pacing and
  prior knowledge were therefore not significant moderators: both levels of each are positive.
- **Prior knowledge** [CHU p. 5]: unlike Richter et al. (2016), this analysis does not show that
  low-prior-knowledge learners benefit more. CHU calls this evidence against an expertise reversal for
  signaling.
- **Caution:** the subgroup ks are small for spotlight (7), flashing (3) and labels (6), and CHU (p. 5)
  warns that the moderator analyses rest on small samples.

**Setting.** Mixed media: text, pictures, animations and video, narrated and written. All ages, mostly
university students. Both system-paced and learner-paced studies.

**What it implies:**

- **On-page prose instead of narration:** this paper is not about modality. Signaling inside written text
  (headings, bold) is among the strongest effects (retention g = 0.71). Structuring cues in on-page prose
  are well supported.
- **One diagram piece per key press:** this paper offers no direct evidence. Signals work equally under
  learner pacing (retention 0.53, transfer 0.30), so a self-paced lesson keeps the benefit.
- **Dimming or colour-cueing the active step:**
  - Colour highlighting of the relevant part of a picture is the one picture-signal type significant for
    both retention (0.44) and transfer (0.39). This supports colour-cueing the active step.
  - A spotlight (darkening everything except a lit region, the closest analogue to dimming the
    non-active parts) was not significant (0.17 / 0.29; k = 7). Dimming should not be the only cue.
    Pair it with colour on the active step and with text that refers to it.
  - Flashing should be avoided (negative, k = 3).
  - Combinations ("mixed") gave the largest picture effects (0.77 / 0.48).
- **Removing elements from a figure:** not tested directly. Permanent signals did at least as well as
  temporary ones (retention 0.58 vs 0.46), which favours cues that persist over ones that disappear.

---

## 3. Jamet, Gavota & Quaireau (2008), attention guiding in multimedia learning

**Citation.** Jamet, E., Gavota, M., & Quaireau, C. (2008). Attention guiding in multimedia learning.
*Learning and Instruction, 18*(2), 135–145. doi:10.1016/j.learninstruc.2007.01.011

**Status: PARTIAL.** I did not get the full text. I did get the abstract plus study-level coding, with all
four cell means for three outcomes, from an open dataset.

What I read:

- **Abstract:** ERIC record EJ788054, via the ERIC API.
- **Coding of the study** in the open dataset behind Richter, Scheiter & Eitel (2016):
  - Richter, J. (2019). *Data for meta-analysis: Signaling text-picture relations in multimedia learning*.
    PsychArchives, doi:10.23668/psycharchives.2387, CC BY-SA 4.0.
  - File: JERR20140714_MetaAnalysisDataStorage_ES_codings.xlsx, from
    https://www.psycharchives.org/bitstream/63583150-67df-4566-a975-ae171f0867f4 (the pada. host gave a
    502 error).
  - Sheets used: "Study Descriptives complete" (row 13), "Moderators", "Distinctiveness of signals" and
    "Effects for selected mm studies" (rows 37–45).
  - The means and SDs were coded by the meta-analysts from the paper. I did not check them against the
    paper's tables.
- **Description of the study** in the authors' preprint of Ozcelik, Arslan-Ari & Cagiltay (2010), *Why does
  signaling enhance multimedia learning? Evidence from eye movements*, Computers in Human Behavior:
  https://users.metu.edu.tr/home401/kursat/wwwhome/CHB_1184-preprint.pdf
- **Brief mentions** in de Koning et al. (2009), *Educational Psychology Review* 21:113–140 (open on
  Springer), p. 124.

Routes that failed:

- ScienceDirect: 403.
- OpenAlex: lists HAL hal-04596474 and two CiteSeerX entries.
  - The HAL API shows hal-04596474 is a metadata-only "notice" with no file. The HAL web pages return an
    Anubis bot check, which I did not bypass.
  - CiteSeerX: HTTP 429, redirecting to the Wayback Machine. Not pursued.
- Rennes 2 personal page of Jamet: citation only, no PDF.
- The related French paper (Jamet & Arguel, 2008, *Le Travail Humain* 71(3), 253–270, on sequential
  presentation): Cairn returned 403. HAL hal-01744031 is a notice only.
- de Koning's 2010 thesis (repub.eur.nl): mentions the study only in passing.

**Findings:**

- **Design** [Richter coding; abstract]:
  - 2 × 2 between subjects: display mode (step-by-step sequential presentation of diagram elements
    synchronised with the spoken explanation, vs whole diagram static) × salience (colour change of the
    element being mentioned, present vs absent).
  - N = 112. The coded comparisons use n = 24–26 per cell (102 in total).
  - Material: a diagram of the cerebral basis of language production, with a spoken explanation. About
    12 minutes; Richter codes "4 parts".
  - Undergraduates (no school pupils), computer-based.
  - Richter codes pacing as **system-paced**. Ozcelik et al. (preprint, p. 2) also say signaling
    "facilitated retention scores in a system-paced presentation of audio-visual material".
  - Signal: Richter codes it as a "colored spot", dynamic. Ozcelik et al. describe it as changing the colour
    of areas "while these areas were mentioned in the narration".
- **Results** [abstract]: "positive, and in some cases additive, effects on a retention task and on the
  perceived ease of learning but not on a transfer task."
  - Effect sizes as reported in the paper, as coded by Richter: process retention d = 0.59, function
    retention d = 0.64, diagram completion d = 0.43, perceived ease of use d = 0.54.
- **Cell means** [Richter coding sheet, "Effects for selected mm studies"; "display sig. absent" read as
  whole-diagram display, "present" as step-by-step]:

  | Condition | n | Process retention | Function retention | Transfer |
  |---|---|---|---|---|
  | Whole diagram, no colour | 24 | 1.85 (2.42) | 1.00 (1.06) | 1.65 (1.44) |
  | Whole diagram + colour change | 26 | 3.65 (2.26) | 2.38 (1.60) | 2.04 (1.56) |
  | Step-by-step, no colour | 26 | 2.71 (2.97) | 2.29 (2.33) | 2.16 (1.23) |
  | Step-by-step + colour change | 26 | 3.92 (2.62) | 3.07 (1.49) | 2.04 (1.48) |

  - Richter's computed effects of colour within whole-diagram display: process retention g = 0.76,
    function retention g = 0.99, transfer g = 0.26 (not significant).
  - Within step-by-step display: g = 0.43, 0.39 and −0.09 (all CIs include 0).
  - Colour present vs absent, averaging display modes: process retention g = 0.81, function retention
    g = 1.57, transfer g = 0.08.
  - Read together: step-by-step display alone and colour alone each raised retention over the plain
    diagram; both together were highest (the "additive" pattern). **Neither improved transfer.**
- **Was the build cumulative?** Not confirmed. The abstract and coding say "step-by-step presentation of
  diagram elements synchronized with a spoken explanation". "Display" of elements suggests that they were
  added and stayed, but I could not verify this without the method section.
- **Classification in Richter et al. (2016):** prior knowledge low, pacing system, picture static, text
  spoken, complexity low. Richter's own computed comparison for the meta-analysis was process retention
  g = 0.76.

**Setting.** French university students, spoken narration (no on-screen text), system-paced, a static
anatomical diagram, about 12 minutes.

**What it implies:**

- **On-page prose instead of narration:** this paper offers no direct evidence; narration was used
  throughout. The cue's job was to link a spoken sentence to a diagram element in time. With on-page prose
  the same link has to be made spatially or by colour: the active step's text and its diagram element
  should share a colour, or sit next to each other.
- **One diagram piece per key press:** supported for retention, though under system pacing with
  narration. Revealing elements step by step in time with the explanation improved retention, and adding
  colour on the active element improved it further. There was no benefit for transfer. Expect better
  recall of parts and functions, not necessarily better problem solving.
- **Dimming or colour-cueing the active step:** colour change on the element being explained had the
  larger and more reliable effect (function retention g ≈ 1.0 with the whole diagram shown). Colour-cueing
  the active step is well supported. This study did not test dimming.
- **Removing elements from a figure:** not tested.

---

## 7. Richter, Scheiter & Eitel (2016), meta-analysis of signaling text-picture relations

**Citation.** Richter, J., Scheiter, K., & Eitel, A. (2016). Signaling text-picture relations in multimedia
learning: A comprehensive meta-analysis. *Educational Research Review, 17*, 19–36.
doi:10.1016/j.edurev.2015.12.003

**Status: FULL TEXT OF THE SAME STUDY READ, in the first author's dissertation.** I did not read the journal
article itself.

- **Dissertation:** Richter, J. (2016). *Signaling Text-Picture Relations in Multimedia Learning: The
  Influence of Prior Knowledge* (Dr. rer. nat. dissertation, Universität Tübingen). Chapter 6, "Study 1:
  Meta-Analysis on Multimedia Signaling", pp. 45–69. Its footnote 1 says the chapter is the published
  ERR article.
  - Repository: Tübingen open-access repository, handle 10900/74617 ("isAllowed=y" bitstream).
  - The live server timed out from here, so I fetched the repository's own PDF through the Internet
    Archive's capture of that URL, timestamp 20240606010530:
    https://publikationen.uni-tuebingen.de/xmlui/bitstream/handle/10900/74617/Dissertation_JulianeRichter_2016_Signaling_Text_Picture_Relations.pdf
  - The same thesis is also listed at core.ac.uk/download/84109201.pdf, which was behind a Cloudflare
    challenge.
- **Open data (also read):** PsychArchives dataset doi:10.23668/psycharchives.2387, CC BY-SA. See paper 3.
- **Routes that failed for the journal article:** ScienceDirect 403; OpenAlex and Semantic Scholar closed;
  ERIC does not index it.

**Findings** [dissertation pp. 47–69]:

- **Scope:**
  - Signals that highlight **correspondences between text and picture**. The thesis calls these MIS. They
    include colour coding of corresponding elements, deictic references ("as you can see in the picture
    …"), and highlighting the picture element when it is mentioned in narration.
  - Outcome: **comprehension/transfer only**; retention was not analysed.
  - 27 articles, k = 45 comparisons, N = 2,464, published 1997–2015. Mostly university students.
  - Random effects (Hedges–Vevea), effect size r.
- **Overall effect:** r = .17, 95% CI [.11, .22], a small-to-medium effect (p. 60). 38 of 45 effects were
  positive. Without removing outliers, r = .19.
  - For a rough comparison with Schneider: r = .17 ≈ d 0.35 (my conversion, not the authors').
  - Fail-safe N = 937; Begg–Mazumdar test not significant, so publication bias is unlikely.
- **Control group type** (p. 61): weak controls (no signals at all) r = .23 [.16, .29]; strong controls
  (basic corresponding labels) r = .13 [.05, .20]. The difference was marginal (p = .056). Signaling still
  helps against a decent control.
- **Moderators, all entered together** (pp. 61–62, Table 3). Only prior knowledge was significant
  (χ²(1) = 12.27, p < .001).

  | Moderator | Level | k | n | r [95% CI] |
  |---|---|---|---|---|
  | Prior knowledge | low/medium | 39 | 2,076 | **.19** [.14, .24] |
  | Prior knowledge | high | 4 | 323 | **−.08** [−.24, .09] (not significant) |
  | Pacing | self-paced | 34 | 1,910 | .13 [.07, .19] |
  | Pacing | system-paced | 11 | 554 | .27 [.16, .37] |
  | Picture | static | 34 | 1,983 | .15 [.10, .21] |
  | Picture | dynamic | 11 | 481 | .20 [.06, .33] |
  | Mapping requirements | few | 19 | 1,073 | .19 |
  | Mapping requirements | many | 26 | 1,391 | .15 |
  | Signal | discursive (verbal, e.g. deictic references) | 11 | 575 | .08 [−.01, .17] (not significant) |
  | Signal | visual (e.g. colour coding, highlighting) | 27 | 1,599 | .19 [.11, .27] |
  | Signal | mixed visual + discursive | 7 | 290 | .20 [.08, .31] |

  - Pacing was significant only when tested on its own (χ²(1) = 4.92, p = .027), not in the joint model
    (p = .208).
  - Pacing is confounded with mapping requirements (χ² = 5.21, Table 4).
  - Three of the four high-prior-knowledge studies found negative effects (p. 64). This points to an
    expertise reversal.
- **The thesis's own field study** (Study 2; ERIC EJ1178409, published separately):
  - 8th graders, a digital multimedia textbook.
  - Adding colour coding and deictic references helped low-prior-knowledge learners and was **detrimental**
    for high-prior-knowledge learners.
- **Contrast with paper 6:** Schneider et al. (2018), with broader signal types and retention included,
  found no prior-knowledge moderation. CHU Kurzreview 22 points out this disagreement explicitly.

**Setting.** Static and dynamic pictures, written and spoken text, mostly self-paced (34 of 45),
mostly university students with low or medium prior knowledge.

**What it implies:**

- **On-page prose instead of narration:** this meta-analysis does not test modality. Most included studies
  were self-paced, and many used written text, so text-picture signaling with on-page prose is
  well-represented and still effective (self-paced r = .13).
- **One diagram piece per key press:** this meta-analysis offers no direct evidence. Richter coded
  "step-by-step presentation" as extra instructional support (p. 51) but reports no separate analysis of
  it.
- **Dimming or colour-cueing the active step:**
  - Visual correspondence signals (colour coding of matching text and picture elements, highlighting)
    work; purely verbal pointers ("see the figure") barely do (r = .08).
  - So colour-link the active step's prose to its diagram element, rather than relying on a phrase like
    "in the figure".
  - The benefit is for novices. For high-prior-knowledge learners it is nil or negative, so allow cueing
    to be toned down or switched off (for example a "plain" or "show all" view) for advanced users.
- **Removing elements from a figure:** not tested.

---

## Cross-paper synthesis for the step-by-step lesson design

1. **Written prose instead of narration in a self-paced lesson.**
   - The modality advantage depends on system pacing.
     - Ginns: system-paced d = 0.93, learner-paced d = −0.14.
     - Wang et al. 2016: learner-paced retention d = −0.07, transfer d = 0.01.
   - The advantage fades with longer texts (Schüler et al. 2013; Wang: long materials d ≈ 0).
   - With written text, learners re-read, and re-reading went with better learning.
2. **Build cumulatively; do not replace.**
   - Boucheix & Schneider 2009: five step frames visible together beat the same frames shown one at a time
     with each replacing the last (functional model d = 0.99), under learner pacing with written text.
   - Imhof et al. 2012: frames that replaced each other were the weakest static format.
   - Keeping earlier steps visible (dimmed, not hidden) preserves the comparisons across steps that
     carried the benefit.
3. **Colour-cue the active element and tie it to its text.**
   - Jamet et al. 2008: colour change on the element being explained raised retention (function retention
     g ≈ 1.0 with the whole diagram). Step-by-step display alone helped somewhat; both together were best.
     There was no transfer gain.
   - Schneider et al. 2018: colour is the one picture-signal type that is significant for transfer
     (g = 0.39). A spotlight, the closest analogue to dimming, was not significant (k = 7). Flashing was
     negative.
   - Richter et al. 2016: visual text-picture correspondence signals r = .19 vs verbal pointers r = .08.
4. **Expect a smaller effect, or none, for experts.**
   - Richter: high prior knowledge r = −.08.
   - Boucheix & Schneider Experiment 2: step-wise control helped low-ability learners and hurt high-ability
     ones.
   - Offer "show whole figure" and "no highlighting" options.
5. **Retention vs transfer.**
   - Signaling: retention g = 0.53, transfer g = 0.33 (Schneider et al. 2018, confirmed by CHU).
   - The step-by-step build and colour cues in Jamet et al. improved retention only.
   - Deep transfer needs more than cueing: worked explanation and self-explanation prompts, for example.

## Summary table

| # | Paper | Status | Best URL used | For someone with library access |
|---|---|---|---|---|
| 1 | Ginns 2005, modality meta-analysis | PARTIAL (ERIC abstract + numbers via Wang et al. 2016 and Mayer 2014) | https://journal.psych.ac.cn/xlkxjz/EN/article/downloadArticleFile.do?attachType=PDF&id=3446 (Wang et al., open) | The moderator table: element interactivity high vs low d; pacing d with k and CIs. doi:10.1016/j.learninstruc.2005.07.001 |
| 2 | Schüler, Scheiter & Gerjets 2013, longer text | PARTIAL (abstract via snippets + precursor ICLS 2008 paper in full + Wang coding) | https://repository.isls.org/bitstream/1/3169/1/311-318.pdf (precursor) | Results tables for Experiments 1–2, including the redundancy (written + spoken) condition, replay counts and text length per segment. doi:10.1016/j.chb.2013.01.047 |
| 3 | Jamet, Gavota & Quaireau 2008, attention guiding | PARTIAL (ERIC abstract + cell means from Richter's open coding data + Ozcelik preprint) | https://www.psycharchives.org/bitstream/63583150-67df-4566-a975-ae171f0867f4 (coding xlsx) | Method section: whether the step-by-step build was cumulative, timing per step, whether learners could pause. doi:10.1016/j.learninstruc.2007.01.011. Also the French companion paper, Jamet & Arguel 2008, *Le Travail Humain* 71(3), 253–270 |
| 4 | Imhof et al. 2012, locomotion patterns | PARTIAL; core data read in full via the CogSci 2010 version of the same two studies | https://escholarship.org/uc/item/5jk3c9np | Journal version, to confirm the numbers and any added analyses. doi:10.1016/j.learninstruc.2011.10.006 |
| 5 | Boucheix & Schneider 2009, static vs animated | FULL TEXT READ (authors' lab copy) | https://lead.ube.fr/wp-content/uploads/2023/09/000192-static-and-animated-presentations-in-learning-dynamic-mechanical-systems.pdf | n/a |
| 6 | Schneider, Beege, Nebel & Rey 2018, signaling meta-analysis | PARTIAL (abstract numbers + full moderator table via the TUM Clearing House review) | https://www.clearinghouse.edu.tum.de/wp-content/uploads/2018/12/CHU_KR-22_-Schneider_2017_Lernmaterial_Hervorhebungen.pdf | The paper's moderator tables with CIs and Q-tests, especially the spotlight, colour and pacing rows; the list of included studies (whether Jamet 2008 is coded as colour). doi:10.1016/j.edurev.2017.11.001 |
| 7 | Richter, Scheiter & Eitel 2016, text-picture signaling | FULL TEXT of the same study via the author's dissertation (ch. 6) | Tübingen OA repository, handle 10900/74617 (fetched via the Internet Archive capture) | The journal version, only to cite page numbers; the content matches the thesis chapter. doi:10.1016/j.edurev.2015.12.003 |

**Notes on sources.**

- No fetched page contained instructions addressed to an AI.
- Pages that served bot checks were not bypassed: core.ac.uk (Cloudflare), hal.science (Anubis), and
  eScholarship's CloudFront for plain downloads.
- One attempt to fetch an eScholarship PDF through the Wayback Machine was refused by this session's
  permission system, and I dropped it.
- The Tübingen dissertation was fetched through its Internet Archive capture because the university server
  did not respond. It is an open-access deposit.
- The CHU Table 1 and the Richter cell means were rebuilt from PDF and spreadsheet layouts. Check them
  against the originals before quoting them in published work.
