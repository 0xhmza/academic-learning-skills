# Verify content, invite guesses, stop counting words

The full texts of 92 supplied sources and a retry for the rest leave the first report's verdict on the architecture of `visual-lesson` standing. They change the order of work and correct several numbers. Permanent on-page prose is on firmer ground than before. Under learner pacing, the narration advantage is about zero in a 91-study meta-analysis read in full (**d = −0.07 for retention, 0.01 for transfer**). Under learner pacing with written text, five step frames kept on screen together beat the same frames shown one at a time by **d ≈ 1.0**.

The first report suggested that teaching changes should come before verification changes. That is withdrawn. In the full SLATE paper, one corrupted rule cut simulated learning gain from **+3.5 to +1.0**, as much harm as stripping the pedagogy. Grounding checks, a page-coverage ledger and the teaching changes now share first priority.

Three findings are new and concrete.
- **Dimming:** dimmed past steps fail WCAG contrast (**3.07:1** in light mode). Dimming alone is the weakest cue in the signaling literature, while colour on the active element is the one picture cue that reliably helps transfer (g = 0.39).
- **Accessibility:** the single-letter shortcuts and the text-less SVG drawings each fail a WCAG Level A criterion.
- **Opening question:** it should withhold its answer, because immediate feedback on a pretest lowered final scores (d = 0.43–0.64).

Several numbers in the first report were wrong. Comparing two cases beats studying them one after another by **d = 0.37**, not 0.50. Refutation text runs **g = 0.37**, and higher, not lower, for college samples. The quoted rule-based accuracy for spotting flawed quiz items sits near the accuracy of a detector that flags nothing.

Anthropic's full Claude Code skills page confirms conditional loading of references. It also shows that after compaction only **5,000 tokens per skill, from a 25,000-token pool shared by all invoked skills**, come back. A measured trigger study found that description wording moves indirect triggering by about **5 points**, so the slash command and evals matter more than polishing the description.

The verdicts on the SOP stand, and the origin of its numbers is now traced. "35–45 words" is what the assertion-evidence researchers measured on the ordinary slides they criticised. No source by the assertion-evidence authors that could be read contains the 50 % visual rule.

The governing caveat is unchanged. Almost all the learning evidence is narrated, system-paced or classroom-based, and nothing has yet tested this lesson format with human learners.

File references are relative to the repository root and were re-checked against the current files.

**Evidence labels**
- **M**: meta-analysis or umbrella review read in full.
- **S**: one or a few controlled studies read in full.
- **G**: official guidance or a standard (Anthropic documentation, WCAG, W3C).
- **P**: practitioner opinion. A narrative review that argues rather than pools is written **S/P**.
- **I**: inference with no direct test. A conceptual analysis without data is written **I/P**.
- **N**: no evidence found.
- **Asterisk (M\*, S\*)**: still known only from an abstract or a secondary source.
- **"Narrated"**: evidence from instructor-led, narrated or system-paced settings, which may not transfer to a self-paced page.

## What the new sources changed

The changes are listed in the order the brief asked for: reversals first, then additions, moved priorities, corrected numbers, and recommendations now confirmed by full text. The change tables at the end mark each row NEW, CHANGED, MOVED or UNCHANGED against the first report.

**Reversed or dropped.** Eleven positions of the first report no longer hold.

