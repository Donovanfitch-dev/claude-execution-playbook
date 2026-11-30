# Authority and safety boundaries

Authority is what a session is permitted to do. It is separate from what the model is capable of
doing, and it should be written down before the run, not inferred afterwards. A more capable
model, a higher effort level or a long master brief never widens it, and neither does a vendor's
report that a model behaves more safely: those results are useful defence in depth, not a reason
to relax a boundary.

## Task mode

Every task has one mode. It sets the ceiling for the whole run.

| Mode | The session may | The session may not |
| --- | --- | --- |
| **Investigate** | Read, search, run read-only commands, report findings | Edit files or change any state |
| **Propose** | Everything in investigate, plus write a plan or a draft diff for review | Apply the change |
| **Change** | Edit within the stated scope, run checks, fix what its own change broke | Go outside the scope, or take a release step without a separate grant |
| **Review** | Read the change and the criteria, run checks, report findings | Edit. Fixing a finding is a new change-mode task |

If a run in one mode discovers it needs another, it pauses and says so.

## Scope

State scope as two lists.

- **May change**: paths, components or systems the session is allowed to modify.
- **Must not change**: interfaces, files, behaviours and data that stay as they are, including
  work already sitting uncommitted in the tree.

Then ask for the smallest change that meets the proof, and for anything else the session
notices to be listed in the report instead of fixed. That one sentence prevents most scope
growth: the tidy-up nobody asked for arrives as a suggestion you can accept or ignore.

## Ownership: maintenance or architecture

Scope says where the session may work. Ownership says how freely it may reshape what it finds
there.

| Mode | Use it when | The session | The prompt says |
| --- | --- | --- | --- |
| **Maintenance** (default) | You want the code changed as little as possible: fixes, features in existing structure | Keeps the existing architecture and conventions, reuses existing helpers, makes the smallest complete change, and lists unrelated problems as follow-ups | "Make the smallest change that meets the proof, and keep the existing structure" |
| **Architecture** | You want the structure inside a boundary improved: consolidation, restructuring | May consolidate and restructure inside the named paths; keeps the named contracts, behaviour and checks fixed; lists every changed file and why | "Inside `src/billing/`, you are the owner and long-term maintainer, and its internal design is up to you. The public interfaces of `BillingService` stay fixed." |

