# Changelog

All notable changes to this project are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses
[Semantic Versioning](https://semver.org/spec/v2.0.0.html): a major version changes the meaning
of a template field or a tier, a minor version adds guidance or templates, and a patch version
corrects text or refreshes the model data.

## [Unreleased]

### Added

- Mission-level workflow compression: accountable direct lead, upfront conditional authorization,
  evidence checkpoints distinct from owner decisions, candidate-bound independent verification,
  bounded correction, continuity and measurable owner involvement.

## [1.1.1] - 2026-12-01

Maintenance. Corrections to the checker, the documentation and the single-file edition; no
template field, tier or piece of guidance changes meaning.

### Fixed

- Checker: only the generated release output in `dist/release/` is skipped. A directory named
  `release` anywhere else is checked like the rest of the repository.
- Checker: the distributed copies are checked themselves, not only their sources. The single-file
  edition and the skill's templates must keep every prompt with an authority block, every safety
  clause and the fixed persistence text, so a build change that drops a clause fails.
  `python3 scripts/check.py --release DIR` checks built release assets the same way, and CI runs
  it on every push.
- Checker: a reviewed exception now covers one whole sentence and one rule. Words added to that
  sentence, the same words in another sentence, and every other rule are still checked.
- Checker: representative rewordings and gaps that the earlier rules missed are now detected:
  encouragement in place of a grant word, a statement that no approval is needed, other
  phrasings of a forced push and of using a credential found in the environment, an instruction
  to set the stop conditions aside, a pause trigger that goes on to grant something, the words
  "every" and "prod" in permission fields, a run card and prompt that name different targets for
  the same step, a production release on the run card without a gate in the prompt, a block
  outside the prompt that asks for a step the run card does not grant, and prose that tells the
  reader to pass an enforcement-bypass flag. These remain static checks of wording: a determined
  rewording can still pass, and they do not prove a prompt safe.
- Model data: fast mode is also available on Claude Mythos 5.2, per the platform page; the
  Claude Code page lists Claude Fable 5.2 and Claude Opus 5.5 (re-read 2026-12-01).
- Enforcement in Claude Code: plugin mods, and where their approvals stand against hooks and
  permission rules (permissions page, re-read 2026-12-01).
- README: "every fenced block" excludes mermaid diagrams, and only `dist/release/` is left out
  of the text-file checks.
- Single-file edition: the preamble now carries the attribution line, with the author, the source
  and the CC BY 4.0 license URL, so a standalone copy carries them.

### Tests

- 15 new weakening fixtures and 2 new legitimate-change fixtures (41 weakenings that must fail
  and 9 legitimate changes that must pass in all), a release-asset test, and unit tests for
  exceptions, cancelled restrictions and the release-output exclusion.

## [1.1.0] - 2026-12-01

Execution behaviour: how much one brief carries, how freely a session may restructure code, what
may proceed without asking, and when a session should keep going or stop. All additions; no
existing template field or tier changes meaning.

### Added

- **Packaging** as a sixth decision: a master brief carries the whole task to the final report
  by default; a surgical gate names one action that waits for the owner's specific approval
  (chapter 02, run card `Packaging` line).
- **Ownership** in the Scope boundary: maintenance by default, architecture only inside named
  paths with named fixed contracts (chapter 04, run card `Ownership` line).
- **What may proceed without asking**: six classes of action, from looking to never, and how to
  write approval rules that name exact actions (chapter 04).
- **Keep going: obstacles and blockers**: work through ordinary obstacles, leave deliberate
  blockers alone, at most two retries per cause, no ending with an offer to continue
  (chapter 07).
- **Sessions**: continuing, fresh, from a handoff note, or independent review; context resets
  and compaction versus a handoff (chapter 05, run card `Session` line).
- **Keep standing instructions current**: auditing `CLAUDE.md`, skills, subagent definitions,
  memory and hooks before a model change (chapter 03).
- What effort does not do (chapter 01); grouping of tool calls (chapter 02); one result per
  check: passed, failed, blocked, not run (chapter 06); progress updates while work runs
  (chapter 08).
- **Gated change** template: analysis first, one named gate with its approval sentence,
  stepwise change with rollback.
- Two worked examples: a security-sensitive change with a surgical gate, and a long-running task
  continued from a handoff note. Every example now has a "Report shape" section.
- Model data: notes from Anthropic's prompting guide for the current Maximum-tier model, with
  the figures the new chapters rely on.
- **Enforcement in Claude Code** (chapter 04): how permission modes, permission rules, hooks,
  the Bash sandbox and managed settings relate to the six classes of action and to the brief;
  a permitted call is not an authorized action, and approval does not override enforcement.
  The run card has an `Enforcement` line, and the model data lists the permission facts used.
- Licensing map: `LICENSE` and `LICENSE-TEMPLATES` list every file category, and the skill
  folder and skill archive carry their own license notice (`skill/execution-brief/LICENSE.md`).
- Checker: every fenced block is checked as a prompt (complete authority blocks with their fixed
  sentences, pause-only additions to `<stop_and_ask>`, a closed release-permission field that
  matches the run card); prose must not permit a prohibited action; credential formats,
  encoded credentials, private paths and model names in any letter case are rejected in every
  text file, the checker included. Examples must have a "Report shape" section, and each prompt
  must follow a template the example names.
- Regression fixtures (`tests/test_regression.py`): deliberate weakenings that must be detected,
  and legitimate changes that must pass.

### Changed

- The execution prompt has a seventh block, `<persistence>`, and its `<stop_and_ask>` block now
  states the whole authority: ask-first actions, what an approval covers, and what never
  happens. Its final report asks for one result per check.
- The handoff note records the authority for the next session and states that approvals do not
  carry over. The completion report, review brief, subagent brief and CLAUDE.md snippet were
  updated to match.
- `<persistence>` now says that it applies only to work the brief authorizes, and does not
  override `<boundaries>`, the Ownership line or `<stop_and_ask>`; other work goes in the report.
- Release assets are built from the committed tree of `HEAD` with `git archive`, never from the
  working tree, and the repository archive records its source commit.
- Model data re-verified against Anthropic's documentation on 2026-11-30, and the fast mode and
  permission pages again on 2026-12-01. Fast mode's research preview is now named precisely
  (Claude Opus 5, on the Claude API).

## [1.0.0] - 2026-11-10

First public edition.

### Added

- Framework reference in nine chapters: overview, model selection, topology and strategy,
  prompt construction, authority and safety, workspace isolation, verification, fallback and
  escalation, completion and release.
- One-page quick reference.
- Model and platform data snapshot, verified against Anthropic's documentation on 2026-11-10:
  Claude Haiku 5.5, Claude Sonnet 5.5, Claude Opus 5.5 and Claude Fable 5.2, with limits,
  default effort on the Claude API and in Claude Code, prices, fast mode, lifecycle dates and
  the Claude Code facts the chapters rely on.
- Nine templates: run card, execution prompt, quick prompt, subagent brief, workflow plan,
  review brief, handoff note, completion report, CLAUDE.md snippet.
- Four worked examples on fictional repositories: routine coding task, complex architectural
  implementation, multi-agent repository workflow, independent security review.
- `execution-brief` skill for Claude Code.
- Single-file edition generated from the modular documents.
- Build script, consistency checker, unit tests and CI.
