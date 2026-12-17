# Supplied full texts: generation benchmarks (Tier B13)

Scope: full texts supplied for seven sources that the report (`reports/Visual lesson skill research.md`)
knew only from abstracts. Each section says whether the full text changes, sharpens or confirms the
report. Line numbers refer to the report. Page numbers are PDF page numbers from the extracted text
("=== page N ==="). Verdicts: CONFIRMS, SHARPENS, CONTRADICTS, NEW.

No file contained text that looked aimed at an AI reader rather than being a quoted research artefact
(searched for the usual injection phrasings; the prompts reproduced in appendices are ordinary research
prompts and were treated as data).

---

## B13_Zhang_2025_LIFEBench

Zhang, W., Zhou, Z., Wang, K., Fang, J., Zhang, Y., Wang, R., Zhang, G., Li, X., Sun, L., Lyu, L., Liu, Y.,
& Su, S. (2025). LIFEBench: Evaluating Length Instruction Following in Large Language Models.
arXiv:2505.16234v2 (11 June 2025).

### Identity check
- It is the paper the id claims. Full text, 104 pages (main paper pp. 1-9, appendices pp. 18-104). Read:
  main paper in full; appendices D.2 (scoring), E.1 (Tables 11-13, per-constraint results), E.2, E.3,
  F (length awareness), G, H (lazy strategies), I (reasoning case study), K (quality vs length),
  M (pre-planning), N (format constraints). Figures (Fig. 3-7, 12-33) are image-only in the extraction
  and were not read; numbers below come from tables and prose.
- Marked "Preprint." on p. 1; no venue stated in the file. Treat as a preprint.
- Models: early-2025 generation — GPT-4o / 4o-mini, o1-mini, o3-mini, Claude 3.7 Sonnet (with and
  without thinking), Gemini 2.0 Flash / 2.5 Pro preview, DeepSeek V3 / R1, Qwen 2.5 / Qwen3, Llama 3.1,
  GLM-4, Mistral-7B, plus three long-writing fine-tunes (Table 10, p. 34). Temperature 0.8 for
  non-reasoning models (p. 34). None is the model that runs this skill.
- Task type: QA, summarisation, reasoning and creative writing in English and Chinese, with the length
  constraint given in the prompt. No validator feedback loop and no structured (JSON) output in the
  main study.

### Key findings
1. Design: 360 base items x 3 control methods (Equal To, At Most, At Least) x 10 targets (16 to 8,192
   words) = 10,800 instances (p. 5). Length Score (LS, 0-100) penalises under-generation more steeply
   than over-generation (k1 = 5, k2 = 2; p. 6, p. 36). For At Least / At Most any compliant output scores
   100 (p. 36).
2. **Minimum-length ("At Least") targets at short lengths are met almost always.** For targets up to 512
   words, 23 of 26 models score above 90 (p. 41); E.2: "all models are able to reliably meet the
   constraints for shorter lengths (≤ 512 words)" (p. 45). Claude 3.7 Sonnet: LS 100 and mean shortfall
   0 % at 16, 32, 64, 128 and 256 words (Table 13, p. 44). Compliance under At Least collapses from about
   1,024 words up: at 8,192 words 18 of 26 models score below 40 (p. 41); Claude 3.7 Sonnet LS 97.3 / 85
   / 70.8 / 47.7 at 1,024 / 2,048 / 4,096 / 8,192 (Table 13).
3. **Maximum-length ("At Most") targets fail mainly at short lengths, by overshoot.** "The largest
   deviations occur predominantly at short constraints (e.g., 16 or 32 words)" (p. 41); "noticeable
   failures in following short constraints (≤ 256 words)" (p. 45). Claude 3.7 Sonnet At Most: LS 90.5 at
   16 words (mean overshoot, counting compliant outputs as 0, of 82 %), 92.1 at 32 (16 %), 93.9 at 64
   (6 %), 94.3 at 128 (7 %), 99.5 at 256 (1 %) (Table 12, p. 43). Above 2,048 words almost all models
   score above 90 (p. 41).
4. **Exact ("Equal To") targets are the hardest.** 23 of 26 models below LS 60; best o3-mini 75.4,
   Claude 3.7 Sonnet Thinking 61.3, Gemini 2.5 Pro 60.0 (Table 1, p. 6; p. 7). Claude 3.7 Sonnet mean
   absolute deviation from an exact target: 91 % at 16 words, 42 % at 32, 24 % at 64, 18 % at 128, 10 %
   at 256, 9 % at 512, 15 % at 1,024, rising to 42 % at 8,192 (Table 11, p. 42). At 16 words, 5 of 26
   models average more than twice the target (p. 45). No model consistently exceeds LS 40 at ≥ 4,096
   words (p. 7).
5. **Direction of error:** models overshoot short targets and undershoot long ones (p. 8, Fig. 5;
   p. 46 F.1). Most models also over-generate in Chinese (p. 7, G.3).
6. **Models cannot count their own output.** Asked to append a self-reported word count, models report
   numbers "consistently closer to the instructed length" than the real count, i.e. they anchor on the
   target; GLM-4-9B reports compliance it did not achieve (p. 8; F.1, p. 46). Claude 3.7 Sonnet and
   o3-mini had the most accurate self-reports. A marker every 100 words showed intervals ranging from
   50 to 800 words in a weak model (F.2).
7. **Counting is expensive when it works.** Claude 3.7 Sonnet Thinking counted words explicitly in its
   reasoning: 466 reasoning words for a 16-word output, 5,910 for a 1,088-word output (asked for 1,024),
   9,624 for 8,961 words (asked for 8,192) (Appendix I, from p. 65; summary paragraph).
8. **Padding / degenerate filler:** a GPT-4o judge rated relevance, accuracy, coherence, clarity and
   breadth (told to ignore length). Most models' quality did not fall when following length
   instructions; the authors say this "rules out" repetition or degenerate patterns as the way models
   meet length requirements (K.1; conclusion on p. 75). Exceptions: weak open models (Suri, LongWriter,
   Mistral-7B, Llama-8B) produced "meaningless repetitions" above 8,192 words. Longer actual outputs
   scored higher (Pearson > 0.6 for 10 of 20 models; K.1.2). Caveat: the judge is an LLM, LLM judges
   favour longer text, and the test concerns targets set in the prompt, not a validator demanding more
   words after a draft.
9. **Lazy strategies** (refusal, partial output) are negligible at ≤ 1,024 words, appear at 2,048,
   rise at 4,096 and exceed 10 % on average at 8,192 (p. 9; H.4).
10. **Planning helps long targets.** Author-written outlines given before generation raised LS at
    8,192 words by more than 57 points for four models, best 76.4 against 39.4 for the best unaided
    model (M.3, Table 19).
11. **Adding a format constraint lowers length compliance.** Requiring Markdown, HTML or LaTeX output
    lowered LS for most models at 128-2,048 words, especially at the extremes (Appendix N; OpenAI and
    Google models only; per-format numbers are in figures not captured by the extraction).
12. Input length: longer inputs reduce length compliance (summarisation lowest for 19 of 26 models;
    p. 7, p. 8-9).

