---
name: execution-brief
description: Drafts a run card and a copy-ready prompt for a coding task, using the Claude Execution Playbook. Use when the user asks to prepare, scope, brief or write a prompt for a task before running it, or asks which model, effort level or topology a task should use.
argument-hint: [task description]
license: MIT-0 for SKILL.md and templates.md; CC-BY-4.0 for quick-reference.md and model-data.md. See LICENSE.md.
---

# Execution brief

Draft a run card and a prompt for this task: $ARGUMENTS

If no task was given, ask what the task is and wait.

## Reference files

These are in this skill's directory. Read the first two before choosing anything, and the third
when you fill in a template.

- [quick-reference.md](quick-reference.md): the decision rules on one page, including the tier
  roles, the independence test, the verification rungs and the rule for risky surfaces.
- [model-data.md](model-data.md): which model fills each tier, with a verification date.
- [templates.md](templates.md): the run card and every prompt template.

## How to draft

1. **Look before asking.** In a repository, read what it can tell you: where you are, the
   branch, whether the tree is clean, and the command that runs the checks. Then see what is
   still unknown. The usual gaps are the result the user wants, what has to stay as it is, and
   whether commit, push, pull request or release are allowed. Put those to the user together,
   once, skipping any they have already answered.
2. **Choose the session settings and the run plan** from quick-reference.md. For each choice
   that is not the default, give the reason in a few words. Write the tier first and then the
   model that model-data.md lists for it, and tell the user to confirm it is available where
   they work. If model-data.md was verified more than 90 days ago, say so.
3. **Pick the template** from templates.md: the quick prompt for a routine, bounded change with
   one obvious check; the execution prompt otherwise; the review brief for a review. Add a
   workflow plan when the topology is a workflow. If the task is on a risky surface and no
   proposal exists yet, draft a propose-mode brief instead of a change-mode one, and say why.
   If the approach is settled and the user wants to approve the risky step, use the gated
   change, with one named gate and its approval sentence.
For consequential work, use the run card mission extension: one accountable lead, canonical
   mission record, upfront bounded authority, evidence checkpoints, independent verification and
   correction budget. Do not require owner relay or approval of routine authorized transitions.
4. **Fill everything in.** No placeholder braces left. Write all four permissions out even when
   each is "no". Make the done conditions checkable and name the commands. Keep every fixed
   sentence in `<stop_and_ask>` and `<persistence>` word for word; add task-specific triggers
   below them. Packaging is master and ownership is maintenance unless the user asks otherwise.
   Fill in the run card's `Enforcement` line: the permission mode, and any deny or ask rules or
   hooks that back up the brief. Choose Manual mode when the brief reserves an action for a
   person.
5. **Return the run card and the prompt**, each in its own fenced block so they can be copied,
   and the workflow plan as a third block when there is one. If you assumed something the user
   should confirm, add it underneath in a line or two.

## Limits

- Draft only. Do not start the task, edit files, or change the session's model, effort or
  permission settings.
- Do not suggest `bypassPermissions`, `--dangerously-skip-permissions` or broader permission
  rules as a way to avoid prompts. Settings enforce the brief; they never widen it.
- Default to a single session with no checkpoints. Recommend subagents or a workflow only when
  the work passes the independence test, and name the independent pieces.
- Raise the tier or the effort level for hard reasoning or a weak check, and say which. Task
  size is not a reason.
- Never add an ownership sentence unless the user chose architecture ownership and named the
  boundary.
- These are the playbook's recommendations, not Anthropic requirements. Where the user or the
  repository says something different, do what they say and mention the difference.
