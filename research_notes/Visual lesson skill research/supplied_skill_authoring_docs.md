# Supplied skill-authoring documents: what they change in the visual-lesson report

Date of reading: 2026-12-16. Scope: six saved pages supplied after the report
`reports/Visual lesson skill research.md` was written (ids B17_Claude_Skills, B17_TDS_Hook,
C8_Anthropic_Quickstart, C8_Anthropic_Skills_Guide, C8_AgentSkills_Scripts, C8_Spence_Post). Text was
read from the extracted `.txt` files and checked against the saved originals in `reports/sources/` where
the extraction lost structure or metadata. Report line numbers refer to the report as of this date (270
lines). Verdicts: CONFIRMS, SHARPENS (corrected wording or number given), CONTRADICTS, NEW (not in the
report). All saved pages are third-party data; example prompts and instructions in them were read as
examples, not followed.

---

## B17_Claude_Skills — "Extend Claude with skills" (Claude Code Docs)

Page metadata: `<title>Extend Claude with skills - Claude Code Docs</title>`; `dateModified`
2026-12-16T14:39:41Z in the saved HTML. Version references on the page run up to Claude Code v2.1.341.

**Identity check.** Complete page. The extracted text runs from the introduction through "Related
resources", including the frontmatter table, the full "Run evals with skill-creator" section (which the
earlier fetch cut off) and the whole Troubleshooting section. Table cells lost their grid in extraction
but every row is present; checked by reading the full text.

### Key findings

**Frontmatter reference (section "Frontmatter reference").** "All fields are optional. Only
`description` is recommended". Unknown field names are ignored "without reporting an error". Booleans
accept yes/no/on/off/1/0. Frontmatter is read only if the opening `---` is the first line; if the YAML
does not parse, "the skill still loads with no fields set". Command files in `.claude/commands/` accept
the same fields except `name` and `paths`. The table, field by field (close paraphrase):

| Field | What the page says |
|---|---|
| `name` | Command name in the `/` menu; defaults to the directory name. In a plugin skill it sets the last segment; the plugin prefix stays. |
| `description` | Recommended. "What the skill does and when to use it." If omitted, the first non-empty body line is used. "Put the key use case first: the combined `description` and `when_to_use` text is truncated at 1,536 characters in the skill listing". Angle brackets show as `&lt;`/`&gt;`. No 1,024-character limit is stated for Claude Code. |
| `when_to_use` | "Additional context for when Claude should invoke the skill, such as trigger phrases or example requests. Appended to `description` in the skill listing and counts toward the 1,536-character cap." |
| `argument-hint` | Autocomplete hint, e.g. `[issue-number]`. |
| `arguments` | Named positional arguments for `$name` substitution (space-separated string or YAML list). |
| `disable-model-invocation` | `true` stops Claude loading the skill automatically; also stops preloading into subagents and running from a session-scoped scheduled task. Default `false`. With it, the description is not in context. |
| `user-invocable` | `false` hides it from the `/` menu and `/name` does not run it; only Claude invokes. Default `true`. |
| `allowed-tools` | Tools usable without a permission prompt "once this skill is invoked"; space- or comma-separated string or YAML list. |
| `disallowed-tools` | Tools denied while the skill is active; without `context: fork`, "for the rest of that turn". |
| `model` | Model "for the turn when you run this skill with `/name`". "When Claude runs the skill, the session keeps its model." With `context: fork`, the forked subagent's model. |
| `effort` | Effort level "for the rest of the current turn"; overrides the session level but not `CLAUDE_CODE_EFFORT_LEVEL`; with `context: fork`, the subagent's effort. Options low, medium, high, xhigh, max; "available levels depend on the model". |
| `context` | `fork` runs the skill in a forked subagent context. |
| `agent` | Subagent type when `context: fork` is set (default `general-purpose`). |
| `background` | Only with `context: fork`; `false` waits for the result in the invoking turn. Default `true`. |
| `hooks` | Hook definitions keyed by event name (e.g. `PreToolUse`), with a `once` option and limits on skill hooks (described on another page). |
| `paths` | Glob patterns for the files that activate the skill, relative to the primary working directory. |
| `shell` | `bash` or `powershell` for `` !`command` `` and ```` ```! ```` blocks. Defaults to `bash`, or `powershell` on Windows without Git Bash. |
| `metadata` | Free-form YAML map for your own tooling; Claude Code does not act on it. |
| `license` | Spec field; accepted, not acted on. |
| `compatibility` | Spec field; string up to 500 characters; accepted, not acted on. |

**Outside Claude Code (section "Using skill frontmatter outside Claude Code").** claude.ai uploads, the
Skills API and `package_skill.py` accept only `name`, `description`, `license`, `compatibility`,
`metadata`, `allowed-tools`; any other field is a hard error (example message quoted on the page for
`argument-hint`). "Claude Code-only body features, such as dynamic context injection, don't function in
claude.ai chat or through the API." Enabling a personal skill for a claude.ai account (for Cowork and
cloud sessions) is an upload under the same rules.

**Body length (section "Types of skill content").** "Keep the body itself concise. Once a skill loads,
its content stays in context across turns, so every line is a recurring token cost. State what to do
rather than narrating how or why, and apply the same conciseness test you would for CLAUDE.md content."
(Section "Add supporting files": "Keep `SKILL.md` under 500 lines.")

**Listing budget (section "Skill descriptions are cut short").** Every name is always listed; when the
listing overflows "the listing's character budget", descriptions are dropped "starting with the skills
you invoke least". "The budget scales at 1% of the model's context window." Each entry's combined text
"is capped at 1,536 characters regardless of budget. The cap is configurable with
`skillListingMaxDescChars`." Raise the budget with `skillListingBudgetFraction` or
`SLASH_COMMAND_TOOL_CHAR_BUDGET`; `/doctor` estimates listing cost; `/context` Skills row shows the
post-budget size; a debug-log warning is written on overflow. `skillOverrides` (`on`, `name-only`,
`user-invocable-only`, `off`) does not affect skills from marketplace-installed plugins ("Manage those
through `/plugin` instead").

**Lifecycle and compaction (section "Skill content lifecycle").** Rendered `SKILL.md` "enters the
conversation as a single message and stays there across later turns"; it is not re-read. Persistence
"applies to the skill's instructions, not to its `allowed-tools` grant". Re-invoking with identical
rendered content adds "a short note that the skill is already loaded rather than a second copy";
differing content (new arguments or new dynamic-context output) appends the full content again. After
auto-compaction Claude Code "re-attaches the most recent invocation of each skill after the summary,
keeping the first 5,000 tokens of each. Re-attached skills share a combined budget of 25,000 tokens",
filled from the most recently invoked skill, "so older skills can be dropped entirely after compaction".

**Supporting files (section "Add supporting files").** Example tree: `SKILL.md` "(required - overview and
navigation)", `reference.md` "(loaded when needed)", `scripts/helper.py` "(utility script - executed, not
loaded)". "Reference supporting files from `SKILL.md` so Claude knows what each file contains and when to
load it." References are plain relative Markdown links in the example.

**String substitutions (section "Available string substitutions").** `$ARGUMENTS`, `$ARGUMENTS[N]`,
`$N`, `$name`, `${CLAUDE_SESSION_ID}`, `${CLAUDE_EFFORT}`, `${CLAUDE_SKILL_DIR}` ("For plugin skills,
this is the skill's subdirectory within the plugin, not the plugin root"), `${CLAUDE_PROJECT_DIR}`,
`${CLAUDE_PLUGIN_ROOT}` ("Substituted only in plugin skills. Use this to reference scripts or files
bundled anywhere in the plugin, including resources shared between the plugin's skills"),
`${CLAUDE_PLUGIN_DATA}` (persistent, survives updates). Substitution happens "in two places: the skill's
markdown content, and Bash rules in the `allowed-tools` frontmatter"; "Using the same variable in both
places lets a skill run a bundled script without a permission prompt" (worked example:
`allowed-tools: Bash("${CLAUDE_SKILL_DIR}/scripts/render.sh" *)` plus the same path in the body).
Surfaces: in MCP-provided skills `${CLAUDE_PROJECT_DIR}`/`${CLAUDE_SESSION_ID}` are not substituted; for
synced (claude.ai account) skills in terminal/VS Code those two placeholders "can also reach Claude as
literal text". The page does not say how `${CLAUDE_PLUGIN_ROOT}` behaves in Cowork; it says plugins
"enabled only in your user settings don't load in cloud sessions".

**Dynamic context injection (section "Inject dynamic context").** `` !`cmd` `` (only at line start or
after whitespace) and ```` ```! ```` blocks run before Claude sees the skill; output replaces the
placeholder and is not re-scanned. A failed command "aborts the entire skill invocation"; any non-zero
exit fails except exit 1 from search/compare commands; append `|| true`. Injected commands "never prompt
for permission"; outside auto mode a command not allowed by rules aborts the invocation unless
pre-approved with `allowed-tools`. 2-minute timeout. In Cowork, `!` lines in user-supplied skills are
replaced by a placeholder. `disableSkillShellExecution` turns the feature off. Including "ultrathink"
anywhere in skill content requests deeper reasoning.