### Bearing on the report
- **Line 13 ("the cheapest way to clear 'min 45' is to add seven words"; "padding itself has not been
  observed")** — SHARPENS. A minimum at 15-45 words lies in the range where every tested model meets an
  At Least instruction almost always, and overshoot is the natural direction at short targets (findings
  2, 3, 5). A floor of 45 therefore pushes in the direction the model already errs. LIFEBench does not
  test the case the report worries about (a validator rejecting a draft and the model adding words), so
  padding under a gate remains unobserved; the LLM-judged quality check (finding 8) is weak evidence
  against crude filler only. The "I" label at line 170 stays correct.
- **Line 13, Anthropic guidance that hard numeric style rules are followed closely and distort prose**
  — NEW supporting evidence of a different cost: a model that tries to hit a number spends many
  reasoning tokens counting (finding 7), and its self-count is anchored on the target (finding 6). A
  word rule the model must police itself is both expensive and unreliable; counts belong only in code.
- **Line 18 ("Aim 65-130 words")** — SHARPENS the case for deleting it. An exact or ranged target is the
  hardest form of length instruction: for Claude 3.7 Sonnet the mean absolute deviation at 64-128-word
  targets was 18-24 % (finding 4). A prose "aim" is unenforceable by the writer.
- **Line 109 and line 181 (proposed warnings at about 45-60 words per reveal step and 160 per slide)** —
  SHARPENS. Ceilings are the form models break at short lengths (finding 3), so a 45-60-word step
  ceiling stated in the instructions would be exceeded noticeably more often than a floor, by older
  models at least; a 160-word slide ceiling sits in the range where compliance was ≥ 94 for Claude 3.7.
  Any ceiling must be counted by the validator, as warnings, as the report already says.
- **Line 170 (P1: demote floors to a low tripwire, function gates; evidence "N for floors; I for the
  Goodhart risk")** — CONFIRMS the change; adds a reason: a floor in the 15-45-word range constrains
  nothing a current model would not do anyway, so as an error it mostly catches empty or truncated slides,
  which is what a tripwire is for.
- **Line 149 (P3: write and build in chunks of four to five slides)** — SHARPENS: length following
  gives no reason to chunk. A whole lesson has no total length target, and per-slide targets are in the
  range models handle well. Compliance problems begin around 1,024-2,048 words *per instructed output*
  (findings 2, 4, 9); a 10-18-slide lesson's prose is in that range only if it is treated as one length
  target, which it is not.
- **Line 50 (outline ablation in PPTAgent) and line 140 (planning step)** — CONFIRMS from another task:
  an outline given before generation sharply improves long-output length control (finding 10).
- **Line 141 ("compute, do not recall")** — CONFIRMS by analogy: models cannot count what they wrote
  (finding 6); the same holds for any quantity the model is asked to keep track of mentally.
- **Line 270 (no study of model padding under minimum-length validators)** — CONFIRMS that the gap is
  still open; LIFEBench is the nearest study and does not close it.
- NEW, minor: length behaviour differs by language (over-generation in Chinese). The skill's German and
  Arabic output has its own word-count behaviour (Arabic clitics change what "a word" is), so any
  retained floor or ceiling should not be one number for all three languages.
- NEW, minor: adding an output-format requirement lowers length compliance (finding 11); in this skill
  the prose sits inside JSON fields, which is a further reason to keep length out of the instructions.
- Previously known only from the abstract, now verified: "follow short-length instructions but
  deteriorate sharply beyond a certain threshold"; reasoning models best; failure to reach claimed
  maximum output. Newly established from the full text: the threshold depends on the control method
  (At Least fails from about 1,024 words, At Most fails at ≤ 256 words, Equal To is poor everywhere and
  collapses at ≥ 2,048-4,096), the direction of error, self-count anchoring, and the counting cost.

---

## B13_Kim_2024_FABLES

Kim, Y., Chang, Y., Karpinska, M., Garimella, A., Manjunatha, V., Lo, K., Goyal, T., & Iyyer, M. (2024).
FABLES: Evaluating faithfulness and content selection in book-length summarization. *Conference on
Language Modeling (COLM 2024)*. arXiv:2404.01261v2.

### Identity check
- It is the paper the id claims; full text with appendices (41 pages). Header: "Published as a conference
  paper at COLM 2024" (p. 1) — peer-reviewed conference paper.
- Models: GPT-3.5-Turbo, GPT-4 (0613), GPT-4-Turbo (0125-preview), Mixtral-8x7B, Claude 3 Opus
  (20240229); summaries generated February 2024 (p. 3, footnote 4). Two model generations behind the
  report's target model.
- Task: hierarchical summarisation of 26 novels published 2023-2024 (mean 121K tokens), summaries of
  about 594 tokens (Table 1, p. 3). Narrative fiction, not lecture material.

### Key findings
1. Claim-level faithfulness (human annotators who had read the book; 3,158 claims, 130 summaries):
   Claude 3 Opus 90.9 % faithful, 2.1 % unfaithful, 6.7 % partial; GPT-4 78.2 % / 4.6 % / 16.0 %;
   GPT-4-Turbo 77.6 % / 7.6 % / 12.1 %; GPT-3.5-Turbo 71.5 % / 11.3 % / 13.1 %; Mixtral 68.7 % / 11.5 % /
   17.2 % (Table 2, p. 5). Only 4 of 130 summaries were 100 % faithful (Appendix D, Fig. 9); some had up
   to 66.7 % unfaithful or partly supported claims.
2. Kinds of unfaithful claim (205 analysed): states of characters or relationships 38.6 %, events
   31.5 %, cause/effect 11.2 %, high-level claims 11.2 %, introspection 7.5 %; refuting them needed
   indirect (multi-hop) reasoning in 50.2 %, direct evidence in 36.8 %, subjective 7.2 %, extra outside
   information 5.7 % (Table 3, p. 5).
3. **Omission is the commonest summary-level defect.** Annotator comments flagged omission of important
   information in 52.0 % of Claude 3 Opus summaries, 65.4 % GPT-4, 80.8 % GPT-4-Turbo, 84.6 %
   GPT-3.5-Turbo, 65.4 % Mixtral (Table 6, p. 9). Key events were missing in 33.3-65.4 % of summaries,
   significant details in 16.7-38.5 %, crucial characters in 23.1 % for GPT-4-Turbo and Mixtral (p. 8,
   Fig. 4). Chronology errors in 33.3-61.5 %.
4. **Position effect is about the input, not the output.** Long-context runs (Claude 3 Opus, GPT-4-Turbo,
   chunks ≥ 100K tokens) over-emphasised the *end of the book* at the expense of its beginning: at least
   20 % of Claude 3 Opus summaries, 7.7 % of GPT-4-Turbo (p. 9). Back matter (author biography etc.)
   distorted 19.2-34.6 % of summaries for all models except Claude 3 Opus (Appendix F). The paper has no
   analysis of faithfulness by position *within the generated summary*; the only remark on that is one
   annotator comment that "most of the sentences at the end of the summary are generalized" (p. 35).
5. **LLM raters cannot find unfaithful claims reliably.** Best configuration (Claude 3 Opus given the
   entire book plus one claim) reached F1 0.955 on faithful claims but 0.582 on unfaithful ones;
   GPT-4-Turbo with BM25 retrieval 0.249; with human-chosen evidence 0.259 (Table 5, p. 8). About 75 %
   of missed unfaithful claims needed multi-hop reasoning (Appendix G). Cost of the entire-book rater:
   about $720 (GPT-4-Turbo) and $1,070 (Claude 3 Opus) for 723 claims (Appendix G.5).
6. Human annotation quality: inter-annotator agreement 91.3 %, Cohen's kappa 0.621 on 115 claims;
   self-consistency 46 of 46 (Appendix C). Cost $5.2K, about 11 hours per annotator per book (p. 4).
7. Claim extraction by GPT-4: 100 % precision on 100 sampled claims; 3.8 % of summary sentences missed,
   mostly generic statements (p. 3; Appendix G.4).

### Bearing on the report
- **Line 149 (P3: chunks of four to five slides; evidence "faithfulness declines late in long outputs;
  abstract only")** — CONTRADICTS the attribution. FABLES does not measure faithfulness by position in
  the output. Its positional finding is over-emphasis of the *end of the source* and neglect of its
  beginning (finding 4). The research note traces "late-output drift" to SWE-agent and ReDeck by
  inference, not to a measurement. The chunking row has no measured support from FABLES; see ReDeck
  and LIFEBench sections for whether anything else supports it.
- **Line 52 and line 174 (coverage ledger: every page in the declared range used or skipped with a
  reason)** — SHARPENS and strengthens. Omission is the most frequent defect for every model, including
  the most faithful one (52-85 % of summaries; finding 3), and when a model sees the whole source at
  once it over-weights the end (finding 4). A page-level ledger directly targets both. Evidence label for
  the ledger can move from "S (one benchmark)" to "S (two benchmarks, slides and book summaries)".
  Suggest adding to the ledger check a warning when the first third of the declared page range is cited
  by markedly fewer slides than the last third.
- **Line 52 / line 171 (resolve locators, fuzzy-match quotes)** — CONFIRMS the value of deterministic
  checks and SHARPENS their limit: half of unfaithful claims are wrong by *inference* (states,
  relationships, causes), which a quote match cannot catch. Quote matching guards the `quote`/`given`
  text; claims about why or how something happens still need the reviewer step.
- **Line 56 and line 143 (independent reviewer with only the built lesson and the cited pages)** —
  SHARPENS. Even the best long-context rater found only about 58 % (F1) of unfaithful claims, and giving
  it short human-chosen evidence snippets did worse (0.26) than giving it the whole book (finding 5).
  For the reviewer subagent this argues for giving it the full cited page range rather than extracted
  snippets, and for treating its "all clear" as weak evidence. Older models; the gap may be smaller now.
- **Line 208 (eval probe: quiz written from the source, answered from the lesson; unanswered =
  omission)** — CONFIRMS the need: omission is the dominant failure, and it is invisible to claim-level
  checking, which only inspects what was written.
- **Line 50 (failure profile is omission and wrong specifics, not appearance)** — CONFIRMS from a
  second, peer-reviewed source and a different task.
- Previously known from the abstract: Claude 3 Opus most faithful, unfaithful claims about events and
  states, raters poor, omissions, end-of-book over-emphasis. Now verified with numbers (above). The
  report's reading "faithfulness declines late in long outputs" is not in the paper.

---

## B13_Pang_2025_Paper2Poster

Pang, W., Lin, K. Q., Jian, X., He, X., & Torr, P. (2025). Paper2Poster: Towards Multimodal Poster
Automation from Scientific Papers. *NeurIPS 2025, Datasets and Benchmarks Track*. arXiv:2505.21497v2
(30 Oct 2025).

### Identity check
- It is the paper the id claims; full text with appendices (50 pages). Footer on p. 1 states NeurIPS 2025
  Datasets and Benchmarks Track (peer-reviewed). Table 2 (PaperQuiz) was garbled in the extraction and
  was read from the PDF page image (p. 9).
- Models: GPT-4o (generator and judge), Qwen-2.5-7B / Qwen-2.5-VL-7B; quiz written by o3; readers
  LLaVA-OneVision-7B, Phi-4-multimodal, Llama-4-Scout, o3, GPT-4o mini, Gemini 2.0 Flash (p. 35).
  Mid-2025 generation.
- Task: one poster per paper (100 AI papers, mean 22.6 pages, 12,156 words; author posters mean 774
  words; p. 3). A single-page compression task, not a stepped lesson.

### Key findings
1. **How PaperQuiz works** (p. 5; Appendix F.4, pp. 34-35): o3 reads the paper (converted to Markdown)
   and writes 100 four-option multiple-choice questions per paper: 50 "verbatim" (answer located
   verbatim or nearly so; 13 aspects from title/authors to limitations, including hyper-parameter values
   and numbers in tables) and 50 "interpretive" (purpose, novelty, method, headline findings; still
   answerable from explicit text). Six VLM readers see only the poster image, are told to use no
   outside knowledge, must cite the poster region for each answer, and answer "NA" when the poster lacks
   the information. Raw accuracy is reported, plus a "density-augmented" score that doubles accuracy
   when the poster is no longer than the median human poster and decays to raw accuracy as text grows.
   No no-poster (prior-knowledge) baseline is reported; the papers are 2022-2024 and could be known to
   the readers, so guessing and recall inflate absolute scores by an unknown amount.
2. **Numbers** (Table 2, p. 9; raw overall accuracy): full paper 66.12; author poster 59.15;
   PosterAgent-4o 58.21; PosterAgent-Qwen 57.46; GPT-4o HTML 56.59; OWL-4o 51.04; GPT-4o image 50.18;
   PPTAgent-4o 31.25. Verbatim questions are harder than interpretive ones (verbatim average: paper 67.20,
   author poster 54.93, PosterAgent-4o 51.06, 4o-Image 39.93, PPTAgent 25.81). Closed-source readers
   score far higher than open-source ones (e.g. paper, verbatim: 82.95 against 51.45). Density-augmented
   overall: author poster 111.78, PosterAgent-4o 116.13, paper 71.52.
3. **Appearance against content.** GPT-4o image generation scored the highest visual similarity to the
   author posters (0.76) but the worst perplexity (77.13 against 8-11 for others), the lowest VLM
   "information" score (1.77 out of 5) and a raw quiz score of 50.18 (Table 1, p. 8; Table 2). "Visually
   appealing at first glance" did not carry content (p. 7). Conversely, text-dense blog-like HTML scored
   well on the quiz (56.59) while rated low on visual readability (p. 9). VLM-judge "Engagement" was below
   3 out of 5 for every system including the author posters (p. 7).
4. **Render-feedback loop** (Painter-Commenter, pp. 6-7): each panel is rendered with python-pptx; a VLM
   commenter, given a zoomed-in image of the panel and two in-context reference images (one with severe
   overflow, one well fitted), returns "overflow", "too blank" or "good to go" (prompt on p. 47 region),
   and the panel is revised until it passes or an iteration cap is reached. Its effect is shown only
   qualitatively, on five papers (Appendix, Figs. 17-21): without the commenter, "severe layout defects
   across all test cases, primarily ... text overflow"; with the commenter but no reference images, some
   overflow remained and large blank areas went unflagged. No numeric ablation of the loop is given.
   Overflow still occurred in PosterAgent output (Appendix H.4).
5. **Trade-off between fixing overflow and keeping content:** with the generator fixed, the stricter
   GPT-4o commenter trimmed overflowing text and lowered PaperQuiz by about 2 points (4o-Qwen +2.1 over
   4o-4o) while raising aesthetic scores (VLM judge 3.72 against 3.58) (Appendix E.4).
6. Validation of the quiz as a proxy for human understanding is thin: one PhD student on 5 papers
   (p. 8-9; Appendix G); the VLM judge's run-to-run std < 0.024 is reliability, not validity (Appendix).
7. Cost: PosterAgent-4o 101.1K tokens, about $0.55 per poster, about 4.5 minutes (2.8 minutes
   parallelised); Qwen version 47.6K tokens, $0.0045 (p. 9; Appendix E.1). Layout coordinates were
   computed by a deterministic binary-tree algorithm because "directly predicting numerical coordinates
   using an LLM was unstable" (p. 6).

### Bearing on the report
- **Line 208 (P2 eval probe: a quiz written from the source pages and answered from the lesson text
  only; unanswered = omission)** — CONFIRMS the design and SHARPENS the wording. Copy three features:
  (a) the reader must cite where in the lesson the answer is, and answer "NA" when it is not there,
  so that "NA" counts as an omission rather than a wrong guess; (b) separate verbatim items (specific
  values, definitions, parameters) from interpretive items, since they behave differently (verbatim is
  harder) and map onto the report's "value mismatch" and "omission" distinction; (c) run a
  no-lesson baseline, which Paper2Poster omits, so prior knowledge and guessing (25 % for four options)
  can be subtracted. Also note the absolute scores are low even for the source itself (66 % raw on the
  full paper), so the probe should be read relatively (old skill against new skill), never as a pass
  mark.
- **Line 50 ("the failure profile ... is not appearance")** — CONFIRMS with a second benchmark: the most
  poster-like output carried the least content (finding 3).
- **Line 183 (P3 render-and-measure gate; "overflow and overlap are the commonest slide flaws; vision
  models detect them poorly")** — CONFIRMS that overflow is the dominant layout defect in code-rendered
  output (finding 4) and that a VLM critic needs reference examples to detect it. It SHARPENS the case for
  measuring rather than looking: the paper's own critic needed zoom-in plus positive and negative
  examples and still let overflow through. Note the different medium: PPTX lacks parent-child clipping
  (Appendix H.4); HTML does clip or scroll, which hides overflow instead of showing it, so a DOM measure
  (scrollHeight > clientHeight) is the right detector for this skill.
- **Line 56 / line 143 (reviewer configuration)** — NEW caution: a layout critic that is too strict
  removes content (finding 5). A render gate should report overflow for the author to fix by
  restructuring, not trigger automatic trimming of teaching text.
- **Line 179 (P2 numeric checks; "spatial and numeric fidelity are the weak spots")** — CONFIRMS: LLM
  coordinate prediction was "unstable" and was replaced by an algorithm (finding 7). Supports keeping
  all coordinates inside `viz.js` components.
- Previously known only from the abstract, now verified: the four metrics; GPT-4o posters "visually
  appealing at first glance" with poor PaperQuiz; 87 % fewer tokens. Newly established: who writes and
  answers the quiz, the numbers, the absence of a no-poster baseline and the weak human validation.

---

## B13_Tian_2026_ReDeck

Tian, M., Zeng, Z., Yang, Y., Gao, X., Li, Y., Huang, Z., Wang, X., Lv, C., Cheng, M., Liu, B., Qiu, K., Dai,
Q., Chen, D., Dong, Y., Zheng, X., Li, J., & Luo, C. (2026). ReDeck: Step-Level Render-Grounded
Refinement for Document-to-Slide Generation. arXiv:2609.00194v2 (5 Sep 2026). Microsoft / Fudan.

### Identity check
- It is the paper the id claims; full text with appendices (31 pages). Preprint, no venue stated.
  Authors built both the method and the main benchmark (DeckQuiz) and the probe library; they add
  external benchmarks and a blinded human study to offset this.
- Models: GPT-5.4, Claude-4.6, Gemini-3.1 as agents (100 papers x 3 seeds each); all judges GPT-5.4
  (Section 4.1). Current generation, close to the model that runs this skill. Statistical inference
  (Holm-corrected, task-paired) only for GPT-5.4; the other two backbones are "descriptive
  replications" (App. N).
- Task: research paper to HTML/CSS slide deck (1280 x 720), also tested on PPTX. Slides are free-layout
  HTML, so the model places elements itself, unlike this skill's template-owned layout.

### Key findings
1. **Feedback signal.** After every atomic edit the environment renders the deck in headless
   Chromium (Playwright) and a DOM extractor computes bounding boxes, an overlap matrix, overflow,
   off-canvas indicators and contrast; the agent receives a compact text observation: the change in
   hard-violation count against the session baseline, the IDs and boxes of failing elements, and the
   positions and text previews of main elements (§3.2, p. 5-6; App. A). Screenshots and subjective scores
   are deliberately excluded at the step level because "step-level screenshots often cause the agent
   to hallucinate" (p. 6). A turn-level critic sees source plus rendered PNGs and runs 3-5 probes per
   turn chosen from 237 (geometric checks, BM25 source-retrieval checks for factual claims, VLM rubric
   items), keeping a persistent issue list the agent cannot mark resolved itself (§3.3, §3.4). A
   submission gate rejects any turn whose hard-violation count exceeds the starting baseline.
2. **How common hard layout defects are, with current models.** Before repair, only 64.1 % of the
   GPT-5.4 deck's slides were free of text clipping, element overlap, out-of-bounds placement and image
   clipping (SCR, Table 1, p. 8); 61.2 % for Gemini-3.1, 62.5 % for Claude-4.6. The strongest published
   baseline (DeepPresenter) reached 63.5-66.8 %.
3. **Gains from the full loop** (Table 1, GPT-5.4, from the unrepaired draft T0 to final): content
   fidelity quiz 80.4 → 88.6; clean-slide rate 64.1 → 91.5; aesthetics 2.95 → 3.64 (0-5); information
   design 62.8 → 71.2. Similar for Claude-4.6 (78.5 → 86.8; 62.5 → 89.6).
4. **Which feedback helped** (Table 2, p. 9, GPT-5.4): per-turn natural-language critique
   (Self-Refine or Reflexion) gave SCR 68.2 but *lowered* fidelity to 76.8 and design to 60.5;
   per-turn screenshot critique gave SCR 78.4, fidelity 78.2, design 65.1; render feedback alone gave
   SCR 80.2 but fidelity 78.5 and design 59.4 (below the draft); the turn-level critic alone gave SCR
   60.8 (below the draft) and fidelity 78.7. Only the combination improved all four. Feeding the critic
   source code without rendered images dropped SCR by 17.3 points and design by 6.1 with fidelity
   unchanged (Table 15): text-only critique "cannot localise spatial violations".
5. **Per-step against batched feedback:** observation after every edit (N = 1) beat every 4 edits
   (SCR 87.4, fidelity 86.2) and every 8 (SCR 82.1, fidelity 83.5) (Table 2). Running all 237 probes
   every turn performed near the unrepaired draft (SCR 62.8): the critic kept raising new style
   findings whose repairs broke layout; regressions rose from 8.2 % to 23.5 % of issue-turns (App. Q,
   Fig. 4). A worked trace (App. B): batched edits without per-edit rendering turned 3 hard issues into
   5; in one ablation case one text-only critique turn raised issues from 24 to 31.
6. **Kinds of defect fixed:** geometric (overflow, overlap, clipping, off-canvas) collapse fastest; the
   persistent list then reduces narrative, completeness, correctness and fidelity issues (Fig. 4).
   Factual-correctness issues were few but had the highest reopen rate, "because edits to neighbouring
   text break previously verified claims" (App. Q).
7. **Detector validity:** the GPT-5.4 vision judge of hard violations reached balanced accuracy 0.89
   against two non-author raters on 150 slides; the deterministic DOM check agreed with it on 92 % of
   slides (kappa 0.83) and preserved the full system ranking (App. E).
8. **Cost:** $1.74 and 3,586 s per deck, 14.5x the cost and 8.5x the time of DeepPresenter. Giving
   DeepPresenter the same money (call cap 150 → 2,175) raised its SCR only from 72.0 to 78.0. A routed
   "Lite" version (planning on GPT-5.4, edits and checks on GPT-5.4-nano) cost $0.28 and 1,450 s with
   SCR 89.8 (§4.4; App. O).
9. Human check: three blinded annotators preferred ReDeck over DeepPresenter on 33 of 45 decks for
   presentation quality (0.73, CI 0.59-0.84) and 31 of 45 for faithfulness (0.69) (§4.5, App. D).
   External benchmarks: small gains (DECKBench +0.02-0.03; SlidesGen-Bench quiz +2.6 points).
10. DeckQuiz content probe (App. K): questions written from the paper alone, 5 per type
    (contribution, method, experiment, limitation), distractors drawn from related papers in the same
    discipline, each answer tied to a ≤ 200-token source span, and a **no-context screen**: questions
    the judge answers correctly from the question alone in more than half of three trials are
    regenerated. The authors chose a quiz over a binary checklist because a checklist confuses
    "omitted" with "phrased differently".
11. Generation itself is chunked: one blueprint call for the whole deck (JSON, slide roles and source
    spans), then one independent code-generation call per slide, run in parallel (App. A). Not compared
    with whole-deck generation.

### Bearing on the report
- **Line 183 (P3 render-and-measure gate; "overflow and overlap are the commonest slide flaws; vision
  models detect them poorly"; "adds a dependency to the build")** — SHARPENS, and argues for raising the
  priority. (a) With current models, about 36 % of free-layout HTML slides had a hard layout violation
  before repair (finding 2). (b) The measured signal should be DOM geometry, reported as text with
  element IDs, not a screenshot (finding 1), which is what the report proposes. (c) "Vision models
  detect them poorly" is out of date for current models: a GPT-5.4 judge reached 0.89 balanced
  accuracy; but the DOM check agrees with it 92 % of the time at no model cost, so the conclusion
  (measure, don't look) stands. (d) The dependency objection is weak here: the same headless-browser
  approach is what `ALS pdf` already uses. Caveat: this skill's components own layout, so the defect
  rate will be lower than for free-layout HTML; the rate on built lessons is unmeasured and should be
  measured first (render every example lesson and count).
- **Line 149 (P3 chunks of four to five slides)** — SHARPENS. ReDeck's evidence is about *feedback
  granularity* — observe after each small edit, fix locally, roll back — not about writing in chunks;
  it does show batched feedback (every 4-8 edits) is worse than per-edit, and that batched rewrites
  without observation multiply defects. The nearest analogue for this skill is building after each
  slide or small group of slides, which supports a `--partial` build. ReDeck's own initial generation is
  plan-then-per-slide (finding 11), consistent with but not a test of chunking. Evidence label stays S,
  weak; the stated rationale should change from "faithfulness declines late" to "local feedback
  attributes defects to the edit that caused them".
- **Line 56 / line 143 (open-ended self-critique is the weakest configuration)** — CONFIRMS with a
  current-generation measurement: per-turn natural-language self-critique lowered content fidelity
  (80.4 → 76.8) and design quality while barely improving layout (finding 4). Also CONFIRMS the binary,
  instance-specific checklist idea and adds a constraint: run a few targeted probes per round, not the
  whole checklist every time (finding 5).
- **Line 143 (reviewer subagent)** — SHARPENS: the critic should hold the issue list and the author
  should not be able to mark items resolved (finding 1); a gate should only require "no worse than the
  start" for hard violations.
- **Line 171 / line 54 (numbers and quotes checked deterministically)** — NEW supporting detail: edits
  to neighbouring text reopened previously verified facts more than any other issue type (finding 6),
  so grounding checks must rerun on every build, not once.
- **Line 208 (quiz probe)** — SHARPENS with two transferable design rules (finding 10): a no-context
  screen to drop guessable questions, and distractors from the same discipline so that topic-level
  similarity does not pass.
- **Line 50** (PresentBench fidelity 45.1) — NEW context: with current models and a refinement loop,
  quiz-measured fidelity reached 85-89 %, so absolute fidelity numbers depend heavily on the metric.
- Cost (line 143 "costs tokens; measure"): a full render-critic loop cost 14.5x a baseline deck
  generator (finding 8). The deterministic part (DOM measurement) is nearly free; the expensive part is
  the model critic. This supports doing the cheap gate first.
- Previously known only from the abstract, now verified: step-level render feedback, multi-granular
  critic, submission gate. Newly established: the size of the gains, the feedback modality (DOM text, not
  screenshots), per-step beats batched, NL critique harms, the cost.

---

## B13_Xu_2025

Xu, Y., Ma, X., Qiu, J., & Zhao, H. (2025). Textual-to-Visual Iterative Self-Verification for Slide
Generation. arXiv:2502.15412v1 (21 Feb 2025).

### Identity check
- It is the paper the id claims; full text (15 pages incl. appendices A-B). Preprint; no venue stated.
- Models: Llama-3.1-8B, GPT-4o, Qwen-2.5-7B for content; the reviewer and refiner are "built on top of
  multimodal large language model" without naming which (p. 6). Early-2025 generation.
- Task: generate one *missing* slide (content and JSON layout) given the paper, the slide topic and the
  neighbouring slides; data from the ACL 2024 in-person poster session 1 (number of papers and slides
  not stated, p. 5).

### Key findings
1. **Method:** the JSON layout (positions, sizes, fonts, colours) is rendered to an image in which each
   element is boxed in colour and labelled with its ID; a multimodal reviewer checks overlap, image
   distortion, text overflow, alignment, font hierarchy and balance, and returns structured,
   element-ID-specific numeric suggestions ("increase text box height by 1.2x"); a refiner applies them
   to the JSON under rules (stay within slide bounds, keep aspect ratio) (pp. 4-5; App. A).
2. **Layout results** (Table 2, p. 8; LLM-as-judge, 1-5 scale; reference slides / baseline / text-only
   JSON self-review / rendered-image review): alignment and spacing 4.5 / 2.0 / 2.1 / 3.0; logical flow
   3.7 / 3.0 / 2.6 / 3.8; coherence 3.8 / 3.3 / 3.4 / 3.4; visual appeal 3.5 / 2.0 / 1.8 / 2.8;
   readability 3.8 / 2.5 / 2.4 / 3.0. **Text-only self-verification on the JSON "cannot improve the
   layout quality, even compromise[s] the Logic, Visual Appeal, and Readability"** (p. 8).
3. Defects addressed: overlap, overflow, misalignment, inconsistent spacing, distorted images. Remaining
   failures: severe initial overlaps the reviewer cannot disentangle, weak handling of image-heavy
   slides, and small errors propagating across iterations (p. 8).
4. Content: neighbouring-slide context raised ROUGE (e.g. Llama ROUGE-1 F1 26.79 → 28.40); section
   retrieval traded a little recall for efficiency (Table 1, p. 7). ROUGE against author slides is a weak
   proxy for content quality.
5. Not reported: number of evaluated slides, judge model, variance, iteration counts, cost. No human
   evaluation.

### Bearing on the report
- **Line 183 (render gate)** — CONFIRMS direction (rendering helps a model fix layout it cannot see in
  text) with weak evidence: one small, under-reported study with an unnamed LLM judge and no variance.
  Its useful detail is the *form* of feedback: element IDs drawn on the render and fix suggestions keyed
  to IDs with numeric amounts, which matches the report's message format (line 178).
- **Line 56 (self-critique in the authoring context)** — CONFIRMS: reviewing the textual layout without
  a render did not help and slightly hurt (finding 2), the same result ReDeck found with a current model.
- **Line 179 (numeric checks without new fields)** — weakly CONFIRMS that spatial facts are what text
  review misses; this skill's equivalent is checking values the components lay out (axis ranges,
  indices), which needs no render.
- Not relevant to chunking: it generates one slide at a time by design and does not compare against
  whole-deck generation, although it shows neighbouring slides as context help coherence (finding 4),
  which a chunked workflow would need to supply.
- Previously known only from the abstract; the abstract's "significantly outperforms" is now seen to
  rest on 1-point differences on a 5-point LLM-judge scale of unstated sample size.

---

## B13_Chen_2024_VisEval

Chen, N., Zhang, Y., Xu, J., Ren, K., & Yang, Y. (2024). VisEval: A Benchmark for Data Visualization in
the Era of Large Language Models. arXiv:2407.00981v2 (7 Aug 2024). Microsoft Research / ShanghaiTech.

### Identity check
- It is the paper the id claims; full text with appendices (19 pages). The file is the arXiv version set in
  the IEEE TVCG template with placeholder dates ("Manuscript received xx xxx"), so peer-review status
  cannot be confirmed from the file. (I believe it appeared at IEEE VIS 2024 / TVCG, but did not verify;
  no web requests.)
- Models: GPT-4, GPT-3.5, Gemini-Pro, CodeLlama-7B, temperature 0; readability judged by GPT-4V.
  2023-early-2024 generation, two generations older than the model running this skill.
- Task: natural language plus data tables to a Python (Matplotlib or Seaborn) chart; 2,524 queries,
  1,150 charts, 146 databases, rebuilt from nvBench with expert review; queries every tested model solved
  were removed, so error rates are inflated relative to an unfiltered workload (§4.1).
- Tables 2 and E were readable in the extracted text (column order confirmed against the header lines).

### Key findings
1. **Three failure layers, all checked automatically** (§4.2, Fig. 5): *validity* (code runs and calls
   a show function; sandbox execution plus a surface check), *legality* (chart type, plotted data and sort
   order meet the query; checked deterministically by parsing the rendered SVG and comparing with
   annotated ground truth and "meta-information" that defines a set of acceptable charts rather than one
   exact answer), *readability* (a GPT-4V rating from 1 to 5 fed with the results of two sub-checks).
2. **Failure rates** (Table 2, p. 7, Matplotlib; invalid / illegal / pass): GPT-4 3.29 % / 21.44 % /
   75.27 %; GPT-3.5 8.79 / 29.42 / 61.79; Gemini-Pro 14.35 / 34.06 / 51.59; CodeLlama-7B 42.95 / 28.88 /
   28.17. With Seaborn, GPT-4's invalid rate rose to 25.41 % (pass 58.70 %). Mean readability of passing
   charts 3.5-3.95 of 5; overall quality score at best 2.89 of 5.
3. **Breakdown by sub-check** (Table E, p. 18, share of all charts, Matplotlib, GPT-4 / GPT-3.5):
   execution failure 3.29 / 8.79 %; wrong chart type 2.01 / 2.42 %; **wrong data 11.04 / 18.67 %**
   (largest legality class for every model); wrong order 9.61 / 10.53 %; **layout (overflow or overlap)
   12.02 / 20.64 %**; scale and ticks 26.27 / 21.29 %. So for the strongest model, readability defects
   (layout plus scale) were more frequent than code failures by a wide margin.
4. **Prompt and example change the layout-defect rate sharply** (Table F, p. 18, GPT-3.5, single-table
   queries, Matplotlib): layout errors 22.27 % with the authors' prompt (whose one-shot example rotates
   tick labels and sets integer ticks "to enhance the chart's readability", p. 6) against 51.42 % (LIDA's
   prompt) and 43.13 % (Chat2vis). The prompts differ in more than the example, so the cause is not
   isolated.
5. **Which checks were automatic and how good they were** (§4.2.3, §4.3, p. 5-6): GPT-4V was tried
   for overflow and overlap and its accuracy was "not sufficiently high" (partly-visible letters; the
   model infers whole words from partial text); no number is given. The authors replaced it with a
   **simulated browser that measures the canvas and element boxes in the SVG**; against three experts on
   100 charts this layout check scored **100 %** accuracy. The scale-and-ticks check scored 99 % when the
   parsed tick values were put in the prompt, 92 % without them (GPT-4V misread integer ticks as
   decimals). The readability rating correlated with mean expert rating at SRCC 0.843 (experts with each
   other 0.782); removing the layout check dropped it to 0.675, removing both sub-checks to 0.507
   (Table 1, p. 6). The judge also had to be told not to re-judge data and order, which it doubted even
   when correct.
6. Error typology (§5.2.1): invalid code (wrong API, missing import, non-existent columns), illegal data
   transformation (misread tables, code that does not do what its comment says), illegal visual mapping
   (wrong channel, missing or wrong legend), illegal order, low readability (decimal years, inverted
   axis, truncated axis title, typos). Adding two unused tables to the prompt lowered pass rates for every
   model (Table 4).
7. The authors recommend feeding the readability evaluator back into generation (§6) but do not test it.

### Bearing on the report
- **Line 183 (P3 render-and-measure gate; "vision models detect them poorly")** — CONFIRMS and
  SHARPENS, with the caveat that the vision model is GPT-4V. This is the clearest source for "measure,
  don't look": a browser-based geometry check reached 100 % agreement with experts on overflow and
  overlap where GPT-4V was not good enough to use. Layout defects affected 12 % of GPT-4's charts and
  21 % of GPT-3.5's (finding 3), so they are not rare. The wording "vision models detect them poorly"
  should be dated ("GPT-4V-era vision models"), since ReDeck reports 0.89 balanced accuracy for a
  current judge; the recommendation (a DOM measure) is unchanged and is the cheaper of the two anyway.
- **Line 143 (reviewer subagent) and line 208 (probes)** — NEW, transferable: an LLM judge does better
  when given the measured facts (parsed ticks, overflow results) and told what has already been verified
  (finding 5: 92 → 99 %; SRCC 0.507 → 0.843). For this skill: give the reviewer the validator's output and
  the computed values, and tell it not to re-check what code has checked.
- **Line 141 ("compute, do not recall") and line 179 (numeric checks)** — CONFIRMS by analogy: wrong
  plotted data was the largest correctness class for every model (11-20 % of charts; finding 3), larger
  than wrong chart type. Values that end up in a drawing need to be computed and checked, not written
  from memory. Evidence stays S/I: the task is table-to-chart, not source-to-lesson.
- **Line 3 / line 52 (fail-closed validator, deterministic checks)** — CONFIRMS that the deterministic
  layers (execution, parsed-output comparison, geometry) are the reliable ones and the LLM layer is the
  weak one.
- NEW, weak: the prompt's worked example measurably shifted layout-defect rates (finding 4). The skill's
  starter file and component examples play that role; if they model compact labels and short captions,
  fewer layout warnings should follow. Not isolated in the study; worth checking in the old-against-new
  eval (line 205).
- Previously known only from the abstract, now verified: three dimensions, automated checkers, GPT-4V
  for readability. Newly established: the failure rates per sub-check, that the layout check is a
  browser measurement and not the vision model, and the accuracy figures.

---

## B13_Geng_2025_JSONSchemaBench

Geng, S., Cooper, H., Moskal, M., Jenkins, S., Berman, J., Ranchin, N., West, R., Horvitz, E., & Nori,
H. (2025). JSONSchemaBench: A Rigorous Benchmark of Structured Outputs for Language Models.
arXiv:2501.10868v3 (27 Feb 2025). EPFL / Microsoft / JSON Schema.

### Identity check
- It is the paper the id claims; full text with appendices (32 pages). "Preprint. Under review." (p. 1).
  Authors include developers of Guidance, one of the frameworks compared (Guidance wins most
  comparisons; conflict of interest worth noting).
- Models: Llama-3.2-1B-Instruct for coverage, Llama-3.1-8B-Instruct for efficiency and quality; OpenAI
  and Gemini structured-output APIs with unnamed proprietary models. Not the model that runs this skill,
  and not the setting: these are decoding engines, not a model writing a JSON file with a file tool.
- Table 4 was garbled in the extraction and was read from the PDF page image (p. 9); Figure 6 (per-keyword
  test-suite coverage) is an image and was read from p. 21.

### Key findings
1. **Compliance without and with constrained decoding** (Table 4, p. 9; empirical coverage = share of
   schemas for which the single greedy output validated; 1B model): LM only (prompt plus two examples,
   no constraint) 0.90 on function-call schemas (GlaiveAI), 0.65 GitHub-Easy, 0.46 Snowplow, 0.38
   GitHub-Medium, 0.56 Kubernetes, 0.40 Washington Post, 0.13 GitHub-Hard, 0.21 JSONSchemaStore. Best
   constrained engine (mostly Guidance): 0.96, 0.86, 0.82, 0.69, 0.91, 0.94 (Llamacpp), 0.41, 0.38
   (Llamacpp). Compliance falls steeply with schema size for both (GitHub splits are by field count:
   easy 10-30, medium 30-100, hard 100-500 fields).
2. **Constrained decoding is not a guarantee.** Engines reject many schemas outright (declared coverage
   0.35-1.00) and, of those they accept, still let some invalid outputs through or time out (compliance
   rate 0.06-1.00; Outlines 0.06 on GitHub-Hard). Provider APIs take the opposite stance: OpenAI accepted
   only 6-30 % of real schemas outside function-calling (declared 0.06-0.30; 0.89 on GlaiveAI), Gemini
   8 % of GitHub-Easy, but were ~100 % compliant on what they accepted.
3. **Which schema features break** (JSON Schema Test Suite, Fig. 6, p. 21; Tables 5-6, p. 10): length and
   count keywords are the worst supported. `maxLength`, `minProperties`, `maxProperties`, `$defs` and
   `dependentSchemas` passed 0 % for all four open engines; `minLength`, `minItems`, `maxItems` 0 % for
   three engines and 50 % for Guidance; `patternProperties`, `if-then-else`, `propertyNames`,
   `dependentRequired`, `contains`, `uniqueItems` mostly 0-33 %. Well supported (Guidance 1.00):
   `pattern`, `minimum`/`maximum`, `anyOf`, `items`, `enum` partly. Outlines took 40 s to 10 min on
   `minItems`, `maxItems`, `enum` and arrays (p. 8). Over-constraining (rejecting valid output) was more
   common than under-constraining for three of four engines; XGrammar was the reverse (Table 6).
4. **Quality:** constrained decoding did not hurt and slightly helped reasoning tasks with a two-field
   JSON answer (Llama-3.1-8B; GSM8K 80.1 % LM-only against 83.8 % Guidance; Last Letter 50.7 → 54.0;
   Shuffle Objects 52.6 → 55.9; Table 8, p. 12). One model, simple schemas.
5. Constrained decoding can be faster than unconstrained (up to 50 % in Guidance by fast-forwarding
   forced tokens; Tables 2-3).

### Bearing on the report
- The report does not discuss constrained decoding; line 251 cites the paper but no row depends on it.
  Its bearing is on the design choice at line 3 ("a schema plus a fail-closed validator").
- **Line 3 / line 170-171 (validator as the enforcement point)** — CONFIRMS. Schema compliance from
  prompting alone collapses as schemas grow (finding 1), and even decoding-time enforcement leaves gaps
  (finding 2). Checking after generation with a real validator, then sending the model back, is the only
  route that catches everything; that is what `ALS build` does. (The skill's model is far stronger than
  a 1B model, so its own compliance rate will be much higher; the paper does not measure frontier models
  writing large documents.)
- **Line 170, line 109, line 181 (where length limits live)** — SHARPENS: if anyone later proposes moving
  word floors, ceilings or item counts into the JSON Schema so a structured-output API enforces them,
  this paper shows those are exactly the keywords engines and provider APIs support least (`minLength`,
  `maxLength`, `minItems`, `maxItems`; finding 3), and word counts are not expressible in JSON Schema at
  all. Keep them in `validate.py`, as warnings where the report says so.
- **Line 125-126 of these notes (LIFEBench: format constraints lower length compliance)** — a nuance,
  not a contradiction: JSONSchemaBench found a JSON wrapper did not hurt short reasoning answers when
  enforced by the decoder (finding 4). The two measure different things (length versus accuracy).
- NEW, low priority: schema size matters to compliance (finding 1). The lesson schema is moderate; a
  schema change that adds conditional keywords (`if-then-else`, `dependentRequired`) would be enforced
  by the Python validator anyway, but such keywords are the ones external tools handle worst, so keep
  conditional rules as semantic checks in `validate.py` rather than schema conditionals. Inference.
- Previously known only from the abstract, now verified: 10K schemas, six frameworks, coverage gaps,
  speed-up, small quality gain. Newly established: the size of the LM-only drop and the list of failing
  keywords.

---

## Changes to the plan

Numbered edits to the prioritized change tables. Confidence: high / medium / low.

1. **Render-and-measure gate (line 183): raise from P3 to P2, keep it DOM-based, reword the evidence,
   and cut the first version down.** New evidence cell: "S (overflow or overlap in about 36 % of
   free-layout HTML slides from current models before repair, ReDeck; 12-21 % of generated charts,
   VisEval; a browser geometry check matched experts on 100 % of 100 charts where GPT-4V was not usable,
   VisEval, and agreed with a current vision judge on 92 % of slides, ReDeck)". First version: overflow
   of any text container (scrollHeight > clientHeight or off-frame), overlap of text boxes, minimum font
   size; contrast can follow. Report per slide with element ids as text (ReDeck found screenshots at each
   step made the agent hallucinate). Before building it, render every example lesson in
   `examples/showcase/` once and count defects: this skill's components own the layout, so the rate may
   be far below 36 %; if it is near zero, leave the row at P3. Confidence: medium (strong evidence for
   free-layout output; unmeasured for template-owned layout).
2. **Chunking row (line 149): reword the rationale; keep at P3 or merge into the render gate.** Replace
   "faithfulness declines late in long outputs; abstract only" with "S, weak: no study compares chunked
   with whole-lesson writing. ReDeck shows that feedback after each small edit beats feedback after 4-8
   edits and that unobserved batched edits multiply defects; FABLES measures over-emphasis of the end of
   the *source*, not decline late in the output; length following (LIFEBench) gives no reason to chunk."
   The useful form is "build after each few slides" (needs `--partial`), justified by local error
   attribution, not by faithfulness. Confidence: high that the current rationale is wrong; low on the
   size of any benefit.
3. **Quiz probe (line 208): specify the design.** Add: questions split into verbatim (values,
   definitions) and interpretive (purpose, mechanism) (Paper2Poster); reader must cite the slide and may
   answer "not in lesson", which counts as omission (Paper2Poster); a no-lesson baseline, and
   regeneration of any question answered correctly without the lesson in more than half of three tries
   (ReDeck); distractors from the same field (ReDeck); about 20 questions per lecture (ReDeck used 20 per
   paper, Paper2Poster 100); read relatively (old against new), never as a pass mark (the source paper
   itself scored only 66 % in Paper2Poster). Evidence label: "S (used by three benchmarks; validated
   against humans only on 5 papers in one and through a 45-task preference study in another)".
   Confidence: high.
4. **Coverage ledger (line 174): keep P2, strengthen the evidence, add a position check.** Evidence:
   "S (omission is the commonest defect in two benchmarks: 66.3 % of content errors in SlidesGen-Bench;
   52-85 % of book summaries in FABLES)". Add a warning when the first third of the declared page range
   is cited by markedly fewer slides than the last third (FABLES: models over-weight the end of the
   source). Confidence: medium (the position effect was measured on book-length input; a lecture is
   shorter).
5. **Reviewer subagent (line 143): add three rules.** (a) Give it the whole cited page range, not
   extracted snippets (FABLES: best rater F1 0.58 with the whole book, 0.26 with short evidence);
   (b) give it the validator's output and computed values and tell it what code has already verified
   (VisEval: 92 → 99 %, SRCC 0.51 → 0.84); (c) a few targeted checks per round, the issue list held by the
   reviewer and not closable by the author (ReDeck: all probes every round regressed to the unrepaired
   level, regressions 8 % → 24 %). Also add to the evidence cell: "same-context natural-language
   self-critique lowered content fidelity with a current model (ReDeck 80.4 → 76.8) and did not improve
   layout (Xu 2025)". Confidence: medium-high.
6. **Word floors (line 170) and "Aim 65-130" (line 18): proceed as planned and add the reason.** Floors of
   15-45 words sit where every tested model already over-delivers (LIFEBench: At Least met almost
   always below 512 words; overshoot at short targets), so the floor constrains nothing and should only
   catch empty or truncated slides. Delete "Aim 65-130": ranged or exact targets are the worst-followed
   form (Claude 3.7 mean deviation 18-24 % at 64-128 words) and a model's own word count is anchored on
   the target. Keep the "I" label for padding risk. Confidence: high for deleting the aim; medium for
   the floor reasoning (model generation is early 2025).
7. **Per-step and per-slide ceilings (lines 109, 181): keep as validator warnings only; never state them
   as instructions for the model to police.** LIFEBench: At Most fails at short targets by overshoot
   (Claude 3.7: 82 % mean overshoot at 16 words) and counting costs hundreds of reasoning words. If kept,
   set them per language (German and Arabic word counts differ from English). Confidence: medium.
8. **Grounding checks (line 171): add "rerun on every build".** ReDeck found factual-correctness issues
   were reopened more than any other kind because edits to neighbouring text broke verified claims.
   Already implied by putting them in `ALS build`; say it so that no one moves them to a one-off audit.
   Confidence: medium.
9. **Numeric checks (line 179) and "compute, do not recall" (line 141): evidence cells can cite VisEval**
   (wrong plotted data was the largest correctness class for every model, 11-20 % of charts) and
   Paper2Poster (LLM coordinate prediction "unstable", replaced by an algorithm). Label stays S/I.
   Confidence: medium.
10. **No change from JSONSchemaBench to the tables**; optionally a one-line note under the validator table:
    "keep length and count limits and conditional rules in `validate.py`, not in the JSON Schema; they are
    the keywords structured-output engines enforce least". Confidence: high that it is correct, low that
    it matters now.

## Corrections to the report text

1. **Line 149**, evidence cell: "faithfulness declines late in long outputs" is not in FABLES or any
   supplied source. FABLES measured over-emphasis of the *end of the input book* and neglect of its
   beginning; no supplied paper measured faithfulness by position in the output. The research note traces
   the claim to SWE-agent and ReDeck by inference. Reword as in plan item 2.
2. **Line 183**, evidence cell: "vision models detect them poorly" holds for GPT-4V-era models (VisEval,
   Paper2Poster) and is out of date for current ones (ReDeck: GPT-5.4 judge balanced accuracy 0.89 on hard
   layout violations). Reword: "a browser measurement matched experts where GPT-4V failed (VisEval) and
   matches a current vision judge 92 % of the time at no model cost (ReDeck)". The "adds a dependency"
   objection is weak: `ALS pdf` already drives the headless browser.
3. **Line 13 / line 170**: the Goodhart reasoning can add that a 45-word floor is below what models
   produce unprompted at that scale, so "the cheapest way to clear min 45 is to add seven words" is
   mostly a risk for slides the model meant to keep short; the risk stays unobserved (LIFEBench does not
   test a validator rejecting drafts).
4. **Line 50**: absolute content-fidelity numbers depend heavily on the metric; ReDeck's quiz-measured
   fidelity reached 80-89 % with current models, against the 45.1 quoted from PresentBench. If the line
   uses a number to say "content is the weak spot", note the metric.
5. **Line 251 (B13 row, "questions it answered")**: "readability failure rates" should read "layout and
   readability failure rates (VisEval Table E)"; "gains from render feedback" is answered quantitatively
   only by ReDeck (Paper2Poster's commenter gain is qualitative, five papers; Xu 2025 gives 1-point
   differences on a 5-point LLM-judge scale, sample size not stated).

## Still unresolved

- **Padding under a validator gate.** No supplied source tests a model sent back by a word-floor error.
  Only the transcript reading at line 206 can settle it.
- **Whether chunked writing helps.** No source compares chunked with whole-lesson generation. ReDeck
  and Xu generate per slide by design, without a comparison.
- **The layout-defect rate of this skill's own lessons.** All supplied rates come from free-layout HTML,
  PPTX or Matplotlib. The template owns placement here, so overflow can only come from text length and
  label size. Measure it before deciding the priority of the render gate.
- **Validity of quiz probes as a proxy for learning.** Paper2Poster validated against one human on five
  papers; ReDeck's 45-task human study measured preference, not comprehension. None measures learning.
- **Model generation.** LIFEBench (early 2025), FABLES (early 2024), VisEval (2023-24) and Xu (early 2025)
  tested older models. Only ReDeck tested a current generation, and it is an author-built benchmark judged
  by a same-family model.
- **Per-language length behaviour** for German and Arabic output. LIFEBench covers English and Chinese
  only.
- **The cost of a render-plus-critic loop for this skill.** ReDeck: $1.74 per deck, or $0.28 with routing.
  The deterministic part is nearly free. Whether a model critic adds anything after a DOM gate, for
  template-owned layout, is untested.
