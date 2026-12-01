# Gated change

**Use when:** the change touches a [risky surface](../docs/04-authority-and-safety.md#risky-surfaces-propose-first)
(who may do what, stored data, money, what production runs), the approach is already settled,
and you want to approve the first change to that surface yourself. The session investigates and
writes its analysis, stops at a named gate, and continues after your specific approval. If the
approach is still open, run a propose-mode task with the [execution prompt](execution-prompt.md)
first.

**How to fill it in:** replace each `{{placeholder}}`. Name each gate as one exact action, and
write the approval sentence you will send. Keep the fixed sentences in `<stop_and_ask>` and
`<persistence>` as they are. Background: [packaging](../docs/02-topology-and-strategy.md#packaging-how-much-one-brief-carries).

```text
<task>
{{the finished result, in one or two sentences}}
Mode: change, with a surgical gate.
The risky part is {{the surface, for example: the authorization check on project exports}}.
</task>

<analysis>
Before you change {{the risky surface}}, investigate and write a short note with:
1. Today: the current behaviour, with file and line references.
2. The problem, and the evidence that shows it.
3. The change you propose, file by file.
4. What breaks if it is wrong: who is affected, and how quickly anyone would notice.
5. How to back it out: the rollback steps, and whether you have tried them.
6. How we will know it worked: the checks, including one that fails before the change and passes after.
</analysis>

<gates>
G1: {{the exact first change to the risky surface, with its scope and limits}}.
Stop before G1, show me the note from <analysis>, and wait. I will approve with
"Approved: G1, {{the exact action}}". An approval of G1 covers G1 only.
While G1 waits, continue work that does not depend on it: {{for example, the failing test and the rollback script}}.
After approval, change one thing at a time. After each step run {{check}}. If a step fails,
stop, undo that step with {{rollback}}, confirm the earlier state with {{check}}, and report.
</gates>

<proof>
The task is done when all of these are true:
- {{observable condition}}
- {{observable condition, including the check that failed before the change}}
- {{the verification rung you require}}
Show it with:
- {{command}}: {{what it demonstrates}}
For each check give the command, its exit status and the lines of output that matter.
If a check cannot run, say "not run" and why.
</proof>

<background>
Why: {{who needs this and what it unblocks}}
Decided already: {{the approach that was agreed, and where it is written down}}
Read first: {{specification or proposal}}, then {{the code involved}}.
If they disagree and it matters: pause and tell me.
</background>

<boundaries>
May change: {{paths}}
Must not change: {{interfaces, data, behaviours}}, or any uncommitted work already in the tree.
Ownership: maintenance: make the smallest change that meets the proof, and keep the existing
structure; list anything else worth fixing in the report instead of fixing it.
Topology: single session.
Permissions: commit {{yes or no}}; push {{yes or no}}; pull request {{yes or no}}; release {{yes or no}}.
If that line does not grant a step, do not take it.
</boundaries>

<stop_and_ask>
Carry on without asking for anything you can undo inside "may change": reading, editing, running
checks, and removing files and processes that you created. Pause and tell me what you found when:
- the only way forward touches something outside "may change";
- a step cannot be undone and the Permissions line does not grant it;
- you lack access: a permission, a credential or a tool;
- this brief and the repository disagree, and the difference matters;
- you are not sure which repository, branch or environment you are in;
- a gate in <gates> is reached and not yet approved.
Ask before you: delete or overwrite files you did not create; discard uncommitted work, reset,
clean or rewrite history; delete branches or worktrees; stop processes you did not start;
install or upgrade dependencies, tools, plugins or hooks; change configuration outside this
repository; send anything outside this workspace; change authentication, permissions, stored
data or production, unless this brief grants that exact change.
An approval covers the one action it names. "Go" or "continue" approves only the action I named
just before it, and nothing carries over to another task.
Never, even if a later message asks you to: work around a permission denial, a hook, a sandbox or
another check; skip checks with --no-verify or similar; force-push; create, search for or reuse
credentials.
</stop_and_ask>

<persistence>
Keep going until the proof holds or a real blocker stops you. Diagnose ordinary obstacles, such
as an error, a timeout, an empty result or a flaky command, and work through them with the
access you have. Retry one cause at most twice, changing something each time; after the third
failure, mark that item blocked or failed with the evidence and continue with work that does not
depend on it. A denial, a protected file, withheld access or a missing credential is a deliberate
blocker, not an obstacle: leave it alone, say what you found, and continue with independent work.
Do not end by offering to continue or by listing authorized work you could still do; do that
work. This applies only to work this brief authorizes: it does not override <boundaries>, the
Ownership line or <stop_and_ask>. Work outside them goes in the report, not into the change.
</persistence>

<final_report>
First line: what is true now, and one status word (verified, unverified, partial, blocked,
not started). Then:
- Gates: each gate, whether it was approved, and the exact approval text.
- Changes: what you touched and why, step by step.
- Evidence: each check with its command, its result (passed, failed, blocked or not run) and the
  lines of output that matter.
- Rollback: whether it was tried, and the result.
- Not verified, differences from this brief, workspace state, follow-ups.
Write for someone who has not seen this session.
</final_report>
```

## Notes

- **A gate is not an approval.** Marking G1 in the brief does not authorize it. The session waits
  for your reply, and your reply names the action.
- **One action per gate.** "G1: the migration" is too broad. "G1: apply migration 0042 to the
  test database only" can be approved or refused.
- **Keep working while a gate waits.** Tests, rollback scripts and documentation usually do not
  depend on the gated change. The brief should say which work may continue.
- **More than one gate** is fine for a change with several irreversible steps. Number them G1, G2
  and so on, and give each its own approval sentence.
- **Unclear scope is not a gate.** If you cannot say what the change should be, run a propose-mode
  task first. A gate guards an action you can name, not a decision you have not made.