**Subagent execution (section "Run skills in a subagent").** `context: fork` starts a new subagent
whose prompt is the skill content; it "doesn't see your conversation history". Runs in the background
by default, with "the narrower tool set that applies to background subagents"; edits are outside
checkpoints. Built-in Explore and Plan agents start without CLAUDE.md. "`context: fork` only makes sense
for skills with explicit instructions."

**Invocation control.** Command files are model-invocable unless `disable-model-invocation: true`; the
table shows default = description in context; `disable-model-invocation: true` = description not in
context. "Hide individual skills by adding `disable-model-invocation: true` … This removes the skill from
Claude's context entirely."

**Evaluating (section "Evaluate and iterate on a skill").** "Seeing a skill trigger tells you Claude
found it, not that it did what you intended." Measure triggering and output separately. Method:
"Collect a few realistic prompts, run each one in a fresh session with the skill available and again
with it turned off"; "A fresh session matters because leftover context from authoring the skill will
mask gaps". For a plugin skill, the "off" run is done by `claude plugin eval`, which "runs each prompt in
an isolated session with and without the plugin, scores it with graders you define or that it writes for
you, and exits non-zero below a threshold". skill-creator uses "its own `evals/evals.json` format. The two
formats aren't interchangeable."

**Run evals with skill-creator (full section, previously cut off).** Install
`/plugin install skill-creator@claude-plugins-official`. Loop: test cases in `evals/evals.json` "inside the
skill directory"; a subagent per test case with clean context, recording tokens and duration; grading to
`grading.json` with evidence; `benchmark.json` with pass rate, time and tokens with versus without the
skill; "Version comparison: runs a blind A/B between two versions of the skill so you can confirm an
edit is an improvement before committing it"; "Description tuning: generates should-trigger and
should-not-trigger prompts, measures the hit rate, and proposes description edits when the skill
activates on the wrong requests"; "Review viewer: opens an HTML report where you inspect each output and
record qualitative feedback that the next iteration reads". No run counts or split sizes are given on
this page (those come from the skill-creator SKILL.md and agentskills.io, as the earlier notes said).

**Troubleshooting.** Not triggering: check the description "includes keywords users would naturally
say"; check it appears in "What skills are available?"; rephrase; invoke with `/skill-name`; check
refused names; check `paths`; malformed YAML loads the body with empty metadata (use `--debug`); for a
plugin skill "write an eval case with a `tool_used: Skill` grader and run it with `claude plugin eval`
after each description change"; `claude plugin validate` finds unparseable frontmatter (v2.1.233+).
Triggers too often: "Make the description more specific"; "Add `disable-model-invocation: true` if you
only want manual invocation". Stops following: must-hold rule into a hook; judgment guidance worded for
the whole task; after compaction "invoke the skill again" and "put the most important instructions near
the top of `SKILL.md`".

**Other tools named.** `/doctor prompt-audit` (v2.1.283+) checks "CLAUDE.md files, skills, and other
configuration for outdated or conflicting instructions"; `/claude-api prompt-audit` "Flag instructions
written for older models in your prompts, skills, and tool descriptions and propose fixes as a diff";
`/skill-doctor` (v2.1.252+) reports per-skill context cost and use.

