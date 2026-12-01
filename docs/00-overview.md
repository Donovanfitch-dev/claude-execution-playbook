# Overview: the decisions behind every run

When you hand a coding task to Claude, a set of decisions gets made whether or not you make them
on purpose: which model runs, how hard it thinks, whether one session or several do the work,
what it is allowed to touch, and what counts as finished. Left implicit, those decisions default
to whatever the session happened to be set to, and the result is hard to review afterwards.

This playbook makes each decision explicit, gives a default and a reason to move off it, and
records the outcome on a short **run card** that travels with the prompt.

## Six decisions

Three are **session settings**. Whoever starts the session applies them in the tool, for example
with `/model` and `/effort` in Claude Code or with request parameters on the API. A prompt
cannot change them for its own session. (A model for subagents or workflow agents is a separate
choice, made in their definitions or requested in the prompt.)

| Setting | The question it answers | Default | Chapter |
| --- | --- | --- | --- |
| Model | How much judgment does the task need? | Your environment's default model | [Model selection](01-model-selection.md) |
| Effort | How deeply should the model reason and check its own work? | The model's documented default | [Model selection](01-model-selection.md#effort) |
| Speed | Is a person waiting on the output? | Standard | [Model selection](01-model-selection.md#speed) |

Three make up the **run plan**. You decide them up front, write them on the run card, and also
state them in the prompt, because the model carries them out.

| Plan | The question it answers | Default | Chapter |
| --- | --- | --- | --- |
| Topology | Does the work split into independent pieces? | One session | [Topology and strategy](02-topology-and-strategy.md) |
| Strategy (checkpoints, unit of work) | Where does the run pause, and is it working through a list? | No checkpoints; the whole task | [Topology and strategy](02-topology-and-strategy.md#execution-strategy) |
| Packaging (master or surgical) | How much of the work does one brief carry, and which single action must wait for your approval? | Master: the whole task, to the final report | [Packaging](02-topology-and-strategy.md#packaging-how-much-one-brief-carries) |

## Four boundaries

These go into the prompt, because the model has to act on them.

| Boundary | The question it answers | Chapter |
| --- | --- | --- |
| Scope | What may change, what must not, and how freely may the session restructure? | [Authority and safety](04-authority-and-safety.md#scope) |
| Authority | May it only look, propose, or change things? May it commit, push or release? | [Authority and safety](04-authority-and-safety.md) |
| Proof | What observable result means the task is done, and which checks show it? | [Verification](06-verification.md) |
| Exit | When does it stop and ask, what happens on a miss, and what does the report contain? | [Fallback](07-fallback-and-escalation.md), [Completion](08-completion-and-release.md) |

[Prompt construction](03-prompt-construction.md) turns the plan and the boundaries into a
prompt, and [Workspace isolation](05-workspace-isolation.md) covers the Git state the session
runs in. Claude Code's permission mode, permission rules, hooks and sandbox enforce part of the
Authority boundary; the run card records them on its `Enforcement` line, and
[enforcement in Claude Code](04-authority-and-safety.md#enforcement-in-claude-code) explains what
they do and do not cover.

## Choosing a configuration by task

Start from the row that matches your task, then adjust with the chapters. These are reasoned
starting points drawn from the vendor's guidance and this playbook's method, not measured
results.

| Task | Model and effort to start | Plan | Template | Example |
| --- | --- | --- | --- | --- |
| Routine coding: known path, one obvious check | Everyday at its default effort | Single session, master | [Quick prompt](../templates/quick-prompt.md) | [1](../examples/01-routine-coding-task.md) |
| Bounded implementation: a feature inside existing structure | Everyday if the path is known; otherwise Advanced | Single session, master | [Execution prompt](../templates/execution-prompt.md) | |
| Complex debugging: cause unknown, crosses components | Advanced at `high` | Investigate first, then change; reproduce before fixing | Execution prompt | |
| Architectural change on a risky surface | Advanced at `high` | Propose first, then change with checkpoints; architecture ownership only inside a named boundary | Execution prompt | [2](../examples/02-architectural-implementation.md) |
| Security-sensitive change, approach settled | Advanced at `high` | Master with a surgical gate | [Gated change](../templates/gated-change.md) | [5](../examples/05-gated-security-change.md) |
| The same change across many items | Advanced for the orchestrator; a lower tier for workers | Workflow with a pilot and a verify stage, one worktree per writer | [Workflow plan](../templates/workflow-plan.md) | [3](../examples/03-multi-agent-workflow.md) |
| Cross-repository work | Per repository | Agree the interface first, then one work item per repository | Execution prompt, once per repository | See [workspace isolation](05-workspace-isolation.md#keeping-a-session-on-one-task) |
| Long-horizon engineering | By difficulty, not duration | Master, with a handoff note at natural boundaries | Execution prompt, [handoff note](../templates/handoff-note.md) | [6](../examples/06-long-mission-with-handoff.md) |
| Independent technical review | At least the author's tier | Fresh session, review mode, read-only tools | [Review brief](../templates/review-brief.md) | [4](../examples/04-independent-security-review.md) |

## Two ground rules

### 1. The decisions are independent

A stronger model is not a reason to add agents. A large task is not a reason to raise effort.
Parallel workers do not make an answer more correct. A brief that carries the whole task is not
permission to delegate, and a gated step is not a reason to lower effort. Decide each one on its
own evidence.

Capability and authority are separate too. A model that can do more is not thereby allowed to do
more: what a session may touch, run, send or release comes from the task owner, and it is
written in the prompt.

Vendor tooling draws the same line. The Claude Code documentation describes ultracode as "a
Claude Code setting rather than a model effort level": it turns on workflow orchestration for the
session at whichever effort level the session runs at
([model configuration](https://code.claude.com/docs/en/model-config)). When a product bundles
decisions behind one switch, write each underlying decision on the run card anyway.

### 2. Principles are stable; model facts are not

Which model is current, what it costs, which effort levels it accepts and where a feature is
available all change, sometimes within weeks. This playbook keeps every such fact in one dated
file, [model data](model-data.md), and the chapters refer to four tier names instead:

| Tier | Role |
| --- | --- |
| Light | High-volume, latency-sensitive, narrow sub-tasks |
| Everyday | Known-path implementation with a strong check |
| Advanced | Judgment-heavy and long-running work; the usual starting point |
| Maximum | The hardest reasoning and longest-horizon work, after a measured shortfall |

The snapshot in this repository is the least reliable source you have for what a model can do.
Current vendor documentation is better, and it tells you a capability exists. Only your own
environment tells you the capability is switched on for your account, your provider and your
client version, so look there before a run card depends on it.

## How to read the text

Two kinds of statement appear in these chapters.

- **Vendor facts** say what Anthropic documents and name the page. They were checked on the date
  shown in [model data](model-data.md) and can go stale.
- **Recommendations** are everything else. They are this playbook's opinion: illustrative
  defaults, not Anthropic requirements, and not validated on your workload.

If the task owner or the repository's own instructions say something different from this
playbook, follow them. This project is not affiliated with, endorsed by, or certified by
Anthropic.

## Where to start

| If you want to... | Read |
| --- | --- |
| Use it in five minutes | [Quick reference](quick-reference.md), then copy a [template](../templates/README.md) |
| Pick a model and effort level | [Model selection](01-model-selection.md) |
| Decide whether to use subagents or a workflow | [Topology and strategy](02-topology-and-strategy.md) |
| Write a prompt that holds up | [Prompt construction](03-prompt-construction.md) |
| See it applied | [Examples](../examples/README.md) |

## Terms

- **Run card**: the one-screen record of the decisions and boundaries for a task.
- **Master brief**: a prompt that carries one task from investigation to the final report.
- **Surgical gate**: one named action inside a task that waits for the owner's specific approval.
- **Operator**: the person (or script) that starts the session and applies its settings.
- **Work item**: one task with one objective, one repository and one definition of done.
- **Check**: something runnable whose result is pass or fail.
- **Miss**: a run that ended without meeting its done conditions.
- **Deliberate blocker**: a denial, a protected file, withheld access or a missing credential.
  Something to report, not something to work around.
