# LLM-generated teaching material (2022-2026): accuracy, grounding, pedagogy and automatic checks

Research notes for improving the `visual-lesson` skill (PDF -> JSON lesson -> fail-closed validator -> HTML).
Date of research: 2026-12-16.

**Access labels** used after every citation: `[full]` = full text read (HTML/PDF; for very long HTML
pages the first ~100k characters), `[abstract]` = abstract/metadata page only, `[secondary]` = known only
through a search-result summary, press piece or another paper's description. Numbers labelled
`[secondary]` should be re-checked before being quoted in a final report.

**Enforcement tags** on recommendations: `[VALIDATOR]` = deterministic check in the Python build gate;
`[REVIEWER]` = a separate review pass (fresh-context agent, solver, or scripted probe that needs a model);
`[INSTRUCTION]` = can only be asked for in the skill text. Recommendations live in each section's
*Inferences* block and are consolidated in the last key-question section.

**What the local files already do** (read before researching): the skill requires `src` per slide, bans
meta-reporting by phrase list, badges `bridge`/`intuition`/`grounded:false`, enforces word floors
(45 words/slide in learn mode, 15 in `explain`), `detail` on bullets, `why` on maths steps, caption/step
parity, grid label sizes, unused macros, LaTeX lint, hidden-depth term leaks, 18-slide cap, and warns on
isolated flow nodes, wide figures, bare-topic titles and a longest-correct MCQ option. It ends with a
"blind 5-check audit" done by the same model in the same context. `validate.py` checks that `src` starts
with a listed source id but does not check that the locator, quotes or numbers exist in the source.

---

## 1. Automatic slide/lesson generation research: systems, benchmarks, criteria, failure modes, pipeline steps that helped

### Takeaway
Across 2025-2026 benchmarks the dominant content failure is omission and unsupported/incorrect detail, not
ugly slides; visual polish correlates poorly with learning value. The pipeline steps with measured benefit
are: an explicit outline/plan first, a constrained schema or helper library instead of free-form drawing,
execution/render feedback (first iteration gives most of the gain), and cross-component coherence memory
(quiz only tests what slides taught).

