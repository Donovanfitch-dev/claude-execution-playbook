# Execution topology, strategy and packaging guide

**Topology** is how many sessions do the work and who coordinates them. **Strategy** is where a
run pauses and whether it works through a list. **Packaging** is how much of the work one brief
carries, and which single action waits for your approval. All three are separate from model and
effort: a stronger model does not need more agents, and more agents do not make a weak plan
stronger.

## The three topologies

| | Single session | Subagents | Orchestrated workflow |
| --- | --- | --- | --- |
| What it is | One conversation does everything | The main session hands bounded tasks to workers and reads their summaries | A script runs many agents through fixed stages |
| Who holds the plan | The session | The session, turn by turn | The script |
| Pays off when | Steps share context or depend on each other | A side task is read-heavy, independent, or needs fresh eyes | The same operation repeats across many items, or the plan must be repeatable |
| Main cost | Context fills up on long tasks | Tokens, plus time for each worker to rebuild context | Many agents' worth of tokens; no input from you mid-run |

The "who holds the plan" row follows the comparison in the Claude Code
[workflows](https://code.claude.com/docs/en/workflows) documentation: with subagents the model
decides turn by turn what to spawn next, and a workflow moves the loop and the intermediate
results into a script.

**Single session is the default.** Move off it only when you can name what the extra sessions
buy, in a form you could check afterwards: wall-clock time saved on pieces that really are
independent, a large exploration kept out of the main context, or a reviewer that has not seen
the work. "More thorough" is not on that list.

A model that is better at delegating is not a reason to delegate. Delegation quality is a
capability; the number of agents a task may use is your decision.

## Workflow compression: mission to verified outcome

Optimize the complete path from intent to verified outcome, not individual tool calls.
Keep one accountable lead and the smallest coherent mission. Use one authorization and a
canonical mission record for the objective, exact base, scope, risk and trust boundaries,
acceptance gates, verification route, bounded correction budget and conditional publication
terms. State the human decisions and the effects each grant actually covers.

The lead carries out authorized work, runs the repository gates, obtains any required fresh
independent review, resolves findings within budget and records the final state. Do not make
the owner manually relay results, reconstruct context or approve routine transitions.
A verifier receives a bounded brief and returns evidence tied to the candidate; the lead
reconciles the verdict. Direct execution remains the default. Invoke a separate session or
automated verifier only when the route is authorized, available and appropriately qualified;
otherwise use an authorized manual route or stop. Do not equate an automated verdict with
authenticated evidence or an independent review with permission to release.

Keep the mission record current enough to resume without rerunning completed work or losing
effect history. Record owner touches and minutes, elapsed time, verification wait, correction
rounds, handoffs and defects caught. Compare like-for-like missions; do not claim savings from
an untested route or confuse active execution time with total elapsed time.

## The independence test

Before delegating anything, answer three questions about each piece of work you would hand off.

1. **Can it be specified without another piece's result?** If piece B needs to know what piece A
   found, they are one piece.
2. **Does it write to files nobody else writes to?** Two writers on the same files is a merge
   conflict you have scheduled in advance.
3. **Is there one owner for the final reconciliation?** Someone, usually the main session, must
   compare the results against the evidence and resolve disagreements. Summaries do not merge
   themselves.

If any answer is "no", keep the work in one session, or re-cut the pieces until all three are
"yes".

```mermaid
flowchart TD
    A[Task] --> B{Pieces specifiable<br/>independently?}
    B -- no --> S[Single session]
    B -- yes --> C{Disjoint write sets<br/>and one reconciler?}
    C -- no --> S
    C -- yes --> D{Same operation over<br/>many items, or must<br/>be repeatable?}
    D -- no --> G[Subagents]
    D -- yes --> W[Orchestrated workflow]
```

## What delegation costs

The Claude Code [best practices](https://code.claude.com/docs/en/best-practices) page is direct
about this. A subagent sends its own requests against the same usage limits; a fresh one first
has to gather context your conversation already had, so it can be slower than doing the task in
place; and by default it is the same model or a smaller one. In its words: "You get parallelism
or a fresh pair of eyes out of it, but not a smarter answer."

Two more costs follow from how delegation works:

- **The handoff is lossy in both directions.** The worker knows only what the brief says, and you
  see only what the summary says.
- **Confident summaries look alike.** A worker's mistake arrives in the same tone as its
  findings. Plan to check anything you will act on.

## Subagents

Good uses, as the vendor documentation lists them:

- Running independent pieces at the same time.
- Keeping long output, such as a full test run or a wide search, out of the main context.
- Getting a reviewer that has not seen how the code was written.
- Giving a task fewer tools than the main session has, such as a read-only reviewer.

Rules for a delegated task:

- **Brief it like a colleague who just walked in.** State the goal, what is already ruled out,
  where to look, and the exact shape of the answer you want back. Use the
  [subagent brief](../templates/subagent-brief.md).
- **One writer per file set.** If two workers must edit, give each its own checkout. Claude Code
  supports this with `isolation: worktree` in a subagent definition
  ([worktrees](https://code.claude.com/docs/en/worktrees)); see
  [workspace isolation](05-workspace-isolation.md).
- **Do not delegate a lookup.** If you already know which file to read, read it.
- **Do not duplicate.** Once a task is delegated, wait for the result instead of also doing it.
- **Set the worker's model on purpose.** Collection and mechanical edits rarely need the main
  session's model. A subagent definition can name its own `model` and `effort`
  ([subagents](https://code.claude.com/docs/en/sub-agents)).
- **State a budget.** Write the number of workers and the purpose of each on the run card before
  the run. If the run needs more, that is a change of plan, not a detail.

This playbook does not prescribe a maximum number of agents. The tools enforce their own runtime
limits (the ones this playbook relies on are listed in [model data](model-data.md)), and the right budget for your team depends on your
usage plan and how much reconciliation one person can review. Pick a number and write it down.

## Orchestrated workflows

A workflow fits when the plan itself is the reusable thing: audit every handler, migrate every
file, review every changed file and write one summary. The Claude Code
[workflows](https://code.claude.com/docs/en/workflows) page lists these as typical cases and
states the trade: a run can use meaningfully more tokens than doing the same
task in conversation, and it takes no input from you mid-run.

Recommendations:

- **Pilot on a small slice.** The workflows page suggests running one directory instead of
  the whole repository to gauge spend. Treat the pilot as part of the plan, and review its output
  before launching the full run.
- **Read the plan before approving it.** The approval prompt shows the planned phases and offers
  the raw script.
- **Put a verification stage in the script.** A fan-out without a check stage produces a large
  amount of unverified work.
- **Split at sign-off points.** A run does not pause for approval between stages, so if a human
  must approve the result of stage one, make stage two a separate run.
- **Ask for a workflow per task, not per session.** Claude Code also has a session-wide switch
  for orchestration. The workflows page says that with it on, a workflow is planned for each
  substantive task, so each request uses more tokens and takes longer, and it advises turning
  the switch off when you return to routine work.

On the run card, record the stages, the worker model, and the pilot result.

## Execution strategy

Inside one session, two things are worth deciding in advance. They are independent of each
other, and most tasks need neither.

### Checkpoints: where does the run pause?

A verification checkpoint is a named evidence condition: when it passes, the session proceeds
within its existing authority. An approval boundary is a named decision reserved for the owner;
the session stops there and asks. Do not turn a passing check into an owner approval by default.

| Use | When |
| --- | --- |
| No checkpoints (default) | A mistake would be caught by the final checks and is cheap to undo |
| Approve the plan first | The approach is open, or you want to see the route before any file changes |
| Verify at named points | A later step should not happen unless an earlier one worked, such as running a data migration before switching code to use it |

When what follows a pause is one action you want to approve yourself, such as the first change
to an authorization check, make it a
[surgical gate](#surgical-gate-one-named-action-waits) instead: name it on the run card's
Packaging line, with the approval wording.

For "approve the plan first", Claude Code has a mode for it. The
[permission modes](https://code.claude.com/docs/en/permission-modes) page describes plan mode as
telling the model to research and propose changes without making them; edits begin when you
approve the plan.

For named points, write them into the prompt as conditions with evidence: "after the migration
is written, show it applying and rolling back on the test database; if both pass, continue
within the authorized scope". A checkpoint
without stated evidence is only a pause.

### Unit of work: is there a list?

Some tasks are one piece of work. Others are the same small piece of work many times: the same
edit at each call site, the same fix in each module.

| Use | When |
| --- | --- |
| The whole task (default) | The work is one connected change |
| One item at a time | The items are alike, do not depend on each other, and each has its own check |

When there is a list, say what the item is, what check applies to each one, and ask for the
result per item. The report should let you point at the items that failed. If the list is long
and the items are truly independent, that is also the case for a
[workflow](#orchestrated-workflows); the item loop is the single-session version of the same
idea.

### Order and grouping of tool calls

You rarely need to say anything about this. Anthropic's
[prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
note that current models run independent tool calls in parallel by default, for example reading
several files at once, and that the behaviour can be steered from the prompt. If an order
matters for a reason the model cannot see, state the order and the reason.

Three rules hold either way:

- **Group only independent, read-only work.** Reading several files at once is fine. A change
  whose next step depends on the result of the last one runs one step at a time, and so does
  anything that needs a judgement about governance or safety.
- **Keep output bounded and attributable.** A combined command that prints thousands of lines,
  or mixes the results of several checks, makes failures harder to see. Each result should be
  traceable to the command that produced it.
- **Do not promise speed.** Fewer requests and fewer tokens are a plausible benefit of grouping.
  Faster or better results are not established by it, so do not set a call limit or claim one.

## Packaging: how much one brief carries

### Master: the whole task in one brief

The default is one brief that carries the task from investigation through the change, the
checks, the fixes the checks call for, and the final report. Prefer it to a chain of small
prompts that each ask for the next step, once you know the outcome, the scope and the proof.
This holds for a one-line fix as much as for a week of work: a small task is a one-stage master
brief, not a different kind of prompt.

A master brief needs a clear result, a clear scope and done conditions you can state. If one of
those is missing, that is a reason to stop and ask, not a reason to split the task into smaller
prompts.

Inside a master brief, the session:

- establishes context once and reuses what it has verified, instead of rediscovering it;
- does not return a plan for approval when the mode is change; it plans as much as the risk
  requires and carries on;
- works through ordinary failures (see [keep going](07-fallback-and-escalation.md#keep-going-obstacles-and-blockers));
- stops only at a real boundary: a stop-and-ask trigger, a missing permission, or a named gate;
- ends with one report that stands on its own.

"Master" here is a way of packaging a task. It is not a workflow and not a reason to add agents:
a master brief runs in one session unless the run card says otherwise.

### Surgical gate: one named action waits

Some tasks contain one action that you want to approve yourself before it happens: the first
change to an authorization check, a migration on real data, a deletion that cannot be undone. A
surgical gate names that action inside the master brief. The rest of the task proceeds as
usual.

| A gate | Write it as |
| --- | --- |
| Names one action | "G1: apply migration 0042 to the staging database", not "G1: the database work" |
| States the evidence the session shows first | The analysis, the failing test, the rollback it has prepared |
| States the approval wording | "Approved: G1, apply migration 0042 to staging" |
| Lets independent work continue | Tests, documentation and rollback scripts usually do not depend on the gated step |
| Runs the gated part one step at a time | Each step checked before the next; a failed step undone and reported |

Three things a gate is not:

- **Not an approval.** Writing the gate into the brief does not authorize the action. Your reply
  does, and only for the action it names.
- **Not a fallback for an unclear task.** If you cannot name the action, the task is not ready.
  Run it in propose mode first.
- **Not a way to split routine work.** A brief that gates every step of an ordinary change
  produces many interruptions and no extra safety. Gate the action that is expensive to get
  wrong, and nothing else.

The [gated change](../templates/gated-change.md) brief is built around one gate on a risky
surface.

## Recording the decision

```text
Packaging:     master
Topology:      subagents (2: one maps call sites read-only; one reviews the final diff)
Checkpoints:   none
Unit of work:  each call site, checked by the type checker and that file's tests
```

A reader should be able to tell from those lines how much the brief carried, how many sessions
ran, what each was for, where the run paused, and what was checked item by item.
