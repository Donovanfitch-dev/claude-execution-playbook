# Execution prompt

**Use when:** the task is consequential, multi-step, or will run unattended. For routine work use
the [quick prompt](quick-prompt.md). When the approach is settled but the first change to a risky
surface needs your sign-off, use the [gated change](gated-change.md) brief instead.

**How to fill it in:** replace each `{{placeholder}}` and delete lines that do not apply. Keep
all seven blocks; an empty block is a decision you have not made yet. Keep the fixed sentences in
`<stop_and_ask>` and `<persistence>` as they are: they are the prompt's whole statement of
authority, and the session sees nothing else. Paste long reference material above the prompt,
not inside it. Background: [prompt construction](../docs/03-prompt-construction.md).

```text
<task>
{{the finished result, in one or two sentences}}
Mode: {{investigate | propose | change | review}}
</task>

<proof>
The task is done when all of these are true:
- {{observable condition}}
- {{observable condition}}
- {{the verification rung you require, for example: targeted tests pass, including one that failed before}}
Show it with:
- {{command}}: {{what it demonstrates}}
- {{command}}: {{what it demonstrates}}
For each check give the command, its exit status and the lines of output that matter.
If a check cannot run, say "not run" and why.
If a check fails: {{what to try, and how many attempts before you stop and report}}.
</proof>

<background>
Why: {{who needs this and what it unblocks}}
Decided already: {{decisions and constraints that are not written in the repository}}
Found so far: {{earlier findings, and where each came from}}
Read first: {{specification or ticket}}, then {{the code involved}}, then {{tests and documents}}.
If they disagree and it matters: {{which one is right | pause and tell me}}.
</background>

<boundaries>
May change: {{paths, components or systems}}
Must not change: {{interfaces, files, behaviours}}, or any uncommitted work already in the tree.
Ownership: {{maintenance: make the smallest change that meets the proof, and keep the existing structure; if you notice something else worth fixing, list it in the report instead of fixing it | architecture: inside {{paths}} you are the owner and long-term maintainer, and its internal design is up to you; {{contracts}} stay fixed; list every changed file and why in the report}}
Packaging: {{master: carry the task through investigation, the change, the checks and any fixes they need, to the final report, without stopping to return a plan | master, with a surgical gate: stop before {{the exact action}}, show me {{evidence}}, and wait for "Approved: {{the exact action}}"; meanwhile continue work that does not depend on it}}
Topology: {{single session | up to N subagents, one purpose each | a workflow, as planned}}
Checkpoints: {{none | pause after ..., show me ..., and wait}}
Unit of work: {{the whole task | each ..., checked and reported one by one}}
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
- {{task-specific trigger}}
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
not started). Then, briefly and in this order:
- Changes: what you touched and why.
- Evidence: each check with its command, its result (passed, failed, blocked or not run) and the
  lines of output that matter.
- Not verified: checks that did not run, and anything you assumed.
- Differences from this brief, if any, and why.
- Workspace: branch, uncommitted changes, commits, and whether anything was pushed or released.
- Follow-ups: things you noticed and left alone.
Write for someone who has not seen this session. Report only what you ran or read during this
task, and mark anything that is an inference.
</final_report>
```

## Mission compression variation

For consequential work use the run card with the canonical mission record, exact base,
threat model, independent verification route, correction budget and conditional publication
terms. Put those fields in the task's scope, proof and authority blocks. Continue after a
passing evidence gate when the next action is authorized; stop only at the existing
stop-and-ask triggers or a named owner decision. Do not change the fixed stop-and-ask or
persistence blocks, or loosen enforcement. Keep the mission record current, and return
candidate-bound evidence and closeout rather than making the owner relay intermediate results.

## Variations

- **Investigate or propose mode:** write "nothing" under `May change` and set every permission
  to "no". The proof becomes "the report answers these questions, with evidence".
- **Architecture ownership:** use it only when you want the structure inside a boundary improved,
  and name the boundary and the fixed contracts. Review the full diff against the report
  afterwards, because a summary can leave out small changes. See
  [ownership](../docs/04-authority-and-safety.md#ownership-maintenance-or-architecture).
- **A surgical gate:** name one action, not a phase, and write the approval wording you will send.
  Use the [gated change](gated-change.md) brief when the gate guards a risky surface.
- **Checkpoints:** name each one and the evidence it needs, for example "after the migration is
  written, show it applying and rolling back on the test database, then wait".
- **A list of items:** say what the item is and which check applies to each, and ask for a
  result per item in the report.
- **"Release"** on the Permissions line covers merge, tag, publish and deploy. If you grant it,
  name exactly what and where.
- **Interactive runs:** add "Before you start, say in a line what you are about to do, and give a
  one-line update every few tool calls." Leave it out for unattended runs.