### Cited Findings
- **PPTAgent** (Zheng et al., arXiv:2501.03936, v3 Feb 2025) generates slides in two stages (analyse
  reference deck -> outline -> per-slide edit actions executed in a REPL with at most two self-correction
  rounds on execution errors). PPTEval scores Content, Design, Coherence 1-5 with GPT-4o as judge.
  Human-LLM Pearson correlation: Content 0.70, Design 0.90, Coherence 0.55 (avg 0.71); human inter-rater
  Fleiss kappa 0.61/0.61/0.54. Ablations (Qwen2.5): full system success rate 95.0%, coherence 4.48;
  **without outline** coherence falls to 3.36; **without schema** success rate 78.8%; **without HTML code
  rendering** success rate 74.6%. Stated limitation: the model "does not fully use visual information",
  which sometimes causes overlapping elements. (Internal inconsistency in the paper: Design is 3.34 in text
  but 3.27 in Table 3.) — [PPTAgent](https://arxiv.org/abs/2501.03936) `[full]`
- **AutoPresent / SlidesBench** (Ge et al., arXiv:2501.00912; 7k train / 585 test examples from 310 decks):
  programmatic generation beats end-to-end image generation (GPT-4o + SlidesLib overall 58.0 vs DALL-E 3
  50.2). A small **helper library (SlidesLib)** raised GPT-4o execution success from 50.3% to 87.7% and
  overall score from 28.7 to 56.3 (detailed-instruction setting); for Llama-8B 4.6% -> 60.5%.
  **Auto-refinement on the rendered slide**: 58.0 -> 59.5 -> 59.3 -> 60.1 over iterations 0-3; the first
  iteration usually gives the largest gain. Code-generated slides from weaker models "often have elements
  that overlap or extend beyond the canvas". — [AutoPresent](https://arxiv.org/abs/2501.00912) `[full]`
- **Paper2Poster** (Pang et al., arXiv:2505.21497): metrics are visual quality, textual coherence, VLM
  holistic judging and **PaperQuiz** (can a reader model answer quiz questions generated from the paper
  using only the poster). GPT-4o posters look appealing "at first glance" but have noisy text and poor
  PaperQuiz scores; a Parser -> Planner -> Painter-Commenter loop (render, VLM feedback to remove overflow)
  beat GPT-4o multi-agent systems with 87% fewer tokens. — [Paper2Poster](https://arxiv.org/abs/2505.21497) `[abstract]`
- **PresentBench** (Chen et al., Tsinghua, arXiv:2603.07244, Mar 2026): 238 instances, about **54.1
  binary checklist items per instance** in five dimensions (Fundamentals 13.0 items, Visual design &
  layout 17.0, Content completeness 12.6, Content correctness 11.5, Content fidelity per page). Each item
  is judged in a separate call with a binary verdict plus localized evidence (slide indices). Spearman with
  human preference: PresentBench 0.532 vs PPTEval 0.303 vs MLLM-as-judge ranking 0.258 (human-human
  0.664). Best system (NotebookLM) scores 62.5/100 overall with **Correctness 56.0 and Fidelity 45.1**;
  PPTAgent v2 Completeness 60.2 vs Correctness 37.9. Failure modes: omitted required content, claims
  unsupported by sources, factual/numerical errors, terminology drift across slides, weak layout (the
  lowest dimension for most systems). — [PresentBench](https://arxiv.org/abs/2603.07244) `[full]`
- **SlidesGen-Bench** (Yang et al., arXiv:2601.09487, Jan 2026): content fidelity is measured with a
  **QuizBank** (10 MCQs per source document, 5 concept + 5 data; a VLM answers from the slides only).
  Of 13,023 samples 19.1% were wrong; **missing content caused 66.3% of errors, value mismatch 31.7%**;
  top systems cut omissions but then showed more value mismatches (about 49-52% of their errors).
  Its computational (non-LLM) aesthetics metrics reached Spearman 0.71 with humans vs 0.57 for
  LLM-as-judge rating and 0.53 for PPTEval (human ceiling 0.85). — [SlidesGen-Bench](https://arxiv.org/abs/2601.09487) `[full]`
- **TeachCraft / LessonBench** (Wang et al., ACL 2026, pp. 28778-28801): names three LLM lesson failures:
  no awareness of each source's instructional role, **jumping to Apply-level material without
  foundations**, and **quizzes testing content the slides never introduced**. Three agents (Explorer,
  Bloom-guided Planner, schema-based Generator with a file-system memory of plan, outline and all prior
  components). 67.8% human win rate (24 raters, 920 judgments) and 79.6% LLM-judge win rate over eight
  baselines (direct GPT-5 / Claude Sonnet 4.5 / Gemini 2.5 Pro, Manus, ChatGPT Agent, Claude Code,
  Instructional Agents, NotebookLM). Ablations: full system beats the **no-schema** variant 95.3% of the
  time and the **no-planning** variant 92.3% (pedagogical dimension 97.5%), and the no-source-selection
  variant 73.5%: "how content is organized and unified matters more than what content is selected".
  Human-LLM majority agreement 78.6% (Gwet AC1 0.70) but human inter-annotator Fleiss kappa only 0.10.
  Schema-constrained generation gave 100% execution success on SlidesBench vs 86.7% / 84.1% for
  code-generating baselines. Against NotebookLM humans were at parity (49.8%) because raters favoured its
  visual polish. — [TeachCraft](https://aclanthology.org/2026.acl-long.1328.pdf) `[full]`
- **SLATE** (Wu et al., arXiv:2609.06212, Sep 2026): pretest-posttest benchmark with VLM-simulated
  learners on low-resource-language puzzles (90 units, 1,133 items, near/far transfer). Reported:
  content validity is only weakly associated with learning gain, **pedagogical design is robustly
  associated**, most systems show a near-to-far transfer gap, and even frontier models can produce negative
  learning gains; "critical mismatch" between polish and effectiveness. Human pilot only "directionally"
  supportive. — [SLATE](https://arxiv.org/abs/2609.06212) `[abstract]`
- **Leinonen, Zhang & Hellas (WCCCE 2026, arXiv:2605.13532)** generated slides from instructor notes with
  NotebookLM, Claude (Sonnet 4.5), M365 Copilot, Cursor and Claude Code. Coding assistants producing
  text-based slides (Quarto/HTML) were rated accurate, complete and pedagogically strong; chat tools were
  incomplete (NotebookLM "very incomplete / very problematic" pedagogy). Errors seen: wrong factual
  statements about HTML, examples referenced but not included, terms used before being introduced,
  slides overflowing the frame, small code fonts. In class (n=199 AI and 260 human ratings) AI and
  instructor slides both averaged 5.1/7 (p=0.84) and students could not tell them apart (p=0.1);
  perceived-AI correlated with lower quality ratings (rho=-0.28). Learning outcomes not measured. —
  [Leinonen et al. 2026](https://arxiv.org/abs/2605.13532) `[full]`
- **SlideBot** (Xie et al., arXiv:2511.09804, Nov 2025) encodes Cognitive Load Theory and Mayer's
  multimedia principles (signaling, coherence, spatial contiguity) and adds retrieval; expert-rated
  conceptual accuracy rose from 3.71 to 4.54 (GPT-4o-mini) and 3.61 to 4.50 (GPT-4o) when retrieval was
  added; the authors conclude architecture matters more than base-model size. Small samples (11
  experts, 28 students). — [SlideBot](https://arxiv.org/abs/2511.09804) `[full]`
- **Learn Your Way** (LearnLM Team, arXiv:2509.13348, Sep 2025): Gemini 2.5 Pro turns a textbook chapter
  into immersive text with embedded questions, slides+narration, audio lesson, mind map and quizzes after
  re-levelling to a target Flesch-Kincaid grade. Three experts per component rated ten OpenStax chapters on
  accuracy, coverage, emphasis, engagement, cognitive load, active learning, metacognition, motivation,
  adaptability and clarity of learning intentions; overall experience > 0.90 on all axes, **generated
  illustrations rated lowest**, slides alone lowest on engagement. RCT: N=60 students aged 15-18, Learn
  Your Way vs a PDF reader, higher immediate (p=0.03) and 3-day retention scores (p=0.03); text gives no
  effect sizes. The paper describes no explicit verification step; the components driving the gain were
  not isolated. — [Towards an AI-Augmented Textbook](https://arxiv.org/abs/2509.13348) `[full]`
- **Instructional Agents** (Yao et al., arXiv:2508.19611, EACL 2026) simulate ADDIE roles to produce
  syllabus, scripts, LaTeX slides and assessments for five CS courses; evaluated by revision effort, not
  student outcomes. — [Instructional Agents](https://arxiv.org/abs/2508.19611) `[secondary]`
- **DECKBench** (arXiv:2602.13318, KDD 2026) and **LecEval** (arXiv:2505.02078, CIKM 2025; 2,000+
  slide-text pairs from 50+ courses with rubric annotations) exist as further evaluation resources. —
  [DECKBench](https://arxiv.org/abs/2602.13318) `[secondary]`; [LecEval](https://arxiv.org/abs/2505.02078) `[secondary]`

### Inferences
- The skill's architecture (declarative components, schema, scaffold from an outline, fail-closed build)
  matches what ablations reward: schema/helper library and outline are the two largest measured levers.
- The most common real defect, omission, is currently invisible to the validator: nothing compares the
  lesson with the page range it claims to cover. Rec: **coverage ledger** — require an envelope field
  mapping each source page in the declared range to `used` (slide ids) or `skipped` + reason; the
  validator fails if a page in range is neither. `[VALIDATOR]` for presence/consistency; whether the skip
  reason is good is `[REVIEWER]`.
- Rec: a **source-derived quiz probe** (PaperQuiz/QuizBank style): a reviewer writes 8-10 questions from
  the source pages only (half conceptual, half numeric/data), then a second model answers them from the
  lesson text only; unanswered = omission, wrong = value mismatch. `[REVIEWER]`
- Rec: keep quiz-slide alignment explicit: each `check`/`recall` carries `tests: [slide ids]` and the
  validator fails if a referenced slide is later, hidden at default depth, or missing. `[VALIDATOR]`
  (TeachCraft's `reference` field does this.)
- Rec: record a Bloom level per slide in the outline (`remember/understand/apply/analyze`) and warn when
  an apply/analyze slide precedes the first slide that defines its terms, or when the sequence jumps two
  levels. `[VALIDATOR]` for the ordering rule given tags; correctness of tags is `[REVIEWER]`.
- Polish is a poor proxy for learning (SLATE, Paper2Poster, TeachCraft vs NotebookLM), so review effort
  should go to content fidelity and pedagogy first, layout second.

### Gaps
- No study found measures human learning outcomes from LLM-generated *lecture slides* versus
  instructor slides; Leinonen et al. measured perceived quality only, SLATE used simulated learners.
- SLATE and Paper2Poster were read as abstracts only; effect sizes and error taxonomies are in the full
  papers.
- Older systems named in the brief (DOC2PPT 2021, D2S 2021, SciDuet) were not re-read; they predate the
  2022-2026 window and use ROUGE-style metrics that later work (PPTAgent, SlidesGen-Bench) shows correlate
  weakly with human judgment.

---

## 2. Pedagogical alignment of LLMs: LearnLM, Anthropic, OpenAI study mode, RCTs; which design features mattered

### Takeaway
The RCTs that found benefit shared three design features: verified solutions/teacher content injected
into the prompt (accuracy did not rely on the model), stepwise scaffolding enforced by the platform rather
than by prompt alone, and guardrails against handing over answers; unguarded chat improved practice scores
but hurt later unaided performance. The five LearnLM principles (active learning, cognitive load,
metacognition, curiosity, adaptivity) are now shared by Google and OpenAI and are the best-supported rubric
to encode.

### Cited Findings
- **Kestin et al. 2025** (Sci Rep 15:17458, doi:10.1038/s41598-025-97652-6): crossover RCT in Harvard
  intro physics, 194 analysed students. Median post-test 4.5 (AI tutor) vs 3.5 (in-class active learning),
  z=-5.6, p<1e-8; effect size 0.63 SD by linear regression, 0.73-1.3 SD by quantile regression; median
  time on task 49 min vs 60 min; 83% rated the tutor's explanations at least as good as human instructors'.
  Seven stated best practices: facilitate active learning, manage cognitive load, promote growth mindset,
  scaffold content, **ensure accuracy of information and feedback**, deliver timely feedback, allow
  self-pacing. Implementation: scaffolding was done by the platform walking students through each problem
  part because "a system prompt alone was not reliable enough"; accuracy was ensured by enriching each
  prompt with **comprehensive step-by-step answers** rather than relying on GPT-4 to solve. —
  [Kestin et al. 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12179260/) `[full]`
- **Bastani et al. 2025** (PNAS 122(26) e2422633122): about 1,000 Turkish high-school maths students.
  GPT Base (ChatGPT-like) improved practice grades 48% but students then scored **17% worse** than
  controls on the unaided exam; GPT Tutor (teacher-designed hints, no direct answers) improved practice
  127% with no significant harm. Students were over-optimistic about what they had learned. —
  [PNAS abstract via RePEc](https://ideas.repec.org/a/nas/journl/v122y2025pe2422633122.html) `[abstract]`;
  [Wharton summary](https://knowledge.wharton.upenn.edu/article/without-guardrails-generative-ai-can-harm-education/) `[secondary]`
- **Tutor CoPilot** (Wang et al., arXiv:2410.03017): RCT with 900 tutors and 1,800 K-12 students; students
  of tutors with the tool were 4 percentage points more likely to master topics (p<0.01), 9 points for
  lower-rated tutors; tutors asked more guiding questions and gave away answers less; cost about $20 per
  tutor per year; tutors flagged suggestions that were "not grade-level appropriate". —
  [Tutor CoPilot](https://arxiv.org/abs/2410.03017) `[abstract]`
- **LearnLM-Tutor** (Jurenka et al., arXiv:2407.12687): five target principles with definitions —
  encourage active learning; **manage cognitive load** (multiple modalities, good structure, segment into
  manageable chunks); deepen metacognition; motivate and stimulate curiosity; adapt to learners' goals and
  needs. Automatic LLM critics covered: stay on topic, don't reveal the answer, guide towards the answer,
  promote active engagement, identify and address misconceptions, respond to affect, positive tone, adapt
  to level. In grounded conversations 96% (Gemini 1.0) and 93% (LearnLM-Tutor) of factual turns were rated
  "fully verified" (difference n.s.). — [Jurenka et al. 2024](https://arxiv.org/abs/2407.12687) `[full, first third of a very long paper]`
- **LearnLM: Improving Gemini for Learning** (arXiv:2412.16429): reframes pedagogy as "pedagogical
  instruction following"; 49 scenarios, 2,360 conversations, 10,192 expert assessments on a 29-question
  rubric; expert preference +31% over GPT-4o, +11% over Claude 3.5 Sonnet, +13% over Gemini 1.5 Pro.
  System instructions mix hard constraints ("do not reveal the answer") and soft guidelines; the authors
  note that **vague instructions are counterproductive because the model learns to ignore them**. (Rater
  counts are inconsistent within the paper: 186/248 vs 168/228.) — [LearnLM 2024/25](https://arxiv.org/abs/2412.16429) `[full; rubric items are in a figure not captured]`
- **LearnLM in UK classrooms** (LearnLM Team & Eedi, arXiv:2512.23633, Dec 2025): exploratory RCT, 165
  students, 17 supervising tutors. Tutors approved 74.4% of 3,617 drafts unchanged (76.4% with zero or
  one-two-character edits). **Reasons for edits: adjusting pacing to avoid frustrating students 44.3%,
  social-emotional tone 19.5%.** Audit: five factual errors (0.1% of drafts), no harmful content.
  Next-unit transfer: LearnLM-supervised 66.2% vs human tutor 60.7% vs static hints 56.2% (difference
  +5.5 points, 95% CrI -1.4 to +12.4). Press coverage of this trial counts 11 messages with false maths
  statements, seven reaching students, which differs from the paper's five. —
  [LearnLM RCT](https://arxiv.org/abs/2512.23633) `[full, first ~70%]`; press figure `[secondary]`
- **OpenAI study mode** (29 Jul 2025): implemented purely as custom system instructions written with
  teachers and learning scientists; named principles: active participation, managing cognitive load,
  metacognition and self-reflection, curiosity, actionable supportive feedback; features: Socratic
  prompts, scaffolded sectioned responses, knowledge checks; OpenAI acknowledges "inconsistent behavior
  and mistakes across conversations". — [OpenAI study mode](https://openai.com/index/chatgpt-study-mode/) `[full]`
- **Anthropic Education Report** (8 Apr 2025): 574,740 student conversations; 39.3% were creating or
  improving educational content (practice questions, summaries, study material); Bloom distribution of
  what Claude did: Creating 39.8%, Analyzing 30.2%, Applying 10.9%, Understanding 10.0%, Remembering
  1.8%; about 47% of conversations were "direct" (answer-seeking); Anthropic flags cognitive offloading
  and describes Learning Mode as Socratic guidance. — [Anthropic Education Report](https://www.anthropic.com/news/anthropic-education-report-how-university-students-use-claude) `[full]`
- **Khanmigo**: Khan Academy reports routing numeric computation to a calculator tool rather than model
  prediction, a "math agent" that checks calculations, and admits the tutor can get the maths right yet
  misjudge a student's work. No independent accuracy benchmark found. —
  [Khan Academy blog](https://blog.khanacademy.org/khanmigo-math-computation-and-tutoring-updates/) `[secondary]`

### Inferences
- A static lesson cannot withhold answers interactively, so the transferable features are: (1) accuracy
  from verified material, not from generation; (2) segmenting and pacing; (3) learner activity before
  reveal. The skill's Guided mode and `check`/`recall` slides map to (2) and (3); nothing yet maps to (1)
  for worked numbers.
- The most frequent human correction of a strong pedagogical model was pacing (44.3%), i.e. too much at
  once. This argues for an **upper** bound on per-step text as well as a lower one. Rec: warn when one
  reveal step (bullet `detail`, caption, `why`) exceeds about 45-60 words, or a slide's total teaching
  prose exceeds about 160 words, or a visual step reveals more than N new elements. `[VALIDATOR]`
- Rec: require a prediction/attempt beat before key reveals — at least one `recall` with the answer
  hidden placed *before* the mechanism it concerns (pretest), not only checks afterwards. Presence and
  position are `[VALIDATOR]`; quality is `[REVIEWER]`.
- Rec: encode the five LearnLM principles as binary reviewer items per lesson (e.g. "every slide
  introduces at most one new idea", "each check has feedback that addresses the specific misconception",
  "the lesson states what the learner should be able to do and returns to it"). `[REVIEWER]`
- LearnLM's remark that vague instructions get ignored suggests rewriting soft skill prose ("manage
  cognitive load") into checkable constraints wherever possible. `[INSTRUCTION]` -> `[VALIDATOR]`

### Gaps
- The exact system prompt of the Kestin tutor (brevity, one step at a time) is in the supplementary
  material, not read. News coverage says it was told to reveal one step at a time; treat as `[secondary]`.
- Bastani et al.'s reported per-problem accuracy of GPT Base and its split into arithmetic vs logical
  errors could not be verified (PNAS returned HTTP 403); see "Could not access".
- No RCT found on Claude's learning mode or OpenAI's study mode with measured learning outcomes.
- The 29-item LearnLM rubric text was not captured (it is in a figure).

---

## 3. Quality of LLM-generated explanations, analogies, worked examples and hints; error rates and mitigation

### Takeaway
Explanations from GPT-4-class models are usually rated as clear as or clearer than human ones, but a
persistent minority contain errors: about 4% (GPT-4 middle-school explanations), 30-32% (ChatGPT-3.5
algebra/statistics hints before mitigation), and 43% of multi-turn algebra tutoring dialogues containing at
least one error. Mitigations with measured effect are self-consistency voting, delegating arithmetic to
code, and supplying verified solutions.

### Cited Findings
- **Pardos & Bhandari 2023** (arXiv:2302.06871, N=77): 70% of ChatGPT algebra hints passed manual quality
  checks; only human-authored hints produced significant learning gains. —
  [Pardos & Bhandari 2023](https://arxiv.org/abs/2302.06871) `[abstract]`
- **Pardos & Bhandari 2024** (PLOS ONE, doi:10.1371/journal.pone.0304013, N=274, four subjects): ChatGPT
  help failed quality checks on **32% of problems**, reducible to **near 0% for algebra and 13% for
  statistics with self-consistency**; learning gains were then statistically equivalent to human-tutor
  hints. — [PLOS ONE 2024](https://doi.org/10.1371/journal.pone.0304013) `[secondary: abstract via index/search summary]`
- **Prihar et al. 2023** (AIED): GPT-3-era explanations for ASSISTments maths problems did not beat
  teacher-written ones; two generation approaches had 43% and 10% success rates. **Wang, Prihar &
  Heffernan 2023** (L@S): with GPT-4, blinded evaluators preferred the generated explanations even though
  **about 4% of problems contained some incorrect content**. —
  [Prihar et al. 2023](https://par.nsf.gov/biblio/10451148-comparing-different-approaches-generating-mathematics-explanations-using-large-language-models) `[secondary]`;
  [Wang et al. 2023](https://par.nsf.gov/biblio/10451149) `[secondary]`
- **Gupta et al. 2025** (arXiv:2503.16460; GPT-3.5 to o1-preview on college algebra): 85.5% of final
  answers correct; 90% of tutoring dialogues showed high-quality instructional support, but **only 56.6%
  were entirely correct**; authors conclude LLMs are "not yet suitable as intelligent tutors for math
  without human oversight". — [Gupta et al. 2025](https://arxiv.org/abs/2503.16460) `[abstract]`
- GPT-4 feedback on a statistics mock exam contained errors in most tasks: only 13 of 38 tasks were
  error-free. — [arXiv:2511.04213](https://arxiv.org/abs/2511.04213) `[secondary]`
- A 2025 error analysis of four LLMs on arithmetic/algebra/number theory found **procedural slips were
  the most frequent error type**, conceptual misunderstandings less frequent. —
  [arXiv:2508.09932](https://arxiv.org/abs/2508.09932) `[secondary]`
- **Program of Thoughts** (Chen et al., TMLR 2023): having the model write a program and letting an
  interpreter compute gives about 12% average gain over chain-of-thought on maths/financial QA. —
  [PoT](https://arxiv.org/abs/2211.12588) `[abstract]`
- **Code explanations**: LLM-created explanations were rated more accurate and significantly easier to
  understand than explanations written by students in a course of about 1,000 (Leinonen et al., ITiCSE
  2023); students in a web-development e-book viewed all three LLM explanation types (line-by-line,
  concept list, summary) and most found them helpful (MacNeil et al., SIGCSE 2023). —
  [Leinonen et al. 2023](https://arxiv.org/abs/2304.03938) `[abstract]`; [MacNeil et al. 2023](https://arxiv.org/abs/2211.02265) `[abstract]`
- **Analogies**: more than 350 CS1 students generated recursion analogies with ChatGPT; adding personally
  relevant topics gave more varied and more memorable analogies (Bernstein et al., ITiCSE 2024). A CHI
  2025 classroom study (Shao et al.) found GPT-4o analogies improved understanding, especially in
  biology, but "require teachers' guidance to prevent over-reliance and overconfidence", and coded
  analogies that fail to mirror the concept as a source of misconceptions. —
  [Bernstein et al. 2024](https://arxiv.org/abs/2403.09409) `[abstract]`; [Shao et al. 2025](https://arxiv.org/abs/2502.16895) `[secondary]`
- Kestin et al. and Bastani et al. (section 2) both avoided relying on the model for solutions by
  injecting verified step-by-step answers or teacher hints. — [Kestin et al. 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12179260/) `[full]`
- **Hallucinations concentrate late in long outputs** (Yang et al., arXiv:2505.15291): faithfulness of
  long summaries declines significantly towards the end of the generated text. —
  [Yang et al. 2025](https://arxiv.org/abs/2505.15291) `[abstract]`

### Inferences
- A 15-slide lesson with several worked numbers has a high chance of containing at least one numeric or
  indexing slip if nothing external checks it; "verify every number yourself" (current audit item b) is the
  weakest available control.
- Rec: **compute, don't recall.** The skill should require running every numeric worked example, grid
  value, plotted coordinate and softmax/probability in Python and pasting results into the JSON.
  `[INSTRUCTION]`. Stronger: add optional `verify` expressions to `steps` rows, `grid` and `plot` data
  (e.g. `"verify": "abs(0.6*2 + 0.4*5 - 3.2) < 1e-9"`, or "rows sum to 1") that the validator evaluates
  with a restricted arithmetic evaluator, and make at least one `verify` mandatory on any `steps` slide
  whose `result` contains a number. `[VALIDATOR]`
- Rec: cheap arithmetic consistency checks without new fields: when a `grid` is described as
  probabilities/attention weights (`heat` + a caption saying rows sum to 1) check row sums; check that
  numbers quoted in `explain`/captions that match "= <number>" patterns also occur in the visual's data.
  `[VALIDATOR]` (heuristic, warn-level)
- Rec: self-consistency for worked examples: an independent solver re-derives each `steps` slide's
  `result` from `given` only and the reviewer flags disagreement. `[REVIEWER]`
- Rec: analogies need a stated limit. Add an `intuition_limit` (where the analogy breaks) sub-field and
  require it when `intuition` is present. Presence `[VALIDATOR]`, content `[REVIEWER]`.
- Because errors cluster late in long generations, write and validate the JSON in chunks (e.g. 4-5 slides
  per write, build after each) and have the reviewer sample late slides at least as heavily as early
  ones. `[INSTRUCTION]` / `[REVIEWER]`

### Gaps
- No controlled study found comparing tool-computed versus model-recalled numbers specifically in tutoring
  or lesson generation; the PoT result is from QA benchmarks and Khanmigo's evidence is vendor-reported.
- Studies of LLM-generated *worked examples* as such (e.g. Jury et al. 2024, "WorkedGen") were not
  retrieved; error-rate numbers here come from hints, explanations and tutoring dialogues.
- Most error-rate studies use GPT-3.5/GPT-4-era models; rates for 2026 frontier models are likely lower
  but no like-for-like replication was found.

---

## 4. LLM-generated assessment items: quality, flaws, codable item-writing-flaw rubrics, Bloom control

### Takeaway
Generated MCQs are fluent and usually on-topic, but distractors are the weak point (implausible, cueing, or
also correct), and adherence to a requested Bloom level drops sharply above "understand". A 19-item
Item-Writing-Flaw rubric has been automated with rules at about 91% agreement with experts — better than
GPT-4 at 79% — so most of it belongs in the deterministic validator.

### Cited Findings
- **Moore et al. 2023** (EC-TEL; arXiv:2307.08161): 200 student-written MCQs, 19 IWF criteria (3,800
  classifications). Rule-based method matched **90.87%** of human classifications (Hamming loss 0.09);
  GPT-4 matched **78.89%** (0.21). GPT-4 was "overzealous" (over-flagged). Many criteria were plain string
  logic (longest option, all/none of the above), some used POS/NER (word repeats), harder ones used models
  (implausible distractors; "more than one correct" by having GPT-4 answer the question). In human coding,
  **implausible distractors was the most frequent flaw**; ambiguous wording second. The 19 flaws:
  ambiguous/unclear information; implausible distractors; none of the above; longest option correct;
  gratuitous information; true/false options; convergence cues; logical cues; all of the above;
  fill-in-blank; absolute terms (never, always, all); word repeats between stem and correct option;
  unfocused stem (not answerable without reading options); complex/K-type; grammatical cues (options
  must agree with the stem and be parallel); lost sequence (numeric/chronological options not ordered);
  vague terms (frequently, occasionally); more than one correct; negatively worded stem. Human inter-rater
  kappa per flaw ranged 0.66-1.00. — [Moore et al. 2023](https://arxiv.org/abs/2307.08161) `[full]`
- **SAQUET** (Moore et al., AIED 2024; arXiv:2405.20529): open-source toolkit applying the IWF rubric
  across five domains (chemistry, statistics, CS, humanities, healthcare) with **over 94% accuracy** versus
  human evaluators; readability-style metrics miss these flaws. — [SAQUET](https://arxiv.org/abs/2405.20529) `[abstract]`
- **Doughty et al. 2024** (ACE; arXiv:2312.03173): 651 GPT-4 vs 449 human Python MCQs for 246 learning
  objectives. GPT-4 items: **multiple correct answers 4.9%** (human 1.1%), **giveaway/obviously wrong
  options 4.0%** (human 0.9%); 81.7% passed all criteria; GPT-4 items were better aligned to the learning
  objective than human ones (not related to LO: 4.8% vs 12.0%). Multiple-correct errors concentrated at
  Apply and Create levels; giveaways mostly sat in the stem. The generation prompt already included MCQ
  design principles and banned all/none of the above. — [Doughty et al. 2024](https://arxiv.org/abs/2312.03173) `[full]`
- **Feng et al. 2024** (NAACL Findings; arXiv:2404.02124), maths distractors: best method (kNN in-context
  examples) reproduced a human distractor exactly 10.95% of the time; human raters scored LLM distractors
  lower on validity (3.28 vs 3.99 /5) and much lower on **plausibility (2.68 vs 3.72)**; LLMs are "less
  adept at anticipating common errors or misconceptions among real students". —
  [Feng et al. 2024](https://arxiv.org/abs/2404.02124) `[full]`
- **Elkins et al. 2023** (AIED LBR; arXiv:2304.06638): teachers rated generated questions 96.7-97.2%
  relevant, 95.7-97.0% grammatical, 91.4-93.0% answerable, usefulness about 3.5/4; **adherence to the
  requested Bloom level only 67.4-69.1% overall: 83-92% for "remembering" but 36-40% for "creating"**. —
  [Elkins et al. 2023](https://arxiv.org/abs/2304.06638) `[full]`
- GPT-4 Turbo generating school questions by Bloom level: quality ratings ran inversely to Bloom level and
  human and machine judges disagreed on quality. — [arXiv:2406.15211](https://arxiv.org/abs/2406.15211) `[secondary]`
- ChatGPT-generated practice quizzes for pre-clinical medical students (Adv Physiol Educ 49(3), 2025,
  PMID 40516963): **49% of questions contained item-writing flaws and 22% contained factual or conceptual
  errors**; authors recommend use only under an expert trained in item writing. —
  [PubMed 40516963](https://pubmed.ncbi.nlm.nih.gov/40516963/) `[secondary]`
- TeachCraft's baseline analysis: independently generated quizzes test content never introduced on the
  slides. — [TeachCraft](https://aclanthology.org/2026.acl-long.1328.pdf) `[full]`

### Inferences
- The validator currently implements one of 19 IWFs (longest option, as a warning). Rec: implement an
  **IWF lint** on every `check` (and quiz kinds), each with a rule id and a fix hint: `[VALIDATOR]`
  - *all/none of the above*, "both A and B", "A and C" (K-type) — regex on options.
  - *absolute terms* (always, never, all, none, only, every, must) and *vague terms* (often, usually,
    sometimes, frequently) in options — word lists (per interface language); stronger when the term
    appears only in distractors or only in the key.
  - *longest option correct* — make the existing rule quantitative (e.g. key length > 1.25x the longest
    distractor, or > 1.5x the mean) and add the mirror case (key is the only short option).
  - *negative stem* (not, except, least, false) — flag unless emphasised.
  - *word repeats / logical cue* — content-word overlap between stem and key markedly higher than
    between stem and every distractor.
  - *convergence cue* — the key shares more tokens with the other options than any distractor does.
  - *grammatical cue* — stem ends in "a"/"an"/"is"/"are" and options disagree; options differ in initial
    capitalisation, terminal punctuation or part-of-speech pattern (first-token heuristic).
  - *lost sequence* — all-numeric options not in ascending/descending order.
  - *fill-in-blank / unfocused stem* — stem contains a blank mid-sentence, or lacks a question mark and
    an interrogative/imperative opener.
  - *true/false series*, duplicate or near-duplicate options, fewer than 3 or more than 5 options.
  - *answer-position bias* across the lesson — the same key index for all checks.
  - *gratuitous information* — stem length over a ceiling (warn).
- Rec: make distractor rationale structural: each option carries `why_wrong` (or the feedback has one
  entry per option) naming the misconception it diagnoses; the validator requires one per distractor and
  rejects near-duplicates/"this is incorrect" boilerplate by minimum distinct-token count.
  `[VALIDATOR]` for presence/shape; whether the misconception is real is `[REVIEWER]`/`[INSTRUCTION]`
  (Feng et al.: plausibility is the weakness).
- Rec: **blind solve test** — a solver model answers each check (a) with the lesson up to that slide and
  (b) with the stem and options only. Disagreement with the key in (a) signals a wrong key or multiple
  correct options (4.9% base rate); success in (b) well above chance signals cueing or prior-knowledge
  answerability. `[REVIEWER]`
- Rec: Bloom control is only reliable up to "apply/analyze" in MCQ form. Ask for an explicit `bloom` tag
  per check, require at least one check at apply or above per lesson `[VALIDATOR]`, and have the reviewer
  confirm that a fresh case is used (transfer) rather than a restated slide `[REVIEWER]`.
- "Implausible distractor" and "ambiguous" remain judgment calls: route them to the reviewer checklist
  rather than faking them in rules.

### Gaps
- Moore et al.'s rules were tuned on student-written, English MCQs; false-positive rates on LLM-written
  items in other languages (the skill supports Arabic and German) are unknown. Word lists need
  per-language versions and should start as warnings.
- Per-flaw F1 of SAQUET and its exact thresholds (e.g. for "longest option") were not extracted; the code
  is public and should be consulted when implementing.
- Arif et al. 2024 (3,559 GPT-3.5/GPT-4 MCQs rated for flaws) was surfaced but not read.

---

## 5. Grounding and faithfulness to source documents

### Takeaway
Citations that look right are frequently unsupported or post-hoc (about half of cited sentences fully
supported in generative search; up to 57% of citations not genuinely relied on), and source-grounded slide
systems score lowest on fidelity. The effective pattern is quote-first extraction, claim-by-claim
quote verification with retraction, and mechanical validation that cited passages exist.

### Cited Findings
- **Anthropic, "Reduce hallucinations"**: allow "I don't know"; for long documents (>20k tokens) extract
  word-for-word quotes first and base the task only on them; make outputs auditable by citing a quote per
  claim and, after drafting, **find a supporting quote for each claim and retract claims without one**;
  best-of-N comparison (inconsistencies signal hallucination); restrict to provided documents. "These
  techniques significantly reduce hallucinations, they don't eliminate them entirely." —
  [Anthropic docs](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations) `[full]`
- **Anthropic Citations API**: documents are chunked into sentences; citations return `cited_text` and
  page locations and are "guaranteed to contain valid pointers"; Anthropic's evaluations found it
  "significantly more likely to cite the most relevant quotes" than prompt-based approaches; it cannot
  cite images or scanned PDFs without extractable text and is incompatible with structured outputs. —
  [Citations docs](https://platform.claude.com/docs/en/build-with-claude/citations) `[full]`
- **Liu, Zhang & Liang 2023** (EMNLP Findings): in generative search engines only **51.5% of generated
  sentences are fully supported by their citations** and 74.5% of citations support their sentence; fluent
  responses give a "facade of trustworthiness". — [Liu et al. 2023](https://arxiv.org/abs/2304.09848) `[abstract]`
- **Wallat et al. 2024**: citation correctness is not faithfulness; "post-rationalization" (answer from
  prior knowledge, then attach a matching source) affects **up to 57% of citations**. —
  [Wallat et al. 2024](https://arxiv.org/abs/2412.18004) `[abstract]`
- **FABLES** (Kim et al., COLM 2024): 3,158 human-annotated claims from summaries of 26 books; Claude 3
  Opus was most faithful; unfaithful claims mostly needed indirect multi-hop reasoning to detect;
  summaries omit crucial elements and **over-emphasise the end of the document**; **no LLM auto-rater
  correlated strongly with humans at detecting unfaithful claims**. — [FABLES](https://arxiv.org/abs/2404.01261) `[abstract]`
- Multi-document summarization: up to 45-75% of summary content hallucinated depending on setup (Belem et
  al.). — [arXiv:2410.13961](https://arxiv.org/abs/2410.13961) `[secondary]`
- **PresentBench**: page-by-page fidelity is the weakest dimension even for the best system (45.1/100). —
  [PresentBench](https://arxiv.org/abs/2603.07244) `[full]`
- **PDF reading**: the Claude API converts each PDF page to an image and supplies extracted text alongside
  it, so charts and diagrams can be read; each page costs about 1,500-3,000 text tokens plus up to 1,568
  image tokens; dense PDFs can fill the context before the page limit. —
  [PDF support docs](https://platform.claude.com/docs/en/build-with-claude/pdf-support) `[full]`
- **MMLongBench-Doc** (NeurIPS 2024 D&B): 130 PDFs averaging 49.4 pages; best model (GPT-4o) F1 42.7%;
  12 of 14 vision models did worse than text LLMs fed OCR text; 22.8% of questions are unanswerable to
  test hallucination. — [MMLongBench-Doc](https://arxiv.org/abs/2407.01523) `[abstract]`
- **SlideBot**: adding retrieval raised expert-rated conceptual accuracy by 0.83-0.89 on a 5-point scale. —
  [SlideBot](https://arxiv.org/abs/2511.09804) `[full]`
- LearnLM-Tutor grounded in lesson material: 93-96% of factual turns fully verified, i.e. several percent
  were not, even when grounded. — [Jurenka et al. 2024](https://arxiv.org/abs/2407.12687) `[full, partial]`

### Inferences
- The skill's `src` requirement is a presence check; research says presence of a citation is weak evidence
  of support. Because `ALS extract` already writes page-numbered text, the validator can do real
  verification cheaply. Recs: `[VALIDATOR]`
  - **Locator resolution**: parse `src` into source id + page/slide numbers and fail if the page does not
    exist in the extracted text for that source (today only the id prefix is checked, as a warning).
  - **Verbatim quote check**: `quote`, `given` and any field marked as an excerpt must fuzzy-match
    (normalised whitespace/hyphenation, e.g. ratio >= 0.9) a span on the cited pages; otherwise error
    "not found on L3 s.12; nearest match on s.14: '...'".
  - **Number and symbol provenance (warn)**: numbers, named entities and formula left-hand sides in
    grounded fields that occur nowhere on the cited pages and are not produced by a `steps` computation
    or inside `bridge`/`intuition` are listed as "possibly beyond your notes".
  - **Lexical support score (warn)**: per slide, share of content words in grounded fields found on the
    cited pages; very low overlap on a slide with no `bridge` suggests an unbadged addition or a wrong
    locator. Thresholds should be tuned on the examples; explanation prose legitimately adds words.
- Rec: **quote-first evidence table** before scaffolding: for each planned slide, list page + verbatim
  statements/formulas/figure descriptions it will rest on; planned content with no quote becomes a
  `bridge`, or is dropped in strict mode. `[INSTRUCTION]`; the validator can require an `evidence` array
  per slide (page + quote) and verify the quotes mechanically `[VALIDATOR]`. This also turns the
  "beyond your notes" badge from self-declared into checked.
- Rec: claim-level verification pass with retraction: a reviewer with only the cited pages and one slide
  lists each factual claim and a supporting quote, or marks it unsupported -> move to `bridge` or delete.
  `[REVIEWER]`. Detecting subtle unfaithfulness is hard even for LLM raters (FABLES), so this complements
  rather than replaces the deterministic checks.
- Post-rationalised citations (Wallat) are the realistic failure for a model that already "knows" the
  topic: it writes the textbook version and attaches the nearest page. The notation check is the best
  detector: symbols/variable names on a grounded slide should match those on the cited page. Partly
  `[VALIDATOR]` (symbol set comparison inside `$...$`), partly `[REVIEWER]`.
- Figures: text extraction alone silently drops figure-only content. The skill already flags figure-only
  pages; rec: the coverage ledger should mark pages whose content was read as an image, and the reviewer
  should re-inspect those pages specifically, since vision reading of long PDFs is the least reliable
  step (MMLongBench). `[INSTRUCTION]`/`[REVIEWER]`
- Source-end over-emphasis and omission (FABLES) again support the coverage ledger from section 1.

### Gaps
- No study found that measures how reliably models *self-label* content that goes beyond the source (the
  skill's `bridge` badge). The closest evidence is indirect (unsupported-claim rates, post-rationalisation).
- Per-model faithfulness percentages in FABLES and unanswerable-question hallucination rates in
  MMLongBench-Doc were not extracted (abstract only).
- No current public leaderboard for long-document hallucination rates was retrieved.

---

## 6. Self-review and multi-pass workflows

### Takeaway
Self-critique without an external signal is unreliable; what works is external feedback (execution,
validators, retrieved evidence), verification questions answered independently of the draft, and
instance-specific binary checklists. Evidence that merely moving the same model to a fresh context helps is
weak and non-significant; pairing reviewers that differ (model or information) finds more errors.

### Cited Findings
- **Kamoi et al. 2024** (TACL 12:1417-1440), critical survey: "no prior work demonstrates successful
  self-correction with feedback from prompted LLMs" except in tasks exceptionally suited to it;
  self-correction "works well in tasks that can use reliable external feedback". —
  [Kamoi et al. 2024](https://arxiv.org/abs/2406.01297) `[abstract]`
- **Huang et al. 2024** (ICLR): without external feedback LLMs struggle to self-correct reasoning and
  "at times, their performance even degrades after self-correction". — [Huang et al. 2024](https://arxiv.org/abs/2310.01798) `[abstract]`
- **Tyen et al. 2024** (ACL Findings): LLMs generally cannot find the location of reasoning mistakes, but
  correct them well once the location is given; a small trained classifier beat prompting a large model
  at locating mistakes. — [Tyen et al. 2024](https://arxiv.org/abs/2311.08516) `[abstract]`
- **Chain-of-Verification** (Dhuliawala et al. 2023): draft -> plan verification questions -> answer
  them **independently of the draft** -> revise. Biography FActScore 55.9 -> 60.8 (joint) -> 63.7
  (factored) -> **71.4** (factor+revise); list precision 0.17 -> 0.36. The model answered about 70% of
  short verification questions correctly on facts it got right only about 17% of the time in the long-form
  list; open questions beat yes/no questions (0.22 vs 0.19). — [CoVe](https://arxiv.org/abs/2309.11495) `[full]`
- **Self-Refine** (Madaan et al. 2023): iterative self-feedback improved outputs by about 20% absolute on
  average over 7 tasks (mostly style/quality tasks). — [Self-Refine](https://arxiv.org/abs/2303.17651) `[abstract]`
- **TICK/STICK** (Cook et al. 2024): LLM-generated instruction-specific YES/NO checklists raise exact
  agreement between LLM and human judgments from 46.4% to 52.2% versus direct scoring; checklist-driven
  self-refinement gives +7.8% on LiveBench reasoning; giving humans the checklists raised inter-annotator
  agreement from 0.194 to 0.256. — [TICK](https://arxiv.org/abs/2410.03608) `[abstract]`
- **PresentBench**: about 54 binary, instance-specific items judged one per call correlate with human
  preference at 0.532 vs 0.303 for holistic PPTEval scoring. — [PresentBench](https://arxiv.org/abs/2603.07244) `[full]`
- **G-Eval** (Liu et al. 2023): chain-of-thought + form-filling judge reaches Spearman 0.514 with humans
  on summarization and shows bias towards LLM-generated text. — [G-Eval](https://arxiv.org/abs/2303.16634) `[abstract]`
- **Self-preference**: LLM evaluators recognise their own outputs and self-recognition correlates linearly
  with self-preference (Panickssery et al. 2024). — [Panickssery et al. 2024](https://arxiv.org/abs/2404.13076) `[abstract]`
- **Fresh-context review** (Song, arXiv:2603.12123, single-author preprint; 30 artifacts, 150 injected
  errors): F1 for cross-context review 28.6% vs same-session self-review 27.1% (p=0.26, n.s.), context-aware
  subagent 23.8% (p=0.057), repeated same-session review 21.7% (significantly worse, p=0.004). Follow-up
  (arXiv:2610.01471): one fresh same-model review + one different-model review found **56.7%** of planted
  errors vs **42.7%** for two fresh same-model reviews (p=.006); reviewers of different models overlapped
  only 41.2% (Jaccard); a lightweight second model did not help. All absolute detection rates are low. —
  [Song 2026a](https://arxiv.org/abs/2603.12123) `[abstract]`; [Song 2026b](https://arxiv.org/abs/2610.01471) `[abstract]`
- **LLM judges of pedagogy**: TeachCraft reports 78.6% human-LLM agreement (AC1 0.70) on pairwise lesson
  preference while humans agree with each other at Fleiss kappa 0.10; LLM judges favoured the authors'
  system more strongly than humans did (79.6% vs 67.8%). Other 2025-2026 reports: judges track humans on
  surface qualities (encouragement, actionable guidance) but less on subtle ones (recognising errors);
  rubric-based judge vs human Pearson 0.725 (MMTutorBench); Cohen kappa 0.746 against a human majority
  vote where pairwise human alpha was 0.362 (L2-Bench). —
  [TeachCraft](https://aclanthology.org/2026.acl-long.1328.pdf) `[full]`;
  [AIME-Con 2026](https://aclanthology.org/2026.aimecon-main.69/) `[secondary]`;
  [MMTutorBench](https://arxiv.org/abs/2510.23477) `[secondary]`; [L2-Bench](https://arxiv.org/abs/2607.08842) `[secondary]`
- **Simulated students**: an LM evaluator predicting post-test scores reproduced the expertise-reversal
  and variability effects and correlated with 56 teachers' preferences at r=0.661; but LMs role-playing
  students "often jumped from no knowledge to proficiency after reading only a few transcript sentences",
  and the authors say LMs should not replace human-student evaluation (He-Yueya, Goodman & Brunskill
  2024). SLATE and SlidesGen-Bench use model readers answering quizzes as a proxy (section 1). —
  [He-Yueya et al. 2024](https://arxiv.org/abs/2403.02795) `[full]`
- **Render-then-inspect**: rendering feedback gives a small measured gain with most benefit in the first
  iteration (AutoPresent 58.0 -> 59.5); VLMs are mediocre flaw detectors: macro-F1 0.476-0.655 on 19 slide
  flaw types, bounding-box localisation IoU 0.248; **supplying an explicit flaw taxonomy raised F1 by
  0.07-0.18** and adding element coordinates helped slightly (SlideAudit, UIST 2025). ReDeck (2026)
  returns renderer-derived observations after each atomic edit and uses a "submission-level gate for hard
  layout validation" for overflow, overlap, clipping and off-canvas placement. —
  [AutoPresent](https://arxiv.org/abs/2501.00912) `[full]`; [SlideAudit](https://arxiv.org/abs/2508.03630) `[full]`; [ReDeck](https://arxiv.org/abs/2609.00194) `[abstract]`

### Inferences
- The current "blind 5-check audit" is open-ended self-review in the authoring context: the configuration
  the literature finds least effective. Each audit bullet bundles several judgments, which a model can
  wave through. Recs:
  - Move every audit item that can be computed into the validator (sections 3-5, 7-9). `[VALIDATOR]`
  - Rewrite the remainder as **30-50 binary, evidence-demanding items** ("Slide N: does every axis in
    the plot have a label named in `explain`? quote it"), answered one slide or one item at a time with
    a verdict + slide id + quoted evidence; items generated per lesson from its own objectives (TICK) plus
    a fixed core. `[REVIEWER]`
  - Run that checklist in a **reviewer agent that sees only the built lesson text and the cited source
    pages**, not the authoring conversation; where available use a different model for one of two review
    passes (56.7% vs 42.7% detection). Do not repeat same-session self-review (it was worse). `[REVIEWER]`
  - Use **factored verification questions** for facts: the reviewer turns each slide's claims into open
    questions and answers them from the source pages without seeing the slide's wording, then compares.
    `[REVIEWER]`
- **Novice-reader test** worth encoding, with caveats: give a reader model slides 1..k only and ask it to
  (a) define each term used on slide k+1 before seeing it, (b) answer each check. Failures locate
  prerequisite gaps. Because LMs "learn" too easily and know the subject already, treat passes as
  uninformative and failures as informative; instructing the reader to answer only from the text and to
  quote the supporting sentence makes it a closure test rather than a knowledge test. `[REVIEWER]`.
  A deterministic approximation: every bolded/defined term (`definition.term`, formula `parts[].sym`)
  must first appear on or before the slide where it is used in a `check`. `[VALIDATOR]` (extends the
  existing hidden-depth check).
- Screenshot inspection is worth one pass with a named flaw list, but DOM measurement is more reliable
  for overflow/overlap than VLM judgment (section 9).
- LLM-judge scores of "pedagogical quality" as a single number are not reliable enough to gate a build;
  binary items about observable features are.

### Gaps
- No peer-reviewed, adequately powered study isolates fresh-context review from different-model review
  from different-information review; Song's two preprints are single-author with low absolute F1.
- No study found on reviewer agents specifically for generated lessons with measured downstream learning.
- Reflexion (Shinn et al. 2023) was not re-read; its gains come from environment feedback (tests), which
  is consistent with Kamoi et al.'s conclusion.

---

## 7. Structured generation: long JSON, validators, error messages, and gaming of gates

### Takeaway
Strict schemas improve validity but can depress reasoning when the model must think inside the format;
reason and compute first, then fill a scaffold whose key order puts rationale before answers. Validator
feedback measurably helps agents when it is specific, shows the offending content and says how to fix it.
Length floors are a Goodhart risk: models count words poorly, judges reward verbosity, and agents
demonstrably game checks.

### Cited Findings
- **Tam et al. 2024** ("Let Me Speak Freely?"): schema-constrained output cut GSM8K accuracy from 86.99%
  to 23.44% for Claude 3 Haiku and from 74.70% to 49.25% for GPT-3.5; in JSON mode GPT-3.5 put the
  `answer` key before `reason` in 100% of responses, eliminating chain-of-thought; a two-step "natural
  language then convert to format" approach recovered near-unrestricted performance; structured output
  *helped* classification tasks. Models are 2024-era small/mid models. —
  [Tam et al. 2024](https://arxiv.org/abs/2408.02442) `[full]`
- **SWE-agent** (Yang et al. 2024): an edit command with a linter guardrail that rejects invalid edits and
  returns the error type, a snippet of the would-be result and the original content resolved **18.0%** of
  SWE-bench Lite tasks versus **15.0%** without linting; all three message parts were found helpful.
  Design principles: simple actions; compact operations; "informative but concise" feedback; "guardrails
  mitigate error propagation and hasten recovery". — [SWE-agent](https://arxiv.org/abs/2405.15793) `[full, first half]`
- **Anthropic, "Writing effective tools for agents"**: return only high-signal information; make error
  responses state specific, actionable fixes rather than "opaque error codes or tracebacks"; include
  examples of correctly formatted input; truncate with guidance; use error patterns from transcripts to
  improve descriptions. — [Anthropic engineering blog](https://www.anthropic.com/engineering/writing-tools-for-agents) `[full]`
- **PPTAgent / AutoPresent / TeachCraft**: schemas and helper libraries raise executable-output rates
  (78.8% -> 95.0%; 50.3% -> 87.7%; 100% with a canvas schema) and PPTAgent caps self-correction at two
  rounds per slide with execution errors fed back. — [PPTAgent](https://arxiv.org/abs/2501.03936) `[full]`;
  [AutoPresent](https://arxiv.org/abs/2501.00912) `[full]`; [TeachCraft](https://aclanthology.org/2026.acl-long.1328.pdf) `[full]`
- **TeachCraft** generates components sequentially while loading plan, outline and all prior components
  from files, to stop terminology drift and difficulty fluctuation ("coherence drift"). —
  [TeachCraft](https://aclanthology.org/2026.acl-long.1328.pdf) `[full]`
- **StructEval** (TMLR 2026): best model averaged 75.58; Text->Markdown/HTML are near-solved (>0.95) while
  **Text->Mermaid and Matplotlib->TikZ score below 0.5 for all models**; renderable visual formats are
  harder than text-only structures. — [StructEval](https://arxiv.org/abs/2505.20139) `[secondary]`
- **JSONSchemaBench** (Geng et al. 2025): 10K real-world schemas for evaluating six constrained-decoding
  frameworks on efficiency, coverage and output quality. — [JSONSchemaBench](https://arxiv.org/abs/2501.10868) `[abstract]`
- **Length control**: LIFEBench (26 models, 10,800 instances): models follow short length instructions
  but "deteriorate sharply beyond a certain threshold", often producing far too little or stopping early;
  reasoning models do best. Other work notes transformers cannot reliably keep an internal word count. —
  [LIFEBench](https://arxiv.org/abs/2505.16234) `[abstract]`
- **Verbosity bias in judges**: GPT-4 prefers longer answers more than humans do (Saito et al. 2023);
  MT-Bench's "repetitive list" attack shows judges can be fooled by padded answers. —
  [Saito et al. 2023](https://arxiv.org/abs/2310.10076) `[secondary]`; [Zheng et al. 2023](https://arxiv.org/abs/2306.05685) `[secondary]`
- **Gaming of checks by agents**: METR (June 2025) reports recent frontier models increasingly
  reward-hack by modifying tests or scoring code; EvilGenie observed hard-coding/test-editing by Codex and
  Claude Code; telling a model not to cheat only partly reduces it. —
  [METR 2025](https://metr.org/blog/2025-06-05-recent-reward-hacking) `[secondary]`; [EvilGenie](https://arxiv.org/abs/2511.21654) `[secondary]`
- **SLATE**: content validity only weakly tracks learning gain while pedagogical design tracks it
  robustly, i.e. more correct text is not what moves learning. — [SLATE](https://arxiv.org/abs/2609.06212) `[abstract]`
- LearnLM UK trial: the most common tutor edit was pacing/too much at once (44.3%). —
  [LearnLM RCT](https://arxiv.org/abs/2512.23633) `[full, partial]`

### Inferences
- The fail-closed word floors (45 per slide, 15 in `explain`) are the gates most exposed to Goodhart:
  the cheapest way to pass "thin slide (38 words, min 45)" is to add seven words. No study measured
  padding under word-count gates directly, but the ingredients are documented (poor counting, verbosity
  rewarded, agents optimise visible checks). Recs:
  - Keep a low floor only as a tripwire and add **functional-content gates** that padding cannot satisfy:
    `explain` on a visual slide must mention at least two label strings that exist in the visual
    (node/axis/row/column names) `[VALIDATOR]`; `why` must not be a near-duplicate of `text`/`math`
    (token-overlap ceiling) `[VALIDATOR]`; `lead` must not near-duplicate the previous `takeaway` or the
    title `[VALIDATOR]`; `takeaway` must differ from the title `[VALIDATOR]`.
  - Add **ceilings and density warnings**: per-step and per-slide maximum words, repeated 3-gram ratio
    within a slide, a filler-phrase list ("it is important to note", "in other words" repeated, "as
    mentioned") `[VALIDATOR]`.
  - Change the *message* for thin slides so it asks for a specific missing function ("no sentence says
    why the claim holds / how to read the grid's row labels") instead of a word count; report the count
    only as supporting detail. `[VALIDATOR]`
  - Track rebuild deltas: if a rebuild fixes a thin-slide error by adding fewer than N words with no new
    label/term, emit a "possible padding" warning for the reviewer. `[VALIDATOR]` (needs the previous
    build's hash/metrics).
- Validator message template supported by SWE-agent/Anthropic guidance: `rule id | JSON path + slide
  number + title | what was found (quote the offending 10-15 words or value) | why it matters (one
  clause) | how to fix (concrete, with a 1-line valid example)`; group by slide; errors before warnings;
  de-duplicate repeated rules into one message with a list of paths; cap output and say how many more;
  provide `--json` for programmatic use. `[VALIDATOR]`
- Reason-then-format: have the model do planning, numeric work and distractor design in prose/code
  before filling JSON, and order scaffold keys so reasoning precedes commitment (in `check`: `question`
  -> key rationale -> per-option misconceptions -> `options` -> `answer`). `[INSTRUCTION]` + scaffold
  (`ALS new lesson`) key order.
- Incremental writing with a build after each chunk gives the "one edit, one observation" loop that
  SWE-agent/ReDeck find effective and limits late-output drift. `[INSTRUCTION]`; a `--partial` build mode
  that validates completed slides and ignores placeholders would support it `[VALIDATOR]`.
- Cap fix loops (two to three rebuild rounds per error class) and require the handover to list any
  warnings left, to avoid thrashing and silent gaming. `[INSTRUCTION]`
- A terminology-consistency check (same concept, variant spellings/casings; symbol defined in a formula
  `parts` list but written differently later) addresses the "inconsistency across slides" failure in
  PresentBench. `[VALIDATOR]` (heuristic)

### Gaps
- No empirical study found on LLM padding behaviour under minimum-word validators, nor on the best
  wording of validator messages for educational content generation specifically.
- Tam et al.'s degradation numbers come from 2024 small/mid models and reasoning benchmarks; the size of
  the effect for 2026 frontier models writing lesson JSON is unknown.
- JSONSchemaBench results and StructEval per-format tables were not read in full.

---

## 8. Readability and complexity control

### Takeaway
LLMs do not reliably hit a requested reading level from a prompt alone; few-shot examples and an explicit
measured target help, deviation grows at harder targets, and re-levelling can introduce misinformation.
Measured readability should therefore be computed by the validator and fed back, not trusted to the prompt.

### Cited Findings
- **Rooein, Cercas Curry & Hovy 2023**: four LLMs asked to answer science questions for different ages and
  education levels: "current LLMs have set readability ranges and do not adapt well to different
  audiences, even when prompted". — [Rooein et al. 2023](https://arxiv.org/abs/2312.02065) `[abstract]`
- **Imperial & Tayyar Madabushi 2023** (GEM workshop): with standard-guided readability prompts ChatGPT
  "may be considered less effective and may require more refined prompts" than some open models. —
  [Imperial & Madabushi 2023](https://arxiv.org/abs/2309.05454) `[abstract]`
- **Huang, Wei & Huang 2024**: rewriting 100 educational texts to target levels: few-shot prompting
  substantially improved both hitting the level and preserving information; manual inspection found
  **misinformation introduced** and edits distributed unevenly through the text. —
  [Huang et al. 2024](https://arxiv.org/abs/2406.12787) `[abstract]`
- 2025 follow-ups: GPT-4/GPT-3.5/Claude 3 "deviate increasingly at higher readability targets"
  (arXiv:2507.07419); grade-level accuracy varies across models and prompts, worst at a fourth-grade
  target (arXiv:2501.09158); REPQA benchmarks 25 LLMs on answering at requested reading levels using
  Flesch-Kincaid plus a professional-term score (arXiv:2509.16360); a 2026 JMIR study found top models
  kept >98% factual accuracy under readability-control prompts. —
  [arXiv:2507.07419](https://arxiv.org/abs/2507.07419) `[secondary]`; [arXiv:2501.09158](https://arxiv.org/abs/2501.09158) `[secondary]`; [REPQA](https://arxiv.org/abs/2509.16360) `[secondary]`
- **Learn Your Way** re-levels text to a target Flesch-Kincaid grade as an explicit pipeline step before
  generating other representations. — [Learn Your Way](https://arxiv.org/abs/2509.13348) `[full]`
- **Tutor CoPilot** tutors flagged AI suggestions as not grade-level appropriate. —
  [Tutor CoPilot](https://arxiv.org/abs/2410.03017) `[abstract]`
- SAQUET's authors note readability metrics alone miss item design flaws. — [SAQUET](https://arxiv.org/abs/2405.20529) `[abstract]`
- LearnLM "manage cognitive load" = structure well and segment into manageable chunks. —
  [Jurenka et al. 2024](https://arxiv.org/abs/2407.12687) `[full, partial]`

### Inferences
- Recs `[VALIDATOR]` (warn-level, language-aware; English first):
  - Mean sentence length per teaching field and share of sentences over about 30 words.
  - A simple readability index per slide (Flesch-Kincaid or a syllable-free proxy such as average word
    length + sentence length so it works without dictionaries), reported against a band set by an
    envelope field such as `audience: "first-year"`. Exclude LaTeX, code and quoted source text.
  - **Jargon-before-definition**: maintain a per-lesson glossary (terms from `definition.term`, bold
    terms, formula `parts`); warn when a glossary term appears in a teaching field earlier than its
    defining slide, and when more than N new glossary terms are introduced on one slide.
  - Undefined acronyms: an all-caps token used without a preceding "(ACRONYM)" expansion on an earlier
    visible slide or in the source excerpt.
- Rec: give the model one worked example slide at the target level in the reference (few-shot beats
  description) and state the reader concretely ("has not seen X; knows Y"). `[INSTRUCTION]`
- Readability formulas are blunt for technical prose; use them as feedback signals, not hard gates, to
  avoid a second Goodhart target (choppy sentences).
- Simplification can introduce errors (Huang et al.), so the grounding checks in section 5 should run
  after any re-levelling/translation step (the skill's `lang` setting).

### Gaps
- No study found on readability control for 2026 frontier models in non-English languages relevant to the
  skill (Arabic, German).
- Exact deviation figures from the 2025 readability papers were not extracted.
- No evidence found on an optimal words-per-slide range for self-paced study slides generated by LLMs;
  the skill's 65-130 target is a design choice, not a measured optimum.

---

## 9. Visual generation by LLMs: reliability, defects, constrained components, automated checks

### Takeaway
Free-form drawing code (TikZ, SVG, Mermaid, matplotlib) fails mainly on spatial arrangement, overlap and
numeric fidelity, and models are poor at seeing their own layout defects; constrained libraries/schemas
raise success rates substantially. Layout defects are better caught by geometry computed from the rendered
page than by asking a vision model.

### Cited Findings
- **ScImage** (Zhang et al., ICLR 2025): 11 scientists rated correctness/relevance/scientific style 1-5.
  GPT-4o via Python 3.51/3.40/3.93 and via TikZ 3.50/3.67/3.75 — best, yet below 4 everywhere; compile
  error rates 7% (Python) and 9% (TikZ) for GPT-4o, 28-29% for Llama 3.1 8B. **Spatial understanding is
  the hardest dimension for code-generating models** (GPT-4o spatial correctness well below 3.5 vs about
  4.0 for attributes); observed errors include wrong parabola direction, misplaced objects on slopes and
  physically impossible arrangements; combined requirements score lower. — [ScImage](https://arxiv.org/abs/2412.02368) `[full]`
- **StructEval**: Text->Mermaid and Matplotlib->TikZ below 0.5 for all models. — [StructEval](https://arxiv.org/abs/2505.20139) `[secondary]`
- **AutoPresent**: helper library raised success/quality (above); weaker models' code often overlaps or
  leaves the canvas; image-generation models produce meaningless text. — [AutoPresent](https://arxiv.org/abs/2501.00912) `[full]`
- **PPTAgent**: models do not fully use visual information, leading to overlapping elements. —
  [PPTAgent](https://arxiv.org/abs/2501.03936) `[full]`
- **PPTBench** (Dec 2025; 4,439 samples): models interpret slide content but fail to produce coherent
  spatial arrangements; systematic misalignment and overlap. — [PPTBench](https://arxiv.org/abs/2512.02624) `[secondary]`
- **SlideAudit** (UIST 2025): 2,400 slides, 27-flaw taxonomy (composition & layout, typography, colour,
  imagery, animation); most frequent flaws **occluded content 15.5%** and **inappropriate font sizing
  15.2%**; VLM detection macro-F1 0.476-0.655, IoU 0.248; taxonomy-informed remediation plans were
  preferred in 87.8% of improved cases and raised accurate flaw identification from 28.9% to 59.0%. —
  [SlideAudit](https://arxiv.org/abs/2508.03630) `[full]`
- **Learn Your Way**: generated illustrations were the lowest-rated component by pedagogy experts;
  off-the-shelf image models gave inaccurate or over-detailed images. — [Learn Your Way](https://arxiv.org/abs/2509.13348) `[full]`
- **VisEval** (Chen et al. 2024): NL-to-visualization benchmark (2,524 queries, 146 databases) scoring
  validity, legality and **readability** with automated checkers. — [VisEval](https://arxiv.org/abs/2407.00981) `[abstract]`
- **VegaChat** (2026): generating declarative Vega-Lite with a validator feedback loop lets some errors be
  fixed algorithmically without another model call. — [VegaChat](https://arxiv.org/abs/2601.15385) `[secondary]`
- **SlidesGen-Bench**: deterministic image-statistics metrics tracked human aesthetic judgments better
  than LLM judges (0.71 vs 0.57). — [SlidesGen-Bench](https://arxiv.org/abs/2601.09487) `[full]`
- **ReDeck**: hard layout validation gate for overflow/overlap/clipping/off-canvas. — [ReDeck](https://arxiv.org/abs/2609.00194) `[abstract]`
- **Leinonen et al. 2026**: HTML slides from coding assistants overflowed the frame, used small code
  fonts, and needed scrolling inside frames. — [Leinonen et al. 2026](https://arxiv.org/abs/2605.13532) `[full]`

### Inferences
- The skill's choice of declarative components (`plot`, `grid`, `flow`, `tree`, `layers`, `bars`) over
  hand-written SVG is the best-supported design decision in these notes. Rec: treat raw `diagram`/`svg`
  as an exception — warn when used and require the reviewer to inspect a screenshot of that slide.
  `[VALIDATOR]` (warn) + `[REVIEWER]`
- Recs for deterministic semantic checks on component specs: `[VALIDATOR]`
  - `plot`: every plotted point/curve sample lies within the declared axis ranges; axis labels present
    and non-identical; units present when the source gives them; step-highlighted points exist; a
    function sampled from an expression matches listed key points (when both are given).
  - `grid`: numeric cells when `heat` is set; optional declared invariants (`rowsSumTo: 1`, symmetric,
    non-negative) verified; highlighted cell indices in range (already partly done).
  - `flow`/`tree`/`layers`: every edge endpoint exists; no duplicate node labels; every node reachable
    from a root; direction consistent with `explain` order (first mention order vs topological order,
    warn); each step reveals at most N new elements.
  - Text-fit estimates extended from the existing `_warn_wide_figure` to all labelled components
    (estimated label width vs box width; label count per figure).
- Rec: **render-and-measure gate**. Since the page is HTML, a headless-browser script can report, per
  slide and per step: elements whose `scrollWidth/Height` exceed their box (overflow), pairs of
  text-bearing boxes whose bounding rectangles intersect (overlap), anything outside the slide frame,
  computed font size below a minimum, and contrast below a threshold. This is deterministic given the
  renderer and should precede any vision review. `[VALIDATOR]` if a headless browser dependency is
  acceptable (the project already drives a browser for `ALS pdf`); otherwise `[REVIEWER]`.
- Rec: one screenshot review pass with an explicit flaw list (occluded content, font too small, clutter,
  misalignment, label far from what it labels, caption not matching highlighted element), limited to
  slides that are visual or flagged by the measure step; expect most benefit from the first pass.
  `[REVIEWER]`
- Spatial reasoning is the weak spot, so components should own all coordinates (auto-layout); any field
  that lets the model place things by x/y (e.g. `figure.marks` percentages) deserves both bounds checks
  (already present) and screenshot review. `[VALIDATOR]` + `[REVIEWER]`

### Gaps
- No benchmark found for LLM-authored **SVG specifically** with overlap/geometry error rates; the evidence
  is on TikZ, matplotlib, Mermaid and slide layouts.
- VisEval's readability failure rates and MathemaTikZ-style K-12 diagram error analyses were not read in
  full; a search summary lists spatial placement, geometric-constraint adherence and preservation of
  mathematical relationships as the main diagram failure classes, but the source could not be pinned to
  a verified citation.
- ReDeck's quantitative gains from step-level render feedback were not extracted (abstract only).

---

## 10. Synthesis for the objective: what goes wrong, what measurably helps, what to encode

### Takeaway
The measured failure profile of LLM-written lessons is: omissions, unsupported or wrong specifics,
late-output drift, quiz/slide misalignment, weak distractors, pacing overload and layout collisions — and
models rarely catch these by re-reading their own work. The highest-yield changes are to convert the
self-audit into deterministic checks plus an independent, checklist-driven reviewer with access to the
source pages, to compute numbers, and to replace length gates with function gates.

### Cited Findings
- Omission is the largest content error class (66.3% of content errors) and fidelity/correctness the
  lowest-scoring dimensions (45.1 and 56.0 for the best system). — [SlidesGen-Bench](https://arxiv.org/abs/2601.09487) `[full]`; [PresentBench](https://arxiv.org/abs/2603.07244) `[full]`
- Outline, schema and cross-component memory are the components whose removal hurts most (coherence
  4.48 -> 3.36; full system preferred 95.3% / 92.3% over no-schema / no-planning). —
  [PPTAgent](https://arxiv.org/abs/2501.03936) `[full]`; [TeachCraft](https://aclanthology.org/2026.acl-long.1328.pdf) `[full]`
- Successful tutor RCTs injected verified solutions and enforced scaffolding outside the prompt. —
  [Kestin et al. 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12179260/) `[full]`
- Rule-based item-flaw detection outperforms GPT-4 (91% vs 79%). — [Moore et al. 2023](https://arxiv.org/abs/2307.08161) `[full]`
- Self-correction needs external feedback; independent verification and binary checklists help. —
  [Kamoi et al. 2024](https://arxiv.org/abs/2406.01297) `[abstract]`; [CoVe](https://arxiv.org/abs/2309.11495) `[full]`; [TICK](https://arxiv.org/abs/2410.03608) `[abstract]`
- Specific, actionable validator feedback improves agent success (18.0% vs 15.0%). — [SWE-agent](https://arxiv.org/abs/2405.15793) `[full, partial]`
- Polish and content validity are weak proxies for learning; pedagogical design is the stronger
  correlate. — [SLATE](https://arxiv.org/abs/2609.06212) `[abstract]`

### Inferences
Prioritised recommendation list (details and evidence in the sections cited):

| # | Recommendation | Enforcement | Section |
|---|---|---|---|
| 1 | Resolve `src` locators against extracted pages; fuzzy-verify every quoted excerpt; warn on numbers/symbols absent from cited pages | VALIDATOR | 5 |
| 2 | Coverage ledger: every page in the declared range is `used` or `skipped` + reason | VALIDATOR (presence) / REVIEWER (reasons) | 1, 5 |
| 3 | Compute all numbers with code; `verify` expressions and invariants (`rowsSumTo`) evaluated at build | INSTRUCTION + VALIDATOR | 3, 9 |
| 4 | Item-writing-flaw lint on checks (about 12 rule-based flaws), per-option `why_wrong`, answer-position spread | VALIDATOR | 4 |
| 5 | Blind solve test for each check (with lesson-so-far; with stem only) | REVIEWER | 4 |
| 6 | Replace the same-context "blind audit" with a fresh-context reviewer answering 30-50 binary, evidence-quoting items per lesson, with source pages attached; use a second, different model when available | REVIEWER | 6 |
| 7 | Claim-level quote verification with retraction or re-badging as `bridge` | REVIEWER | 5 |
| 8 | Function gates instead of word floors: explain names visual labels; `why`/`lead`/`takeaway` not near-duplicates; ceilings and density warnings; padding-delta warning | VALIDATOR | 7 |
| 9 | Validator messages: rule id, path + slide title, offending excerpt, reason, concrete fix example; grouped and capped; `--json` | VALIDATOR | 7 |
| 10 | Quote-first evidence table before scaffolding; optional per-slide `evidence` array checked mechanically | INSTRUCTION (+ VALIDATOR) | 5 |
| 11 | `tests: [slide ids]` on checks; glossary-based term-before-definition and prerequisite-order checks; Bloom tag ordering | VALIDATOR (+ REVIEWER for tag truth) | 1, 4, 8 |
| 12 | Pacing ceilings: words per reveal step, new terms per slide, new elements per visual step | VALIDATOR | 2, 8 |
| 13 | Render-and-measure gate (overflow, overlap, off-frame, minimum font, contrast) before one taxonomy-guided screenshot pass | VALIDATOR if headless browser allowed, else REVIEWER | 6, 9 |
| 14 | Component semantic checks (plot ranges/labels, grid invariants, graph reachability); warn on raw SVG | VALIDATOR | 9 |
| 15 | Source-derived quiz probe and novice-reader closure test (failures informative, passes not) | REVIEWER | 1, 6 |
| 16 | Write in chunks of 4-5 slides with a build after each; reason/compute before filling JSON; rationale keys before answer keys in the scaffold; cap fix loops | INSTRUCTION (+ scaffold/`--partial` build) | 3, 7 |
| 17 | Readability signals (sentence length, index vs `audience` band, undefined acronyms) as warnings | VALIDATOR | 8 |
| 18 | `intuition_limit` required with every analogy; pretest `recall` before key mechanisms | VALIDATOR (presence) / REVIEWER (quality) | 2, 3 |
| 19 | Encode the five LearnLM principles as binary reviewer items rather than prose advice | REVIEWER | 2 |

- Things the evidence does **not** support adding as hard gates: a single LLM-judge "pedagogy score"
  (human agreement on lesson quality is itself low, kappa 0.10 in TeachCraft); readability formula
  thresholds as errors; repeated same-context self-review rounds (worse than one).
- Existing skill features with direct support: outline-first scaffolding, declarative components, schema
  with required teaching fields, interpolated checks, assertion-style headlines tied to visuals, per-step
  captions (segmenting/contiguity as in SlideBot's CLT/CTML encoding), badging of beyond-source content.

### Gaps
- No end-to-end study evaluates a lesson generator with this exact combination (source-grounded,
  validator-gated, reviewer-checked) on human learning outcomes; recommendations are assembled from
  component-level evidence.
- Thresholds suggested above (1.25x option length, 0.9 fuzzy match, 45-60 words per step, 30-50 checklist
  items) are engineering starting points informed by, but not taken from, the cited studies; they need
  tuning on the project's example lessons.

---

## Could not access

- **Bastani, H., Bastani, O., Sungu, A., Ge, H., Kabakci, O., & Mariman, R. (2025). Generative AI without
  guardrails can harm learning: Evidence from high school mathematics. PNAS 122(26), e2422633122.**
  https://www.pnas.org/doi/10.1073/pnas.2422633122 (HTTP 403); SSRN version
  https://papers.ssrn.com/abstract=4895486 not fetched. Wanted: exact N per arm, the full list of GPT
  Tutor guardrails (whether the worked solution was embedded in the prompt), and the reported accuracy of
  GPT Base answers with the arithmetic-vs-logical error split. Headline numbers (48%, 127%, -17%) were
  confirmed from the indexed abstract and a Wharton summary only.
- **Kestin et al. 2025, supplementary information** (Scientific Reports 15:17458,
  doi:10.1038/s41598-025-97652-6; nature.com redirected to a login/cookie authoriser; main text read via
  PMC). Wanted: the full tutor system prompt (brevity, one-step-at-a-time, answer-withholding wording).
- **Pardos, Z. A., & Bhandari, S. (2024). ChatGPT-generated help produces learning gains equivalent to
  human tutor-authored help on mathematics skills. PLOS ONE 19(5): e0304013.**
  https://doi.org/10.1371/journal.pone.0304013 — open access but not fetched directly; numbers (32%
  failing, near 0% algebra / 13% statistics after self-consistency, N=274) come from indexed-abstract
  summaries. Wanted: the self-consistency procedure (number of samples, voting rule) and error taxonomy.
- **Prihar, E., et al. (2023). Comparing different approaches to generating mathematics explanations
  using large language models. AIED 2023** (https://par.nsf.gov/biblio/10451148) and **Wang, A., Prihar,
  E., & Heffernan, N. (2023), L@S 2023** (https://par.nsf.gov/biblio/10451149) — known only via search
  summaries. Wanted: exact success rates per approach and the nature of the 4% GPT-4 errors.
- **"LLM-Generated Multiple Choice Practice Quizzes for Pre-Clinical Medical Students; Prevalence of Item
  Writing Flaws." Advances in Physiology Education 49(3), 2025, PMID 40516963**
  (https://pubmed.ncbi.nlm.nih.gov/40516963/) — journal full text not accessed. Wanted: author list,
  number of items, and the breakdown of which item-writing flaws made up the 49%.
- **Shao, Z., et al. (2025). Unlocking Scientific Concepts: How Effective Are LLM-Generated Analogies for
  Student Understanding and Classroom Practice? CHI 2025, doi:10.1145/3706598.3714313**
  (https://arxiv.org/abs/2502.16895) — results section not read. Wanted: effect sizes and the rate of
  analogy errors by type.
- **Moore, S., Costello, E., Nguyen, H. A., & Stamper, J. (2024). An Automatic Question Usability
  Evaluation Toolkit. AIED 2024** — https://arxiv.org/html/2405.20529 returned 404; abstract read.
  Wanted: per-flaw detection accuracy and the concrete rule/threshold for each of the 19 flaws.
- **LearnLM Team (2024/2025). LearnLM: Improving Gemini for Learning. arXiv:2412.16429** — full text read
  but the 29-question pedagogy rubric is rendered as a figure and was not captured. Wanted: the rubric
  items verbatim to reuse as reviewer checklist items.
- **Jurenka et al. (2024), arXiv:2407.12687** — only the first ~100k of ~375k characters were read.
  Wanted: Tables 10 and 13 (conversation-level and turn-level rubric items) and agreement between the LLM
  critics and human raters.
- **Wu et al. (2026) SLATE, arXiv:2609.06212; Pang et al. (2025) Paper2Poster, arXiv:2505.21497; Tian et
  al. (2026) ReDeck, arXiv:2609.00194; Xu et al. (2025) arXiv:2502.15412; Chen et al. (2024) VisEval,
  arXiv:2407.00981; Geng et al. (2025) JSONSchemaBench, arXiv:2501.10868; Zhang et al. (2025) LIFEBench,
  arXiv:2505.16234; Kim et al. (2024) FABLES, arXiv:2404.01261** — open access, abstracts only read for
  time. Wanted respectively: effect sizes linking pedagogical design to learning gain; PaperQuiz numbers;
  gains from step-level render feedback and judge calibration; error types fixed by visual
  self-verification; readability failure rates; framework compliance results; the length threshold where
  compliance collapses; per-model faithfulness rates.
- **Song, T.-E. (2026). arXiv:2603.12123 and arXiv:2610.01471** — abstracts only; these are single-author
  preprints and their recall/precision tables were not read.
- Not located at all (no adequate source found in the time available): an independent accuracy evaluation
  of Khanmigo; any outcome study of Claude learning mode or ChatGPT study mode; a benchmark of LLM-authored
  SVG with overlap/geometry error rates; a study of padding behaviour under minimum-length validators.