| First report said | Now | What changed it |
|---|---|---|
| SLATE suggests pedagogy matters more than content validity, so the teaching changes may matter more than the verification changes | **Withdrawn.** Across 10 systems, pedagogy correlated with simulated gain at ρ = 0.72 and content at 0.38 (n.s.). That pattern drops to 0.48 without two truncated decks, and crude completeness counts correlate as strongly (0.83–0.89). One wrong central rule cut gain from +3.5 to +1.0. Teaching, grounding and completeness share P1 | SLATE full text ([Wu et al. 2026](https://arxiv.org/abs/2609.06212)) |
| A floor of about three slides between checks is prudent | **Dropped.** The impairment comes from item-by-item interleaving of retrieval and new learning on the same cue (g = −0.56, about 0 after one bias correction). No study sets a minimum spacing for lesson checks. What remains is "check after a coherent chunk, never after each new item" | [Boustani & Shanks 2022](https://doi.org/10.1525/collabra.31996); [Davis et al. 2017](https://dr.lib.iastate.edu/server/api/core/bitstreams/9fffb3f8-a405-429e-9fdf-c9ea6a8ab603/content) |
| Retrieve each core idea twice | **Softened** to at least once after it is taught, plus a cumulative item before `summary` where the lesson allows. The opening pre-question does not count | [Roediger & Karpicke 2006](https://doi.org/10.1111/j.1467-9280.2006.01693.x) (three tests against one, d = 0.31, n.s.); [Adesope et al. 2017](https://doi.org/10.3102/0034654316689306) (one test 0.70, two or more 0.51) |
| Refutation works "provided the wrong belief is one students actually hold" | **Dropped as an evidence condition.** Screening for holders did not moderate the effect. It stays as a relevance rule | [Danielson et al. 2024](https://doi.org/10.1080/00461520.2024.2365628) |
| Write in chunks because faithfulness declines late in long outputs | **Rationale dropped.** No decline by output position was found. Chunking survives only as a way to get validator feedback sooner | [FABLES](https://arxiv.org/abs/2404.01261); [ReDeck](https://arxiv.org/abs/2609.00194) |
| Rule-based flaw detection matched human coders on 90.87 % against 78.89 % for GPT-4 | **Dropped as evidence that the rules work.** About 93 % accuracy is reached by flagging nothing. The informative figure is per-flaw F1: at least 0.83 for structural flaws, at most 0.45 for judgement flaws | [Moore et al. 2024](https://arxiv.org/abs/2405.20529) |
| The 12px muted diagram labels are most at risk in dark mode | **Reversed** by contrast ratio: 4.74:1 in light mode against 7.85:1 in dark. Dark mode's cost is low overall luminance, which is largest in dark rooms at small sizes | WCAG formula applied to `theme.css`; [Dobres et al. 2017](https://jdobr.es/pdf/Dobres-etal-2017-Ambient.pdf) |
| Measure whether dimming drops text below 4.5:1 | **Measured by calculation: it does.** Past body text is 3.07:1 (light) and 4.24:1 (dark). Past muted text is 1.80:1 and 2.34:1 | [WCAG 2.2](https://www.w3.org/TR/2024/REC-WCAG22-20241212/) |
| A visible, focusable control per single-key command meets accessibility needs | **Wrong.** SC 2.1.4 (Level A) needs an off switch, remapping or focus scoping | [WCAG 2.2](https://www.w3.org/TR/2024/REC-WCAG22-20241212/) |
| `intuition` analogies are "strongly recommended" with a required shape | **Opt-in** until a reviewer checks them. About half of GPT-4o's teaching analogies contained an error | [Shao et al. 2025](https://doi.org/10.1145/3706598.3714313) |
| Seductive details cost less under learner pacing | **Reversed.** The cost was −0.40 under both learner and system pacing | [Sundararajan & Adesope 2020](https://doi.org/10.1007/s10648-020-09522-4) |

**Added.** The new sources add the following recommendations; each appears in the change tables.

| Area | What is added | Main source |
|---|---|---|
| Building steps | Never replace an earlier part of a figure; build cumulatively | [Boucheix & Schneider 2009](https://lead.ube.fr/wp-content/uploads/2023/09/000192-static-and-animated-presentations-in-learning-dynamic-mechanical-systems.pdf) |
| Cueing | Colour the active element, and do not rely on dimming alone | Schneider et al. 2018 via [CHU](https://www.clearinghouse.edu.tum.de/wp-content/uploads/2018/12/CHU_KR-22_-Schneider_2017_Lernmaterial_Hervorhebungen.pdf) |
| Opening question | Give no answer or feedback at the opening | [Sana et al. 2020](https://doi.org/10.1187/cbe.19-11-0257) |
| `pitfall` | A flagged error that the learner explains, reusing the learner's own wrong guess where it fits | [Booth et al. 2013](https://files.eric.ed.gov/fulltext/ED543090.pdf); Große & Renkl via [Dieterich et al. 2025](https://doi.org/10.1007/s10648-025-10071-x) |
| Assessed notation | Write worked examples and checks in the notation and answer format the student will be assessed in | SLATE, one case |
| Accessibility | A shortcut switch; no faint-grey content text; 24-pixel targets; right/wrong not shown by colour alone; layouts that survive user text-spacing overrides | [WCAG 2.2](https://www.w3.org/TR/2024/REC-WCAG22-20241212/) |
| Arabic text | Per-label text direction in drawings; no justified prose; one family of digits per lesson | [ALREQ](https://www.w3.org/TR/2025/DNOTE-alreq-20251002/) |
| Drawing rules | No edge crossings, arrows only for one-way relations, bars for categories | [Purchase 1997](https://doi.org/10.1007/3-540-63938-1_67); [Tversky 2011](https://doi.org/10.1111/j.1756-8765.2010.01113.x) |
| Text size | Body text at least 18 CSS px | [Rello et al. 2016](https://doi.org/10.1145/2858036.2858204) |
| Controls | Expose fewer controls | [Scheiter & Gerjets 2007](https://doi.org/10.1007/s10648-007-9046-3) |
| Skill frontmatter | An `allowed-tools` rule for the build script | [Claude Code skills docs](https://code.claude.com/docs/en/skills) |
| Prompt audit | Run `/doctor prompt-audit` before rewording the skill | Claude Code skills docs |
| Command wrappers | Test hiding the command wrappers from automatic invocation | Claude Code skills docs |
| Trigger hint | Test a one-line hint in the existing hook instead of a forcing hook | [Romanov 2026](https://towardsdatascience.com/a-session-start-hook-raised-claude-code-skill-firing-from-15-to-62/) |
| Evals | A delayed post-test; no self-ratings or rater preference as outcomes | Roediger & Karpicke 2006; [Bastani et al. 2025](https://doi.org/10.1073/pnas.2422633122) |

**Priorities moved.**

| Change | From | To | Why |
|---|---|---|---|
| Coverage ledger | P2 | **P1** | Completeness predicted gain in SLATE, and omission is the commonest content error |
| `check` feedback content | P2 | **P1** | Elaborated feedback beat correct-answer feedback by 0.39 in direct comparisons ([Van der Kleij et al. 2015](https://doi.org/10.3102/0034654314564881)) |
| Text alternatives for drawings | P2 | **P1** | WCAG Level A |
| Render-and-measure gate | P3 | **P2** | Now DOM-based. A browser layout check was exact where a vision model was unusable ([VisEval](https://arxiv.org/abs/2407.00981)), and DOM text feedback beat screenshots ([ReDeck](https://arxiv.org/abs/2609.00194)) |
| `${CLAUDE_PLUGIN_ROOT}` for the `ALS` path | P3 | **P2** | Documented for exactly this case |
| Sub-goal labels | P2 | **P3**, optional | A replication found no main effect ([Morrison et al. 2015](https://doi.org/10.1145/2787622.2787744)) |
| Dimming fix | P1 | P1 | Stays P1, but changes from "measure" to "fix" |

**Numbers corrected.**

| Topic | Correction |
|---|---|
| Comparison of cases | d = 0.37 against sequential study. The 0.50 pools all control types ([Alfieri et al. 2013](https://doi.org/10.1080/00461520.2013.775712)) |
| Refutation | g = 0.37 overall and 0.41–0.43 for college samples (Danielson et al. 2024). This replaces "0.41 overall, 0.33 postsecondary" |
| Correct-answer feedback | g = 0.33, not 0.32 |
| Signaling | 0.53 is retention and 0.33 is transfer. The first report left this unresolved |
| Learner control | Median g = 0.05, now read in full ([Karich et al. 2014](https://doi.org/10.3102/0034654314526064)) |
| Kestin tutor | "Verified answers" were instructor-written solutions. The effect was 0.63 SD against in-class active learning ([Kestin et al. 2025](https://doi.org/10.1038/s41598-025-97652-6)) |
| Song reviews | The 56.7 % pairing is against two same-model fresh reviews. It is not significantly better than two top-tier second-model reviews (+4.1 points) |
| Morrison et al. 2015 DOI | 10.1145/2787622.2787744 |
| Adesope & Nesbit 2012 DOI | 10.1037/a0026147. The first report's DOI resolves to an unrelated article |
| WCAG SC 1.4.8 | Level AAA, and it asks only for a mechanism to reach at most 80 characters per line, not that content uses them |
| Text-size claim | The size claim attributed to Piepenbrock et al. comes from no supplied Piepenbrock paper. Dobres et al. 2017 supports it, but only in dark surroundings |
| "20 words per slide" | The self-reported slide density of the single best-rated of ten instructors, with no learning measure (Brock & Joglekar 2011) |
| Skill description limit | 1,024 characters applies to the spec, the API and claude.ai. Claude Code caps `description` plus `when_to_use` at 1,536 characters |

**Confirmed by full text where the first report had only an abstract or a summary.**
- **Modality:** [Reinwein 2012](https://doi.org/10.1007/s10936-011-9180-4) and [Wang et al. 2016](https://doi.org/10.3724/SP.J.1042.2016.00335), and Lindow et al.'s two failed replications ([2011](https://doi.org/10.1024/1010-0652/a000049)).
- **Worked examples:** [Barbieri et al. 2023](https://doi.org/10.1007/s10648-023-09745-1), [Wittwer & Renkl 2010](https://doi.org/10.1007/s10648-010-9136-5) (d = 0.16) and [Sinha & Kapur 2021](https://doi.org/10.3102/00346543211019105).
- **Testing, feedback and AI tutoring:** Sana et al. 2020, Van der Kleij et al. 2015 and the Song review preprints (version 2 of each).
- **Expertise:** [Kalyuga et al. 2003](https://ro.uow.edu.au/edupapers/136) on expertise reversal, [Nathan & Petrosino 2003](https://core.ac.uk/display/79899049) on expert blind spot and [Hinds 1999](https://doi.org/10.1037/1076-898X.5.2.205).
- **Review reliability:** the LORI quality-review framework and its reliability study ([Leacock & Nesbit 2007](https://www.sfu.ca/~jcnesbit/articles/LeacockNesbit2007.pdf); [Vargo et al. 2003](https://www.sfu.ca/~jcnesbit/articles/VargoNesbit2003.pdf)).
- **Assertion-evidence:** [Alley & Neeley 2005](https://writing.engr.psu.edu/ae_rethinking.pdf), [Garner et al. 2009](https://writing.engr.psu.edu/ae_psychology.pdf), [Garner & Alley 2016](https://writing.engr.psu.edu/Garner_et_al_2016.pdf) and [Wolfe et al. 2006](http://web.archive.org/web/20060902013638/http://fie.engrng.pitt.edu/fie2006/papers/1363.pdf).
- **Anthropic:** the [Claude Code skills page](https://code.claude.com/docs/en/skills) in full, including the skill-creator section.

## Self-pacing removes the case for narration and word limits and sharpens the case for cumulative, colour-cued steps

The honest planning number for multimedia design principles is still small. An overview of 29 systematic reviews puts the average at **g = 0.38**: **0.27** for learner-paced against 0.41 for system-paced material, and 0.70 for complex against 0.20 for simple material ([Noetel et al. 2022](https://doi.org/10.3102/00346543211052329)).

The large single figures in the canon are single studies:
- **Segmenting:** d = 1.36 rests on one learner-paced study that showed one or two sentences per click.
- **Signaling:** d = 0.74 rests on one study of outlines and headings.
- **Pre-training:** d = 1.00 rests on three studies ([Mayer & Moreno 2003](https://doi.org/10.1207/S15326985EP3801_6)).

The theory supplies the boundary. Split-attention, redundancy and modality costs vanish when elements of the material do not interact ([Sweller et al. 1998](https://doi.org/10.1023/A:1022193728205), p. 291). The contiguity advantage was **0.78 for complex and 0.28 (n.s.) for simple** material ([Ginns 2006 via Beege et al. 2019](https://www.frontiersin.org/journals/education/articles/10.3389/feduc.2019.00086/pdf), M\*). So `lesson-design.md:49` should not imply classic effect sizes. Stepping, caption and cueing effort belongs on high-interactivity slides: mechanisms, derivations and multi-part diagrams.

The skill's central premise, that a self-studied page must carry the prose a lecturer would have spoken, is now well supported.

**Modality.** Wang et al.'s 91-study meta-analysis, read in full, finds narration beats on-screen text by only d = 0.24 (retention) and 0.25 (transfer) overall ([Wang et al. 2016](https://doi.org/10.3724/SP.J.1042.2016.00335), M).
- Under learner pacing: **d = −0.07 and 0.01**.
- For materials of ten minutes or more: −0.01 and 0.09.
- No reverse effect anywhere.

The earlier modality meta-analysis reports system-paced d = 0.93 against learner-paced −0.14 (Ginns 2005, reported by Wang, M\*). Reinwein's pooled 0.38 falls to **0.20 after trim-and-fill**. In his data the self-paced subgroup is 0.14 and n.s., and pace is confounded with research group: one Dutch group's six self-paced effects average −0.48 against +0.28 for everyone else ([Reinwein 2012](https://doi.org/10.1007/s10936-011-9180-4), M).

In the original learner-paced experiment, written text beat spoken text (retention d ≈ 0.67, transfer 0.47, computed from the reported means) ([Tabbers et al. 2004](https://doi.org/10.1348/000709904322848824), S). With multi-sentence texts, modality had no effect under either pacing, and re-reading went with better learning ([Schüler et al. 2008](https://repository.isls.org/bitstream/1/3169/1/311-318.pdf), S, precursor of the 2013 paper). Two direct replications of the classic system-paced lesson failed ([Lindow et al. 2011](https://doi.org/10.1024/1010-0652/a000049), S).

**Redundancy.** Duplicating text in two channels under learner pacing gives g = 0.068 (n.s.), and with images present −0.006. Short key-word labels, the low-redundancy case, give **0.526** ([Adesope 2010 dissertation](https://summit.sfu.ca/_flysystem/fedora/sfu_migrate/9947/etd5852.pdf), the precursor of [Adesope & Nesbit 2012](https://doi.org/10.1037/a0026147), M).

**Assertion-evidence.** Every outcome study of the assertion-evidence slides that inspired the headline rule had a speaker or a recorded narration ([Garner & Alley 2013](https://www.ijee.ie/articles/Vol29-6/23_ijee2791ns.pdf)). The 2016 effect (d = 0.49 on higher-order probes) measured what the slide authors learned from writing assertion slides, not what an audience learned from reading them ([Garner & Alley 2016](https://writing.engr.psu.edu/Garner_et_al_2016.pdf), S). With no narrator, the page text is the narration.

Word ceilings are wrong for this medium, and word floors are unanchored. No study in any of the notes varies words per screen for self-paced text plus graphics.

The generation evidence predicts how each kind of number behaves ([LIFEBench](https://arxiv.org/abs/2505.16234), S):
- **Floors:** models meet "at least N words" targets up to 512 words almost always. A floor is satisfied by padding as easily as by teaching.
- **Ceilings:** "at most" targets overshoot at short lengths.
- **Self-checking:** a model's own word counts anchor on the target.

SLATE's generation prompt asked for about 80 words per slide, and words per slide tracked learning gain at only ρ = 0.24 across ten systems ([Wu et al. 2026](https://arxiv.org/abs/2609.06212)). Duarte's guidance for decks read without a presenter calls 100 words a page concise and 250 dense, from experience only ([Slidedocs](https://www.slideshare.net/duarte/duarte-slidedocs-15mcafslideshare), P).

Anthropic's guide for the model that runs this skill warns that hard numeric style rules are followed closely and distort prose ([Prompting Claude Fable 5.2](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2)). The floor also counts optional drawer text (`shared/scripts/als_lib/validate.py:148-166`), so a slide can pass on words the default view hides. Padding itself has still not been observed in a transcript of this skill.

| Current rule | Where it lives | Empirical anchor | Replace with |
|---|---|---|---|
| At least 45 explanation words per `learn` slide, 15 in `explain`, 20 in `revise` | `SKILL.md:59`, `:95`; `lesson-design.md:154-155`; `validate.py:112-114`, `:704-708`, `:713-715` | None (N). Floors are what models satisfy most easily (LIFEBench, S) | A low warning for near-empty slides plus function gates: `explain` names labels present in the visual; `why` is not a near-copy of `text`/`math`; `lead` is not a near-copy of the previous `takeaway`; `takeaway` differs from `title` |
| "Aim 65–130 words" | `lesson-design.md:155` | None (N); SLATE words per slide ρ = 0.24 | Delete. State the purpose: the slide carries what the lecturer would have said |
| Strictly one piece per press | `SKILL.md:33`; `lesson-design.md:79` | The one learner-paced segmenting study showed one or two sentences per click (S). Designer-defined segments help (M) | "One logical component, or one to two sentences, per press"; objectives, short lists and definitions in one or two presses |
| `detail` on every point, `why` on every maths row | `validate.py:640-658` | Provided explanations in examples d = 0.16, no better than prompts (M) | Keep as presence checks for principle rows only; turn one or two `why` texts per derivation into a prompt |
| A `check` or `recall` every 4–5 slides | `SKILL.md:59`, `:83`; `lesson-design.md:74` | Backward testing effect strong (M); the lecture anchor is about 5.5 minutes of video, not a slide count (S) | Warning on a long gap and on none before `summary`; no minimum spacing |
| 10–15 slides, hard cap 18 | `SKILL.md:70`; `validate.py:110`, `:523-524` | None (N) | Keep as a scope tripwire with a comment; fix "10–18" at `lesson-design.md:104` |
| 2–4 objectives, 4–6 points, 1–2 sentence `lead`, 6–12 code lines, 25 diagram elements, MCQ length rule 14 words / 1.6× / 8 | `lesson-design.md:115`, `:125`, `:127`; `components.md:172`; `validate.py:577` | "About four items per level" from working-memory reasoning (P). The rest unsourced; the length-flaw convention among human coders is "second-longest under 80 % of the longest" (S) | Label conventions as conventions; replace the MCQ thresholds with the 80 % rule |
| Fixed three-stage concreteness fading | `SKILL.md:81-82`; `lesson-design.md:64-67` | Linking is supported; stage order is not (S, conflicting) | "Start from a representation the learner can read; same labels for concrete and formal on the same slide" |

**Designer-defined steps are worth keeping, and they must accumulate rather than replace.**

*Segmenting.* Segmenting improves retention and transfer by d = 0.32 and 0.36. The benefit is larger when the designer defines the segments than when learners do ([Rey et al. 2019](https://doi.org/10.1007/s10648-018-9456-4), M). Learners take longer with segmented content (g = 0.92) ([Noetel et al. 2022](https://doi.org/10.3102/00346543211052329)).

*Cumulative against replacing frames.* The closest study to this template used written text, no narration, and learner pacing. Five integrated step frames visible together produced a **functional-model score of 61.6 against 41.2** for the same five frames shown one at a time with each replacing the last (**d = 0.99**). The replacing format fell to the level of a single static picture ([Boucheix & Schneider 2009](https://lead.ube.fr/wp-content/uploads/2023/09/000192-static-and-animated-presentations-in-learning-dynamic-mechanical-systems.pdf), S). In a narrated, system-paced study, frames that replaced each other were the weakest static format ([Imhof et al. 2010](https://escholarship.org/uc/item/5jk3c9np), S, conference version of the 2012 paper).

*What a reveal supplies.* In a narrated animation, separating pauses from boundary cues showed that 2-second pauses raised scores (6.46 against 5.80 of 8) and a brief darkening at each boundary lowered mental effort, both small (ηp² ≈ .03) ([Spanjers et al. 2012](https://doi.org/10.1016/j.compedu.2011.12.024), S). A key-press reveal supplies both.

*Prior knowledge.* Segmentation helped low-prior-knowledge learners' efficiency and neither helped nor hurt stronger ones ([Spanjers et al. 2011](https://doi.org/10.1016/j.chb.2010.05.011), S). Step-wise control helped low-ability learners and hurt high-ability ones (Boucheix & Schneider, Experiment 2).

*Consequences.* The `-id` token, which removes an element from a figure (`components.md:46`), recreates the weak replacing condition. A "show all" option for advanced readers is justified.

*Comparative layouts.* Comprehension was better in stepper layouts than in scrolling ones ([Hohman et al. 2020](https://distill.pub/2020/communicating-with-interactive-articles/)).

**Colour on the active element is the cue; dimming steers the eye but teaches little on its own.**

*Signaling overall.* Signaling yields **g = 0.53 for retention and 0.33 for transfer**, with learner-paced studies at 0.53 and 0.30. That resolves the first report's open question (Schneider et al. 2018 via the [TUM Clearing House review](https://www.clearinghouse.edu.tum.de/wp-content/uploads/2018/12/CHU_KR-22_-Schneider_2017_Lernmaterial_Hervorhebungen.pdf), M\*, moderator table rebuilt from the review). Signal types differ:
- **Colour highlighting of part of a picture: 0.44 and 0.39**, the only picture signal significant for transfer.
- **Spotlight** (light on one part, the rest darkened), the closest analogue to dimming: 0.17 and 0.29, n.s., k = 7.
- **Flashing:** negative.
- **Combinations:** largest, 0.77 and 0.48.

*Text–picture correspondence.* Visual correspondence signals such as colour coding give r = .19, against .08 (n.s.) for verbal pointers like "see the figure" ([Richter et al. 2016](https://doi.org/10.1016/j.edurev.2015.12.003), M, read in the author's dissertation).

*Narrated studies.*
- Colour on the narrated element raised retention (function retention g ≈ 1.0 with the whole diagram shown) and did nothing for transfer ([Jamet et al. 2008](https://doi.org/10.1016/j.learninstruc.2007.01.011), S\*, from coded cell means in the [open meta-analysis data](https://doi.org/10.23668/psycharchives.2387)).
- A transient red highlight on the label being spoken raised transfer (d ≈ 0.71) and label mapping ([Ozcelik et al. 2010](https://users.metu.edu.tr/home401/kursat/wwwhome/CHB_1184-preprint.pdf), S, narrated).

*Dimming.* A dim-the-rest spotlight raised looks at the cued part (d ≈ 1.0), mainly in the first 22 seconds, with **no effect on comprehension or transfer** ([de Koning et al. 2010](https://repub.eur.nl/pub/17496/Proefschrift%20Bjorn%20de%20Koning_inclusief%20omslag.pdf), S, narrated-free but system-paced). An earlier study with the same animation did find gains. Cueing improved transfer only when learners were also prompted to self-explain (same thesis, chapter 5, skimmed). No study reports a dimming level.

*The template.* The template dims past text to 44 % opacity and past SVG elements to 38 % (`shared/templates/lesson.html:111`, `:257`). Applying the WCAG formula to the theme tokens gives these ratios, still to be confirmed in a browser:

| Element (`lesson.html` line) | Light mode | Dark mode | WCAG minimum |
|---|---|---|---|
| Past body text (`:111`) | **3.07:1** | **4.24:1** | 4.5:1 for text |
| Past muted text | **1.80:1** | **2.34:1** | 4.5:1 for text |
| Past SVG elements (`:257`) | **2.55:1** | **3.40:1** | 4.5:1 for labels; 3:1 for strokes |

All of these miss the 4.5:1 text minimum, and the past SVG elements also miss the 3:1 graphics minimum in light mode ([WCAG 2.2](https://www.w3.org/TR/2024/REC-WCAG22-20241212/), G).

*The fix.*
- Render past text in the `--text-muted` colour at full opacity (4.74:1 light, 7.85:1 dark), and never dim text that is already muted.
- Dim SVG strokes and fills but keep their labels at text contrast.
- Put the cue in an accent colour on the active element, with the step's caption naming it.

**Captions should add, not re-describe.**
- *Text beside or restating a figure.* With mutually dependent text and diagram, integrating the text into the figure helped. When the diagram was intelligible alone, a restating text cost study time and lowered learning: the diagram alone beat diagram plus text, integrated or not, on five of six problems ([Chandler & Sweller 1991](https://doi.org/10.1207/s1532690xci0804_2), S, read through the first author's thesis). The term "element interactivity" is not in that paper. It comes from [Sweller & Chandler 1994](https://doi.org/10.1207/s1532690xci1203_1) (S\*).
- *Words placed next to the part they describe.* This has the largest pooled effect, g = 0.63, falling to 0.26 (n.s.) when the diagram is understandable alone ([Schroeder & Cenkci 2018](https://doi.org/10.1007/s10648-018-9435-9), M\*).
- *Short restating text.* A narrative review finds short step-wise restating text helpful for novices ([Trypke et al. 2023](https://doi.org/10.3389/fpsyg.2023.1148035), S/P). That is not a contradiction once step size is fixed.

The rule that follows: a caption may name what this step adds in a short clause using the figure's own labels, then give the reason or consequence. It does not re-describe the whole figure.

Motion and control need restraint.
- **Animation.** Its advantage over static pictures is **g = 0.226** overall, 0.31 when system-paced, −0.12 under full learner control, and 0.105 (n.s.) with written text ([Berney & Bétrancourt 2016](https://doi.org/10.1016/j.compedu.2016.06.005), M). Information that disappears has to be held in working memory ([Sweller et al. 2019](https://doi.org/10.1007/s10648-019-09465-5)). The autoplay key (`lesson.html:962`, key `P` at `:1156`) turns a learner-paced page into a system-paced one, so it should go on learning grounds. WCAG does not require its removal, because the learner starts and can pause it.
- **Learner control.** Control averages a median **g = 0.05** (k = 25), 0.07 for college samples and 0.00 for academic outcomes ([Karich et al. 2014](https://doi.org/10.3102/0034654314526064), M). A narrative review locates the harm in control over sequence, selection and representation rather than pace, and finds more links go with worse learning ([Scheiter & Gerjets 2007](https://doi.org/10.1007/s10648-007-9046-3), S/P).
- **Expertise.** Expertise reversal is asymmetric: novices gain from high assistance (d = 0.505) and experts lose (d = −0.428) ([Tetzlaff et al. 2025](https://doi.org/10.1016/j.learninstruc.2025.102142), M).

The defensible default is that pace belongs to the learner, order and default depth belong to the lesson, and views that reduce content are opt-in. Calling the `V` toggle "Expertise Reversal Calibration" (`lesson-design.md:79`) still overstates it.

Seductive details cost **g = −0.33** overall, and the cost was the same under learner and system pacing (−0.40 each). It was larger on paper (−0.61) than on screen (−0.27), and for constant (−0.43) than for transient (−0.12) material ([Sundararajan & Adesope 2020](https://doi.org/10.1007/s10648-020-09522-4), M). Collapsing a drawer therefore does not license tangential content. Print expands every drawer (`lesson.html:329`), which turns optional detail into constant material on paper.

Typography, accessibility and drawing rules are the most mechanically checkable, and they now carry concrete values.

**Type size and polarity.**
- *Size and comprehension.* In an eye-tracking study, comprehension was lower at the two smallest sizes than at 18, and fixation gains flattened between 18 and 22 ([Rello et al. 2016](https://doi.org/10.1145/2858036.2858204), S; the paper's "points" are probably screen pixels on a coarser monitor, so the CSS value is approximate). That supports body prose of **at least 18 CSS px**. `.ls-prose` falls to 1.05rem at narrow widths (`lesson.html:98`), and `.ls-detail` (`:97`) and derivation glosses (`:143`) sit below 16 px.
- *Polarity.* Dark text on light gave better acuity and proofreading for younger and older adults (proofreading η² = 0.06) in a study that did not vary size ([Piepenbrock et al. 2013](https://doi.org/10.1080/00140139.2013.790485), S). The size interaction comes from a glance-legibility study. In dark surroundings, white-on-black text at the smaller size needed 122 ms against 84 ms for black-on-white. In bright surroundings polarity did not matter ([Dobres et al. 2017](https://jdobr.es/pdf/Dobres-etal-2017-Ambient.pdf), S).
- *Label size.* Raise the 12 px diagram labels (`lesson.html:180`) to at least 14 px in both modes. By contrast ratio they are weaker in light mode.
- *Line length.* The 55–75-character target with an 80-character ceiling remains a design default. WCAG SC 1.4.8 is Level AAA and asks only for a mechanism, not a layout.

**WCAG failures in the template** ([WCAG 2.2](https://www.w3.org/TR/2024/REC-WCAG22-20241212/), G):
- **Shortcuts (Level A).** Twelve single-letter shortcuts are bound globally with no off switch (`lesson.html:1150-1163`, `shared/templates/core.js:445`), which fails SC 2.1.4.
- **Drawings (Level A).** `viz.js` emits SVG with no role, title or description (`shared/templates/viz.js:24`), so the core content fails SC 1.1.1 and 1.3.1.
- **Faint grey text.** `--text-faint` (`theme.css:24`) gives 2.52:1 in light and 4.18:1 in dark mode. It is used for option letters (`lesson.html:650`), source locators (`base.css:141`) and hints (`lesson.html:69`, `:87`).
- **Green as text.** `--good` used as text is 3.30:1 (`lesson.html:132`).
- **Step dots.** The dots are 9 px targets about 15 px apart with a 1.48:1 border (`lesson.html:80-82`).
- **Right and wrong colours.** The two marks differ only by red and green hue (1.47:1 against each other, `lesson.html:221-222`). [Wong 2011](https://doi.org/10.1038/nmeth.1618) warns against exactly this pair.

**Arabic text** ([ALREQ](https://www.w3.org/TR/2025/DNOTE-alreq-20251002/), G; a W3C Group Draft Note, not a standard):
- Moving joined Arabic letters apart "creates undesirable results". The letter-spacing reset (`base.css:262`) is therefore right.
- Justifying by inter-word space alone produces rivers, so lesson prose should never be justified.
- Digit families are regional. Keep European digits in maths, code and plots, and do not mix families in one lesson.
- SVG is forced left-to-right (`lesson.html:151`), so an Arabic label that ends in punctuation needs its own text direction.

**Drawing rules.**
- *Crossings and bends.* Edge crossings dominate graph readability (errors 0.80 against 0.29, time 140 s against 66 s). Bends and symmetry matter less, and orthogonality and edge angles not at all ([Purchase 1997](https://doi.org/10.1007/3-540-63938-1_67), S).
- *Marks and layout.* Use arrows for one-way relations, lines for symmetric ones and boxes for groups; up means more; bars are for categories and lines for continuous variables. Cycles read clockwise from 12 o'clock ([Tversky 2011](https://doi.org/10.1111/j.1756-8765.2010.01113.x), S/P).
- *Quantities.* Encode quantities by position on a common scale rather than by area or angle ([Heer & Bostock 2010](https://homes.cs.washington.edu/~jheer/files/2010-MTurk-CHI.pdf), S, replicating Cleveland & McGill).

## Learner activity still adds more than further explanation, under tighter conditions

**Interpolated checks.** The interpolated check remains the best-supported element. Classroom quizzing improves learning by **g = 0.50**, 0.49 at university level ([Yang et al. 2021](https://doi.org/10.1037/bul0000309), M). Two conditions are disputed:
- *Feedback.* Yang finds 0.54 with feedback against 0.37 without. An earlier meta-analysis finds 0.63 against 0.60, but its "no feedback" controls usually saw the material again ([Adesope et al. 2017](https://doi.org/10.3102/0034654316689306), M).
- *Repetition.* Yang finds 0.44 tested once against 0.60 twice. Adesope finds 0.70 for one test against 0.51 for two or more, between studies.

**Timing of the final test.** Timing matters more than either condition. Restudy beat testing on a five-minute test and lost at two to seven days (d = 0.83–1.26) ([Roediger & Karpicke 2006](https://doi.org/10.1111/j.1467-9280.2006.01693.x), S). An evaluation of a lesson with more retrieval and less rereading therefore needs a delayed post-test, or it may show the better lesson as worse.

**Forward benefit and spacing.** The claim that a check boosts learning of the *next* segment is weaker than the first report implied. The standard segment design gives g = 0.75 uncorrected, but 0.52 or −0.08 under two bias corrections. Item-by-item interleaving of retrieval with new learning on the same cue gives −0.56 ([Boustani & Shanks 2022](https://doi.org/10.1525/collabra.31996), M, a re-analysis of the unread Chan et al. 2018 data). Switching between retrieval and new paired associates went from **d = +0.83** with no switches to **−1.03** with 39 switches ([Davis et al. 2017](https://dr.lib.iastate.edu/server/api/core/bitstreams/9fffb3f8-a405-429e-9fdf-c9ea6a8ab603/content), S, word-pair materials). The lecture studies that anchor the cadence used about 5.5-minute video segments with open recall questions and no feedback ([Szpunar et al. 2013](https://doi.org/10.1073/pnas.1221764110), S). The rule follows: check after a coherent chunk, never after each new item, with no slide-count floor.

**Feedback type carries the benefit to transfer.** In computer-based learning:

| Feedback type | Effect |
|---|---|
| Elaborated | **0.49** |
| Correct answer only | 0.33 |
| Right or wrong only | 0.05 |
| Elaborated against correct answer, direct comparisons (k = 23) | **0.39** [0.20, 0.60], 90 % CI |
| On higher-order outcomes | 0.63 |
| With praise added | Effects fall |

Source: [Van der Kleij et al. 2015](https://doi.org/10.3102/0034654314564881), M.

For learning from text, the elaborated-against-correct-answer difference was not significant ([Swart et al. 2019](https://doi.org/10.1016/j.edurev.2019.100296), M). That is a real conflict, resolved here by the transfer evidence. Explanation feedback improved new inference questions where correct-answer feedback did not ([Butler et al. 2013](https://scholars.duke.edu/publication/746629), S), and transfer from testing needs high initial accuracy, elaborated practice and congruent formats ([Pan & Rickard 2018](https://sc-pan.github.io/pdf/PR_2018.pdf), M). "Test transfer, never rote recall" (`lesson-design.md:75-76`) still needs a near item first.

**Item construction.**
- *Options.* The guidelines support three options (a key and two plausible distractors), "none of the above" only as a distractor, never as the key, and no "all of the above". The rule against a longest correct option is consensus, not evidence ([Haladyna et al. 2002](https://doi.org/10.1207/S15324818AME1503_5), G/P). A synthesis of distractor research agrees on a key plus two distractors ([Gierl et al. 2017](https://doi.org/10.3102/0034654317726529), M).
- *Generated items.* GPT-4 items for a physiology course had implausible distractors in 60 % of cases, factual errors in 22 %, and no item at application level ([Camarata et al. 2025](https://doi.org/10.1152/advan.00106.2024), S).
- *What selection does.* Choosing among options is an "active", not a constructive, response ([Chi & Wylie 2014](https://doi.org/10.1080/00461520.2014.965823), I/P). That is why `recall` (produce, predict, explain) and `check` (select, with feedback) serve different functions.

**The opening should be a question the learner answers, with no answer shown yet.**

*Pre-questions.* They help the content they target (**g = 0.54**) and nothing else (0.04), and they work when a guess is required (0.65 against 0.22) ([St. Hilaire et al. 2024](https://doi.org/10.3758/s13423-023-02353-8), M).

*Objectives and pretest feedback.* In the full paper of the lab study the first report cited ([Sana et al. 2020](https://doi.org/10.1187/cbe.19-11-0257), S; system-paced five-minute passages):
- Objectives before a passage helped (d = 0.49 against none).
- Posing them as pretest questions helped more (d = 0.84 against objective statements).
- **Immediate correct-answer feedback on the pretest lowered final scores** (d = 0.64 for multiple choice, 0.43 for short answer).

Other conditions found in the full texts:
- A narrative review notes large effects in some studies that gave feedback plus the passage, so "no reveal at the opening" is the safe choice, not a proven necessity. It also finds the effect is strongest for discrete content stated in one place ([Pan & Carpenter 2023](https://doi.org/10.1007/s10648-023-09814-5), S/P).
- Pre-testing effects run g = 0.34–0.44 with no sign of publication bias, and a lag between test and learning reportedly removes them (Boustani & Shanks 2022).
- The classroom null result on objectives concerns rewording syllabus objectives in non-randomised semester cohorts of 16 to 29 students ([Mitchell & Manzo 2018](https://doi.org/10.1080/15512169.2018.1433542)), so it says nothing about lesson objectives.
- Advance organisers are small and old evidence: Δ ≈ 0.21, written ones 0.17 ([Luiten et al. 1980](https://doi.org/10.3102/00028312017002211), M). A larger 0.66 for long-term retention is known only second-hand, with concrete and illustrated organisers doing better than abstract written ones ([Stone 1983](https://doi.org/10.1080/00220973.1983.11011862), M\*).

*Problem-first designs.* They average **0.36 on conceptual and transfer outcomes and −0.03 on procedures**, and 0.56 when instruction builds on student solutions against 0.20 otherwise ([Sinha & Kapur 2021](https://doi.org/10.3102/00346543211019105), M). They need contrasting cases or instruction that works with the learner's own solutions, and an own attempt beats evaluating designed errors ([Loibl et al. 2017](https://doi.org/10.1007/s10648-016-9379-x), S/P). A fixed page can offer one attemptable opening problem for conceptual goals and return to it. It cannot build on what each learner wrote.

**Worked examples help novices, and the add-on gains come from generation, not from more provided explanation.**

*Worked examples in mathematics.* g = 0.48 [0.36, 0.60], 0.44 after trim-and-fill, with I² = 93.7 % ([Barbieri et al. 2023](https://doi.org/10.1007/s10648-023-09745-1), M). Self-explanation prompts were a negative moderator **between studies** (β = −0.24), and correct-only example sets a positive one (+0.26). Fading, example–problem pairs and postsecondary samples were not analysed, so that paper cannot settle whether to fade.

*Self-explanation prompts.* g = 0.55 overall and 0.61 for undergraduates. Multiple-choice self-explanation prompts were not reliably effective (0.24, two studies) ([Bisra et al. 2018](https://doi.org/10.1007/s10648-018-9434-x), M).

*Provided explanations.* d = **0.16** [0.03, 0.30], 90 % CI, and no better than prompts (−0.01) ([Wittwer & Renkl 2010](https://doi.org/10.1007/s10648-010-9136-5), M). Learners rate such explanations as helpful without learning more from them ([Wittwer & Renkl 2008](https://doi.org/10.1080/00461520701756420), S/P).

*Sub-goal labels.* They helped in two programming studies ([Margulieux et al. 2012](https://doi.org/10.1145/2361276.2361291), S). A later study found no main effect, and given labels plus isomorphic practice was the worst cell ([Morrison et al. 2015](https://doi.org/10.1145/2787622.2787744), S).

*Fading.* Fading the last worked-out steps helps near transfer ([Atkinson et al. 2003](https://doi.org/10.1037/0022-0663.95.4.774), S).

*The AI tutor that beat active learning.* Its pedagogy came from three places ([Kestin et al. 2025](https://doi.org/10.1038/s41598-025-97652-6), S, supplement read in full):
- a short prompt requiring "one step at a time" and an attempt before answers;
- an instructor-written solution embedded for each question;
- a platform that enforced the order of problem parts.

The cheap upgrade is content: one or two prompts at pivotal steps, `why` on rows where a principle is applied, and a learner turn after a worked example of the same kind.

**One example is not enough for transfer, and the evidence is about linking, not stage counts.**

*Comparison of cases.* Comparing two cases beats sequential study of the same cases by **d = 0.37** [0.31, 0.44], against 0.50 pooled over all controls ([Alfieri et al. 2013](https://doi.org/10.1080/00461520.2013.775712), M). Moderators:
- Looking for similarities beats similarities plus differences (0.68 against 0.28).
- Stating the principle after the comparison reached 1.18, but in one paper. Stating it before (0.37) was no better than not stating it (0.47).
- The effect fell from 0.57 on an immediate test to 0.22 the next day.

*Variability and consistency.* Less experienced learners did better with low variability, in two small experiments with pre-university adults ([Likourezos et al. 2019](https://doi.org/10.1007/s10648-019-09462-8), S). When an example and a stated rule disagree, learners follow the example, and irrelevant perceptual detail is learned in place of the concept ([Weinstein et al. 2018](https://doi.org/10.1186/s41235-017-0087-y), S/P). Analogies work when the source is visible, aligned and shown at the same time ([Richland & Simms 2015](https://doi.org/10.1002/wcs.1336), S/P).

*Concreteness fading.*
- The case for a fixed concrete-to-formal order rests on a narrative review that stresses linking the stages as "mutual referents" ([Fyfe et al. 2014](https://doi.org/10.1007/s10648-014-9249-3), S/P) and a conceptual analysis with no data ([Kokkonen & Schalk 2021](https://doi.org/10.1007/s10648-020-09581-7), I/P).
- One classroom study in grade 5 found concrete-only beat fading (g = 1.08), which it attributed to weak linking between stages (Jaakkola & Veermans 2018, S).
- With children, concrete-to-symbolic order beat the reverse with explicit linking ([Fyfe et al. 2015](https://doi.org/10.1016/j.learninstruc.2014.10.004), S\*).

The supported rule is a second, surface-different case shown side by side with the first, with similarities asked for first and the principle stated after. Each part of the concrete case reappears with the same label in the formal statement.

**Analogies and pitfalls need structure because generated ones go wrong.**

*Generated analogies.* Of 30 GPT-4o analogies for high-school concepts, **16 were fully correct**. A correct but incomplete analogy produced a misconception on one test item, and learners' confidence rose without their accuracy ([Shao et al. 2025](https://doi.org/10.1145/3706598.3714313), S). The `intuition` drawer, now "strongly recommended" (`lesson-design.md:40`), should be opt-in until a reviewer checks the mapping. It should name one aspect, map each source element to exactly one target element, and state where the analogy stops.

*Refutation text.* Refutation runs g = **0.37** overall and **0.41–0.43** for college samples, with no text or reader moderator ([Danielson et al. 2024](https://doi.org/10.1080/00461520.2024.2365628), M, text-only studies). Its 95 % prediction interval runs from −0.53 to 1.26. The subgroup closest to a self-paced page, not embedded in a course and with no authority present, is 0.24 and n.s. (k = 4). A review supports refuting one discrete belief and showing the correct case first, the latter from one study ([Tippett 2010](https://doi.org/10.1007/s10763-010-9203-x), S/P).

*Erroneous examples.*
- With learners using a tutoring system, erroneous examples gave d = 0.22 (n.s.) immediately and 0.33 a week later ([McLaren et al. 2015](https://doi.org/10.1007/s40593-015-0064-x), S).
- Incorrect examples whose error was flagged by the system, followed by "what was done" and "why it is wrong", improved conceptual knowledge (72 % against 53 % correct-only in one experiment) and not procedures ([Booth et al. 2013](https://files.eric.ed.gov/fulltext/ED543090.pdf), S).
- Low-prior-knowledge learners benefited from errors only when the errors were highlighted ([Große & Renkl 2007, via Dieterich et al. 2025](https://doi.org/10.1007/s10648-025-10071-x), S\*).

The `pitfall` becomes a three-part refutation: the wrong belief, an explicit "this is not right", and the correct explanation with its reason. The error is flagged, the learner is asked why it fails, and where the opening guess was predictably wrong, that guess is the belief refuted.

*Linking and closing.* Explicit connectives matter: cohesion explained most of the advantage of expert explanations for novices ([Lachner & Nückles 2015](https://doi.org/10.1037/xap0000038), S). A closing `summary` still has no direct evidence. The supported closing act is a cumulative retrieval item, with the summary after it.

## LLM lessons fail by omission and wrong specifics, and both need checking

**Benchmarks agree that the failures are omission and wrong specifics, not appearance.**
- Missing content caused **66.3 %** of content errors ([SlidesGen-Bench](https://arxiv.org/abs/2601.09487)). The best system scored 45.1 of 100 on fidelity to the source ([PresentBench](https://arxiv.org/abs/2603.07244)).
- In book-length summarisation, 52–85 % of summaries omitted key content and the end of the source was over-weighted. Faithfulness did not decline by output position ([FABLES](https://arxiv.org/abs/2404.01261), S).
- For current models on slides, **36 % of slides had hard violations** before repair, and factual content was reopened most often ([ReDeck](https://arxiv.org/abs/2609.00194), S). Feeding back DOM text beat feeding back screenshots. Open-ended self-critique in natural language lowered fidelity (80.4 to 76.8), and repairing step by step beat batching. A DOM check agreed with a model judge 92 % of the time, at about $1.74 per deck.
- In chart generation, a browser layout check was 100 % accurate where a vision model was unusable. Layout defects ran at 12–21 % and wrong data at 11–20 %, and a judge given measured facts rose from 92 % to 99 % accuracy ([VisEval](https://arxiv.org/abs/2407.00981), S).
- Strict critics trimmed content in poster generation ([Paper2Poster](https://arxiv.org/abs/2505.21497), S).
- The skill's schema and outline are the design choices ablations reward ([PPTAgent](https://arxiv.org/abs/2501.03936)).

**SLATE, now read in full, is the only study with human learning from generated self-study decks.** Its result should be stated without the gloss the first report gave it ([Wu et al. 2026](https://arxiv.org/abs/2609.06212), S, preprint).
- *Correlations.* Across ten generator systems, a three-model judge panel's pedagogy score correlated with a vision-language learner model's gain at ρ = 0.72 and its content-validity score at 0.38 (n.s.). Visual-aid completeness, table count and exercise inclusion correlated as strongly (0.83–0.89). Without the two systems that produced truncated decks, pedagogy falls to 0.48.
- *Error injection.* In controlled error injection, one altered central rule cut gain from +3.5 to +1.0 and far transfer from 7.5 to 3.0, matching the harm of removing worked examples.
- *Human pilot.* A 30-person human pilot reproduced the ranking of three systems: Opus 4.7 +15.6 points, Sonnet 4.6 +11.8, and Gemini 3.1 Pro **−2.7**. It did not test pedagogy against content.
- *Format mismatch.* In one case, worked examples in a decomposed notation the test did not use produced −30 points.
- *Judges.* Model judges agreed with humans at r = 0.69 on pedagogy and 0.51 on practice quality, and over-credited surface structure.
- *Caveats.* The human-pilot reporting has internal inconsistencies, and two of the three judges are also generators under test.

What SLATE supports is doing three things at once: verifying content, teaching actively, and checking that required parts are present.

**The validator is blind to the commonest defect.** It checks only that `src` begins with a listed source id, as a warning (`validate.py:563-564`). Citations that look right are weak evidence of support: only 51.5 % of sentences in generative search were fully supported by their citations ([Liu et al. 2023](https://arxiv.org/abs/2304.09848)). Anthropic's own advice is to extract quotes first and retract claims without one ([Reduce hallucinations](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations)).

`ALS extract --module` already writes page-numbered text, so four deterministic checks are cheap, and they should run on every build:
- Resolve each locator to a real page.
- Fuzzy-match `quote` and `given` against the cited pages.
- Warn on numbers found nowhere on the cited pages.
- Require a coverage ledger in which every page in the declared range is used or skipped with a reason.

The ledger should also flag lessons whose cited pages cluster at the end of the range, the bias FABLES found.

**Numbers and methods fail more often than arithmetic.**
- *Without the answer supplied.* GPT-4 was fully correct on 51 % of high-school problems. Logical errors were 42 % against 8 % arithmetic. Unrestricted access lowered later exam scores by 17 %, and students misjudged how much they had learned ([Bastani et al. 2025](https://doi.org/10.1073/pnas.2422633122), S).
- *With the answer supplied.* GPT-4 explanations were valid in 94–96 % of cases ([Wang et al. 2023](https://par.nsf.gov/biblio/10451149), S).
- *Hints.* 32 % of generated hints were wrong, and ten-sample self-consistency left 13 % errors in statistics ([Pardos & Bhandari 2024](https://doi.org/10.1371/journal.pone.0304013), S).

These are older models in tutoring settings. The remedy is to follow the source's worked method when it has one and compute every number in Python. Code alone addresses only the smaller, arithmetic share.

**Flaw detection for quiz items should be linted only where it is reliable.**
- *Rule-based detection.* A rule-based toolkit reached 94.13 % accuracy on 5,149 classifications, about one point above a detector that flags nothing ([Moore et al. 2024](https://arxiv.org/abs/2405.20529), S). Per-flaw F1 is what matters: at least 0.83 for structural flaws (longest option 0.92, negative wording 0.83, all/none of the above 0.92/0.96, true/false 0.96). Judgement flaws scored below 0.45, and "more than one correct answer" 0.26.
- *Generated items.* GPT-4 produced more than one correct answer in 4.9 % of items ([Doughty et al. 2024](https://arxiv.org/abs/2312.03173)).

So the validator should error only on structural facts, warn on the reliable heuristics, and leave plausibility and correctness of options to a reviewer.

**The reviewer must bring information the author lacks.**

*Review configurations, from full texts of both preprints:*
- A fresh-context review found 28.6 % of planted errors (F1) against 27.1 % for self-review, n.s.
- A second review pass in the authoring context was significantly worse (21.7 %) ([Song 2026a](https://arxiv.org/abs/2603.12123), S, version 2).
- Pairing a same-model and a different-model reviewer reached 56.7 % against 42.7 % for two same-model fresh reviews, but was not significantly better than two top-tier second-model reviews (+4.1 points). A lightweight second model was no better than self-review ([Song 2026b](https://arxiv.org/abs/2610.01471), S, version 2).

*Human raters do not supply reliability either:*
- Human raters of tutoring agreed at α = 0.33–0.36 ([Jurenka et al. 2024](https://arxiv.org/abs/2407.12687)).
- Single raters on a nine-dimension quality instrument reached ICC 0.13–0.55, rising to 0.60–0.92 only when ten were averaged. Content accuracy was among the least reliable items without subject expertise ([Vargo et al. 2003](https://www.sfu.ca/~jcnesbit/articles/VargoNesbit2003.pdf), S).
- Most rubric studies did not reach 70 % exact agreement ([Jonsson & Svingby 2007](https://doi.org/10.1016/j.edurev.2007.05.002), M\*, via the first author's later papers).
- Experts predicted novices would need 12.9 minutes for a task that took a median of 33, and debiasing prompts did not help them ([Hinds 1999](https://doi.org/10.1037/1076-898X.5.2.205), S).

*What these results support:*
- Compute what can be computed.
- Give a reviewer the built lesson, the cited source pages and the validator output, plus a short list of binary items that each require a quoted line.
- Treat its findings as advisory.
- Get difficulty judgements from novice-like probes, not from the author.

## The SOP's loop is sound; its numbers are invented and several citations miss

The SOP (`research_notes/Visual lesson skill research/_input-slide-design-sop.md`) is a protocol for a live talk with speaker notes. Its sequence of concrete problem, map, stepwise build and check matches the small-steps-then-check pattern in classroom research ([Rosenshine 2012](https://www.aft.org/sites/default/files/Rosenshine.pdf)). That sequence has never been tested as a package in self-paced material.

The retry traced its numbers.
- **No per-slide figure from Alley.** Alley's own guidance, read in the author's book-derived checklist, gives no per-slide word figure. It limits text blocks to two lines and asks that the audience read **no more than 20 projected words per minute** ([AE checklist](https://writing.engr.psu.edu/AE_checklist.pdf), P).
- **"40 to 45 words per slide"** is a technical-writing handbook's rule, which Alley's group cites as conventional advice and argues against ([Alley et al. 2010](https://peer.asee.org/projected-words-per-minute-a-window-into-the-potential-effectiveness-of-presentation-slides.pdf)).
- **"33–43 words"** is what the group measured on the ordinary bullet slides it criticised ([Garner et al. 2009](https://writing.engr.psu.edu/ae_psychology.pdf)).
- **No 50 % visual or white-space rule** appears in the 2005 article, the 2009 analysis, the checklist, the template or the 2010 paper. The book chapter itself remains unread.

| # | SOP claim or rule | Verdict | Evidence and strength | What it becomes in the skill |
|---|---|---|---|---|
| 1 | One terminal objective phrased as predict, trace or diagnose | Adapt | No test of one against several (N). Objectives helped d = 0.49; posed as pretest questions d = 0.84 against statements (S, lab, system-paced) ([Sana et al. 2020](https://doi.org/10.1187/cbe.19-11-0257)). The classroom null result concerns syllabus objectives | One objectives slide; each objective mirrored by the opening question or a later check |
| 2 | A map of at most four pillars, re-shown with the current one highlighted | Adapt | Organisers small: Δ ≈ 0.21, written 0.17 (M) ([Luiten et al. 1980](https://doi.org/10.3102/00028312017002211)). Outline signaling d = 0.74 from one study (S). "Four" is working-memory reasoning (P) | One map; section signposts; no re-shows on organiser evidence |
| 3 | Cut everything that does not serve the objective | Adopt | Seductive details g = −0.33; self-pacing does not protect (−0.40 both) (M) ([Sundararajan & Adesope 2020](https://doi.org/10.1007/s10648-020-09522-4)) | Optional depth in drawers, and drawers stay relevant; print expands them |
| 4 | One persistent toy example; never switch (cited to Merrill's "problem progression") | Adapt | Misattributed: Merrill prescribes varied, compared problems ([Merrill 2002](https://mdavidmerrill.wordpress.com/wp-content/uploads/2019/04/firstprinciplesbymerrill.pdf)). Comparison d = 0.37 against sequential (M); low variability for novices (S) | One running example; a second, surface-different case side by side; structural variation in the transfer item |
| 5 | Anchor slide with zero jargon | Adapt | Pre-question with a guess (M); no answer shown at the opening (S). The absolute ban has no source (N) | Opening `recall` or `check` on the running example, answered later in the same section |
| 6 | Progressive diffing: exactly one new element per slide | Adapt | Cumulative steps beat replacing ones, d ≈ 1.0 (S, learner-paced, written text). Mayer & Moreno do report segmenting, from one study with one or two sentences per click; the element-interactivity rationale cited to Chandler & Sweller 1991 is the misattribution (the term is from 1994). "Exactly one" has no source (N) | One logical component or one to two sentences per press; never remove an earlier part; complete figure at the end |
| 7 | A check per 3–5 build slides; answer on the next slide; "dramatically outperforms" | Adapt | Backward testing effect g = 0.50 (M); the forward boost is uncertain after bias correction (M); item-by-item switching impairs (S). Answer-only feedback is the weak form (0.33 against 0.49) | Check after a coherent chunk; feedback explains each option; near item before far |
| 8 | Toy-to-real order of intuition, visual, formalism, frontier (cited to pre-training) | Adapt | Wrong principle cited. Order evidence conflicts and is mostly from children (S); linking is the active ingredient (S/P) | Shared labels across representations; formal-first allowed when the notation is familiar; "frontier" stays inside the source in strict mode |
| 9 | Identical colour coding from variable to diagram | Adopt | Colour is the one picture signal significant for transfer, g = 0.39 (M\*); visual correspondence r = .19 against verbal .08 (M); colour raised retention, not transfer, in a narrated study (S\*) | Same colour for a symbol in formula, caption and drawing; two to four colours; always with a label; strongest on the active step |
| 10 | One idea per 60–90 seconds | Reject the timing | Author experience (P) ([Naegle 2021](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1009554)); dwell time belongs to the reader | "One idea per step" only |
| 11 | 35–45 words per slide, average at most 40, hard fail above 65 | Reject | No source (N). Alley's rule is a rate, at most 20 projected words per minute (P); 33–43 words was the criticised common practice ([Garner et al. 2009](https://writing.engr.psu.edu/ae_psychology.pdf)); the experiment's control slides averaged 41.5 words and the treatment 21.2, with narration ([Garner & Alley 2013](https://www.ijee.ie/articles/Vol29-6/23_ijee2791ns.pdf)). Read-alone decks: 100 words concise, 250 dense (P) | No word ceiling; cap structure: line length, items per list, one idea per block |
| 12 | Bullets of at most six words; no paragraphs | Reject | Folklore ([Manner of Speaking](https://mannerofspeaking.org/?p=2518)). The working-memory rule is about four items and two lines per bullet (P) ([Kosslyn et al. 2012](https://www.frontiersin.org/articles/10.3389/fpsyg.2012.00230/full)); read-alone guidance asks for full sentences (P) | Full sentences |
| 13 | At least 50 % visual or white space (cited to Alley 2013); fail if over 20 % of slides are text-only | Reject | Absent from every Alley-group source read; the only area figure is the description of PowerPoint's 60 % default text box (Garner et al. 2009). The book chapter is unread | A text-only slide is legitimate for definitions, quotes and proofs |
| 14 | Jargon gate: never show a term before its visual demonstration (cited to pre-training) | Adapt | Pre-training says the opposite: teach part names and characteristics first, d = 1.00 from three studies (S, narrated) ([Mayer & Moreno 2003](https://doi.org/10.1207/S15326985EP3801_6)); isolated parts first helped novices only on high-interactivity material ([Pollock et al. 2002](https://doi.org/10.1016/S0959-4752(01)00016-0), S, via thesis) | Define each term at first use, next to what it refers to |
| 15 | "Dual coding": visuals on the slide, narrative only in speaker notes | Reject | Misattributed: dual coding is a theory of representation ([Clark & Paivio 1991](https://clark.faculty.uwinnipeg.ca/Clark/Publications/1991-Clark&Paivio-DCT&Educ.pdf)). The modality advantage is about zero under learner pacing (M) ([Wang et al. 2016](https://doi.org/10.3724/SP.J.1042.2016.00335)) | Words on the page next to the visual; `notes` never hold essential prose |
| 16 | Insert a 60-second live visualiser for dynamic concepts | Adapt | Animation g = 0.226, −0.12 under full learner control (M); integrated static frames matched animation under learner pacing (S); "60 seconds" has no source | Learner-stepped state changes inside the slide |
| 17 | Experts cannot judge clarity (cited to expertise reversal) | Adopt the practice, fix the citation | Expertise reversal concerns learners ([Kalyuga et al. 2003](https://ro.uow.edu.au/edupapers/136)). The reviewer bias is expert blind spot ([Nathan & Petrosino 2003](https://core.ac.uk/display/79899049), S) and the curse of expertise: experts predicted 39 % of actual novice time, and debiasing failed ([Hinds 1999](https://doi.org/10.1037/1076-898X.5.2.205), S) | Mechanical checks and novice-like probes ahead of impressions |
| 18 | Mechanical telemetry: word density, visual ratio, diff rate, check cadence, jargon before context | Adapt two, reject two | Countable rule violations reach inter-rater agreement 0.88–0.98 (S) ([Kosslyn et al. 2012](https://www.frontiersin.org/articles/10.3389/fpsyg.2012.00230/full)); the thresholds are invented | Keep long-gap and term-before-definition as warnings; add an edge-crossing count; drop word density and area ratio |
| 19 | Reverse dependency trace: every symbol defined earlier | Adopt | No named literature (P); a sensible prerequisite check | Extend the hidden-depth closure check to all visible slides |
| 20 | Three-second squint test, worth scored points | Reject as a scored item | Unscientific heuristic; the three-second figure traces to a practitioner book (P) | Optional reviewer question at most |
| 21 | Split test: slides must be incomplete without narration | Reject; invert | Redundancy arises when one source is intelligible alone (S) ([Chandler & Sweller 1991](https://doi.org/10.1207/s1532690xci0804_2)); read-alone decks must stand alone (P) | The lesson is complete when read alone; explanation names the labels in the visual |
| 22 | Toy-example continuity audit | Adapt | Follows row 4 | Build phase only |
| 23 | Analogies simplify scale, never invert mechanism; state where the toy model breaks | Adopt | About half of generated analogies had an error; an incomplete one created a misconception (S) ([Shao et al. 2025](https://doi.org/10.1145/3706598.3714313)) | `intuition` maps one aspect one-to-one and states its limit; reviewed before shipping |
| 24 | Up-to-date primitives | Adapt | Expert practice (P) | The lecturer's material governs; a newer convention goes in a badged `bridge` |
| 25 | 100-point scorecard; ship at 85 | Reject | Unvalidated weights. Single-rater ICC 0.13–0.55 ([Vargo et al. 2003](https://www.sfu.ca/~jcnesbit/articles/VargoNesbit2003.pdf), S); most rubric studies under 70 % agreement (M\*); analytic scoring more consistent | Must-pass binary gates plus an item profile; no compensatory total |

## Anthropic's guidance: load less, keep invariants early and in code, measure triggering and output

**Loading.** A skill loads in three stages: name and description always, the body when triggered, and bundled files only when read or run ([Agent Skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)). The full Claude Code page adds the numbers that matter for this plugin ([Extend Claude with skills](https://code.claude.com/docs/en/skills), G):
- **Listing.** The combined `description` and `when_to_use` text is truncated at **1,536 characters** in the listing. The listing budget is 1 % of the context window, and descriptions of the least-invoked skills are dropped first. `skillOverrides` cannot demote skills from marketplace-installed plugins, so this plugin controls its own listing cost.
- **Persistence.** The rendered `SKILL.md` stays in context as one message across turns.
- **Compaction.** After compaction, Claude Code re-attaches "the most recent invocation of each skill", keeping "the first 5,000 tokens of each", from "a combined budget of 25,000 tokens". The pool is filled newest first, "so older skills can be dropped entirely". Reference files read with a file tool are ordinary history and are not re-attached.
- **Description limit.** The 1,024-character limit belongs to the spec, the Skills API and claude.ai ([Skills API guide](https://platform.claude.com/docs/en/build-with-claude/skills-guide)). Keeping it gives portability, not compliance.

**Density and duplication.** The skill passes every hard limit. Its problems are density and duplication.
- *Forced reading.* `SKILL.md:12-15` forces three references, 33,561 characters, to be read on top of a 12,062-character body, an estimated 11,500 to 13,000 tokens by character count.
- *Duplication.* The build-gate list exists three times (`SKILL.md:94-101`, `lesson-design.md:143-165`, and the validator). The decorative-flowchart rule appears six times, and the grounding rules twice.
- *What survives compaction.* Rules that must survive a long session belong in the first part of `SKILL.md`. Everything else should be pointed to conditionally, "so Claude knows what each file contains and when to load it".
- *Description.* The description (`SKILL.md:3`) uses 1,009 characters and spends about half on a feature list.

**Wording.** Two Anthropic positions need reconciling. The prompting guides say a rule with its reason generalises better, and emphasis and absolutes now cause over-application ([Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)). The skills page says to "State what to do rather than narrating how or why". Both hold if each reason is one clause and named theory goes.

The four files use "never" 28 times, and three prohibitions on `flow` (`components.md:12`, `:109`; `lesson-design.md:69`) sit beside a subject pattern that recommends `flow` (`lesson-design.md:198`). "Fix every error and warning until exit code is 0 cleanly" (`SKILL.md:100-101`) makes heuristic warnings mandatory. Anthropic now ships an audit for exactly this: `/claude-api prompt-audit` flags "instructions written for older models … and propose[s] fixes as a diff". It is a cheap first pass before manual rewording.

**Plugin features.**
- *`${CLAUDE_PLUGIN_ROOT}`.* It is substituted in plugin skill bodies "including resources shared between the plugin's skills". That is exactly the `ALS` path (`SKILL.md:11`); `${CLAUDE_SKILL_DIR}` would point at the skill's own folder.
- *`allowed-tools`.* The same variable in an `allowed-tools` rule lets the build script run without a permission prompt. The grant ends when the user sends the next message, so it covers the build loop only inside one turn.
- *Fields not to adopt.* `model` applies only when the user types `/name`, and `effort` only for the current turn, so neither can pin an Opus-class configuration for a multi-turn lesson. `context: fork` drops the conversation, which this skill needs for its clarifying question, although it suits a separate reviewer. Dynamic context injection aborts the whole skill when a command fails.
- *Portability.* The skill cannot run outside a plugin anyway: the Skills API copies only the skill folder, so `../../shared/scripts/als.py` would not exist there.

**Scripts.** The page on scripts asks for non-interactive scripts, `--help` as the interface, data on stdout and diagnostics on stderr ([Using scripts in skills](https://agentskills.io/skill-creation/using-scripts.md), G). `ALS` meets the first two. It prints build warnings on stdout (`shared/scripts/als.py:132-137`).

**Triggering is measurable and responds little to wording.** A pre-registered test used 26 public skills, 104 prompts and three runs each on three models ([Romanov 2026](https://towardsdatascience.com/a-session-start-hook-raised-claude-code-skill-firing-from-15-to-62/), S):
- **Indirect requests** fired the target in **0 % (Haiku 5.5), 19 % (Sonnet 5.5) and 27 % (Opus 5.5)** of runs.
- **Direct requests** fired it in 8 %, 58 % and 79 %.
- **A "pushy" description sentence** added 5.2 points, missing the author's own bar.
- **A forcing session-start hook** raised the pooled indirect rate to 62 %. It also raised wrong-neighbour loads on near-misses from 43 to 75 of 324 runs.
- **Near-misses** never fired their own target.

An earlier forced-evaluation hook reached 84 % against 20 % for a simple hook, but in five prompts on Haiku 4.5 through synthetic API calls, which the author later qualified ([Spence 2025](https://scottspence.com/posts/how-to-make-claude-code-skills-activate-reliably), P). The figures of 55 % and 50 % the first report quoted come from a second post that remains unread.

For Opus-class users the practical reading is that the slash command and explicit naming matter more than description polish. A forcing hook would run in every session where the plugin is enabled, including non-study work. The plugin's own `SessionStart` hook already prints only when a study workspace exists (`hooks/session_start.py:18`). A plain one-line hint there is the variant worth testing.

**Evaluation.** Evaluation is where the skill is thinnest, and it now has ready-made tools.
- *Version comparison.* skill-creator offers a blind A/B "Version comparison" between two versions of a skill, plus a benchmark of pass rate, time and tokens with and without it. Its cases live in `evals/evals.json` inside the skill directory.
- *Trigger tests.* `claude plugin eval` runs prompts with and without the plugin and exits non-zero below a threshold. Its "formats aren't interchangeable" with skill-creator's.
- *Current state.* The repository's `evals/triggers.json` holds three positives and one negative for this skill (`evals/triggers.json:16-19`).
- *Model tiers.* No supplied Anthropic page gives authoring advice per model tier. The only tier-specific measurement is Romanov's, which argues for running every eval on each tier the plugin's users have.

## Where the sources disagree

The sources contradict one another on these points, or the notes read them differently. Each is listed with how this report treats it.

| Topic | One position | The other position | Treatment here |
|---|---|---|---|
| Self-explanation prompts in worked examples | g = 0.55 overall, 0.61 for undergraduates ([Bisra et al. 2018](https://doi.org/10.1007/s10648-018-9434-x)) | Prompts a negative between-study moderator, β = −0.24 ([Barbieri et al. 2023](https://doi.org/10.1007/s10648-023-09745-1)) | Few, open, targeted prompts at pivotal steps; the between-study confound is the likely reconciliation (I) |
| Feedback in text study | Elaborated beat correct-answer feedback by 0.39 ([Van der Kleij et al. 2015](https://doi.org/10.3102/0034654314564881)) | No significant difference for text ([Swart et al. 2019](https://doi.org/10.1016/j.edurev.2019.100296)) | Elaborated feedback on checks, justified by the transfer evidence |
| Feedback after a pre-question | Immediate feedback lowered final scores, d = 0.43–0.64 ([Sana et al. 2020](https://doi.org/10.1187/cbe.19-11-0257)) | Large effects remained with feedback plus the passage (Pan & Sana 2021, via [Pan & Carpenter 2023](https://doi.org/10.1007/s10648-023-09814-5)) | No reveal at the opening, as the safe choice |
| Feedback as a moderator of testing | 0.54 against 0.37 ([Yang et al. 2021](https://doi.org/10.1037/bul0000309)) | 0.63 against 0.60, controls re-exposed ([Adesope et al. 2017](https://doi.org/10.3102/0034654316689306)) | The requirement rests on feedback type, not this moderator |
| Repeated retrieval | Two tests 0.60 against one 0.44 (Yang) | One test 0.70 against two or more 0.51 (Adesope); three against one n.s. (Roediger & Karpicke) | At least once after teaching; a cumulative item where possible |
| Spacing of checks | No minimum spacing is evidenced; the impairment is item-level interleaving ([Boustani & Shanks 2022](https://doi.org/10.1525/collabra.31996)) | Frequent switching reversed the benefit, d to −1.03 ([Davis et al. 2017](https://dr.lib.iastate.edu/server/api/core/bitstreams/9fffb3f8-a405-429e-9fdf-c9ea6a8ab603/content)) | Compatible: check after a chunk, never after each item; no slide floor |
| Dimming or spotlight cues | Spotlight improved comprehension and transfer, d = 0.65–0.84 (de Koning 2007, notes) | No learning effect despite eye guidance ([de Koning et al. 2010](https://repub.eur.nl/pub/17496/Proefschrift%20Bjorn%20de%20Koning_inclusief%20omslag.pdf)); spotlight n.s. in the meta-analysis (k = 7) | Dimming kept legible as context; colour on the active element is the cue |
| Does prior knowledge moderate signaling? | High prior knowledge r = −.08 (k = 4) ([Richter et al. 2016](https://doi.org/10.1016/j.edurev.2015.12.003)) | High prior knowledge 0.67/0.55, no moderation (Schneider et al. 2018, M\*) | Cues on by default; a plain view available |
| Does prior knowledge moderate assistance? | d = 0.505 against −0.428 ([Tetzlaff et al. 2025](https://doi.org/10.1016/j.learninstruc.2025.102142)) | No average moderation of design principles ([Noetel et al. 2022](https://doi.org/10.3102/00346543211052329)); segmentation lost its edge but did not harm ([Spanjers et al. 2011](https://doi.org/10.1016/j.chb.2010.05.011)) | Full assistance by default; reduction offered |
| Reverse modality effect | Written beat spoken in single learner-paced experiments ([Tabbers et al. 2004](https://doi.org/10.1348/000709904322848824)) | No reverse effect in 91 studies; learner-paced ≈ 0 ([Wang et al. 2016](https://doi.org/10.3724/SP.J.1042.2016.00335)) | About zero on average under self-pacing; either reading supports on-page prose |
| Seductive details and pacing | −0.66 time-limited against −0.10 learner-paced (Rey 2012, M\*) | −0.40 under both ([Sundararajan & Adesope 2020](https://doi.org/10.1007/s10648-020-09522-4)) | The full-text meta-analysis governs: self-pacing does not protect |
| Short restating captions | Short step-wise restating text helps novices ([Trypke et al. 2023](https://doi.org/10.3389/fpsyg.2023.1148035), S/P) | Restating a self-explanatory diagram lowered learning ([Chandler & Sweller 1991](https://doi.org/10.1207/s1532690xci0804_2)) | Name what the step adds in a short clause, then the reason |
| Erroneous cases and how to present them | Correct-only sets did better ([Barbieri et al. 2023](https://doi.org/10.1007/s10648-023-09745-1)); own attempt beats designed errors ([Loibl et al. 2017](https://doi.org/10.1007/s10648-016-9379-x)) | Flagged errors with explanation help conceptual knowledge ([Booth et al. 2013](https://files.eric.ed.gov/fulltext/ED543090.pdf)); refutation g = 0.37 ([Danielson et al. 2024](https://doi.org/10.1080/00461520.2024.2365628)) | One `pitfall` after the correct case, error flagged, learner explains why; reuse the learner's own opening guess where it fits |
| Concreteness fading order | Order matters with explicit linking (children) ([Fyfe et al. 2015](https://doi.org/10.1016/j.learninstruc.2014.10.004), S\*) | Concrete-only beat fading in grade 5 (Jaakkola & Veermans 2018); order less general than claimed ([Kokkonen & Schalk 2021](https://doi.org/10.1007/s10648-020-09581-7)) | Linking with shared labels is the rule; stage order is a default |
| Names first or concept first | Pre-training d = 1.00 (three studies) ([Mayer & Moreno 2003](https://doi.org/10.1207/S15326985EP3801_6)); isolated parts first helped novices ([Pollock et al. 2002](https://doi.org/10.1016/S0959-4752(01)00016-0)) | Concept before jargon gave more correct arguments in one course ([McDonnell et al. 2016](https://www.sei.ubc.ca/handle/seima/2169)) | Introduce each part by what it does on the running example and name it at once |
| Label risk in dark mode | Dark polarity costs legibility, most in dark rooms at small sizes ([Dobres et al. 2017](https://jdobr.es/pdf/Dobres-etal-2017-Ambient.pdf)) | By contrast ratio the muted labels are weaker in light mode (4.74 against 7.85) | Raise labels to at least 14 px in both modes |
| Direction of drawings in Arabic lessons | Repository convention: drawings stay left-to-right (`CLAUDE.md`; `lesson.html:151`) | Arabic speakers spontaneously map time right to left ([Tversky 2011](https://doi.org/10.1111/j.1756-8765.2010.01113.x), production evidence only) | Open question for an eval with Arabic readers; no silent change |
| Pedagogy or content first | Pedagogy ρ = 0.72, content 0.38 across systems ([Wu et al. 2026](https://arxiv.org/abs/2609.06212)) | One wrong rule harmed as much as removing pedagogy (same paper) | Both at P1, with completeness |
| Fresh-context review | Helps because the reviewer has not seen the reasoning ([Best practices for Claude Code](https://code.claude.com/docs/en/best-practices)) | No significant gain over self-review ([Song 2026a](https://arxiv.org/abs/2603.12123)) | The reviewer gets different information (source pages, validator output) and binary items |
| Anthropic wording advice | A rule with its reason generalises better (prompting guides) | "State what to do rather than narrating how or why" ([skills page](https://code.claude.com/docs/en/skills)) | One-clause reasons |
| Description length | 1,024 characters (spec, API, claude.ai) | 1,536 combined with `when_to_use` (Claude Code) | Keep 1,024 for portability; aim near 640 |

## Conclusion

The new full texts move the weight of this report from "teach more actively" to "teach actively and prove the content". The first report treated verification and pedagogy as rivals and leaned towards pedagogy on an abstract. The full SLATE paper shows a single wrong rule erasing most of a lesson's benefit, and shows crude completeness predicting gain as well as any pedagogy score. The cheapest high-value work is therefore deterministic:
- quotes matched to pages;
- pages accounted for in a ledger;
- numbers computed;
- structural quiz flaws linted;
- contrast and text alternatives fixed.

The same sources also make the teaching changes more specific than before. Opening questions should hold back their answers. Steps should accumulate rather than replace. Cues should be colour on the active element rather than dimming of the rest. Pitfalls should flag the error and ask why. None of this requires new layouts.

Two claims would still be overreach. Nothing yet shows these lessons teach better than the current ones. And word counts remain the one design lever with no evidence on either side, yet the one a capable model can satisfy without teaching anything. The evaluation plan is what turns this report from argument into finding: a blind old-against-new skill comparison, trigger tests on each model tier, a source-quiz probe, and a small human test with a delayed post-test.

## Prioritized changes, grouped by where they land

**Priority**
- **P1**: do first (high expected value, low risk).
- **P2**: do next.
- **P3**: worthwhile but costly or weakly evidenced.

**Effort**
- **S**: under an hour in one file.
- **M**: half a day, touching code and tests or two to three files.
- **L**: a data-format change under the repository's convention (schema, starter, `validate.py`, template, `shared/references/data-formats.md`, a test) or a new dependency.

**Status against the first report**
- **NEW**: the row is new.
- **CHANGED**: content or wording changed.
- **MOVED**: priority changed.
- **UNCHANGED**: carried over as it was.

Line numbers were re-checked against the current files.

### SKILL.md (`skills/visual-lesson/SKILL.md`)

| Status | P | Where | Change | Evidence | Effort |
|---|---|---|---|---|---|
| CHANGED | P1 | `:12-15` | Replace the forced read of three references with conditional pointers (planning arc, component sections, grounding). Fold rules needed on every run into the first part of the body, because only its first 5,000 tokens return after compaction, from a 25,000-token pool shared by all invoked skills | G (Claude Code skills page, full) | M |
| UNCHANGED | P1 | `:94-101` | Delete the prose gate list. Say: run `ALS build`, which prints one line per problem with its fix; repeat until it exits 0; fix warnings unless one is a false positive and name any left in the handover | G | S |
| CHANGED | P1 | `:3` | Rewrite the description: outcome in one clause, triggers including indirect phrasing, boundaries against `.pptx`, plain explanation, flashcards and quizzes; no feature list and no "pushy" sentence. Keep at most 1,024 characters (draft about 640). Expect a small gain and rely on the slash command | G; S (pushy wording +5.2 points; Opus 5.5 fired on 27 % of indirect requests) | S |
| CHANGED | P1 | `:79-85` | Rewrite the planning step. (a) Open with one answerable question on the running example that needs a committed guess, with no answer or feedback at the opening; the answer is stated within the same section. (b) After each worked example, a learner turn (complete, predict, explain) of the same kind. (c) A second, surface-different case side by side with the first, similarities asked first, principle after, learner maps one or two parts before the mapping shows. (d) Every core idea retrieved at least once after it is taught, plus a cumulative item before `summary` where possible; the pre-question does not count. (e) `pitfall` after the correct case | M (pre-questions, testing, worked examples, comparison d = 0.37); S (no reveal at the opening); laboratory and classroom, none on self-paced slides | S |
| CHANGED | P1 | `:87-93` | "Follow the source's method; compute, do not recall": use the lecture's worked solution when it has one, compute every number, grid value and plotted coordinate in Python and paste the results, and when the source has no solution, compute the final value first and write the explanation to reach it | S (51 % correct without the answer, mostly logical errors; 94–96 % valid with it; older models) | S |
| UNCHANGED | P1 | `:33`, `:126-128` | Remove the viewer-mechanics paragraph and the inline shortcut list; keep "write for Guided and Study"; give the handover as a fixed template | G | S |
| CHANGED | P2 | `:102-125` | Replace the same-context "blind 5-check audit" with the validator additions below plus a reviewer subagent. The reviewer sees only the built lesson text, the cited source pages and the validator output, and answers about twelve binary items, each requiring a quoted line: numbers on the cited page, the source's method, no contradictions, terms defined before use, basic before advanced, no off-objective content, analogy mapping and limit, feedback per option, checks not answerable from their own lead or testing untaught content, an attempt before each worked result, every objective tested, uncertain claims marked. Same model in a fresh context is acceptable; a second model only if top-tier; findings advisory | S (Song v2, full texts; critic design from Jurenka et al.); item yield unmeasured; costs tokens | M |
| CHANGED | P2 | all four files | One-clause reasons instead of narration or named theory; remove absolutes the validator does not enforce. `flow`: draw one when boxes and labelled arrows carry causes, sequences or transforms; for a verbal procedure use `steps` or `points` | G | S |
| UNCHANGED | P2 | `:86` | Replace the single quantitative scaffold outline with "take the outline from the subject pattern", or two contrasting outlines | G | S |
| UNCHANGED | P2 | `:106-116` | Move the machine-learning-specific audit wording to a conditional reference for lessons with maths, code or quantitative claims | G | M |
| CHANGED | P2 | `:33`, `:59` | "Pace belongs to the learner; order and default depth belong to the lesson; views that reduce content are opt-in." Set the starting depth from the student's stated familiarity | M (control g = 0.05; assistance asymmetry) | S |
| CHANGED | P2 | new section | A short "Gotchas" section: LaTeX backslashes with the file tool; macros must be used; captions match step counts; prerequisites (Python 3.9+, Poppler or `pypdf` for extraction) | G | S |
| MOVED | P2 (was P3) | `:11`, `:54`, `:69` | `ALS` = `python "${CLAUDE_PLUGIN_ROOT}/shared/scripts/als.py"`; one name per setting; run `ALS settings` once. Update the path-existence test | G (documented for plugin skill bodies; Cowork and cloud sessions untested) | S |
| NEW | P2 | front matter | Add `allowed-tools: Bash(python "${CLAUDE_PLUGIN_ROOT}/shared/scripts/als.py" *)` behind a test. The grant ends at the user's next message; whether it matches commands run through the PowerShell tool on Windows is unknown | G | S |
| NEW | P2 | whole skill | Run `/claude-api prompt-audit` (or `/doctor prompt-audit`) before the manual rewording; treat it as a second opinion | G | S |
| CHANGED | P3 | `:94` | Build in chunks of four to five slides only to get validator feedback sooner (per-step repair beat batching); drop the "late outputs degrade" rationale. Needs a `--partial` mode | S | S–M |
| NEW | P3 | `:79-85` | Worked examples and checks use the course's notation and the answer format the student will be assessed in | S (one SLATE case, simulated learner) | S |
| NEW | P3 | `:80` | One plain sentence with the opening question saying a wrong guess is expected and helps | S\*/I (learners undervalue pretests; dropout in one MOOC) | S |

Frontmatter fields and features not to adopt, with the reason from the skills page: `model`, which applies only when typed as `/name`; `effort`, which applies only for the current turn; `context: fork`, which drops the conversation the skill needs; `paths`; `disable-model-invocation` on the skill itself; `when_to_use`, unnecessary once the description shrinks; and dynamic context injection, which aborts the skill when a command fails.

### References (`skills/visual-lesson/references/`)

| Status | P | Where | Change | Evidence | Effort |
|---|---|---|---|---|---|
| UNCHANGED | P1 | `lesson-design.md:143-165`, `:13`, `:104` | Delete the gate table or generate it from code; remove the legacy keys from the envelope example; reconcile "10–18" with "10–15, cap 18"; add a contents block (214 lines) | G | S |
| CHANGED | P1 | `lesson-design.md:49-83` | Reframe "Seven Research-Backed Principles": effects come mostly from narrated, system-paced lessons and are smaller under self-pacing. Add the element-interactivity sentence (stepping, captions and cues matter for interacting parts; their costs vanish for simple material). Principle 4 becomes "start from a representation the learner can read; concrete and formal share labels on the same slide; every labelled part of the concrete case reappears in the formal step; no decorative detail; in the sciences treat observation, model and symbol as complementary; formal-first allowed when the notation is familiar". Principle 6 becomes "a near item first, then a new case". Rename principle 7 | M for the discount; S for order; S/P for linking | S |
| CHANGED | P1 | `lesson-design.md:40` | `intuition` becomes opt-in, no longer "strongly recommended", until the reviewer checks it. Required shape: one aspect; each source element mapped to exactly one target element; one sentence on where it stops; shown beside, not instead of, the explanation; followed by an item on a part the analogy does not cover | S (about half of generated analogies had an error) | S |
| MOVED | P1 (was P2) | `lesson-design.md:47` | State what `check` feedback must contain: why the key is right and why each distractor is wrong, shown after correct answers too; three options by default, four allowed; each distractor tied to a named error; "none of the above" only as a distractor; no "all of the above". Exceptions: the opening pre-question gets no feedback box; prediction prompts reveal the answer and reason at once, and only where the learner has a basis to predict | M (elaborated against correct-answer feedback 0.39); G (item-writing guidelines); S (pretest feedback) | S |
| CHANGED | P2 | `lesson-design.md`, layouts section | Content rules with one-clause reasons. A caption may name what the step adds using the figure's labels, then the reason; it does not re-describe a self-explanatory figure. A `lead` links with a connective. `why` belongs on rows where a principle is applied. A `compare` prompt asks what changes together and why, with the principle stated after. No "imagine, then see the figure" prompts. Sub-goal labels optional | S; M for generative activities ([Fiorella & Mayer 2016](https://doi.org/10.1007/s10648-015-9348-9)) | S |
| NEW | P2 | `lesson-design.md` (`pitfall`) | `pitfall` is a three-part refutation (wrong belief in one sentence, an explicit "this is not right", the correct explanation with its reason); one discrete belief; after the correct case; error flagged and the learner asked why it fails; the learner's own opening guess reused where it was predictably wrong; one per lesson, kept short | M (refutation g = 0.37); S (flagged errors; order from one study) | S |
| UNCHANGED | P2 | `lesson-design.md:104-116` | Replace the "five pillars of a core mechanism" with the conditional technical-fidelity reference | G | M |
| CHANGED | P2 | `components.md` | Contents block (173 lines). One positive `flow` rule in place of three bans. Drawing rules with reasons: no edge crossings in `flow` and `tree` (at most one or two if unavoidable); straight edges, then fewest bends; arrows only for one-way relations with one arrow meaning per drawing; plain lines for symmetric links; boxes for groups or stages; bars for categories, lines for continuous variables; up means more; cycles clockwise from 12 o'clock; quantities by position on a common axis. Note that `-id` (`:46`) removes information and that builds should accumulate. Add one non-ML worked example | S (crossings, cumulative builds); S/P (arrow and mark semantics) | M |
| UNCHANGED | P2 | `grounding.md`; `SKILL.md:35-50` | Make `grounding.md` the only home of the grounding rules; reduce `SKILL.md:35-50` to three lines; add the quote-first step; rename one of the two files called `grounding.md` | G | M |
| CHANGED | P3 | `lesson-design.md` | "Meet the parts": before a mechanism with about four or more new interacting symbols, one skippable slide naming each part and what it does alone. Novices on high-interactivity material only; the original used a separate study session | S (isolated parts first, via thesis); S, narrated (pre-training) | S |
| NEW | P3 | template conventions (`CLAUDE.md` or a reference) | Never justify lesson prose; keep European digits in maths, code and plots and one digit family per lesson; dim Arabic text with solid colours, not alpha | G (ALREQ, WCAG 1.4.8) | S |

### Validator (`shared/scripts/als_lib/validate.py`)

| Status | P | Where | Change | Evidence | Effort |
|---|---|---|---|---|---|
| CHANGED | P1 | `:112-114`, `:704-708`, `:713-715` | Demote the word floors to a low warning for near-empty slides and add function gates (`explain` names at least two labels present in the visual; `why` not a near-copy of `text`/`math`; `lead` not a near-copy of the previous `takeaway` or the `title`; `takeaway` differs from `title`). No ceilings as errors; if any, warnings per language. Word the message as the missing function | N for floors; S (floors trivially met, ceilings overshot) | M |
| CHANGED | P1 | `:563-564` | Verify grounding against the extracted text on every build: resolve every `src` locator to an existing page; fuzzy-match `quote` and `given` against cited pages and report the nearest match; warn on numbers and symbols found nowhere on the cited pages and not produced by a `steps` computation | S (problem exists; per-step DOM feedback works); G (remedy) | M–L |
| CHANGED | P1 | `:567-583` | Split the quiz lint. Errors: answer index out of range, duplicate options, "all of the above", "none of the above" as the key. Warnings: key longer than every distractor with the second-longest under 80 % of it (replacing 14 / 1.6× / 8 at `:577`), negative stem without emphasis, absolute terms, unordered numeric options, the key in the same position across the lesson. Do not lint plausibility or "more than one correct": those go to the reviewer. Word lists per language start as warnings | S (per-flaw F1 at least 0.83 structural, under 0.45 judgement, 0.26 for more than one correct); G | M |
| UNCHANGED | P1 | `:109-114`, `:577` | Justify every constant in a comment where it is defined; mark conventions as conventions | G | S |
| MOVED | P1 (was P2) | envelope; new check | Coverage ledger: each page in the declared range maps to slides or to "skipped" with a reason; fail when a page is neither; warn when used pages cluster at the end of the range | S (omission the commonest error; completeness predicted gain; end-of-source over-weighting) | L |
| CHANGED | P2 | new check | Retrieval structure: warn on a long gap between `check`/`recall` slides and on none before `summary`; no minimum spacing. Optional `tests: [slide ids]` on checks, failing when a tested slide comes later or is hidden at default depth; warn when no learner turn follows a `steps` example before the next new idea | M (testing); S (spacing); the gap threshold is a convention | L, or M without `tests` |
| UNCHANGED | P2 | `:192-216` | Term-before-definition across visible slides, reusing `_extract_hidden_terms`; warn on undefined acronyms | S, weak; P | M |
| UNCHANGED | P2 | `:127-137`, `:683-688` | Narrow the meta-reporting patterns: phrases with a reporting verb stay errors; bare-noun patterns ("the slide", "on page N") become warnings | I; G | S |
| CHANGED | P2 | messages; `shared/scripts/als.py:132-137` | Message format: rule id, slide number and title, the offending 10–15 words, one-clause reason, a one-line valid example; grouped by slide; `--json`; warnings to stderr when not in JSON mode | S; G (scripts guidance) | M |
| CHANGED | P2 | new check | Numeric and layout checks without new fields: `heat` row sums when the caption says rows sum to 1; plotted points inside declared axes; highlighted indices in range; edge crossings between `flow`/`tree` edges after layout (warning), optionally bends per edge | I; S (crossings) | M |
| MOVED | P2 (was P3) | `ALS build` with the browser that `ALS pdf` drives | DOM-based render-and-measure gate: overflow, overlapping text boxes, off-frame elements, computed contrast of every text node against its real background including dimmed states (4.5:1; 3:1 for large text and strokes), font sizes (body at least 18 px, labels at least 14 px), and the WCAG 1.4.12 spacing overrides (line height 1.5, letter spacing 0.12 em, word spacing 0.16 em). Measure the example lessons first to set thresholds | S (DOM checks exact where vision models fail; per-step DOM feedback beats screenshots); G | L |
| UNCHANGED | P3 | `steps`, grids | Optional `verify` expressions evaluated by a restricted arithmetic evaluator | S, weak | L |
| UNCHANGED | P3 | new check | Pacing warnings: words per reveal step, new terms per slide, new ids per visual step; engineering defaults only | S, weak (one tutoring trial; words per slide ρ = 0.24 in SLATE) | M |
| UNCHANGED | P3 | new command | A read-only `ALS outline` printing layout, title, `src`, retrieval spacing and term order per slide, for the reviewer | G | M |

Not recommended as gates:
- **A single model-judged "pedagogy score".** Model and human judges agreed at r = 0.69 on pedagogy and 0.51 on practice quality, and models over-credited surface structure ([Wu et al. 2026](https://arxiv.org/abs/2609.06212)). Human raters agreed at α = 0.33–0.36 ([Jurenka et al. 2024](https://arxiv.org/abs/2407.12687)).
- Readability-formula thresholds as errors.
- Bloom-level tags with ordering rules.
- Word-count deltas between rebuilds.
- The SOP's scorecard.

### Lesson template (`shared/templates/lesson.html`, with `viz.js`, `theme.css` and the schema where noted)

| Status | P | Where | Change | Evidence | Effort |
|---|---|---|---|---|---|
| CHANGED | P1 | `:111`, `:257` | Fix, not measure. Past text steps: `opacity: 1; color: var(--text-muted)` (4.74:1 light, 7.85:1 dark); never dim text that is already muted. Past SVG elements: dim strokes and fills to at least 3:1, keep labels at text contrast. Carry the cue as an accent colour on the active element, which the step's caption names. Check in a browser against `--bg-elev` and `--accent-soft` | G + calculation (3.07:1 and 4.24:1 now); M\* (colour cues help transfer, spotlight n.s.) | S |
| CHANGED | P1 | `:962`, `:1156`, `autoplaySec` | Take autoplay out of `learn` and `revise`, or confine it to Present view. The case is transience and the system-paced-only advantage of animation; WCAG does not require removal | M (animation 0.31 system-paced, −0.12 under learner control); S | S |
| NEW | P1 | `:1150-1163`; `core.js:445` | WCAG 2.1.4 (Level A): a persisted "single-key shortcuts" switch that `ALS.onKey` respects, shown in the help panel, or letters moved behind a modifier. Arrows, Space, Enter, Page and Home/End keys need no change. New strings through `T()` in en, ar and de | G | S–M |
| MOVED | P1 (was P2) | `viz.js:24`; schema | Text alternatives from data already present: `role="img"`, `<title>` and `<desc>` (title, one-line summary, per-step captions); `grid` exposed as a real table; `flow` as a nested list (WCAG 1.1.1 and 1.3.1, Level A) | G | M |
| NEW | P1 | `theme.css:24`; `lesson.html:26`, `:69`, `:87`, `:650`; `base.css:141`, `:256`; `lesson.html:27`, `:132` | Stop using `--text-faint` for content text (2.52:1 light, 4.18:1 dark): option letters, source locators, hints, outline numbers, code comments. Use `--text-muted`, and document `--text-faint` as decoration-only. Use `--good-text`, not `--good` (3.30:1), where green is text | G | S |
| CHANGED | P2 | `:447-460` | Step grain: "one logical component, or one to two sentences, per press"; objectives, short lists and definitions in one or two presses; visuals and derivations one component per press; earlier parts never removed | M (segmenting); S (cumulative beats replacing, d ≈ 1.0) | M |
| CHANGED | P2 | `:605-607` | Make the guess overt: an ungraded text field or a "my guess" control before the reveal, replacing "Answer in your head or aloud"; support an opening pre-question with no feedback box whose answer a later slide states | M (guess required 0.65 against 0.22); S (no feedback at opening); S (hint-only tutors removed harm) | M |
| CHANGED | P2 | `:98`, `:97`, `:143`, `:180`, `:49` | Sizes in both modes: body prose at least 18 CSS px (`.ls-prose` lower clamp 1.05rem to 1.125rem); content-bearing secondary text at least 16 px (`.ls-detail`, `.ls-deriv-row .w`); diagram labels at least 14 px; line height between about 1.45 and 1.75 for Latin script, never below 1.2, current Arabic values kept. Line length about 55–75 characters with 80 as a design ceiling, measured in a browser | S (comprehension at small sizes; polarity cost in dark rooms); G | S |
| NEW | P2 | `:80-82`; `theme.css:27` | Step dots: 24 × 24 px hit area (padding or a pseudo-element) with the visible dot kept small; border in `--text-muted` (now 1.48:1); light-mode focus ring darker than `#a3a3a3` (2.52:1) | G (SC 2.5.8, 1.4.11) | S |
| NEW | P2 | `:221-222`, `:676-677`; `theme.css:37-38` | Mark the learner's chosen option with an icon or "Your answer", not colour alone; consider moving `--bad` towards vermillion and `--good` towards blue or bluish green, since they now differ only by red and green hue | G (SC 1.4.1); S ([Wong 2011](https://doi.org/10.1038/nmeth.1618)) | S |
| NEW | P2 | `:190`; `viz.js:36` | Text-spacing robustness and Arabic glyph room: fixed 24 px `.d-fo` labels and `foreignObject`s with `line-height: 1` and `nowrap` may clip; use visible overflow and a height derived from font size | G (SC 1.4.12; ALREQ §7.4); untested in a browser | S–M |
| NEW | P2 | `:151`; SVG labels | Per-label text direction in drawings (`unicode-bidi: plaintext` on SVG text, `dir="auto"` on foreignObject content) so Arabic labels ending in punctuation render correctly; geometry stays left-to-right | G (ALREQ §3.2) | S |
| NEW | P3 | `:329` | Print expands every drawer. Set drawer content apart in print (badge or rule), since persistent irrelevant detail costs more on paper (−0.61 against −0.27 on screen) | M (seductive details by medium) | S |
| CHANGED | P3 | `viz.js`, `viz_ids.py`, schema, `components.md` | Colour-link a formula's `parts[].sym`, its caption term and the matching diagram element. Two to four colours per slide from defined tokens per mode (light-mode strokes: Wong blue, vermillion, bluish green, reddish purple; text in colour only where it reaches 4.5:1), always with a label, strongest on the active step | M\*/M (colour signals and visual correspondence); S\* (narrated colour studies: retention, not transfer) | L |
| UNCHANGED | P3 | `viz.js` | Callouts or leader lines at the active element for multi-part figures, with the caption under the figure kept for the reason | M\* (spatial contiguity g = 0.63, nil for self-explanatory figures) | L |
| NEW | P3 | toolbar, keys | Expose fewer controls by default; keep next, back, depth and a plain or "show all" view visible and move the rest to the help panel | S/P ([Scheiter & Gerjets 2007](https://doi.org/10.1007/s10648-007-9046-3)); M (control g = 0.05) | M |
| NEW | P3 | schema `check` | Optional per-option feedback field shown when that option is chosen | M (elaborated feedback); P | L |
| NEW | P3 | `:151`; `CLAUDE.md` convention | Open question: whether `timeline` and left-to-right `flow` chains should mirror in Arabic lessons (plots, axes, maths, code and source figures stay unmirrored). Needs an eval with Arabic readers and a decision on the repository convention | I (production evidence only) | M |

### Evals (`evals/`, `skills/visual-lesson/evals/`, and a new output-quality suite)

| Status | P | Where | Change | Evidence | Effort |
|---|---|---|---|---|---|
| CHANGED | P1 | `evals/triggers.json:16-19` | Restructure the trigger set for this skill: about 4 direct prompts; 6 indirect prompts that share no content word with the name or description, with a mechanical check of that; 6 near-misses ("make a PowerPoint from lecture 5", "summarise lecture 5", "quiz me on lecture 5"); 2–4 unrelated controls. Run 3 times per prompt on every model tier, with the success bar set before running. Grade the whole transcript with a `tool_used: Skill` grader and count `/als-lesson` command hits. Include a workspace fixture with a lecture PDF, since prompts about "my lecture" made agents look around first | S (Romanov 2026); G | S |
| CHANGED | P1 | `skills/visual-lesson/evals/evals.json` | Old-against-new with skill-creator's blind A/B "Version comparison" and its benchmark (pass rate, time, tokens) on two or three lectures from different subjects (one quantitative, one text-based, one figure-heavy). Add first-attempt build pass, build iterations and a human read. Run before and after the `SKILL.md` and reference edits | G | M |
| UNCHANGED | P1 | transcripts | Read the transcripts for the inferred risks: padding to the word floor, avoidance of `flow`, false positives from the meta-reporting patterns, which references are opened and when | G | S |
| CHANGED | P2 | `evals/` | Ownership: the clash is only between the custom repo-root `triggers.json` and `claude plugin eval`'s default suite directory; skill-creator keeps its cases inside the skill folder. Keep `triggers.json` and point `claude plugin eval` elsewhere, or convert it | G | S |
| NEW | P2 | trigger eval arm | Test `disable-model-invocation: true` on the seventeen thin command wrappers: does `visual-lesson` fire as often, and does listing cost fall? Users can still type `/als-lesson` | G (mechanism documented; effect unmeasured) | S |
| NEW | P2 | `hooks/session_start.py:18-22` | An eval arm with one plain sentence in the existing workspace-only hook output naming when to use the lesson skill. Keep it only if indirect firing rises without near-miss neighbour loads rising. Do not ship a forcing hook | S (forcing hook 62 % but more wrong-neighbour loads); I for the hint | S |
| CHANGED | P2 | output-quality suite | Lesson-quality probes as eval graders, not build gates: a source-written quiz answered from the lesson text only (unanswered = omission, wrong = value mismatch); a blind solve of each check from its stem and options alone; a reader given slides 1 to k defining the terms of slide k + 1; include hard and transfer items. Optionally a SLATE-style proxy (pretest, study the rendered lesson with a vision-language learner model, same-item post-test, near and far transfer items). Log option choices. No self-ratings or rater preference as outcomes | S; the proxy matched humans on three systems only | M–L |
| UNCHANGED | P2 | all suites | Run every suite on each model tier the plugin's users have | G; S (tiers differed widely in triggering) | S |
| CHANGED | P3 | human study | A small human pretest and post-test on one lesson built with the current and revised skill, with a delayed post-test of at least two days as the primary measure | S (restudy wins at 5 minutes and loses at 2–7 days) | L |

## Source accounting

The source index lists 128 items.

| Status | Count | What it covers |
|---|---|---|
| Read in full from the user's files | **86** | 92 files were supplied; 86 were the intended document. Two of them (Moore et al. 2024; Spence's first activation post) are the right documents but do not contain every figure the first report attributed to their authors. The other six were wrong or incomplete: an abstract or landing page in place of Leacock & Nesbit 2007, Wang et al. 2016 and the Slidedocs e-book, and the wrong paper in place of Alley & Neeley 2005, Garner et al. 2009 and Garner & Alley 2016 |
| Obtained in full in the retry, or the same study read in full in a thesis or manuscript | **17** | Twelve of the 36 not supplied: Boucheix & Schneider 2009, Richter et al. 2016, Booth et al. 2013, de Koning et al. 2010, Spanjers et al. 2011 and 2012, Pollock et al. 2002, Ozcelik et al. 2010, Dobres et al. 2017, Wolfe et al. 2006, Hinds 1999, Chandler & Sweller 1991. Five of the six wrong files, replaced with the right document: Alley & Neeley 2005, Garner et al. 2009, Garner & Alley 2016, Leacock & Nesbit 2007, Wang et al. 2016 |
| Partly covered | **25** | Ginns 2005 and Schüler et al. 2013 (through Wang's coded data and a precursor paper); Jamet et al. 2008 (abstract plus coded cell means); Imhof et al. 2012 (conference version of the same studies); Schneider et al. 2018 (moderator table in a published review); Chan et al. 2018 (open re-analysis plus the primary frequency study); Adesope & Nesbit 2012 (precursor dissertation); Rey 2012 (numbers in a dissertation); Höffler & Leutner 2007 (numbers in a later meta-analysis); Ginns 2006 (numbers in a later paper); Sweller & Chandler 1994, Mayer & Johnson 2008 and Moreno & Mayer 1999 (secondary descriptions); Fyfe et al. 2015 (author's later description); Große & Renkl 2007 (a 2025 systematic review); Butler 2018 (news release and summaries); Ozcelik et al. 2009, Baker et al. 2018 and Wecker 2012 (abstracts); Barnett & Ceci 2002 (abstract plus open restatement); Stone 1983 (abstracts plus a secondary report); Cleveland & McGill 1984 (replication); Jonsson & Svingby 2007 (first author's later papers); Alley 2013 (author's book-derived checklist); the Slidedocs e-book (publisher's own transcript, without the grid and white-space pages) |
| Still not read | **0 of the 128** | About ten further works named by these sources or by the first report remain unread: Moore et al. 2023 (the 78.89 % figure); Spence's sandboxed-evals post (the 55 % and 50 % figures); the Piepenbrock group's character-size study (citation unverified); Kokkonen et al. 2022; the Bastani supplement with the tutor prompts; Rello et al. 2013 (W4A); Jamet & Arguel 2008; the WCAG Understanding documents; the W3C Arabic Script Gap Analysis and Arabic mathematics notes |

**What is still worth fetching**, ordered by how much it could change a recommendation. Everything here needs institutional library access or a person at a browser; no web requests were made for this revision.

| Rank | Source | DOI or URL | Why it was not obtained | Question it would settle |
|---|---|---|---|---|
| 1 | Große, C. S., & Renkl, A. (2007). Finding and fixing errors in worked examples. *Learning and Instruction, 17*(6), 612–634 | https://doi.org/10.1016/j.learninstruc.2007.09.008 | Publisher bot check; no repository copy | Prior-knowledge by error-highlighting statistics: should novices find errors or be shown flagged ones? Decides the `pitfall` form |
| 2 | Schneider, S., Beege, M., Nebel, S., & Rey, G. D. (2018). *Educational Research Review, 23*, 1–24 | https://doi.org/10.1016/j.edurev.2017.11.001 | Publisher bot check; table known only from a reconstructed review | Confidence intervals for spotlight against colour cues, signal type by pacing, which studies count as dimming. Decides how much the dimming fix matters against colour-linking |
| 3 | Chan, J. C. K., Meissner, C. A., & Davis, S. D. (2018). *Psychological Bulletin, 144*(11), 1111–1146; data at https://osf.io/7wufc | https://doi.org/10.1037/bul0000166 | APA paywall; OSF download failed on a certificate error | Moderators for number of tests, lag, feedback and material type. Decides check spacing and repetition |
| 4 | Jamet, E., Gavota, M., & Quaireau, C. (2008). *Learning and Instruction, 18*(2), 135–145 | https://doi.org/10.1016/j.learninstruc.2007.01.011 | Publisher bot check; repository record has no file | Whether the stepwise build was cumulative and paced. Decides how far its retention gain transfers to the key-press reveal |
| 5 | Ozcelik, E., Karakus, T., Kursun, E., & Cagiltay, K. (2009). *Computers & Education, 53*(2), 445–453 | https://doi.org/10.1016/j.compedu.2009.03.002 | Publisher bot check; no repository file | Pacing, number of colours, effect sizes. Sets the colour-linking specification |
| 6 | Ginns, P. (2006). *Learning and Instruction, 16*(6), 511–525 | https://doi.org/10.1016/j.learninstruc.2006.10.001 | Publisher bot check | A pacing moderator for contiguity. Decides whether callouts at the active element earn their cost |
| 7 | Fyfe, E. R., McNeil, N. M., & Borjas, S. (2015). *Learning and Instruction, 35*, 104–120; Kokkonen, T., et al. (2022) | https://doi.org/10.1016/j.learninstruc.2014.10.004 | Publisher bot check; Kokkonen 2022 not supplied | Conditions, ages and transfer sizes for concrete-to-formal order. Decides principle 4 |
| 8 | WCAG 2.2 Understanding documents for SC 1.4.3 and 1.4.11 | https://www.w3.org/WAI/WCAG22/Understanding/ | Not supplied | Whether focus indicators fall under 1.4.11; whether SVG labels count as "part of a picture". Decides the focus-ring and label-contrast rows |
| 9 | W3C Arabic Script Gap Analysis; Arabic mathematical notation notes | https://www.w3.org/TR/alreq/ (links) | Not supplied | Browser support for Arabic justification and layout of Latin maths inside Arabic prose. Decides the Arabic template rows |
| 10 | Spence, S., "Measuring Claude Code skill activation with sandboxed evals" | https://scottspence.com/posts/measuring-claude-code-skill-activation-with-sandboxed-evals | Not supplied | Method and run counts behind 55 % and 50 %. Refines the trigger-eval design |
| 11 | Moore, S., Nguyen, H. A., Chen, T., & Stamper, J. (2023). EC-TEL | https://arxiv.org/abs/2307.08161 | Not supplied | GPT-4 flaw-detection accuracy and per-rule thresholds. Refines lint thresholds |
| 12 | Bastani et al. (2025), supplementary information | https://doi.org/10.1073/pnas.2422633122 | Main text only supplied | The verbatim tutor prompts and guardrails |
| 13 | Mayer, R. E., & Johnson, C. I. (2008). *Journal of Educational Psychology, 100*(2), 380–386 | https://doi.org/10.1037/0022-0663.100.2.380 | APA paywall | Effect sizes for short labels next to picture parts |
| 14 | Stone, C. L. (1983). *Journal of Experimental Education, 51*(4), 194–199 | https://doi.org/10.1080/00220973.1983.11011862 | Taylor & Francis not covered | Illustrated against written and concrete against abstract organisers. Refines the opening |
| 15 | Alley, M. (2013). *The Craft of Scientific Presentations* (2nd ed.), chapter 4 | https://doi.org/10.1007/978-1-4419-8279-7 | Springer eBook not covered | Whether any 50 % or words-per-slide figure appears. Attribution only; the SOP verdicts would not change |

**No longer needed, because another source settled the question.**
- **Modality.** Ginns 2005 and Schüler et al. 2013 matter less now that Wang et al. 2016 is read in full and settles the pacing question. Moreno & Mayer 1999 is covered by the same meta-analysis and Mayer's own statement of the pacing boundary.
- **Animation and seductive details.** Höffler & Leutner 2007 is superseded by Berney & Bétrancourt 2016, which carries the pacing split. Rey 2012 is superseded by Sundararajan & Adesope 2020.
- **Redundancy and element interactivity.** Adesope & Nesbit 2012 is covered by its precursor dissertation for the pacing and image moderators. Sweller & Chandler 1994 adds nothing the 1998 review and the 1991 experiments do not already establish.
- **Contrast in dark mode.** The Piepenbrock character-size study is not needed, because Dobres et al. 2017 already gives the size-by-polarity direction.
- **Quiz items.** Butler 2018 is not needed, because Haladyna et al. 2002 and Gierl et al. 2017 give the same option rules in full.
- **Review reliability.** Jonsson & Svingby 2007 adds little to the LORI reliability data.
- **Graphical encoding.** Cleveland & McGill 1984 is replicated in full by Heer & Bostock 2010.
- **Slides as such.** Baker et al. 2018 answers its one relevant question in its abstract: slides as such neither help nor harm college learning, and features were not coded. Wecker 2012 concerns slides competing with a live speaker, which this format does not have.
- **Transfer and slide design.** Barnett & Ceci's taxonomy is available in an open restatement. The missing Slidedocs pages on grids and white space would add practitioner layout advice only.
- **Imhof et al. 2012.** The journal version matters only for page numbers, since the same two studies were read in their conference version.
