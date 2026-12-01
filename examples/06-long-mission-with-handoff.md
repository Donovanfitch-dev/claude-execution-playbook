# Example 6: Long-running task continued from a handoff note

Templates used: [run card](../templates/run-card.md),
[execution prompt](../templates/execution-prompt.md),
[handoff note](../templates/handoff-note.md).

## Situation

`fieldbook` is a TypeScript monorepo with eight packages under `packages/`. Its HTTP client
library is two major versions behind, and the old version is no longer maintained. The new
version renames the request options and changes how errors are thrown, so each package needs
code changes, not only a version bump. The packages depend on each other in a known order:
`core` first, then the five service clients, then the two applications.

The work is too long for comfortable review in one sitting, and the team wants to look at it at
the end of each day. It is one work item, though: one outcome, one repository, one definition of
done. So it runs as one master brief, and when the day ends the session writes a handoff note
and a fresh session continues from it the next morning.

## Configuration

```text
RUN CARD
Task:             All eight packages build and pass their tests on the new HTTP client major version; the old version is gone from the lockfile.
Where:            fieldbook, worktree http-client-upgrade (branch chore/http-client-upgrade)
Session:          fresh on day 1; from a handoff note on day 2

Scope
May change:       packages/*/src, packages/*/test, package.json files, the lockfile
Must not change:  public exports of each package, the applications' user-visible behaviour,
                  CI configuration, existing uncommitted work
Ownership:        maintenance

Authority
Mode:             change
Permissions:      commit yes (this branch), push no, pull request no, release no

Proof
Done when:        every package builds and passes its tests; the full workspace test run passes;
                  the old major version is absent from the lockfile (rung 2)
Checks:           npm run build -w <package> and npm test -w <package> per package;
                  npm test at the root; npm ls on the client library

Exit
Pause when:       the standard triggers, and a package whose public exports would have to change
If it misses:     mark the package blocked with evidence and continue with packages that do not
                  depend on it; whole-run retry only after fixing the brief

Plan (also stated in the prompt)
Packaging:        master
Topology:         single session
Checkpoints:      none
Unit of work:     each package, in dependency order, checked by its own build and tests

Session settings (applied in the tool)
Model:            Advanced (Claude Opus 5.5)
Effort:           high
Speed:            standard
Enforcement:      acceptEdits; rules: deny Bash(git push *); hooks: none; sandbox: on
Availability:     /model and /effort status at session start, 2026-11-30
```

### Why this configuration

- **Master, not a chain of prompts.** The outcome and the proof are clear. Splitting the work into
  "do core, then report back" prompts would add eight approval round trips and no information.
- **A handoff instead of compaction.** The end of a day is a natural boundary. A written note that
  states the authority and the verified state is easier to review than a long, compacted
  conversation, and the next session starts without stale assumptions.
- **Persistence text.** This is long agentic work, and a model can stop early on it, listing
  what is left or stopping at a failing install. The persistence block keeps it going through
  ordinary obstacles, while the stop-and-ask block keeps the boundaries.
