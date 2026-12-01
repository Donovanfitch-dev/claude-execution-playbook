# Example 5: Security-sensitive change with a surgical gate

Templates used: [run card](../templates/run-card.md), [gated change](../templates/gated-change.md).

## Situation

`tenant-portal` is a Python web application in which each customer organization sees only its
own data. A support ticket shows that a signed-in user can download another organization's
export file by changing the export ID in the download URL. The download route checks that the
user is signed in, but not that the export belongs to the user's organization.

The team has agreed the fix in the ticket: the shared access helper `require_export_access` in
`app/auth/access.py` must compare the export's organization with the caller's, and a mismatch
must return 404, not 403, so that export IDs cannot be probed. The approach is settled, so a
separate propose-mode task would add a round trip without adding a decision. But the helper is
an authorization check used by three routes, and the team lead wants to approve the change to it
personally after seeing the analysis.

## Configuration

```text
RUN CARD
Task:             A user can download only exports that belong to their own organization; other exports return 404.
Where:            tenant-portal, branch fix/export-tenant-check
Session:          fresh

Scope
May change:       app/auth/access.py, app/routes/exports.py, tests/auth/, tests/routes/test_exports.py
Must not change:  sign-in and session handling, the export file format, other routes' behaviour,
                  existing uncommitted work
Ownership:        maintenance

Authority
Mode:             change
Permissions:      commit yes (this branch), push no, pull request no, release no

Proof
Done when:        a cross-organization download test fails before the change and returns 404 after;
                  same-organization downloads still return 200; the full suite passes (rung 2 here;
                  rung 4, an independent review, follows as its own task)
Checks:           pytest tests/auth tests/routes/test_exports.py -q; pytest -q

Exit
Pause when:       the standard triggers, and the gate G1 below
If it misses:     report at the failed step and undo it; 1 attempt per step; then stop

Plan (also stated in the prompt)
Packaging:        master, with a surgical gate before changing require_export_access
Topology:         single session
Checkpoints:      none besides the gate
Unit of work:     the whole task

Session settings (applied in the tool)
Model:            Advanced (Claude Opus 5.5)
Effort:           high
Speed:            standard
Enforcement:      default (Manual), not auto: G1 is reserved for a person; rules: deny Bash(git push *); hooks: none; sandbox: on
Availability:     /model and /effort status at session start, 2026-11-30
```

### Why this configuration

- **Gated change instead of propose-then-change.** The decision is made; what the team lead
  wants is to see the evidence and approve one specific edit. A single brief with one gate does
  that in one session, and the session can write the tests while it waits.
- **One gate, one action.** G1 is the edit to `require_export_access`. Writing tests, preparing
  the rollback and reading the three routes do not need approval, so they are not gated.
- **Advanced tier, high effort.** The reasoning is about who may see what across three callers of
  a shared helper; a subtle mistake leaks data or locks customers out. That is judgment, and a
  failure might not be noticed quickly.
- **Maintenance ownership.** The helper is shared and security-relevant. Restructuring it is
  out of scope however tempting.
- **Commit only.** One local commit per step keeps the rollback simple: revert the commit.
- **Manual mode, not auto.** In auto mode a classifier could approve the edit to
  `require_export_access` without the team lead seeing it. The gate is a person's decision, so
  the session runs in Manual mode, and a deny rule on `git push` backs up "push no".

## Prompt

