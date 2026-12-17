# Retry: slides, interpolated testing and worked-example sources

Purpose: lawful open-access copies of sources earlier attempts could not open, for (a) the report on
self-paced step-by-step on-screen lessons with interpolated quiz checks and (b) the fact-check of the
slide-design SOP that cites Alley's assertion-evidence work ("35-45 words per slide", "at least 50 %
visual or white space").

Labels: "[doc]" = read in the document itself; "[snippet]" = search-result snippet only; "[memory]" =
from background knowledge, not verified in this session.

---

## 1. Chan, Meissner & Davis (2018), Psychological Bulletin 144(11), 1111-1146, doi:10.1037/bul0000166

**Status: PARTIAL (no lawful full text exists online; abstract + open reanalysis of its data + the
authors' own later open papers read).**

Routes tried for the article itself:
- OpenAlex record (api.openalex.org, doi:10.1037/bul0000166): `is_oa: false`, `oa_status: closed`, no
  repository full text. Semantic Scholar API: `openAccessPdf: CLOSED`. Europe PMC: "Subscription required".
- OpenAlex lists an OSF record https://osf.io/7wufc : it is the authors' **data** project ("These files
  contain the data that were used to compute the meta-analysis"), one file `TPNL Meta-Analysis Data for
  Sharing.xlsx`; no manuscript. The file download failed on a TLS certificate mismatch at OSF's storage
  host (files.osf.io -> objectstorage host); not bypassed.
- Iowa State Digital Repository (dr.lib.iastate.edu) search API: the 2018 review is **not deposited**
  (several other Chan-lab papers are). works.bepress.com/jason_chan/30 redirects to an Elsevier
  Digital Commons gateway (no file). core.ac.uk returned 403. PubMed page needs cookies.
- Exact-title + "pdf" web searches (standard and extended): only citing papers.

Read instead:
- Abstract (Europe PMC REST API, PsycINFO abstract) [doc].
- **Boustani, S., & Shanks, D. R. (2022). Heterogeneity and publication bias in research on
  test-potentiated new learning. Collabra: Psychology, 8(1), 31996. doi:10.1525/collabra.31996** - CC BY
  version of record on UCL Discovery:
  https://discovery.ucl.ac.uk/id/eprint/10144434/1/Shanks_Heterogeneity%20and%20Publication%20Bias%20in%20Research%20on%20Test-Potentiated%20New%20Learning_VoR.pdf
  (full text read; it re-runs Chan et al.'s meta-analysis on the authors' OSF data).
- **Davis, S. D., Chan, J. C. K., & Wilford, M. M. (2017). The dark side of interpolated testing: Frequent
  switching between retrieval and encoding impairs new learning. JARMAC, 6(4), 434-441** - author
  manuscript in Iowa State repository (full text read):
  https://dr.lib.iastate.edu/server/api/core/bitstreams/9fffb3f8-a405-429e-9fdf-c9ea6a8ab603/content
  (this is the primary study behind the "testing too often impairs new learning" moderator).
- Chan, Ahn, Szpunar, Assadipour & Gill (2025), In-lecture quizzes improve online learning for university
  and community college students, Communications Psychology 3:54 (open; Iowa State repository copy).

### Findings
- Abstract [doc]: testing "reliably potentiates the future learning of new materials by increasing correct
  recall or by reducing erroneous intrusions, and several factors have a powerful impact on whether testing
  potentiates or impairs new learning." Four classes of account: resource, metacognitive, context,
  integration; metaregression gives "considerable support for the integration account".
- Overall effect (as reported and reproduced by Boustani & Shanks, p. 1-2) [secondary, doc]: **Hedges'
  g = 0.44, 95% CI [0.34, 0.54]**, k = 159 effects (t(158)), heterogeneity **I^2 = 86%**, tau = 0.60
  (95% of true effects span roughly -0.76 to 1.64 - "a substantial number of studies finding that testing
  impairs new learning"). Chan et al. found published g = 0.50 vs unpublished g = 0.19 and attributed the
  gap to design confounds, not publication bias (Boustani & Shanks p. 1-2).
- By design (Boustani & Shanks Table 1, p. 4) [secondary, doc]:
  - **Standard design** (study list/segment 1 -> test or restudy -> study new material -> test; e.g.
    Szpunar et al. 2013 video segments): g = 0.75 [0.66, 0.85], k = 84. Bias-corrected: 3PSM 0.52
    [0.34, 0.71]; PET -0.08 [-0.30, 0.14] (not different from zero).
  - **Pre-test design**: g = 0.34 [0.19, 0.50] (Chan et al.'s own figure 0.35 [0.20, 0.50]), k = 45;
    no sign of publication bias. A lag between the pre-test and the new learning "completely eliminates the
    pre-testing effect but has little impact on TPNL" (p. 4).
  - **Interleaved design** (test and new learning intermixed item by item): Chan et al. reported
    -0.02 [-0.16, 0.13]; Boustani & Shanks, after recoding, -0.56 [-0.73, -0.40] (k = 22), i.e.
    interleaving retrieval with new learning **impairs** new learning (PET-corrected 0.02, so uncertain).
  - Pooled across designs, bias-corrected estimates are ~0 (3PSM 0.02; PET -0.02).
- Chan et al.'s meta-regression conclusion, quoted by Boustani & Shanks (Chan et al. p. 1133): integration
  theories "provided better predictions for the data than did all other theories". Boustani & Shanks show
  the ranking differs by design (Table 2), so the theoretical conclusion is fragile.
- Online vs lab (Chan et al. 2025, p. 1, citing the 2018 meta-analysis as ref. 6) [doc]: "online
  (g = 0.69) and lab (g = 0.76) studies produce comparable effect sizes", but "only three of the included
  studies were conducted online". TPNL observed with word lists, paired associates, spatial routes, text
  passages and video lectures (same page).
- **How often to test** - Davis, Chan & Wilford (2017) [doc]: N = 376; 20 face-name (original) then
  face-profession (new) items; interpolated retrieval vs restudy, switching between old-item
  retrieval and new learning every 1, 2, 5, 10 or 20 trials (39, 19, 7, 3, 0 switches). Retrieval vs
  restudy effect on new learning: 0 switches **d = +.83**; 3 switches d = +.41 (p = .085); 7 switches
  **d = -.48**; 19 switches d = -.60; 39 switches **d = -1.03**. "Increasing task-switch frequency first
  reduced the benefit of retrieval practice on new learning, and then reversed and magnified the
  impairment." Restudy was not affected by switch frequency. Caveat stated by the authors: AB-AD
  paired-associate materials; may not generalise to other material types.
- Number of tests / spacing / material type as numeric moderators of the 2018 meta-analysis: **not
  verified** - these tables are only in the paywalled article. Search snippets said feedback weakened the
  effect but was confounded with interleaving [snippet, unverified].

### What it implies
- Interpolated quizzes **between blocks** of a lesson (test segment n, then present segment n+1) are the
  supported pattern (standard design, g ~ 0.75 uncorrected; real but smaller after bias correction).
- **Do not interleave** a retrieval question after every single new item: item-by-item alternation
  between retrieving old material and encoding new material impaired new learning (d up to -1.03) in the
  one study that varied frequency. A check every few steps (after a coherent chunk) is safer than after
  every step. Note the frequency result comes from paired associates, not prose or video.
- Effect is heterogeneous and publication-bias-sensitive; the report should describe it as "likely
  helpful, size uncertain", not as a fixed g = 0.44.

---

## 2. Alley, M., & Neeley, K. A. (2005). Rethinking the design of presentation slides: A case for sentence headlines and visual evidence. Technical Communication, 52(4), 417-426.

**Status: FULL TEXT READ.** Scan of the published article (journal pages 417-426) hosted by the first
author on Penn State's assertion-evidence site: https://writing.engr.psu.edu/ae_rethinking.pdf (linked from
https://writing.engr.psu.edu/research.html, where the site lists it under the alternative subtitle "The
Assertion-Evidence Approach"). OCR text is imperfect but complete. (Note: OpenAlex has no OA record for this
article; the ASEE paper doi:10.18260/1-2--11436 "Rethinking the design of presentation slides" is a
different, 2003-era Alley & Robertshaw conference paper - likely the file obtained by mistake earlier.)

### Findings [doc]
- Type of paper: "Applied theory" argument plus a dissemination report; it contains **no controlled
  experiment**. The conclusion says testing "needs to determine the effectiveness of the design in terms of
  both audience comprehension and audience retention" (p. 425).
- Origin of the guidelines (p. 419): refined through critique sessions of "more than 400 technical
  presentations given over four years at Virginia Tech", where audiences discussed what they had
  comprehended and remembered; builds on a Lawrence Livermore National Laboratory design (Gottlieb 2002).
- **Table 1, "Guidelines for the alternative design of presentation slides (Alley 2003a)"** (p. 420) -
  i.e. sourced to the first edition of *The Craft of Scientific Presentations* - exact content:
  - Style: sentence headline stating the slide's main assertion on every slide but the title slide,
    left-justified in the upper left corner; body presents supporting evidence visually ("with images,
    graphs, or visual arrangements of text (such as a table or text blocks connected by arrows)"); avoid
    bulleted lists; "Limit the number of slides so that at least 1 minute can be spent on each slide".
  - Typography: sans serif such as Arial (boldface in rooms seating more than 20); "use **28 point** type
    for the headline and **18-24 point** type for the body text"; avoid all capitals.
  - Layout: "Keep blocks of text, including headlines, to **one or two lines**." "Keep lists to two,
    three, or four items." "**Be generous with white space**, but give preference to internal white space
    between text blocks and graphic elements within the slide, as opposed to border white space".
  - Organization: image on title slide; mnemonic images on mapping slide; end with conclusion slide.
- **No words-per-slide figure and no percentage of visual or white space** appear anywhere in the
  article. The only numeric layout rules are 1-2 lines per text block (headline included), 2-4 list items,
  28 pt / 18-24 pt type, and >= 1 minute per slide.
- Evidence offered: argument from cognitive psychology citations (Paivio's dual coding, Sadoski & Paivio
  2001, Mayer 2001, Carney & Levin 2002: representational images aid recall, decorative ones may reduce
  it; Toulmin for persuasion), worked example slides, and a **survey of 62 workshop participants** at
  least three months later (Table 2, p. 424): sentence headlines used on all/most/some/no slides 32/35/26/7%;
  visual evidence on all/most/some/no slides 37/45/18/0%; audience reaction mostly receptive 57%, somewhat
  receptive 18%, mixed 21%, somewhat or mostly averse 4%.
- The article frames slides as projected **behind a speaker**; it also argues sentence headlines help
  "when the audience utilizes the slides as a set of notes" (p. 419) - an argument, not a test.

### What it implies
- The SOP's "35-45 words per slide" and "at least 50 % visual or white space" are **not in this
  article**. What Alley & Neeley actually state is qualitative ("be generous with white space") plus line
  and type-size limits. Attribute any word or percentage rule elsewhere or drop it.
- The design rules here are expert recommendations from critique sessions, not experimental findings.

---

## 3a. Garner, J. K., Alley, M., Gaudelli, A. F., & Zappe, S. E. (2009). Common use of PowerPoint versus the assertion-evidence structure: A cognitive psychology perspective. Technical Communication, 56(4), 331-345.

**Status: FULL TEXT READ.** Published-article scan on the author's Penn State site:
https://writing.engr.psu.edu/ae_psychology.pdf (linked from https://writing.engr.psu.edu/research.html).

### Findings [doc]
- Design: **descriptive content analysis plus theoretical argument; no learning experiment.** 2,025 slides
  coded: 501 slides / 36 sets from professionals (Army Research Lab, Brookhaven, EPA, NIOSH, Sandia, United
  Technologies); 1,009 slides / 48 sets from the 2008 ASEE conference; 515 slides / 33 sets from
  international PhD students (16 countries). Title, acknowledgement and placeholder slides excluded.
- Table 1 (p. 333): phrase headline on 92 / 84 / 94 % of slides per set; bullet list on 63 / 69 / 75 %;
  phrase headline + bullets 59 / 63 / 71 %. ~65 % of slides followed the topic-subtopic default.
- **Table 2 (p. 339): "Number of words per slide" in common practice = 43 (SD 18) professionals,
  33 (SD 12) conference, 39 (SD 13) PhD students; lines of text per slide = 8 in each group;** slides with
  graphics 61 / 42 / 61 %. Text p. 338: at the conference, 33 words per slide with ~1 min per slide;
  "1 min is not enough time for an audience to read and comprehend 33 words on a slide and to listen to
  and comprehend the speaker, who is likely speaking at a rate of 120 words/min."
- PowerPoint default body text box "occupies 60% of the space on the slide master" (p. 338) - this is the
  only percentage-of-area figure in the paper, and it describes the default, not a target.
- A-E guidance restated: sentence headline "no more than two lines" (p. 342, citing Alley 2003; Atkinson
  2005; Doumont 2007); headline "taking up no more than two lines when written in 28-point font" (p. 342);
  "the presenter should spend at least 1.5 min speaking about the typical slide (Alley 2003, 116)", i.e.
  about 180 words of speech summarised by the headline.
- Image classification of common-practice graphics (Table 3, p. 340): decorate 5/5/0 %, partially
  represent 12/15/5 %, represent 53/46/57 %, explain 30/35/37 %.
- Evidence status stated by the authors (p. 342): "only a few formal experiments have been published on
  this structure (for example, Alley and colleagues 2006)".

### What it implies
- **Likely origin of a "35-45 words per slide" figure:** 33-43 words is what Garner et al. measured on
  *ordinary bullet-list slides* they criticise as too wordy. It is not an A-E recommendation; using it as a
  target inverts the source. (Inference - the SOP's own source chain was not checked here.)
- All presenter-context: slides are projected while a speaker talks; the arguments rest on redundancy
  with speech.

## 3b. Garner, J. K., & Alley, M. P. (2016). Slide structure can influence the presenter's understanding of the presentation's content. International Journal of Engineering Education, 32(1A), 39-54.

**Status: FULL TEXT READ (updated).** Published version (IJEE typeset PDF, pp. 39-54) posted by the
author and linked from the assertion-evidence site's research page (https://www.assertion-evidence.com/research-papers.html):
https://writing.engr.psu.edu/Garner_et_al_2016.pdf

First routes that failed (kept for the record): IJEE issue page https://www.ijee.ie/contents/c320116A.html
links https://www.ijee.ie/latestissues/Vol32-1A/05_ijee3175ns.pdf, which returns HTTP 401 (subscriber
login); not listed on writing.engr.psu.edu/research.html; pure.psu.edu 403; Dialnet record
(https://dialnet.unirioja.es/servlet/articulo?codigo=6902014) abstract only.

**Full-text findings (2016 article) [doc]:**
- Analysed n = 107: 57 A-E (53 compliant from the A-E condition + 4 from the open condition who chose
  A-E) vs 50 topic-subtopic (from the open condition); hybrids excluded (Table 1). Prior knowledge
  2.34 (SD 1.39) vs 2.71.
- Post-test: **total points did not differ significantly** (open 10.19, SD 3.30 vs A-E 10.97, SD 3.76;
  Table 2); misconceptions and secondary information also n.s. The control/manipulation-check question
  (content no one made slides about) was identical, 4.51 vs 4.51. **Probe questions (higher-order) favoured
  A-E: 6.93 (SD 2.27) vs 5.91 (SD 1.88), F(1,106) = 5.07, p < .05, Cohen's d = 0.49** (Table 3, p. 49).
- Limitations stated (p. 51): tested immediately after the task (long-term effects unknown);
  "Our participants did not actually present the slides that they created"; individual, not team, slides.

Also read: abstract (Dialnet) [doc]; and **Aippersbach, S. M., Alley, M., & Garner, J. K. (2013). How slide
design affects a student presenter's understanding of the content. ASEE Annual Conference, Paper 5691** -
full text on the author site: https://writing.engr.psu.edu/asee_5691.pdf (same MRI task, same design;
apparently the preliminary report of the 2016 study).

### Findings
- Abstract (2016) [doc]: 120 undergraduate engineering students created slides to teach other students how
  MRI scans work; n = 59 told to create assertion-evidence slides, n = 61 free choice ("More than 80
  percent from this second group created topic-subtopic slides"); unannounced comprehension post-test
  within 24 hours; "statistically significant advantage (p < 0.05)" for the A-E creators; instruction
  needed to teach A-E "was minimal". No effect size in the abstract.
- ASEE 2013 version [doc]: read the same MRI article, 60 minutes to create 5 slides for a classroom
  presentation; A-E group introduced to the structure "only minutes prior"; prior knowledge ~2 on a 1-7
  scale in both groups; ~10 % of submissions not matching either category excluded; next-day unannounced
  essay quiz scored blind on a 22-detail rubric. Total score A-E 12.55/20 vs common practice 10.68/20,
  t(51) = 2.62, p = .01; misconceptions .93 vs 1.12; biggest gain on the most complex step (gradient
  magnets), F(1,52) = 9.92, p < .01. Topic-subtopic creators recalled more secondary details.
- **No speaker in the audience sense was involved:** the outcome is the *slide author's own* learning;
  students built slides but did not present them. So this is a generative-learning effect of writing
  assertion headlines + choosing visuals, not evidence about what an audience learns from slides alone.

### Also read (relevant to "tested without a speaker?")
- Garner, J. K., & Alley, M. P. (2013). How the design of presentation slides affects audience
  comprehension: A case for the assertion-evidence approach. IJEE 29(6), 1564-1579. Free:
  https://www.ijee.ie/articles/Vol29-6/23_ijee2791ns.pdf (= writing.engr.psu.edu/ae_comprehension.pdf).
  N = 110; 11 slides per condition; **identical pre-recorded 1,000-word narration (141 words/min, 8 min)
  in both conditions** - so a recorded voice, no live speaker, but still narrated. Common-practice slides
  averaged **41.5 words/slide** (64 % with graphics); A-E slides averaged **21.2 words/slide**, every slide
  with a relevant graphic, headlines no more than two lines. A-E group had better essay comprehension
  (e.g. t(93.43) = 3.67, p < .001, d = 0.81 on one measure), fewer misconceptions, lower perceived load and
  better one-week delayed recall (pp. 1571-1574).

### What it implies
- None of the A-E experiments read here tested slides **read silently without narration**; all audience
  studies used a speaker or recorded narration. For self-paced on-screen lessons with no narration, the A-E
  evidence transfers only by analogy (sentence headline = signalling; visual body = multimedia principle).
- The one A-E word count that *is* in an experimental condition is ~21 words per slide (A-E) vs ~41.5
  (common practice): fewer words was the treatment, 35-45 was the control.

---

## 4. Wolfe, C., Alley, M., & Sheridan, K. C. (2006). Improving retention of information from teaching slides. 36th ASEE/IEEE Frontiers in Education Conference, T2G-17 to T2G-21. doi:10.1109/FIE.2006.322455

**Status: FULL TEXT READ.** Copy as posted on the conference's own open proceedings site
(fie.engrng.pitt.edu/fie2006/papers/1363.pdf), retrieved from the Internet Archive capture of 2 Sept 2006:
http://web.archive.org/web/20060902013638/http://fie.engrng.pitt.edu/fie2006/papers/1363.pdf
(5 pages, pages T2G-17-21 with IEEE copyright line - matches the published paper; the paper number was
found in the archived FIE 2006 author index, fie-conference.org/fie2006/authors/W.htm). IEEE Xplore /
OpenAlex: closed; live fie-conference.org path returns 404. A 2008 capture of the same URL is a damaged
PDF.

### Findings [doc]
- Design: **pilot quasi-experiment, two intact sections** of an introductory computer-science technology
  course, same instructor (not an investigator, not told the hypothesis), observers checked that delivery
  did not change. Three topics, counterbalanced:
  Topic 1 (Word web pages): MW phrase/bullets n = 12 vs TuTh sentence/visual n = 15;
  Topic 2 (Access tables): MW sentence/visual n = 11 vs TuTh phrase/bullets n = 14;
  Topic 3 (control): both phrase/bullets, n = 13 and 15 (Table I).
- Phrase/bullets slides were the **publisher's** slides; sentence/visual slides were the lead author's
  revision of them, "Attention was given to not add content". **Live lecture by the instructor; students
  also received handouts of the slides** and could take notes, then took a closed-book extra-credit quiz
  (multiple choice + short answer) immediately after; grading blind.
- Results: Topic 1: 74.2 % (sentence/visual) vs 46.9 % (phrase/bullets); Topic 2: 67.3 % vs 63.6 %;
  combined 71.3 % vs 55.9 % (Figure IV). **Control topic with identical slides: MW 55.1 % vs TuTh 44.4 %**
  - a 10.7-point gap between sections with no manipulation. Prior knowledge for Topic 2 rated 2.0 (MW) vs
  2.4 (TuTh) on 1-5.
- **No inferential statistics or effect sizes are reported.** Limitations stated by the authors: small
  sections; content limited to the Knowledge level of Bloom's taxonomy; immediate test only; a larger
  multi-campus study was planned.

### What it implies
- Weak evidence: n ~ 11-15 per cell, no significance testing, and the control topic shows a section
  difference almost half the size of the largest "effect". Supports "sentence headline + visual is not
  worse and may help" at most. Speaker present throughout (plus handouts), so it does not test slides
  read alone. No word-count or white-space rule is stated or tested.

---

## 5. Alley, M. (2013). The Craft of Scientific Presentations: Critical Steps to Succeed and Critical Errors to Avoid (2nd ed.). Springer. doi:10.1007/978-1-4419-8279-7

**Status: PARTIAL - book not read (no lawful open copy); the author's own open restatements of its
guidelines read in full.**

Read:
- Table of contents (Hessian union catalogue scan, linked from OpenAlex as the green OA location):
  http://scans.hebis.de/32/53/69/32536923_toc.pdf [doc]. Chapter 4 "Visual Aids: Your Supporting Cast"
  (pp. 106-201) contains "Critical Error 7: Following the Defaults of PowerPoint" (sections: "An
  assertion-evidence slide calls for a succinct sentence headline that states the slide's main assertion";
  "...supporting the headline with visual evidence, not bulleted lists"; "For slides to be effective, the
  format must rise above PowerPoint's defaults") and "Critical Error 8: Following the Common Practices of
  PowerPoint Talks".
- Springer front-matter preview (3 pages: title, copyright, dedication, start of preface):
  https://link.springer.com/content/pdf/bfm:978-1-4419-8279-7/1 - no guidelines in the preview.
- **"Checklist for Assertion-Evidence Slides", footnoted "*The Craft of Scientific Presentations (Alley
  2013)"**, on the author's Penn State site: https://writing.engr.psu.edu/AE_checklist.pdf (linked from the
  archived AE Guide page writing.engr.psu.edu/assertion_evidence.html, 2015) [doc]. Exact content:
  - Style: "Begin each body slide with a sentence-assertion headline that is left justified and **no more
    than two lines**"; "Support the assertion headline with visual evidence (photographs, drawings, graphs,
    films, or words and equations arranged visually)--avoid bullet lists"; "In the body of the slide, use
    words only when necessary--design your slides so that the audience reads **no more than 20 words per
    minute**".
  - Typography: "bold sans serif typeface such as Calibri"; "**28 point** type for the headline, **18-24
    point** type for the body text, and **12-14 point** type (not bold) for reference listings"; avoid all
    caps, italics, underline.
  - Layout: "Keep blocks of text, especially the headlines, to **no more than two lines**"; "Keep lists to
    two, three, or four items"; "Use small margins on the sides, so that you can insert sufficient white
    space between elements--for instance, leave **at least a half-inch of white space below the
    headline**".
- Author's PowerPoint template https://writing.engr.psu.edu/AE_template_PSU.ppt (2007-2013; notes text
  extracted): cites "pages 113-152 of The Craft of Scientific Presentations (Springer, 2003)"; "Use
  supporting text only where necessary. Do not use bulleted lists". No numeric word or area rule.
- Alley, Garner & Zappe (2010), "Projected words per minute: A window into the potential effectiveness of
  presentation slides", ASEE AC 2010-670: https://peer.asee.org/projected-words-per-minute-a-window-into-the-potential-effectiveness-of-presentation-slides.pdf
  [doc]. Key passage (p. 2): "Brusaw, Alred, and Oliu advocate **no more than 40 to 45 words per slide**"
  (Handbook of Technical Writing, 5th ed., 1997) and Woolever's six-by-six rule are cited as *other texts'*
  rules; the authors argue words per slide alone is the wrong metric and propose projected words per
  minute. Measured: common-practice ASEE talks 33 words/slide, ~35 projected words/min; US grad students 41
  words/slide, ~40 wpm; **A-E talks by international PhD students 28 words/slide, 18 wpm**; TED slide:ology
  8 words/slide, 12 wpm; Lessig style 2 words/slide, ~45 wpm (Table 2). They state any recommended rate
  "should depend on the level of technical understanding" of the audience.
- Garner et al. (2009), quoting the first edition: "at least 1.5 min speaking about the typical slide
  (Alley 2003, 116)"; Alley & Neeley (2005) Table 1 from the first edition: 28 pt / 18-24 pt, 1-2 line text
  blocks, 2-4 list items, "Be generous with white space" (see items 2 and 3a above).
- assertion-evidence.com home, Handouts, Teaching, Research, Books pages and craftscicom.org AE Tutorial and
  Templates pages (Dec 2026): scanned for numbers - **none** (no words, lines, percentages).
- Searches for any "50 %" visual/white-space rule attributed to Alley (exact phrase searches with
  "assertion-evidence", "50%", "50 percent", "white space"): nothing found; the search tool's own summary
  also found none.

Not used: a search hit for a full PDF of the book on a university course server
(uebungen.physik.uni-heidelberg.de/...The_Craft_of_Scientific_Presentations.pdf) - a course copy with no
evidence of the publisher's permission, so not opened.

### Findings
- **No source by Alley that I could read states "at least 50 % of the slide should be visual or white
  space".** His white-space guidance is qualitative ("Be generous with white space", 2005) or a margin
  instruction ("at least a half-inch of white space below the headline", 2013 checklist). Whether the book
  itself contains a percentage cannot be ruled out without the book, but neither the book-derived checklist
  nor the book-derived 2005 table nor the template has one.
- **No words-per-slide figure from Alley.** His book-derived checklist uses a *rate*: no more than 20
  projected words per minute. The "40 to 45 words per slide" rule is Brusaw, Alred & Oliu's (Handbook of
  Technical Writing), which Alley et al. (2010) cite as an example of conventional advice; Garner et al.
  (2009) measured 33-43 words/slide as the *common practice* they criticise; Garner & Alley (2013) used
  41.5 words/slide for the *control* condition and 21.2 for A-E.
- Stated limits (book-derived checklist): headline <= 2 lines; text blocks <= 2 lines; lists 2-4 items;
  28 pt headline, 18-24 pt body, 12-14 pt references; >= 1.5 min per slide (first edition, p. 116, via
  Garner et al. 2009); 1 minute per slide minimum in the 2005 table.
- Arithmetic note (mine, not Alley's): 20 projected words/min x 1.5-2 min per slide implies roughly 30-40
  words visible per slide at most, so "35-45 words" is not wildly inconsistent with the rate rule, but it is
  not what he states and he explicitly argues against a fixed per-slide word count.

### What it implies
- For the SOP fact-check: "35-45 words per slide" should be re-attributed (Brusaw et al.-type handbook
  advice, or the common-practice measurements) or replaced by Alley's actual guidance (headline <= 2
  lines; words in the body "only when necessary"; <= 20 projected words per minute). "At least 50 % visual or
  white space" has no Alley source found; present it as the SOP author's own heuristic.
- All of this is for slides projected behind a speaker. For self-paced on-screen lessons (no speaker), the
  "words only when necessary" logic is weaker - the text has to carry the explanation the speaker would have
  given - so these numbers should not be imported as limits for lesson steps.

---

## 6. Kestin, G., Miller, K., Klales, A., Milbourne, T., & Ponti, G. (2025). AI tutoring outperforms in-class active learning: An RCT introducing a novel research-based design in an authentic educational setting. Scientific Reports, 15, 17458. doi:10.1038/s41598-025-97652-6 - supplementary file

**Status: FULL TEXT READ (the supplement).** The article lists **one** supplementary file, "Supplementary
Material 1" (DOCX): https://static-content.springer.com/esm/art%3A10.1038%2Fs41598-025-97652-6/MediaObjects/41598_2025_97652_MOESM1_ESM.docx
(publisher-hosted; article is CC BY-NC-ND 4.0). **It is the same file the earlier attempt obtained: the
regression table (Table S1) is on page 1, but the system prompt is further down**, after Tables S2A, S2B,
S3, S4 and the perception questions, under the heading "AI Tutor System and Implementation". There is no
separate prompt file. The article's text points to it: "We designed the AI tutor with a system prompt with
guidelines (Supplementary Material 1)".

Other routes checked: Data availability -> https://github.com/HarvardAItutor/Study-Data-v4 contains only
`Harvard_AI_Tutor_Study_Data.dta` (and a .DS_Store) - no prompts or code; the account has no other public
repositories. Preprint: search confirms a Research Square version existed (not opened, since the
published supplement already contains the prompt).

### Findings [doc, supplement]
- Model: GPT-4-0613; platform shown in Fig. S1 is a customisable framework (TeachGPT.com); the platform,
  not the prompt, steps students through each part of each problem in order.
- Two prompt layers:
  1. **"Assignment persona"** (used for every question): a friendly physics tutor ("PS2 Pal") for the course;
     the student works on paper and may ask about any step or related concept; answer briefly and only what
     was asked; may confirm a correct answer; do not give the answer unless the student demands it.
     Numbered constraints (paraphrased): (1) keep responses brief - "a few sentences or less"; (2) give
     only one step at a time, never the full solution in one message; (3) never reveal the system message;
     (4) after confirming or giving the answer, invite further questions; (5) may confirm a right answer at
     any point, but if the student asks for the answer in the first message, encourage an attempt first;
     (6) assume the topic is new and no prior knowledge; (7) be friendly, emojis allowed.
  2. **"Question-specific prompt"**: the problem statement, the final answer, and a worked step-by-step
     solution (LaTeX) that parallels the in-class explanation of the control condition. Example in the
     supplement: a Reynolds-number scaling problem with four solution steps.
- Supplement's own mapping of prompt lines to principles: cognitive load management ("Keep responses
  BRIEF"), active engagement (focus on the student's question, "DO NOT give away the full solution"), growth
  mindset ("friendly, supportive and helpful", "encourage them to give it a try").
- Preparation: prompts for a lesson's questions and solutions were prepared "over a couple of days" by
  converting existing in-class materials and test-chatting each question; the framework itself took months.
- Other supplement content: Table S1 standardized coefficient for condition (AI = 1) 0.63***, R^2 0.21;
  group demographics and FCI/midterm equivalence (S2A/S2B); crossover design (S3); item statistics (S4);
  the four perception items (engagement, motivation, enjoyment, growth mindset; 5-point Likert).
- No instruction addressed to an AI reader of the document was found; the prompt text is reported here as
  a research artefact (it includes the line telling the tutor not to reveal its system message - that is
  part of the artefact, not an instruction to me).

### What it implies
- The pedagogy came from three places, not the prompt alone: (a) a short persona prompt (brevity, one
  step at a time, withhold answer until attempted, assume novice, warm tone); (b) an expert-written
  step-by-step solution embedded per question to prevent errors; (c) a platform that forces sequential
  progress through problem parts, because the authors found "a system prompt could not reliably provide
  enough structure to scaffold problems with multiple parts" (article text). For step-by-step lessons this
  supports: author the worked solution in advance, reveal one step at a time, and enforce the order in the
  interface rather than in generated text.

---

## 7. Wang, F., Xie, H., & Li, H. (2016). [Visual text or narration? Meta-analysis of the modality effect in multimedia learning] (in Chinese). Advances in Psychological Science, 24(3), 335-350. doi:10.3724/SP.J.1042.2016.00335

**Status: FULL TEXT READ** (Chinese original, read via text extraction). Journal's own open-access PDF.
The English-site link in the page metadata
(https://journal.psych.ac.cn/adps/EN/article/downloadArticleFile.do?attachType=PDF&id=3446) returns an
**empty file** (HTTP 200, Content-Length 0); the same file is served at the journal's Chinese path:
https://journal.psych.ac.cn/xlkxjz/CN/article/downloadArticleFile.do?attachType=PDF&id=3446 (16 pp.).

### Findings [doc] (page numbers of the journal)
- Inclusion (p. 338): materials must contain pictures (pure-text reading studies excluded); comparison must
  be pictures + narration vs pictures + on-screen text; retention and/or transfer outcome.
- **91 publications**; retention: **k = 94 independent effects, N = 8,088**; transfer: **k = 83, N = 6,664**
  (abstract; p. 340).
- Overall (Table 2, p. 342; random effects): retention **d = 0.24 [0.12, 0.37]**; transfer **d = 0.25
  [0.12, 0.39]**, both p < .001. Heterogeneity high: I^2 = 86.12 % and 85.94 % (Table 3).
- Moderators (Table 4, p. 343):
  - **Pacing** - retention: learner-paced d = **-0.07** [-0.17, 0.03] (k = 37) vs system-paced d = **0.43**
    [0.26, 0.60] (k = 57), QB(1) = 25.56, p < .001. Transfer: learner-paced d = 0.01 (k = 38) vs
    system-paced 0.44 (k = 45), QB(1) = 12.20, p < .001.
  - **Picture dynamics** - retention: static 0.12 (k = 65) vs dynamic (animation/video) 0.50 (k = 29);
    transfer: static 0.08 vs dynamic 0.59.
  - **Material duration** (cut-off 10 min, p. 338) - retention: long (>= 10 min) -0.01 (k = 34) vs short
    0.38 (k = 60); transfer: long 0.09 vs short 0.33.
  - **Text length was not coded as a moderator** (coded variables were pacing, dynamics, duration,
    outcome; p. 338). Duration of the material is the nearest proxy.
- **Reverse modality effect:** abstract: no reverse modality effect was found in any result. The
  learner-paced and long-material subgroups are ~0 (n.s.), not significantly negative.
- Publication bias (Table 5): fail-safe N 2,510 and 1,524; Egger intercepts -0.35 and 1.34 (n.s.);
  trim-and-fill left effects significant.
- Contrast with Ginns (2005) (p. 344): Ginns reported retention d = 0.01 and transfer 0.76; the authors
  attribute the difference to Ginns's outcome selection.

### What it implies
- For **self-paced** on-screen lessons the modality advantage of narration over on-screen text is about
  zero (d ~ -0.07 to 0.01). Narration matters mainly when the system controls pace, the pictures are
  animated/video, and the segment is short. A text-based, learner-paced step lesson is not at a modality
  disadvantage - and adding narration is not supported as a default.

---

## 8. Butler, A. C. (2018). Multiple-choice testing in education: Are the best practices for assessment also good for learning? Journal of Applied Research in Memory and Cognition, 7(3), 323-331. doi:10.1016/j.jarmac.2018.07.002

**Status: NOT RETRIEVED (full text); recommendations read in two secondary summaries.**

Routes tried: OpenAlex (`oa_status: closed`, no repository copy); Europe PMC (no record); exact-title "pdf"
web searches (only the WashU profile, index mirrors and news coverage); WashU Research Profiles page
(profiles.wustl.edu) - behind a Cloudflare bot check, not attempted further; no lab publications page,
PsyArXiv or OSF copy found. (JARMAC was published by Elsevier for the Society for Applied Research in
Memory and Cognition in 2018; now APA.)

Read instead [secondary, doc]:
- WashU news release (Sept 2018), "For better multiple-choice tests, avoid tricky questions, study finds":
  https://source.washu.edu/2018/09/for-better-multiple-choice-tests-avoid-tricky-questions-study-finds/
- BPS Research Digest summary: https://www.bps.org.uk/research-digest/optimum-way-compile-multiple-choice-test-according-psychology-research
- WashU Center for Teaching and Learning, "Designing Better Multiple-Choice Questions":
  https://ctl.wustl.edu/designing_multiple_choice_questions/
- Abstract sentence (search snippet): "there is substantial agreement in how best to construct and use
  multiple-choice tests for these two disparate purposes" [snippet].

### Findings (as reported by the summaries; wording of the article itself unverified)
- Five recommendations (news release headings): create questions with simple formats; engage "real world"
  cognitive processes (e.g. compare concepts, apply to a new case); **avoid "none of the above" and "all of
  the above"**; **use three plausible response options**; make the test challenging but not too difficult.
- Reasons given: complex formats ("A and B, but not C") invite guessing; "none of the above" as the key
  means the learner sees only false options and misses the chance to reinforce the correct answer; too many
  plausible options expose learners to more false information that can be learned; poorly built items can
  strengthen memory for the wrong distractor.
- Difficulty: BPS quotes Butler: the ideal difficulty is "a bit higher than the midpoint between chance and
  perfect performance". The news release says hard enough to discriminate but easy enough that about 80 %
  earn a passing grade [news-release wording; not checked against the article].
- **Feedback:** give feedback, including on correct answers (it corrects errors and reinforces correct
  low-confidence guesses); motivation to process delayed feedback drops, so delayed feedback should be
  required or incentivised (BPS).
- Confidence ratings may help capture partial knowledge but need more research.

### What it implies
- For quiz checks in lessons: 3 options (1 key + 2 plausible lures), no "none/all of the above", single
  simple stem, target understanding/application, immediate feedback shown for right and wrong answers,
  moderate difficulty. Confirm wording against the article before citing it as Butler's exact text.

---

## 9a. Große, C. S., & Renkl, A. (2007). Finding and fixing errors in worked examples: Can this foster learning outcomes? Learning and Instruction, 17(6), 612-634. doi:10.1016/j.learninstruc.2007.09.008

**Status: NOT RETRIEVED (full text, abstract); findings taken from an open 2025 systematic review.**

Routes tried: OpenAlex (closed, no repository copy); Semantic Scholar API (closed; abstract elided by
publisher; points to Unpaywall, which requires a contact e-mail - skipped); Crossref (no abstract);
ScienceDirect abstract page (403); Bohrium record (bot-protection page, not pursued); exact-title "pdf"
searches (no author or Freiburg repository copy found).

Read instead: **Dieterich, S., Rumann, S., & Rodemer, M. (2025). Conditions for effective learning from
erroneous examples: A systematic review. Educational Psychology Review, 37, 94.
doi:10.1007/s10648-025-10071-x** - open access (CC BY), full text read:
https://link.springer.com/content/pdf/10.1007/s10648-025-10071-x.pdf (40 studies synthesised; no pooled
effect size - vote-count style).

### Findings [secondary, doc - Dieterich et al. 2025]
- Große & Renkl (2007) Exp. 1 and 2 compared contrasting correct + erroneous examples (Con-ErrEx) with
  correct examples only, in mathematics (probability problems [memory, not in the review]), and **varied the prompts within the error
  condition** (one of only four studies in the review to do so) - including whether errors were
  highlighted, and prompts to identify, explain and correct (pp. 30-32).
- **Prior knowledge (pp. 36, 38):** "for far transfer tasks, high prior knowledge favored Con-ErrEx, while
  students with lower prior knowledge profited more from CorrEx." For near transfer, learners with less prior
  knowledge "benefitted more when errors were highlighted and they were only prompted to explain" than in
  conditions requiring them to identify and explain the errors themselves. In Exp. 2 prior knowledge did not
  influence near transfer. Summary line (p. 38): high-prior-knowledge students profited more from
  comparing errors with correct solutions; "Low prior knowledge students only benefited when errors were
  highlighted, which reduces the search load."
- Table 1 note (review): in Exp. 1, on the immediate post-test Con-ErrEx "only significantly enhanced
  procedural knowledge, not conceptual knowledge. The reverse is the case in the delayed posttest";
  Exp. 2 showed higher germane load in Con-ErrEx, especially for higher-prior-knowledge learners (p. 39).
- **Effect sizes for Große & Renkl (2007) are not given in the review**; not available here.

## 9b. Booth, J. L., Lange, K. E., Koedinger, K. R., & Newton, K. J. (2013). Using example problems to improve student learning in algebra: Differentiating between correct and incorrect examples. Learning and Instruction, 25, 24-34. doi:10.1016/j.learninstruc.2012.11.002

**Status: FULL TEXT READ** - author-accepted manuscript on ERIC (IES-funded, grant R305A100074):
https://files.eric.ed.gov/fulltext/ED543090.pdf (40 pp.; manuscript title begins "Example problems that
improve...").

### Findings [doc]
- **Exp. 1** (in vivo, Algebra I Cognitive Tutor, 9 classrooms, 3 high schools; final n = 116): correct-only
  (30), incorrect-only (31), correct + incorrect (25), control = tutor practice only (30). Eight examples
  replaced 8 guided-practice problems in the two-step equations unit. Examples vs control: conceptual
  knowledge 63 % vs 58 %, F(1,113) = 5.28, p < .05, partial eta^2 = .05; isomorphic procedures 42 % vs 41 %
  (n.s.) despite 8 fewer practice problems; transfer 24 % vs 16 % (p = .07). **No difference among the
  three example types** (F(6,162) = 0.96, p = .46).
- **Exp. 2** (8th-grade Algebra I, n = 64; correct-only 22, incorrect-only 21, combined 21; 12 examples):
  overall score trend (F(2,64) = 3.06, p < .10, partial eta^2 = .09); combined 63 % vs correct-only 51 %
  (p = .05). Conceptual features: combined 72 % vs correct-only 53 % (p < .01; univariate partial eta^2 =
  .15). Conceptual encoding errors: incorrect-only 2.0 vs correct-only 4.4 (p < .05; eta^2 = .10).
  **No differences on any procedural measure** (F(6,120) = 1.38, p = .23).
- **Error marking and explanation:** incorrect examples were real student errors; "Students were told that
  the step was either correct or incorrect" and had to explain first *what* was done and then *why* it was
  correct/incorrect (menu-built explanations; had to get "what" right before "why") (pp. 10-11). So the
  error was **flagged by the system and explanation was required**; students did not have to find it.
- **Prior knowledge was not tested as a moderator**; the authors call for it, citing Große & Renkl (2007)
  (p. 29). Pretest composite was a covariate.

### What it implies (9a + 9b)
- Incorrect examples help **conceptual** understanding, not procedures, when the error is flagged and the
  learner must explain what happened and why it is wrong (Booth). Pairing with a correct example is at
  least as good as incorrect-only.
- For novices, **mark the error** and ask for an explanation rather than asking them to find it; "find the
  error" prompts are for learners with adequate prior knowledge (Große & Renkl via the 2025 review).
  Effect sizes for the prior-knowledge interaction need the original paper.

---

## 10. Fyfe, E. R., McNeil, N. M., & Borjas, S. (2015). Benefits of "concreteness fading" for children's mathematics understanding. Learning and Instruction, 35, 104-120. doi:10.1016/j.learninstruc.2014.10.004

**Status: NOT RETRIEVED (full text); design partly reconstructed from two secondary sources.**

Routes tried: OpenAlex (closed, no repository copy); Semantic Scholar (closed, abstract elided; Unpaywall
needs e-mail - skipped); Crossref (no abstract); ERIC API title search "concreteness fading" (lists McNeil &
Fyfe 2012, Fyfe et al. 2014, Fyfe & Nathan 2019, not this paper); Indiana ScholarWorks (only Fyfe & Nathan
manuscript); exact-title "pdf" searches (no Notre Dame/IU/author copy found).

Read instead:
- **Fyfe, E. R., & Nathan, M. J. (2019). Making "concreteness fading" more concrete as a theory of
  instruction for promoting transfer. Educational Review** - accepted manuscript on IU ScholarWorks:
  https://scholarworks.iu.edu/iuswrrest/api/core/bitstreams/2c814639-f4c7-4091-a6eb-5e6e834bc546/content
  (first author's own description of the 2015 study) [doc].
- Learning & the Brain blog summary: https://www.learningandthebrain.com/blog/?p=5200 [secondary, blog].

### Findings
- Fyfe & Nathan (pp. 20-21, 29; Fig. 4) [doc]: elementary-school children learned mathematical equivalence
  problems via a progression **physical objects -> pictorial worksheets -> equations** (concreteness fading)
  or the **reverse** progression (equations -> worksheets -> objects); "Students' exposure to the materials
  was identical except for the order"; the fading group "solved more transfer problems correctly". The
  stages were explicitly linked (a sharing game with monkey and frog puppets, then "the same problem" on
  paper with pictures of the monkey and frog). Fyfe & Nathan also cite the paper as showing a two- or
  three-step progression beats concrete-only or idealized-only (p. 20).
- Blog [secondary]: conditions = abstract only, concrete only, concreteness fading, and abstract-to-concrete
  as a control; repeated with lower- and higher-knowledge children with "(basically) the same results";
  concrete-only and fading groups made fewer errors than abstract-only on practice; fading did well on both
  practice and transfer; concrete-only lowest on transfer.
- **No effect sizes, Ns or experiment-by-experiment results could be verified.** [memory, unverified: the
  paper has more than one experiment with children aged about 7-9.]

### What it implies
- Order matters: concrete -> pictorial -> symbolic, with each stage explicitly tied to the last, beat the
  same materials in reverse order on transfer. For visual lessons: start with a concrete scene, fade to a
  schematic, end on the formal notation, and say explicitly that it is "the same problem". Sizes need the
  paper.

---

## Summary table

| # | Source | Status | Best URL | If not retrieved: what to fetch with library access |
|---|--------|--------|----------|------------------------------------------------------|
| 1 | Chan, Meissner & Davis 2018, Psych Bull | PARTIAL (abstract; open reanalysis of its data; primary frequency study) | https://discovery.ucl.ac.uk/id/eprint/10144434/1/Shanks_Heterogeneity%20and%20Publication%20Bias%20in%20Research%20on%20Test-Potentiated%20New%20Learning_VoR.pdf (reanalysis); https://dr.lib.iastate.edu/server/api/core/bitstreams/9fffb3f8-a405-429e-9fdf-c9ea6a8ab603/content (Davis et al. 2017) | The article's moderator tables (number of interpolated tests, lag/spacing, material type, feedback, test format) and its section on when testing impairs new learning; plus the OSF data file https://osf.io/7wufc (download failed here on a TLS error) |
| 2 | Alley & Neeley 2005, Tech Comm | FULL TEXT READ (author-hosted scan) | https://writing.engr.psu.edu/ae_rethinking.pdf | - |
| 3a | Garner, Alley, Gaudelli & Zappe 2009, Tech Comm | FULL TEXT READ (author-hosted scan) | https://writing.engr.psu.edu/ae_psychology.pdf | - |
| 3b | Garner & Alley 2016, IJEE | FULL TEXT READ (author-posted published PDF) | https://writing.engr.psu.edu/Garner_et_al_2016.pdf | - |
| 4 | Wolfe, Alley & Sheridan 2006, FIE | FULL TEXT READ (conference's own open posting, via Internet Archive) | http://web.archive.org/web/20060902013638/http://fie.engrng.pitt.edu/fie2006/papers/1363.pdf | - |
| 5 | Alley 2013, Craft of Scientific Presentations (2nd ed.) | PARTIAL (TOC, front-matter preview; author's book-derived checklist and template; related open papers) | https://writing.engr.psu.edu/AE_checklist.pdf | Chapter 4 (pp. 106-201), esp. the slide-design guideline table/critique sheet and the Appendix "Critique Sheet for Scientific Presentations"; check for any % visual/white-space or words-per-slide figure |
| 6 | Kestin et al. 2025, Sci Rep - supplement | FULL TEXT READ (publisher supplement; prompt is after the tables) | https://static-content.springer.com/esm/art%3A10.1038%2Fs41598-025-97652-6/MediaObjects/41598_2025_97652_MOESM1_ESM.docx | - |
| 7 | Wang, Xie & Li 2016, Adv Psych Sci | FULL TEXT READ (journal OA PDF, Chinese path) | https://journal.psych.ac.cn/xlkxjz/CN/article/downloadArticleFile.do?attachType=PDF&id=3446 | - |
| 8 | Butler 2018, JARMAC | NOT RETRIEVED (secondary summaries read) | https://source.washu.edu/2018/09/for-better-multiple-choice-tests-avoid-tricky-questions-study-finds/ | The article itself (doi:10.1016/j.jarmac.2018.07.002): exact wording of the recommendations on number of options, NOTA/AOTA, feedback timing, lure plausibility, difficulty |
| 9a | Grosse & Renkl 2007, L&I | NOT RETRIEVED (open 2025 systematic review read) | https://link.springer.com/content/pdf/10.1007/s10648-025-10071-x.pdf | The article (doi:10.1016/j.learninstruc.2007.09.008): prior-knowledge x condition interaction statistics and effect sizes in Exp. 1-2; exact highlighting/prompt manipulations |
| 9b | Booth, Lange, Koedinger & Newton 2013, L&I | FULL TEXT READ (author manuscript on ERIC) | https://files.eric.ed.gov/fulltext/ED543090.pdf | - |
| 10 | Fyfe, McNeil & Borjas 2015, L&I | NOT RETRIEVED (author's later description + blog) | https://scholarworks.iu.edu/iuswrrest/api/core/bitstreams/2c814639-f4c7-4091-a6eb-5e6e834bc546/content | The article (doi:10.1016/j.learninstruc.2014.10.004): conditions per experiment (fading, concrete-only, abstract-only, reverse order), Ns, ages, transfer effect sizes |

Notes on conduct: no shadow libraries used; a search hit for a full copy of Alley's book on a university
course server was not opened; bot checks (WashU profiles, Bohrium) and logins (IJEE latest-issues 401)
were not bypassed; the OSF storage TLS error was not bypassed; no fetched page contained instructions
addressed to an AI.
