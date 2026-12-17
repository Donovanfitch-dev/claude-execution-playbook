# Quick reference

One page. The chapters are authoritative; this is the condensed form.

## 1. Session settings (applied in the tool)

| Setting | Default | Move off the default when |
| --- | --- | --- |
| **Model** | Your environment's default | **Down** to Everyday: path known, result checkable. **Down** to Light: narrow repeated sub-task or simple worker. **Up** to Maximum: measured shortfall on Advanced at its highest practical effort |
| **Effort** | The model's documented default, set explicitly | **Down** one level: the check is strong. **Up** one level: a specific, evidenced miss |
| **Speed** | Standard | A person is waiting and the premium is worth it |
| **Enforcement** | Whatever mode your client starts in, checked and written down | **Manual**: the brief reserves an action for a person. **Deny rules or hooks**: a boundary must hold every time. Never `bypassPermissions` outside an isolated container or VM |

Tiers: **Light** for narrow, high-volume sub-tasks; **Everyday** for known-path work with a
strong check; **Advanced** for judgment-heavy and long-running work; **Maximum** for the hardest
reasoning, after a measured shortfall. Current models for each tier are in
[model data](model-data.md). Confirm availability in your environment before writing a setting
on the run card.

## 2. Run plan (on the card and in the prompt)

| Plan | Default | Move off the default when |
| --- | --- | --- |
| **Topology** | Single session | **Subagents**: independent, read-heavy, or fresh-eyes work. **Workflow**: the same operation over many items, or a plan that must be repeatable |
| **Strategy: checkpoints** | None | **Approve the plan first**: the approach is open. **Evidence gates**: continue when the prior check passes; stop for a named owner decision |
| **Strategy: unit of work** | The whole task | **One item at a time**: the items are alike, independent, and each has its own check |
| **Packaging** | Master: one brief carries the task to the final report, whatever its size | **Surgical gate**: one named action that must wait for your specific approval |

Before delegating, the independence test:

1. Can each piece be specified without another piece's result?
2. Does each writer have its own files, and its own checkout?
3. Is there one owner for reconciling the results?

Any "no": keep it in one session.

**Mission compression:** one accountable lead, one bounded authorization, one canonical record.
Evidence gates advance automatically within authority; owner decisions stop the run.
Independent verification, bounded correction and conditional publication remain distinct.

## 3. Boundaries (in the prompt)

| Boundary | Write down |
| --- | --- |
| **Scope** | What may change; what must not. Ownership: maintenance (default, smallest change) or architecture (named paths, fixed contracts) |
| **Authority** | Mode: investigate, propose, change or review. Permissions: commit, push, pull request, release, each off unless granted for a named target. Ask first before lasting, risky or outside-the-workspace actions, named exactly. Never work around a denial or a check |
| **Proof** | Done conditions that can be observed; the checks and the evidence to capture; the verification rung required |
| **Exit** | When to pause and ask; what to try on a miss and how many times; the shape of the final report |

Risky surfaces (who may do what, stored data, money, what production runs): propose first, then
change as a second task with checkpoints.

Pause and ask when: the way forward is outside "may change"; a step cannot be undone and is not
granted; access is missing; the brief and the repository disagree and it matters; the location
is unclear.

## 4. Common tasks

| Task | Start with | Plan | Template |
| --- | --- | --- | --- |
| Routine coding | Everyday, default effort | Single session | Quick prompt |
| Bounded implementation | Everyday if the path is known, else Advanced | Single session, master | Execution prompt |
| Complex debugging | Advanced, `high` | Investigate, then change | Execution prompt |
| Architectural change | Advanced, `high` | Propose first; architecture ownership in a named boundary | Execution prompt |
| Security-sensitive change | Advanced, `high` | Surgical gate | Gated change |
| Same change across many items | Advanced orchestrator, lower-tier workers | Workflow with pilot and verify stage | Workflow plan |
| Cross-repository work | Per repository | One work item per repository | Execution prompt, per repository |
| Long-horizon engineering | By difficulty, not duration | Master, handoff notes | Execution prompt, handoff note |
| Independent review | At least the author's tier | Fresh session, read-only | Review brief |

## 5. Verification rungs

| Rung | Evidence | Typical minimum for |
| --- | --- | --- |
| 1 | Build, types, lint | Documentation and formatting |
| 2 | Targeted tests, including one that failed before | Routine code changes and bug fixes |
| 3 | The real program run and observed | User-visible behaviour |
| 4 | Independent review by a fresh session | Risky surfaces |
| 5 | Human review | Anything released |

A check that did not run is reported as not run.

## 6. Keep going, and on a miss

During the run: work through ordinary obstacles (errors, timeouts, empty results); leave
deliberate blockers (denials, protected files, missing credentials) and report them; retry a
cause at most twice; do not end with an offer to continue while authorized work remains.

After a miss: classify first: **brief**, **environment**, **scope** or **capability**. Only a
capability miss climbs the ladder: raise effort a level at a time, then move up a tier, then go
back to the owner. A retry never widens scope or permissions.

## 7. Final report

Outcome and status word first (verified, unverified, partial, blocked, not started). Then
changes, evidence with one result per check (passed, failed, blocked, not run), not verified,
differences from the brief, workspace state, follow-ups. Write for someone who was not there.

## Templates

| Need | Template |
| --- | --- |
| Record the decisions | [Run card](../templates/run-card.md) |
| Consequential task | [Execution prompt](../templates/execution-prompt.md) |
| Routine task | [Quick prompt](../templates/quick-prompt.md) |
| Risky surface, approved at a named step | [Gated change](../templates/gated-change.md) |
| Delegate | [Subagent brief](../templates/subagent-brief.md) |
| Fan out | [Workflow plan](../templates/workflow-plan.md) |
| Review | [Review brief](../templates/review-brief.md) |
| Hand over | [Handoff note](../templates/handoff-note.md) |
| Report | [Completion report](../templates/completion-report.md) |
| Standing rules | [CLAUDE.md snippet](../templates/claude-md-snippet.md) |