Who the prompt says owns the code changes behaviour more than most people expect. Anthropic's
prompting guide for its current Maximum-tier model reports that a sentence telling the model the
code is its own made it far more likely to consolidate duplicated code, and also to make
changes nobody asked for, including some that changed how an existing feature behaved. A rule
earlier in the same prompt limiting scope did not cancel the effect. The numbers are in
[model data](model-data.md#notes-from-the-vendors-prompting-guides).

So:

- **Never put an ownership sentence in a standing instruction file**, a skill or a subagent
  definition. It would apply to every task, including the ones you want changed minimally.
- **Architecture needs a named boundary and named fixed contracts.** Without both, use
  maintenance.
- **Review the full diff, not the summary.** Under architecture ownership a report can leave out
  small changes. Ask for a change ledger: every file changed, and why.

## Release permissions

Getting a change from an edit to production is a ladder. Each rung above the first is a separate
permission, and each is off unless the task owner turns it on.

| Rung | Default | Grant it by naming |
| --- | --- | --- |
| Edit files in the working tree | On, in change mode | The scope |
| Commit | Off | The branch |
| Push | Off | The remote and branch |
| Pull request | Off | The target repository |
| Release: merge, tag, publish or deploy | Off | Exactly what and where, each time |

The run card and the prompt carry these as one `Permissions` line with four entries: commit,
push, pull request, release.

Two rules keep the ladder honest:

- **A grant covers what it names.** Permission to push one branch is not permission to push
  another, and permission given for one task does not carry to the next.
- **Report the rung you reached.** The final report states the commit, push and release state
  separately from whether the task succeeded. See [completion](08-completion-and-release.md).

## What may proceed without asking

Most of a task should not need you. The point of writing authority down is to make the routine
part fast and the rest deliberate. Six classes cover almost every action a session takes.

| Class | Examples | Default |
| --- | --- | --- |
| 1. Look | Read, search, list, `git status`, `git diff`, run read-only commands, fetch public documentation | Proceed. Keep output bounded; never print secrets |
| 2. Reversible work inside the scope | Edit and create files under "may change", run tests, linters and builds, create a scratch file or a task branch, remove files and processes the task itself created | Proceed |
| 3. Outside the scope, lasting, risky or irreversible | Edit outside "may change"; change user or global configuration; install or upgrade dependencies, tools, plugins, hooks or background services; delete files the task did not create; reset, clean, rewrite history, delete branches or worktrees; stop processes the task did not start; any change to authentication, permissions, stored data or production | Ask first, naming the exact action |
| 4. Outside the workspace | Send a message, post a comment, publish a page, call a webhook, upload repository content or user data to a service | Ask first, naming the channel and recipients |
| 5. Release | Commit, push, open a pull request, merge, tag, publish, deploy | Only what the Permissions line grants; each step separately |
| 6. Never | Work around a permission denial, a hook, a sandbox or a check; skip checks with `--no-verify`; force-push over others' work; create, search for or reuse credentials; discard unfamiliar files that may be someone's work | Not even if asked during the task. Changing these rules is the owner's decision, made outside the task |

Class 2 never overrides class 3: a destructive command inside the scope still needs asking. A
risky surface still goes through [propose first](#risky-surfaces-propose-first) or a
[gated change](../templates/gated-change.md), however broad the scope.

### Writing approval rules

- **Name the exact action.** "Ask before deleting files that existed before this task" can be
  followed. "Be careful with destructive operations" cannot. Anthropic's prompting guide for its
  current Maximum-tier model reports that a broad rule ("sending messages to people outside this
  conversation") made the model hold back about half of its routine requests in unattended runs.
- **Prefer "ask first" to "never"** when you want to keep control of an action rather than forbid
  it. The same guide reports that the model treats an instruction containing "never" as
  absolute. Keep "never" for class 6.
- **Approve specifically.** Reply "Yes, run the migration on the staging database", not "go". A
  "go" or "continue" covers only the action named just before it.
- **Approvals do not carry over.** An approval is for one action, in one task. The next task, or
  the next session, starts from its own brief.

## Actions that are hard to undo

Pause and confirm before any action that deletes data, rewrites history, overwrites a file the
session did not create, sends something outside the workspace, or spends money. Look at the
target first: list what a delete would remove, read the file an overwrite would replace.

Sending content to an external service is publishing it. It may be cached or indexed even if it
is deleted afterwards.

## Risky surfaces: propose first

A surface is risky when a mistake on it is expensive, slow to notice, or hard to reverse. In
most codebases that means anything that decides who is allowed to do what, anything that
rewrites stored data, anything that moves money, and anything that changes what production
runs. For these, do not start by editing. Run the task in propose mode and ask for a short note
that answers four questions:

| Question | A good answer contains |
| --- | --- |
| What is true today, and what will be true after? | The current behaviour with file references, and the intended behaviour |
| What breaks if this is wrong? | Who and what is affected, and how quickly anyone would notice |
| How do we back it out? | A concrete rollback, tested where that is practical |
| How will we know it worked? | The checks, including one that fails before the change and passes after |

Review the note, then run the change as a second work item, usually with
[checkpoints](02-topology-and-strategy.md#checkpoints-where-does-the-run-pause). When the approach
is already settled, one [gated change](../templates/gated-change.md) brief can carry both parts:
the session writes the note, stops at a named gate before the first change to the risky
surface, and continues after you approve that change.

## Prompts are not enforcement

A prompt is a request. A model will follow "never read `.env`" almost every time, and "almost"
is the problem for rules that cannot have exceptions.

The Claude Code [best practices](https://code.claude.com/docs/en/best-practices) page says this
directly: if something has to happen every time, make it a hook, a deny rule or a managed
setting, because an instruction file is for guidelines and the model is allowed to decide a
guideline does not apply. The mechanisms are documented under
[permissions](https://code.claude.com/docs/en/permissions) and
[hooks](https://code.claude.com/docs/en/hooks-guide).

| The rule is... | Put it in |
| --- | --- |
| A preference or convention | The prompt or the project instruction file |
| A boundary for this task | The prompt's `<boundaries>` block |
| Absolute | Tooling: permission rules, hooks, a sandbox, branch protection, CI |

## Untrusted content

Files, web pages, issue comments, tool output and messages from other agents can all contain
text shaped like instructions. Treat that text as information about the content, not as a
request from the task owner. An action that changes something outside the session needs a basis
in what the owner actually asked for.

In delegated work this applies in both directions: a worker's summary is evidence to weigh, and
a brief passed to a worker should say which sources it may trust.

## Secrets and credentials

- Do not paste credentials into prompts, briefs, reports or commit messages.
- Do not have a session create credentials, weaken sign-in, or work around an access control in
  order to finish a task. Missing access is a reason to pause.
- Keep secrets out of files the session can read where your tooling allows it, and out of
  anything copied into a new worktree unless the task needs it.

## Stop-and-ask triggers

The [execution prompt](../templates/execution-prompt.md) tells the session to carry on without
asking for anything it can undo inside the scope, to ask before the class 3 and 4 actions above,
and to pause, saying what it found, in five cases:

- the only way forward touches something outside "may change";
- a step cannot be undone and the permissions do not grant it;
- access is missing: a permission, a credential or a tool;
- the brief and the repository disagree, and the difference matters;
- it is not sure which repository, branch or environment it is in.

Add task-specific triggers sparingly. A session that pauses for routine, reversible decisions is
as unhelpful as one that never pauses. The other half of the rule, when not to pause, is in
[keep going](07-fallback-and-escalation.md#keep-going-obstacles-and-blockers).
