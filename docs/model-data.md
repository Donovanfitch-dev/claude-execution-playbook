# Model and platform data (volatile)

**Verified: 2026-12-01**, by reading the linked Anthropic pages. (First verified 2026-11-10;
re-verified 2026-11-30; the fast mode and permission pages read again on 2026-12-01.)

This is the only file in the playbook that names model versions, IDs, prices and product limits.
Everything here is a snapshot of vendor documentation, not policy, and it will go out of date.
Before a decision depends on a fact below, check the source page, and then check that your own
environment actually offers what the page describes.

## Tier mapping

The chapters use four tier names. On the verification date they map to the current lineup like
this. The "vendor description" column quotes Anthropic's
[models overview](https://platform.claude.com/docs/en/about-claude/models/overview).

| Tier | Model | Claude API ID | Vendor description |
| --- | --- | --- | --- |
| Light | Claude Haiku 5.5 | `claude-haiku-5-5` | "For high-volume, latency-sensitive tasks such as classification, extraction, and routing" |
| Everyday | Claude Sonnet 5.5 | `claude-sonnet-5-5` | "The best combination of speed and intelligence" |
| Advanced | Claude Opus 5.5 | `claude-opus-5-5` | "For long-running agentic coding and knowledge work" |
| Maximum | Claude Fable 5.2 | `claude-fable-5-2` | "For demanding reasoning and long-horizon agentic work" |

The tier names and the mapping are this playbook's. Anthropic does not use them.

The same page gives the vendor's starting point: "If you're unsure which model to use, start with
Claude Opus 5.5 for most workloads. Use Claude Fable 5.2 for demanding reasoning and
long-horizon agentic work, or when your evals on Claude Opus 5.5 at higher effort still fall
short."

Other cloud platforms use their own identifiers for the same models; the models overview lists
them. Claude Mythos 5.2 is documented as offering the same capabilities as Claude Fable 5.2 to
verified organizations only and is not part of the tier mapping.

## Limits and effort

Source: [models overview](https://platform.claude.com/docs/en/about-claude/models/overview),
[effort](https://platform.claude.com/docs/en/build-with-claude/effort),
[Claude Code model configuration](https://code.claude.com/docs/en/model-config).

| Model | Context window | Max output | Effort levels | Default effort, Claude API | Default effort, Claude Code |
| --- | --- | --- | --- | --- | --- |
| Claude Haiku 5.5 | 1M tokens | 128K tokens | `low` to `max` | `medium` | `medium` |
| Claude Sonnet 5.5 | 1M tokens | 128K tokens | `low` to `max` | `high` | `medium` |
| Claude Opus 5.5 | 1M tokens | 128K tokens | `low` to `max` | `medium` | `medium` |
| Claude Fable 5.2 | 1M tokens | 128K tokens | `low` to `max` | `high` | `medium` |

`low` to `max` means all five levels: `low`, `medium`, `high`, `xhigh`, `max`.

Two things to notice, because they are the reason the playbook says to set effort explicitly:

- The API default is not the same for every model.
- For two of the four models, the Claude Code default differs from the API default.

The effort page also notes that one current model's levels were recalibrated from its
predecessor's, and that another's default sits one level lower than its predecessor's. A setting
carried over from an earlier model does not necessarily mean the same thing.

## Prices

Source: [pricing](https://platform.claude.com/docs/en/about-claude/pricing). US dollars per
million tokens, Anthropic first-party API, base rates.

| Model | Input | Output | Batch input | Batch output |
| --- | --- | --- | --- | --- |
| Claude Haiku 5.5, prompts up to 100,000 tokens | $0.10 | $0.50 | $0.05 | $0.25 |
| Claude Haiku 5.5, prompts over 100,000 tokens | $0.50 | $2.50 | $0.25 | $1.25 |
| Claude Sonnet 5.5 | $2 | $10 | $1 | $5 |
| Claude Opus 5.5 | $4 | $20 | $2 | $10 |
| Claude Fable 5.2 | $8 | $40 | $4 | $20 |

Prompt caching, long-context and partner-platform rates are on the pricing page and are not
reproduced here. Prices are one input to cost. The cost that matters is per finished task.

## Fast mode

Source: [fast mode](https://platform.claude.com/docs/en/build-with-claude/fast-mode).

The page describes fast mode as up to 2.5x higher output tokens per second at premium pricing,
available on Claude Fable 5.2, Claude Mythos 5.2 and Claude Opus 5.5. It lists one research
preview: Claude Opus 5, on the Claude API only, by request through an account manager or a
waitlist. It is not available with the Batch API. In Claude Code, the
[fast mode](https://code.claude.com/docs/en/fast-mode) page lists Claude Fable 5.2 and Claude
Opus 5.5 as available and Claude Opus 5 in research preview; it does not list Claude Mythos 5.2.

| Model | Fast input | Fast output |
| --- | --- | --- |
| Claude Opus 5.5 | $8 | $40 |
| Claude Fable 5.2 | $16 | $80 |
| Claude Mythos 5.2 | $16 | $80 |

Platform availability differs by model; check the page before relying on it.

## Lifecycle

Source: [model deprecations](https://platform.claude.com/docs/en/about-claude/model-deprecations).
All four models are listed as Active. The dates are stated as "not sooner than", which is a
floor, not a schedule.

| Model | Retirement not sooner than |
| --- | --- |
| Claude Haiku 5.5 | October 7, 2027 |
| Claude Sonnet 5.5 | September 28, 2027 |
| Claude Opus 5.5 | September 22, 2027 |
| Claude Fable 5.2 | November 9, 2027 |

## Claude Code facts used in the chapters

| Fact | Source |
| --- | --- |
| The `default` model setting resolves to Opus 5.5 on Pro, Max, Ultra, Team, Enterprise and Anthropic API accounts | [model configuration](https://code.claude.com/docs/en/model-config) |
| Model aliases include `sonnet`, `opus`, `haiku` and `fable` | [model configuration](https://code.claude.com/docs/en/model-config) |
| A subagent definition can set `model`, `effort` and `isolation: worktree` | [subagents](https://code.claude.com/docs/en/sub-agents) |
| Subagents can nest up to three layers below the main conversation by default | [subagents](https://code.claude.com/docs/en/sub-agents) |
| Spawning fails while 20 subagents are running in a session, by default; sessions with ultracode on are exempt | [subagents](https://code.claude.com/docs/en/sub-agents) |
| A workflow runs up to 16 concurrent agents by default and 1,000 agents in total per run | [workflows](https://code.claude.com/docs/en/workflows) |
| The default workflow size guideline is `medium`, fewer than 10 agents (`small`, fewer than 5, on a Pro plan), and is advice to the model, not a cap | [workflows](https://code.claude.com/docs/en/workflows) |
| Ultracode turns on workflow orchestration for the session at the session's effort level; `claude --effort ultracode` also sets the level to `xhigh` | [workflows](https://code.claude.com/docs/en/workflows), [model configuration](https://code.claude.com/docs/en/model-config) |
| `claude --worktree <name>` creates `.claude/worktrees/<name>/` on branch `worktree-<name>` | [worktrees](https://code.claude.com/docs/en/worktrees) |
| Personal skills live in `~/.claude/skills/<name>/SKILL.md`; project skills in `.claude/skills/<name>/SKILL.md` | [skills](https://code.claude.com/docs/en/skills) |

Several of these carry minimum client versions in the documentation. If a command behaves
differently for you, check your version against the page.

### Claude Code permission facts

Used in [authority and safety](04-authority-and-safety.md#enforcement-in-claude-code).

| Fact | Source |
| --- | --- |
| Permission modes are `default` (shown as Manual; `manual` is accepted as an alias), `acceptEdits`, `plan`, `auto`, `dontAsk` and `bypassPermissions` | [permission modes](https://code.claude.com/docs/en/permission-modes) |
| With Claude Code v2.1.283 or later, `auto` is the built-in starting mode for interactive terminal and VS Code sessions; if auto mode is not available to the session, it starts in Manual; a `defaultMode` setting or the `--permission-mode` flag changes the starting mode | [permission modes](https://code.claude.com/docs/en/permission-modes) |
| In v2.1.302 or later, `claude -p` and Agent SDK runs with no permission mode set start in Manual, and calls that need approval are denied unless an allow rule, a hook or a permission callback approves them | [permission modes](https://code.claude.com/docs/en/permission-modes) |
| Auto mode's classifier blocks by default, among other things: downloading and running code, sending sensitive data to external endpoints, production deploys and migrations, force push, and commands such as `git reset --hard` that would discard uncommitted work | [permission modes](https://code.claude.com/docs/en/permission-modes) |
| Boundaries stated in conversation are a block signal for the classifier but are not stored as rules, and can be lost when the conversation is compacted; the page recommends a deny rule instead | [permission modes](https://code.claude.com/docs/en/permission-modes) |
| Rules are evaluated deny, then ask, then allow; deny rules block in every mode, including `bypassPermissions`; allow rules have no effect in `bypassPermissions` | [permissions](https://code.claude.com/docs/en/permissions), [permission modes](https://code.claude.com/docs/en/permission-modes) |
| A `PreToolUse` hook that exits with code 2 stops the tool call before permission rules are evaluated; a hook's `allow` does not override a matching deny or ask rule | [permissions](https://code.claude.com/docs/en/permissions) |
| The Bash sandbox is off by default, restricts the files and network hosts of shell commands and their child processes, and does not cover file tools, MCP servers or hooks | [sandboxing](https://code.claude.com/docs/en/sandboxing) |
| A plugin mod that handles the `tool.check` event answers after `PreToolUse` hooks. With managed settings, a `managed-mcp.json` file or a Team or Enterprise `/login`, a built-in guard keeps deny rules, ask rules and hook blocks in force when a mod that is not the organization's approves a call; without any of these, the mod can approve a call that a hook blocked and some calls that a deny rule refuses. Permission rules do not stop a tool call a mod makes itself | [permissions](https://code.claude.com/docs/en/permissions) |
| In managed settings, `permissions.disableAutoMode` and `permissions.disableBypassPermissionsMode` turn off auto mode and `bypassPermissions` for an organization | [permission modes](https://code.claude.com/docs/en/permission-modes) |

## Notes from the vendor's prompting guides

Source: [Prompting Claude Fable 5.2](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2).
The chapters state the principles; this section keeps the model-specific findings and numbers,
because they are measurements on one model and will change. All figures are Anthropic's, from
its own testing as described on that page; this playbook has not reproduced them.

| Topic | What the page reports for Claude Fable 5.2 | Where the playbook uses it |
| --- | --- | --- |
| Effort | Start at `high`, its API default; most of the capability gain arrives at `high`; move down to `medium` where your evals hold; `xhigh` only where a gain was measured; `max` for measuring the ceiling or rare tasks where time and tokens do not matter. Rerun the effort sweep instead of carrying a setting over from another model | [Effort](01-model-selection.md#effort) |
| What effort does not do | Effort has little effect on reply length. An instruction to answer without deliberating did not stop thinking at `medium` and above | [What effort does not do](01-model-selection.md#what-effort-does-not-do) |
| Finishing the task | Early stops are more common at `low` and `medium`. With a version of the page's persistence text, about half as many replayed sessions ended with continuable unfinished work, output tokens rose by about 30 percent, and the page advises keeping your own confirmation step for risky actions | [Keep going](07-fallback-and-escalation.md#keep-going-obstacles-and-blockers) |
| Approval rules | A rule listing "sending messages to people outside this conversation" among steps needing approval made the model hold back about half of its routine requests in unattended simulated tasks. The page recommends replying with the exact action ("Yes, run the migration on the staging database") rather than "continue" | [Writing approval rules](04-authority-and-safety.md#writing-approval-rules) |
| Code ownership | With an ownership sentence, the model consolidated duplicated code in about 75 percent of small-task runs (under 10 percent without it), output tokens rose by about 70 to 80 percent, it made unrequested changes and sometimes changed existing behaviour; a scope-limiting rule earlier in the prompt did not cancel the effect, and its summaries often left out small changes | [Ownership](04-authority-and-safety.md#ownership-maintenance-or-architecture) |
| Subagents | At `xhigh` and `max`, the model used subagents in an agentic coding product to review its own work; subagents can be a large part of a session's cost; standing instructions to delegate in prompts, skills and agent files should be reviewed first | [Topology](02-topology-and-strategy.md#subagents) |
| Caution building up | Cautious instructions accumulate in memory, notes and instruction files and cause unnecessary approval requests; the model treats "never" as absolute | [Standing instructions](03-prompt-construction.md#keep-standing-instructions-current) |
| Prompts from earlier models | Reconsider standing delegation lines, token budgets shown to the model, instructions to think less, hard style rules, and accumulated cautions | [Standing instructions](03-prompt-construction.md#keep-standing-instructions-current) |
| Progress and reports | Updates between tool calls arrive as `thinking` blocks whose text is empty at the default `thinking.display` of `"omitted"`; the page suggests `"updates"` (beta) or `"summarized"`, an opening line before the first tool call, and reports written for a reader who has not seen the session | [While the work runs](08-completion-and-release.md#while-the-work-runs) |
| Refusals | A declined request returns `stop_reason: "refusal"` with a `stop_details.category` such as `cyber`, `bio`, `frontier_llm`, `reasoning_extraction` or `general_harms`. Instructions that ask the model to write out its reasoning in the response should be removed | [Outcomes that are not errors](07-fallback-and-escalation.md#outcomes-that-are-not-errors) |

The same page notes that on this model, changing the system prompt, the tools or an earlier
message invalidates later thinking blocks (the request fails a prefix check), so harnesses
should keep conversation history append-only apart from compaction and context editing.
The [models overview](https://platform.claude.com/docs/en/about-claude/models/overview) lists the
Amazon Bedrock ID for this model as `global.anthropic.claude-fable-5-2`.

## Re-verifying this file

1. Open each source page above and compare it with the tables.
2. In your own environment, confirm the model and effort you plan to use, with the commands in
   the [model selection guide](01-model-selection.md#verify-before-you-depend-on-it).
3. Update the tables, the tier mapping and the **Verified** date at the top together.
4. Run `python3 scripts/check.py`. It fails if a versioned model name, model ID or price appears
   in any stable chapter or template, and warns when the verified date is more than 90 days old.