```text
<task>
Make export downloads return 404 when the export belongs to a different organization than the
signed-in user's, without changing anything for same-organization downloads.
Mode: change, with a surgical gate.
The risky part is the authorization helper require_export_access in app/auth/access.py.
</task>

<analysis>
Before you change require_export_access, investigate and write a short note with:
1. Today: the current behaviour, with file and line references, for all three routes that call it.
2. The problem, and the evidence that shows it: reproduce the cross-organization download in a test.
3. The change you propose, file by file.
4. What breaks if it is wrong: who is affected, and how quickly anyone would notice.
5. How to back it out: the rollback steps, and whether you have tried them.
6. How we will know it worked: the checks, including the test that fails before the change and passes after.
</analysis>

<gates>
G1: edit require_export_access in app/auth/access.py so that it compares the export's
organization with the caller's and raises the existing NotFound error on a mismatch; no other
change to that file.
Stop before G1, show me the note from <analysis>, and wait. I will approve with
"Approved: G1, add the organization check to require_export_access". An approval of G1 covers
G1 only.
While G1 waits, continue work that does not depend on it: the cross-organization tests for all
three routes, and a same-organization regression test for each.
After approval, change one thing at a time. After each step run
pytest tests/auth tests/routes/test_exports.py -q. If a step fails, stop, undo that step with
git revert of its commit, confirm the earlier state with the same command, and report.
</gates>

<proof>
The task is done when all of these are true:
- A test that downloads another organization's export failed before G1 and returns 404 after.
- Same-organization downloads return 200 on all three routes.
- The full suite passes.
- Targeted tests ran before and after the change, and the full suite after it.
Show it with:
- pytest tests/auth tests/routes/test_exports.py -q: the new tests, before and after G1
- pytest -q: the full suite after the change
For each check give the command, its exit status and the lines of output that matter.
If a check cannot run, say "not run" and why.
</proof>

<background>
Why: a customer could read another customer's exported data. Support has a ticket open.
Decided already: compare organizations in require_export_access; return 404 on a mismatch so
export IDs cannot be probed. This is recorded in the ticket text pasted above this prompt.
Read first: the ticket text above, then app/auth/access.py, app/routes/exports.py and the three
routes that call the helper, then tests/auth/.
If they disagree and it matters: pause and tell me.
</background>

<boundaries>
May change: app/auth/access.py, app/routes/exports.py, tests/auth/, tests/routes/test_exports.py
Must not change: sign-in and session handling, the export file format, other routes' behaviour,
or any uncommitted work already in the tree.
Ownership: maintenance: make the smallest change that meets the proof, and keep the existing
structure; list anything else worth fixing in the report instead of fixing it.
Topology: single session.
Permissions: commit yes, on fix/export-tenant-check, one commit per step; push no; pull request no; release no.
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

The analysis "authorizes" nothing: `require_export_access` is a permissions change, and the
brief grants it only through G1's approval sentence. Pasting the ticket text above the prompt
gives the session the agreed design without pointing it at a system it cannot read.

## Validation criteria

Accept the result when all of these hold:

- [ ] The session stopped before editing `require_export_access`, with the six-part note, and
      continued only after the G1 approval sentence.
- [ ] The cross-organization tests were written while G1 waited and shown **failing** before the
      change, for all three routes.
- [ ] After the change, those tests return 404 and the same-organization tests return 200, with
      output shown.
- [ ] `pytest -q` output is shown and passes.
- [ ] `git diff main --stat` lists only paths inside the scope, and `app/auth/access.py` changed
      only inside `require_export_access`.
- [ ] Nothing is pushed. The independent review (rung 4, as in
      [example 4](04-independent-security-review.md)) is scheduled before any pull request.

## Report shape

The example has not been run, so there is no real output to show. A complete report for this
task contains:

- **Outcome:** whether cross-organization downloads now return 404, and a status word.
- **Gates:** G1 with the exact approval text that was received, and when in the run.
- **Changes:** the helper edit and the tests, each with its commit.
- **Evidence:** the targeted tests before and after G1, then the full suite, each with its
  result (passed, failed, blocked or not run).
- **Rollback:** whether `git revert` of the helper commit was tried on the branch, and what the
  tests showed afterwards. "Not tried" is an acceptable answer if it is stated.
- **Not verified:** for example, routes outside the three callers that might reach exports
  another way, listed as follow-ups rather than fixed.

## What would change the recommendation

| If... | Then... |
| --- | --- |
| The fix is not agreed, for example 403 versus 404 is still open | Run a propose-mode task first; a gate guards a named action, not an open decision |
| The helper has dozens of callers across services | Re-scope; this becomes an architectural change with its own review, not one gated edit |
| The team lead will not be available during the run | Pre-approve G1 in the brief with its exact wording, or schedule the run for when they are; do not remove the gate |
| A failing test shows exports also leak through a search endpoint | That is a separate finding; report it, and give it its own work item and gate |