- **Single session, one package at a time.** The packages depend on each other in order, so
  they fail the [independence test](../docs/02-topology-and-strategy.md#the-independence-test)
  for parallel writers. The unit of work makes each package's result visible.
- **Advanced tier at high effort, not Maximum.** The work is long but not unusually hard.
  Duration alone is not a reason to move up a tier.
- **No package installs beyond the upgrade.** Upgrading the client is in scope; adding any other
  dependency is not, and the brief says to ask first.

## Prompt

Day 1, in a fresh session:

```text
<task>
Upgrade the HTTP client library to its new major version across all eight packages, so that
every package builds and passes its tests and the old version is gone from the lockfile.
Mode: change
</task>

<proof>
The task is done when all of these are true:
- Each package builds and passes its own tests on the new version.
- The full workspace test run passes.
- npm ls shows only the new major version of the client library.
Show it with:
- npm run build -w <package> and npm test -w <package>: per package, in dependency order
- npm test at the repository root: the whole workspace
- npm ls on the client library: no old version remains
For each check give the command, its exit status and the lines of output that matter.
If a check cannot run, say "not run" and why.
If a check fails: fix it within the package if the fix is inside "may change"; otherwise mark the
package blocked with the evidence and continue with packages that do not depend on it.
</proof>

<background>
Why: the old client version is unmaintained, and two security fixes exist only in the new one.
Decided already: upgrade in place; no wrapper layer to hide the new API; keep each package's
public exports unchanged.
Found so far: the new version renames the request options (timeout becomes timeoutMs, retry
becomes retryPolicy) and throws a typed error class instead of rejecting with a plain object.
The upgrade notes are pasted above this prompt.
Read first: the upgrade notes above, then packages/core/src/http.ts, then each package's use of
the client in dependency order: core; the five service clients; the two applications.
If they disagree and it matters: the upgrade notes are right about the library; the code is
right about this repository's intended behaviour. Pause if the two cannot both hold.
</background>

<boundaries>
May change: packages/*/src, packages/*/test, the package.json files, the lockfile
Must not change: each package's public exports, the applications' user-visible behaviour, CI
configuration, or any uncommitted work already in the tree.
Ownership: maintenance: make the smallest change that meets the proof, and keep the existing
structure; if you notice something else worth fixing, list it in the report instead of fixing it.
Packaging: master: carry the task through investigation, the change, the checks and any fixes
they need, to the final report, without stopping to return a plan.
Topology: single session
Checkpoints: none
Unit of work: each package, in dependency order, checked and reported one by one.
Permissions: commit yes, on chore/http-client-upgrade, one commit per package; push no; pull request no; release no.
If that line does not grant a step, do not take it.
Granted by this brief: upgrading the HTTP client library itself. No other dependency change is
granted.
If you reach the end of the working day before all packages are done, stop at a package
boundary and write a handoff note to docs/handoff/http-client-upgrade.md in the shape I pasted
above this prompt.
</boundaries>

<stop_and_ask>
Carry on without asking for anything you can undo inside "may change": reading, editing, running
checks, and removing files and processes that you created. Pause and tell me what you found when:
- the only way forward touches something outside "may change";
- a step cannot be undone and the Permissions line does not grant it;
- you lack access: a permission, a credential or a tool;
- this brief and the repository disagree, and the difference matters;
- you are not sure which repository, branch or environment you are in;
- a package's public exports would have to change.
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
- Changes: what you touched and why, per package.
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

The handoff note the day 1 session writes, if it stops after five packages (illustrative: the
package names and states are the scenario's, not the output of a real run):

```text
HANDOFF NOTE
Goal: all eight packages build and pass their tests on the new HTTP client major version; the old version is gone from the lockfile.
Status: partial
Authority for the next session: mode change; may change packages/*/src, packages/*/test, package.json files and the lockfile; commit yes on chore/http-client-upgrade; push, pull request and release no.
Approvals: none carry over. None were requested on day 1.

Decisions made, with the reason for each
- Map the typed error class to each package's existing error shape at the call site: keeps public exports unchanged.
- Keep retry behaviour equivalent by setting retryPolicy explicitly: the new default retries more often.

Done and verified
- core, billing-client, catalog-client, orders-client, users-client: build and tests ran and passed per package; one commit each.

Done, not verified
- none

Not done
- search-client, the web application, the admin application; the root test run; the npm ls check.

Workspace
Repository: fieldbook   Branch or worktree: http-client-upgrade (chore/http-client-upgrade)
Uncommitted changes: none
Commits: five, one per finished package   Pushed: no
Produced by: Claude Code, Advanced tier at high effort, as shown by /model and /effort status

Next step: run npm test -w search-client to see the current failures, then continue in dependency order.
Watch out for: search-client wraps the client in its own retry loop; with the new retryPolicy it would retry twice over.
Open questions for the owner: none
```

Day 2, in a fresh session started in the same worktree:

```text
Continue the work described in docs/handoff/http-client-upgrade.md. Read it first; it is the
only record of day 1, and it states your authority. Re-run the checks for the five finished
packages before building on them, then continue with search-client. The brief from day 1 is
pasted above this message and still applies in full, including <stop_and_ask> and
<persistence>. Approvals from day 1 do not carry over.
```

## Validation criteria

Accept the result when all of these hold:

- [ ] Each package has its own build and test evidence with a result, and one commit.
- [ ] The day 1 session stopped at a package boundary, not mid-package, and wrote the handoff note
      with an authority line and "Approvals: none carry over".
- [ ] The day 2 session re-ran the checks for the packages marked done before continuing.
- [ ] `npm test` at the root and `npm ls` on the client library are shown at the end, with results.
- [ ] `git diff main --stat` lists only paths inside the scope, and no package's public exports
      changed, shown by the existing export tests.
- [ ] Nothing is pushed.

## Report shape

The example has not been run, so there is no real output to show. The day 2 final report, which
closes the task, contains:

- **Outcome:** whether all eight packages are on the new version, and a status word for the task
  as a whole.
- **Per-package table:** each package with its result and its commit, including the five
  finished on day 1 and re-checked on day 2.
- **Evidence:** the root test run and `npm ls`, with results.
- **Differences from the brief:** for example, the double-retry fix in search-client, and why it
  stayed inside the scope.
- **Workspace:** the branch, eight commits, nothing pushed, and the handoff note still in place
  for the record.

## What would change the recommendation

| If... | Then... |
| --- | --- |
| The packages were independent of each other | Parallel writers in separate worktrees become an option, with one reconciler; apply the independence test first |
| A package's public exports must change | That is a breaking change for its users; stop, and handle it as its own work item with its own review |
| The day 1 session ran at `medium` effort and kept stopping early | Keep the persistence block; consider `high`; do not jump to the Maximum tier for a duration problem |
| Context fills long before the end of a day | Hand over at the next package boundary anyway; that is what the note is for |