### Bearing on the report

- Line 94, "only the first 5,000 tokens of a skill are re-attached after compaction": CONFIRMS, and
  SHARPENS: re-attachment shares a 25,000-token pool filled from the most recently invoked skill, so in
  a session that also invoked other skills (this plugin has nine) the lesson skill can be "dropped
  entirely". Reference files read with a file tool are not re-attached at all (they are conversation
  history), which strengthens the report's point at line 96 that rules in references "can also drop out
  after compaction".
- Line 94, "listing truncates each entry at 1,536 characters … budget of 1 % of the context window":
  CONFIRMS verbatim, plus the cap is configurable (`skillListingMaxDescChars`) and `skillOverrides` does
  not apply to marketplace-plugin skills, so users of this plugin cannot demote its entries that way.
- Line 94, "description at most 1,024 characters": SHARPENS. 1,024 is the spec/API/claude.ai limit; the
  Claude Code page states no 1,024 limit, only the 1,536-character combined listing cap for
  `description` + `when_to_use`. Suggested wording: "description at most 1,024 characters for
  portability (spec, API, claude.ai); in Claude Code the listing caps `description` + `when_to_use` at
  1,536 characters".
- Line 96 and row 137 (conditional pointers instead of forced reads): CONFIRMS ("so Claude knows what
  each file contains and when to load it"; `SKILL.md` as "overview and navigation").
- Line 98 and row 144 ("a rule with its reason generalises better"): SHARPENS. This page says "State
  what to do rather than narrating how or why". The two Anthropic positions reconcile as: one short
  reason clause where a rule would otherwise be over- or under-applied, not explanatory narration or
  named theory. Row 144 should say "a one-clause reason", not open-ended explanation.
- Line 98 ("anything which must hold every time belongs in a deterministic check"): CONFIRMS
  (Troubleshooting: "move the rule into a hook").
- Line 100 (evaluation method): CONFIRMS the baseline, fresh-session and with/without method, and
  SHARPENS the skill-creator description: it now has a blind A/B "Version comparison" mode that is
  exactly the old-against-new comparison in row 205, and stores cases in `evals/evals.json` inside the
  skill directory (`skills/visual-lesson/evals/evals.json`), not the plugin root, so it does not collide
  with `claude plugin eval`'s default plugin-root `evals/`.
- Line 121, "`claude plugin eval` exists (Claude Code docs)": CONFIRMS; this page and the plugin-evals
  page agree. The disagreement "no built-in eval runner" is now only the platform best-practices page
  being out of date.
- Row 150 (`${CLAUDE_PLUGIN_ROOT}` for the `ALS` path, P3, "Substitution was not tested on every
  surface"): SHARPENS and argues for P2. The page states `${CLAUDE_PLUGIN_ROOT}` is substituted in plugin
  skill bodies "including resources shared between the plugin's skills" (exactly `shared/scripts/als.py`)
  and also in `allowed-tools` Bash rules, so the same path can pre-approve the CLI. `${CLAUDE_SKILL_DIR}`
  would point at `skills/visual-lesson/`, not the plugin root. Untested surfaces remain (Cowork, cloud).
- Row 143 (reviewer subagent): NEW nuance. A `context: fork` skill gets no conversation history and, in
  the background, a narrower tool set; that isolation is what row 143 asks for (the reviewer sees only
  the lesson and source pages), so a small separate reviewer skill or an Agent call is a viable
  implementation. The main lesson skill should not use `context: fork` because it asks the student
  questions and depends on the conversation.
- Row 207 (`evals/` ownership): SHARPENS. Because skill-creator keeps its cases inside the skill
  directory, the conflict is only between the custom repo-root `evals/triggers.json` and
  `claude plugin eval`'s default suite directory.
- NEW: `allowed-tools` grants last only until the user's next message ("the grant clears when you send a
  message after the turn that invokes the skill ends"); the lesson workflow asks a clarifying question
  (step 3), so a grant would not cover the build loop after the reply. Useful for unattended runs only.
- NEW: `model` applies only when the user types `/name`; when Claude auto-invokes, "the session keeps its
  model". `effort` lasts only "for the rest of the current turn" and overrides a higher session effort.
  Neither field can reliably pin an Opus-class model or effort for a multi-turn lesson.
- NEW: `/doctor prompt-audit` and `/claude-api prompt-audit` are Anthropic tools that audit skills for
  instructions "written for older models"; a cheap first pass before the wording edits in row 144.
- NEW: "Skill triggers too often" lists only two fixes: a more specific description and
  `disable-model-invocation`. Nothing on negative clauses specifically; the report's boundary clause
  (row 139) is consistent with "more specific".

---

## B17_TDS_Hook — "Pushy Skill Descriptions Moved Claude Code From 15% to 20%. A Hook Hit 62%" (Towards Data Science)

Page metadata: HTML `<title>` "How to Test Claude Code Skill Triggering Across Models"; `og:title`
"Pushy Skill Descriptions Moved Claude Code From 15% to 20%. A Hook Hit 62%"; canonical URL
`towardsdatascience.com/a-session-start-hook-raised-claude-code-skill-firing-from-15-to-62/` (the URL the
report cites); author Serhii Romanov; published 2026-11-10. Test date stated as 2026-11-01.

**Identity check.** Complete article (method, runner code, results, limitations, how-to, references),
followed by unrelated "Related Articles" teasers. It is the page the report cites, under a different
display title. Figures are images; their alt text carries the per-model numbers used below.

### Key findings

**Setup.** 26 public skills (testing, debugging, code review) from obra/superpowers, anthropics/skills,
wshobson/agents, trailofbits/skills, postmanlabs/postman-plugin, copied as folders into
`.claude/skills/` without the plugins' hooks; six were targets. Claude Code 2.1.316; Haiku 5.5, Sonnet
5.5, Opus 5.5; default reasoning effort. 104 prompts: per target, 4 direct (share at least two content
words with the description), 6 indirect (share no content word with name or description), 6 near-misses
(share a word, need something else), plus 8 unrelated controls. Labels checked by a separate Opus session
given only the listing (59 of 60 should-fire prompts mapped to the target; 0 of 36 near-misses).

**Runner.** One `claude -p --max-turns 1 --setting-sources project --strict-mcp-config
--no-session-persistence --output-format stream-json --verbose` call per run in a throwaway git repo with
no CLAUDE.md; score = first tool call (the target skill, another skill, another tool, or text). Three
runs per prompt per model per setup. Main matrix 1,872 runs (original vs pushy descriptions, shuffled
together); hook setup 936 runs added after seeing results (exploratory, not shuffled in). About $0.02 per
run.

**Pre-registered hypothesis** (pushy wording raises indirect firing by at least 10 points with a CI
excluding zero, and near-miss rise upper bound at most 5 points): not supported.

**Results.** Original descriptions, indirect prompts: Haiku 0 of 108 runs, Sonnet 19 %, Opus 27 %,
pooled 15 %. Direct prompts: Haiku 8 %, Sonnet 58 %, Opus 79 % (pooled 49 %). Pushy sentence: indirect
15 % to 20 % (+5.2 points, 95 % CI 2.2 to 8.3 over prompts, −1.1 to 11.6 over skills), all from three
skills, 0 on Haiku; direct +7.9 points. Hook (superpowers session-start hook): indirect 15 % to 62 % (+47,
CI 39 to 55); Sonnet 19 to 92 %, Haiku 0 to 42 %, Opus 27 to 53 %; direct 49 % to 85 % (Opus 79 % to 85 %,
or 69 % if prefixed-name calls are scored as misses). Near-misses never fired their target in any setup
(0 of 972), but with the hook near-misses loaded a neighbouring skill in 75 of 324 runs against 43
without, and one direct request was pulled to the wrong skill in all nine hook runs. Repeats disagreed in
27 of 126 cells with any firing (about one in five).

**What failed.** Three of six skills never fired on an indirect prompt without the hook. Indirect
prompts were "mostly how-to and why questions"; 88 of 108 misses for two skills were plain text answers.
Opus as labeler named the target for 11 of 12 such prompts but as agent loaded it in 0 of 36 runs.
Prompts that mention "our"/"my" code made the agent look around the folder first (138 of 157 look-around
misses). Description length did not track firing.

**What the hook injected.** The superpowers plugin's hook "puts its `using-superpowers` skill into the
context"; that text "tells the model to invoke a skill whenever there's even a small chance it applies,
before any answer, clarifying question, or looking at the code", "with its main rules in capital
letters". It was installed "without the plugin's planning skills". Only this one hook was tested.

**Can a plugin ship such a hook.** Yes by the article's own account: superpowers is "a Claude Code
plugin" and the hook is installed with it ("Installed as a plugin, superpowers also adds a hook that runs
when a session starts").

**Limitations stated.** First action only (a later skill load counts as a miss); one harness, one day;
author-written prompts; labeler is a model under test; output quality not measured. Advice: four direct,
six reworded, six near-miss prompts per skill plus controls; three runs per model the team uses; score the
first tool call with code; "If a skill must run every time, invoke it with `/skill-name` or add a
session-start hook"; "If the model can already do the job, ask what the skill adds."

### Bearing on the report

- Line 100, "55 % and 50 % activation without a forcing hook in one 22-prompt test (Spence 2026)" and
  the earlier note's "unverified 15 % to 62 %": SHARPENS. Now verifiable and stronger than Spence: 104
  prompts × 3 runs × 3 models, pre-registered main comparison, near-miss controls. Suggested report text:
  "On six public skills, indirect requests fired the target in 0 % (Haiku 5.5), 19 % (Sonnet 5.5) and
  27 % (Opus 5.5) of runs; a pushy sentence added 5 points; the superpowers session-start hook raised the
  pooled rate to 62 % but also raised wrong-neighbour loads on near-misses (75 against 43 of 324)
  (Romanov 2026, Towards Data Science; one harness, first action only)."
- Line 121 and earlier notes (skill-creator's "pushy" advice): CONTRADICTS the expectation that pushy
  wording fixes undertriggering; measured gain was small and missed the author's own bar. Supports the
  report's "let the measured trigger rate decide wording".
- Row 139 (rewrite description; "adopt only after the 20-query trigger eval"): CONFIRMS the need to
  measure, and SHARPENS the expectation: description wording alone moved indirect firing little; budget
  for the possibility that indirect student prompts ("I missed lecture 5…") stay low on any wording.
- Row 204 (trigger set of about 20, three runs, hold out 40 %): CONFIRMS run count (3) and SHARPENS the
  mix: the article uses 4 direct + 6 indirect (no shared content word) + 6 near-miss per skill plus a few
  unrelated controls, and a mechanical check that indirect prompts share no content word with the name or
  description. Score by first tool call. Run on every model tier (row 209: CONFIRMS; Haiku and Opus
  differed widely).
- NEW for Opus-class users: even Opus 5.5 fired on only 27 % of reworded requests and 79 % of direct ones
  in this harness, so the slash command (`/als-lesson`) and the explicit "use visual-lesson" path matter
  more than description polish.
- NEW: a forcing session-start hook trades precision for recall (neighbour loads on near-misses rose;
  one request was captured by the wrong skill). Its text used capital-letter rules, the style current
  guidance advises against.

---

## C8_Spence_Post — "How to Make Claude Code Skills Activate Reliably" (Scott Spence)

Page metadata: `<title>How to Make Claude Code Skills Activate Reliably - Scott Spence</title>`;
published 2025-11-16 ("November 16, 2025" on the page), `dateModified` 2026-09-13; banner says it was
updated three months ago.

**Identity check.** Complete post, and it is the one the report's C8 row names (Spence's *first*
activation post, URL slug `how-to-make-claude-code-skills-activate-reliably`). It is not the
sandboxed-evals post cited at report line 100 ("Measuring Claude Code Skill Activation With Sandboxed
Evals", 22 prompts, 55 % and 50 %); that post is only linked under "Related posts" here and its numbers
cannot be checked from this file. The hook script itself appears only as short excerpts (collapsed code
blocks in the saved page).

### Key findings

**Method (section "The test prompts" and the 13 September 2026 update).** Four SvelteKit skills by the
author. Five prompts, "running each through Haiku 4.5 ten times", i.e. 50 runs per hook configuration.
The update box says: "The results below came from synthetic API calls. I later ran follow-up tests
against the actual Claude Code binary in isolated sandboxes. The setup and results differ, so read those
before treating these percentages as a prediction for your project." The intro claims "200+ tests"; the
tables account for 150 (three configurations × 50). A "No hook" baseline is listed among the four
approaches but no no-hook result is reported in either table.

**Results (section "The results").** Simple instruction hook 20 % (10/50); LLM-eval hook 80 % (40/50);
forced-eval hook 84 % (42/50). Per prompt: Form/Route Creation (a three-skill prompt) Simple 0 %,
LLM-eval 0 %, Forced 80 %; Data Loading 0/100/100; Server Actions 10/100/40; Remote Functions 90/100/100;
Svelte 5 Runes 100/100/100. Cost per test about $0.006–0.007 on Haiku 4.5. The intro's "50 % coin flip"
refers to the simple hook in his earlier manual use, not to this table (20 %).

**Which phrasings failed.** The multi-skill prompt (route + form + reactive state) failed with the simple
and LLM-eval hooks; LLM-eval "missed svelte5-runes every time" on it. Single-keyword prompts (`$state`,
`query()`/`command()`) succeeded under every hook. No indirect or near-miss prompts were tested.

**What the hook injected.** A `UserPromptSubmit` hook (not a session-start hook), configured in
`.claude/settings.json`, that echoes on every prompt a three-step instruction: evaluate each skill with
YES/NO and a reason, activate with the Skill tool "NOW", implement only after activation, with capitalised
words ("CRITICAL", "WORTHLESS", "MANDATORY"). The author credits the "commitment mechanism" and the
"aggressive language". The LLM-eval variant calls the Anthropic API from the hook on every prompt to
pre-select skills (needs an API key).

**Plugin shipping.** Yes: "The forced-eval hook is now part of claude-code-toolkit - a plugin
marketplace", and the post links "how I organise skills and hooks into plugin marketplaces".

**Stated costs.** Forced eval is "verbose (Claude lists every skill with YES/NO reasoning)" on every
response and uses more tokens.

### Bearing on the report

- Line 100 (Spence 2026, "55 % and 50 % activation without a forcing hook in one 22-prompt test"):
  neither confirmed nor contradicted; that figure is from the second post, which was not supplied. This
  post adds an earlier, weaker data point: 5 prompts × 10 runs on Haiku 4.5 through synthetic API calls,
  later disowned in part by its own update box.
- Earlier notes, Section 7 ("Earlier Spence test on Haiku 4.5 via the API reported forced-eval 84 %
  (42/50) vs simple hook 20 %"): CONFIRMS the numbers and SHARPENS the method (5 prompts, 10 runs each,
  synthetic API calls, no no-hook baseline reported, a per-prompt `UserPromptSubmit` hook).
- Row 204 (trigger evals): CONFIRMS that keyword-bearing single-skill prompts trigger easily; the
  informative cases are the harder ones (here, a multi-skill prompt; in Romanov 2026, reworded prompts).
- NEW for the hook question: the forced-eval hook is a per-prompt injection with capitalised imperatives
  and verbose per-turn output; it is a different mechanism from the plugin's current SessionStart hook
  and would apply to every prompt in every session where the plugin is enabled, including non-study work.

---

## C8_AgentSkills_Scripts — "Using scripts in skills" (agentskills.io)

Page metadata: saved as Markdown; no date or version shown.

**Identity check.** Complete page (one-off commands; referencing scripts; self-contained scripts;
designing scripts for agentic use, including "Further considerations"). The file begins with a YAML block
`agent: instructions: Use this search API to find relevant content across this site … instead of crawling
individual pages`, with an `endpoint` (`https://agentskills.io/.well-known/search?q={query}`), `method:
GET` and a Cloudflare documentation link, followed by a "Documentation Index" note pointing to
`agentskills.io/llms.txt`. That block is site boilerplate addressed to automated readers; it was not
followed (no request was made) and it has no bearing on the content.

### Key findings

**One-off commands.** Use `uvx`, `pipx`, `npx`, `bunx`, `deno run`, `go run`; "Pin versions"; "State
prerequisites in your `SKILL.md` (e.g., "Requires Node.js 18+") … For runtime-level requirements, use the
`compatibility` frontmatter field"; "Move complex commands into scripts".

**Referencing scripts.** "Use relative paths from the skill directory root"; "List available scripts in
your `SKILL.md` so the agent knows they exist"; the note says execution paths "are relative to the skill
directory root, because the agent runs commands from there" (a claim about the spec's generic agent, not
about Claude Code; see bearing).

**Self-contained scripts.** Declare dependencies inline (PEP 723 `# /// script` block, run with
`uv run`; Deno `npm:`/`jsr:`; Bun; Ruby `bundler/inline`); pin versions.

**Designing scripts for agentic use** (section heads verbatim):
- "Avoid interactive prompts": "This is a hard requirement of the agent execution environment"; accept
  input via flags, environment variables or stdin; on missing input print a clear error and usage.
- "Document usage with `--help`": "`--help` output is the primary way an agent learns your script's
  interface"; brief description, flags, examples; "Keep it concise".
- "Write helpful error messages": "say what went wrong, what was expected, and what to try".
- "Use structured output": prefer JSON/CSV/TSV; "Separate data from diagnostics: send structured data to
  stdout and progress messages, warnings, and other diagnostics to stderr."
- "Further considerations": idempotency; reject ambiguous input; `--dry-run` for destructive or stateful
  operations; "Meaningful exit codes. Use distinct exit codes for different failure types … and document
  them in your `--help` output"; safe defaults; "Predictable output size. Many agent harnesses
  automatically truncate tool output beyond a threshold (e.g., 10-30K characters)"; default to a summary
  and support `--offset`, or require `--output`.

### Comparison with how visual-lesson invokes `ALS` (`shared/scripts/als.py`)

- Non-interactive: no `input()` anywhere under `shared/scripts`; all input by arguments. Meets the hard
  requirement.
- Help: argparse with a help string on every subcommand; the module docstring says "Run `python als.py
  <command> -h` for details". Meets it. The skill never tells Claude that `-h` exists (it lists exact
  commands instead), which is fine for a fixed workflow.
- Error messages: the validator's messages name path, value, threshold and fix (earlier notes, section 8);
  `extract` explains how to fix a missing extractor ("install Poppler (pdftotext) or run `pip install
  pypdf`"). Meets it.
- Structured output: `build` and `validate` print free text; `build` sends failures to stderr but
  warnings to stdout (`als.py:132-137`), the reverse of "diagnostics to stderr". `--json` exists only for
  `due`, `status`, `settings`. Partly meets it; the report's validator row "Message format … `--json`"
  already covers this.
- Exit codes: `build`/`validate` return 1 on any failure, 0 otherwise (warnings exit 0); no distinct
  codes, none documented in `--help`. Partly meets it. Low value for this workflow, since the next step
  is the same (read the messages).
- Dependencies: standard library only; PDF extraction uses Poppler or optional `pypdf`/`pymupdf` and says
  so on failure. Not self-contained in the spec's sense (no PEP 723 block), but there is nothing to
  install for the build path. The skill does not state the Python prerequisite; a `compatibility` line
  would be the spec's place for "Python 3.9+, Poppler or pypdf for PDF extraction".
- Paths: the skill references `../../shared/scripts/als.py` from its base directory, outside its own
  folder, which the spec's relative-path convention does not cover. In Claude Code the working directory
  is the session's, not the skill's (B17_Claude_Skills, "How injected commands run": use
  `${CLAUDE_SKILL_DIR}` or `${CLAUDE_PROJECT_DIR}` "in paths that must resolve the same way every time"),
  so the spec's "the agent runs commands from there" does not hold for Claude Code.
- Output size: `extract --toc` and a build with many warnings can be long; no `--offset` or summary mode.
  Not observed to be a problem; noted only.

### Bearing on the report

- Row 150 (`${CLAUDE_PLUGIN_ROOT}` for the `ALS` path): CONFIRMS the direction; the spec's relative-path
  convention cannot express a path outside the skill folder, and Claude Code's own page gives the
  substitution for exactly this case.
- Validator row "Message format: rule id, path …, `--json`": CONFIRMS and SHARPENS: also move build
  warnings to stderr or emit `--json` on stdout, so data and diagnostics are separated as the page asks.
- Earlier notes' gap ("`using-scripts.md` was not fetched; script-design rules above come from the
  best-practices and specification pages"): closed. The page adds the non-interactive "hard requirement",
  `--help` as the primary interface, stdout/stderr separation, distinct documented exit codes and output
  size limits; none of these changes the report's priorities, because `ALS` already satisfies the ones
  that matter for an agent loop.
- NEW: state the runtime prerequisite (Python 3.9+, and Poppler or `pypdf` for extraction) once, in a
  `compatibility` field or a one-line prerequisite in `SKILL.md`.

---

## C8_Anthropic_Quickstart — "Get started with Agent Skills in the API" (Claude Platform Docs)

Page metadata: `<title>Get started with Agent Skills in the API - Claude Platform Docs</title>`; no date
shown; examples use `anthropic-version: 2026-10-21`, model `claude-opus-5-5`, tool
`code_execution_20260521`, CLI `ant` 2.21.0.

**Identity check.** Complete page. It is a usage tutorial for Anthropic's pre-built `pptx`/`xlsx`/`docx`/
`pdf` skills through the Messages API (list skills, create a presentation, download the file through the
Files API), not an authoring guide. Most of the extracted text is the same request repeated in ten
languages.

### Key findings

- Section "Step 1: List available Skills": the list endpoint "returns each Skill's metadata: its name and
  description. Claude loads this metadata at startup … This is the first level of progressive
  disclosure".
- Section "Step 2": skills are named in the `container.skills` parameter (`type`, `skill_id`, `version`,
  `"latest"` = most recently published); "tools: Enables code execution (required for Skills)"; any
  current code-execution tool version works. "Claude automatically matches your task to the relevant
  Skill … and loads its full instructions: the second level of progressive disclosure."
- Next steps point to the authoring best-practices page and "Create custom Skills"; no authoring rules,
  limits or model-specific advice on this page.

### Bearing on the report

- Line 94 (three-stage loading): CONFIRMS for the API surface, with no new numbers.
- Nothing here touches any row of the SKILL.md, references or evals tables. Model-specific content:
  none beyond "a model that supports the code execution tool".

---

## C8_Anthropic_Skills_Guide — "Using Agent Skills with the API" (Claude Platform Docs)

Page metadata: `<title>Using Agent Skills with the API - Claude Platform Docs</title>`; no date shown;
header states "Not ZDR eligible", "Not HIPAA eligible"; says "The Skills API is out of beta and needs no
beta header".

**Identity check.** Complete page (overview, using skills in Messages, files, multi-turn, long-running
operations, workspace isolation, creating/listing/versioning skills, how skills are loaded, use cases,
limits and constraints, best practices, caching, error handling, beta migration, data retention). The
extracted text is about 90 % code samples; the prose was read by joining lines in the relevant sections.

### Key findings

- "Limits and constraints": "Maximum Skills for each request: 20"; "Maximum Skill upload size: 30 MB (all
  files combined, uncompressed)"; `name` "Maximum 64 characters, lowercase letters/numbers/hyphens only,
  no XML tags, no reserved words (anthropic, claude)"; `description` "Maximum 1,024 characters, non-empty,
  no XML tags". Environment: "No network access", "No runtime package installation: Only pre-installed
  packages available", "Isolated environment: A fresh container is created unless you specify an
  existing container ID".
- "Creating a Skill": a bundle is "a directory containing a SKILL.md file at the top level with name and
  description YAML frontmatter, plus any supporting scripts or resources"; `SKILL.md` must be at the
  upload root or the top of one enclosing folder; `display_name` optional, up to 255 characters.
- "How Skills are loaded": metadata (name, description) goes in the system prompt; "Skill files are
  copied into the container at `/skills/{skill-name}/`"; Claude "loads full Skill instructions only when
  needed"; multiple skills compose.
- "Versioning": custom skills get `skver_…` IDs; "A new version is a complete snapshot, not a delta:
  upload the Skill's full file set each time"; the new version's `SKILL.md` `name` must match.
  "Version management strategy": pin a version in production; `latest` means "a version uploaded by
  anyone in the workspace immediately changes what your production agents run".
- "Best practices": combine skills for multi-format tasks; "Avoid: Including unused Skills (impacts
  performance)". "Prompt caching considerations": changing the skills list breaks the cache; publishing a
  new version "can invalidate the cached prefix if it changes the Skill's description".
- "Long-running operations": `pause_turn` stop reason; resend with the same container ID or files are
  lost.
- Custom skills are workspace-wide, not per user; not covered by ZDR.
- Model-specific: only "Skills require the code execution tool, so use a model listed in its API support
  section". No authoring advice per model.

### Bearing on the report

- Line 94 ("description at most 1,024 characters"): CONFIRMS for the API; together with B17 this is the
  API/claude.ai limit, not a Claude Code limit (see B17 SHARPENS).
- Earlier notes, section 8 ("the skill folder alone cannot be zipped for claude.ai or uploaded to the
  Skills API"): CONFIRMS with mechanism: only the skill directory is copied to `/skills/visual-lesson/`,
  so `../../shared/scripts/als.py` would not exist, and the container has no network or package
  installation. The skill is a Claude Code plugin skill by construction; using Claude Code-only features
  (`${CLAUDE_PLUGIN_ROOT}`, `allowed-tools` with a substituted path) gives up nothing that currently
  works.
- Row 150: CONFIRMS that portability is not a reason to avoid `${CLAUDE_PLUGIN_ROOT}`.
- Versioning and caching rules are API-deployment concerns; plugin versioning stays in
  `.claude-plugin/plugin.json` and `marketplace.json` (repository convention). No row affected.
- "Avoid including unused Skills (impacts performance)": CONFIRMS in spirit the listing-budget concern
  about a plugin with nine skills and seventeen model-invocable command files (earlier notes, section 6
  inference); no number given.

---

## Changes to the plan

1. **Row 150 (`${CLAUDE_PLUGIN_ROOT}` for the `ALS` path): raise from P3 to P2 and extend.** Define
   `ALS` = `python "${CLAUDE_PLUGIN_ROOT}/shared/scripts/als.py"` in `SKILL.md:11` (not
   `${CLAUDE_SKILL_DIR}`, which resolves to `skills/visual-lesson/`). Evidence: B17 "Available string
   substitutions" (substituted "only in plugin skills … including resources shared between the plugin's
   skills"); C8 Skills guide (the skill cannot run outside a plugin anyway). Update the path-existence
   test in the same change. Confidence: high on the mechanism, medium on Cowork and cloud sessions.
2. **New frontmatter field to start using, behind a test: `allowed-tools`.** Add
   `allowed-tools: Bash(python "${CLAUDE_PLUGIN_ROOT}/shared/scripts/als.py" *)`, the pattern B17 shows for
   running a bundled script without a prompt. Limits stated on the page: the grant ends when the user
   sends the next message, so it covers the build loop only in the invoking turn or in unattended runs;
   auto mode's classifier can still block. Open question for the test: whether the rule matches when
   Claude uses the PowerShell tool on Windows. P2, effort S. Confidence: medium.
3. **Frontmatter fields not to adopt**, with the reason from B17: `model` (applies only when the user
   types `/name`; "When Claude runs the skill, the session keeps its model"); `effort` (only "for the
   rest of the current turn", and it would override a higher session effort); `context: fork` (no
   conversation history, background tool set; the lesson workflow asks the student questions);
   `paths` (would narrow activation to matching files); `disable-model-invocation` on the skill (students
   need automatic triggering); `when_to_use` (not needed once the description drops to about 640
   characters, and it breaks claude.ai/API packaging). `compatibility` is accepted but "Claude Code …
   doesn't act on it", so a prerequisite line belongs in the `SKILL.md` gotchas (row 148), not only there.
4. **Row 144 (reasons for rules): reword to "a one-clause reason".** B17 says "State what to do rather
   than narrating how or why"; the prompting guides say a rule with its reason generalises. Both hold if
   each reason is one clause and named theory goes. Confidence: medium.
5. **Row 137 (conditional pointers): add one clause.** Keep the rules that must survive a long session in
   the first part of `SKILL.md`: after compaction only the first 5,000 tokens of each invoked skill come
   back, from a 25,000-token pool shared with the other invoked skills, newest first, "so older skills can
   be dropped entirely"; references read with a file tool are not re-attached. Confidence: high (B17).
6. **Row 139 (description rewrite): keep P1 but lower the expected gain.** Use plain wording and
   boundaries, not a "pushy" sentence: in Romanov 2026 a pushy sentence added 5.2 points on reworded
   requests (CI 2.2 to 8.3) and missed the author's pre-set bar. Keep 1,024 characters as the repository
   limit. Confidence: medium (six coding skills, not study skills).
7. **Row 204 (trigger set): restructure, keep P1.** Per Romanov 2026: about 4 direct prompts, 6 indirect
   prompts that share no content word with the name or description (add a mechanical check), 6 near-miss
   prompts and 2–4 unrelated controls; 3 runs per prompt on every model tier (row 209: Haiku 5.5 fired on
   0 % of reworded requests, Opus 5.5 on 27 %). Set the success bar before running. Score with a
   `tool_used: Skill` grader over the whole transcript, not first action only, and count a call to the
   `als-lesson` command as a hit until item 9 is settled. Include a workspace fixture with a lecture PDF,
   because prompts about "my lecture" made agents look around the folder first. Confidence: medium.
8. **Row 205 (old against new): name the tool.** skill-creator's "Version comparison" ("blind A/B between
   two versions of the skill") and `benchmark.json` (pass rate, time, tokens) do this inside Claude Code;
   its cases live in `skills/visual-lesson/evals/evals.json` and do not collide with `claude plugin eval`.
   Confidence: high (B17).
9. **New, P2, effort S: decide whether the seventeen thin command wrappers should be model-invocable.**
   B17: command files are invoked by Claude and listed with their descriptions unless
   `disable-model-invocation: true`, which removes the description from context and still lets the user
   type `/als-lesson`. Marketplace-plugin skills cannot be demoted with `skillOverrides`, so the plugin
   controls its own listing cost. Test in the trigger eval: with the flag on the wrappers, does
   `visual-lesson` fire as often? Confidence: medium (mechanism documented; effect not measured).
10. **Session-start hook: do not ship a forcing hook; test a one-line hint instead.** The 62 % result
    came from one plugin's hook that injects a whole skill with capitalised rules telling the model to
    check skills before anything else; it also raised wrong-neighbour loads on near-misses (75 against
    43 of 324 runs) and pulled one request to the wrong skill. Spence's forced-eval hook is a per-prompt
    `UserPromptSubmit` injection that makes every reply list every skill. Either would run in every
    session where the plugin is enabled, including non-study work, and push all nine skills. The plugin's
    existing SessionStart hook (`hooks/session_start.py`) already prints only when a study workspace with
    `profile.md` exists. Add, as an eval arm, one plain sentence to that output naming when to use the
    lesson skill (and the other study skills), and keep it only if the indirect-prompt rate rises without
    near-miss loads rising. P2, effort S. Confidence: low to medium (untested variant).
11. **New, P2, effort S: run `/doctor prompt-audit` or `/claude-api prompt-audit` on the skill before the
    manual rewording in rows 138–146.** B17 lists both; the second "Flag[s] instructions written for older
    models in your prompts, skills, and tool descriptions and propose[s] fixes as a diff". Treat its
    output as a second opinion. Confidence: medium.
12. **Validator row "Message format … `--json`": add "warnings to stderr (or JSON on stdout)".** Using
    scripts in skills: "send structured data to stdout and … diagnostics to stderr"; `als.py:132-137`
    prints build warnings on stdout and failures on stderr. Low priority. Confidence: high on the rule,
    low on the benefit.
13. **Do not adopt dynamic context injection** (for example `` !`ALS settings` ``) for this skill. B17: a
    failing command aborts the whole invocation; outside auto mode a command that is not pre-approved
    aborts it; Cowork replaces `!` lines with a placeholder; and the module id is not known when the skill
    loads. Confidence: high.

## Corrections to the report text

- Line 94: "description at most 1,024 characters" → "description at most 1,024 characters on the spec,
  API and claude.ai surfaces; in Claude Code the listing caps `description` plus `when_to_use` at 1,536
  characters (configurable with `skillListingMaxDescChars`)".
- Line 94: after "only the first 5,000 tokens of a skill are re-attached after compaction" add "from a
  25,000-token pool shared by all invoked skills and filled from the most recent, so an older skill can be
  dropped entirely".
- Line 98: after "a rule with its reason generalises better" add that the Claude Code skills page asks
  bodies to "State what to do rather than narrating how or why", so reasons should be one clause.
- Line 100: the Spence figures (55 %, 50 %, 22 prompts) come from his sandboxed-evals post, which was not
  among the supplied pages and stays unverified here. Add the Romanov 2026 result as the main community
  evidence: on six public skills (Claude Code 2.1.316; Haiku, Sonnet, Opus 5.5; 104 prompts, 3 runs
  each), reworded requests fired the target in 0 %, 19 % and 27 % of runs; a pushy description sentence
  added 5 points; the superpowers session-start hook raised the pooled rate to 62 % and increased
  wrong-neighbour loads; near-misses never fired their target (0 of 972).
- Line 121, last row: "no built-in eval runner (platform pages)" is out of date. The Claude Code skills
  page names two runners (`claude plugin eval` and skill-creator), and their formats "aren't
  interchangeable".
- Row 150, evidence column: "Substitution was not tested on every surface" → "Documented for plugin skill
  bodies and `allowed-tools` rules; not tested in Cowork or cloud sessions".
- Row 207: the clash is only between the custom repo-root `evals/triggers.json` and `claude plugin eval`'s
  default directory; skill-creator keeps its cases inside the skill directory.
- Row 255 (B17): the page is now read in full from a saved copy (modified 2026-12-16), including the whole
  skill-creator section. The TDS article is no longer "HTTP 403". Its display title is "Pushy Skill
  Descriptions Moved Claude Code From 15% to 20%. A Hook Hit 62%" (HTML title "How to Test Claude Code
  Skill Triggering Across Models"), by Serhii Romanov, 10 November 2026. The URL slug carries the title
  the report uses.
- Row 268 (C8): the quickstart, the Skills API guide, "Using scripts in skills" and Spence's first post
  have now been read. Only the per-model prompting guides other than Fable 5.2 and Opus 4.8 remain unread.
  Neither Platform page gives model-specific authoring advice.
- Earlier notes, section 7, "Earlier Spence test on Haiku 4.5 via the API": confirmed as 5 prompts × 10
  runs per hook, synthetic API calls, no no-hook result reported; the hook was `UserPromptSubmit`.

## Still unresolved

- Spence's sandboxed-evals post (the source of the report's 55 % and 50 %) was not supplied; its method
  and run counts remain unchecked.
- Whether `${CLAUDE_PLUGIN_ROOT}` is substituted for this plugin in Cowork, cloud and desktop-app
  sessions (B17 documents plugin skills generally and says user-settings-only plugins do not load in
  cloud sessions).
- Whether an `allowed-tools` `Bash(...)` rule pre-approves the same command when Claude runs it through
  the PowerShell tool on Windows.
- Whether `claude plugin eval` runs a plugin's SessionStart hook inside each case (needed for the hook
  arm in item 10), and whether `claude plugin eval` is available on the installed Claude Code version.
- Whether a model-invocable command wrapper and its skill compete in trigger selection; no page states
  it.
- Transfer of the Romanov trigger rates from coding and testing skills to student requests; no
  measurement exists for this plugin. A one-line hint in a conditional session-start hook has not been
  tested anywhere.
- No supplied page gives authoring advice per model tier; per-model guides other than Fable 5.2 and
  Opus 4.8 are still unread.
