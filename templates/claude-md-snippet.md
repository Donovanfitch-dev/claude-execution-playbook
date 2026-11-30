# CLAUDE.md snippet

**Use when:** you want the playbook's standing rules applied to every Claude Code session in a
repository, without repeating them in each prompt.

**How to fill it in:** replace each `{{placeholder}}`, delete what does not fit your project,
and paste the block into the project's `CLAUDE.md`. Keep the file short. These lines are
guidance to the model; anything that must hold every time belongs in permission rules, hooks or
CI (see [authority and safety](../docs/04-authority-and-safety.md#prompts-are-not-enforcement)).

```text
## Working agreement

- Checks: run `{{command that runs tests, types and lint}}` before reporting a change as done,
  and show the output.
- Scope: change only what the task needs. Leave unrelated files and existing uncommitted work
  alone; list anything else worth fixing as a follow-up.
- Permissions: do not commit, push, open pull requests or release (merge, tag, publish, deploy)
  unless the task says so and names the target.
- Ask first before deleting files you did not create, rewriting history, installing or upgrading
  dependencies, or changing configuration outside this repository.
- Risky areas: for {{the parts of this project where a mistake is expensive or hard to undo}},
  write a short proposal (today and after, what breaks if wrong, rollback, proof) and wait for
  approval of the specific change.
- Keep going through ordinary errors and timeouts; pause and ask when the way forward is out of
  scope, a step cannot be undone, or access is missing. A denied action stays denied.
- Delegation: work in this session by default. Use a subagent only for independent, read-heavy
  or fresh-eyes work, and give each writer its own worktree.
- Reports: outcome and status first (verified, unverified, partial, blocked, not started), then
  changes, each check with its result (passed, failed, blocked, not run), what was not verified,
  and the branch, commit and push state.
```

## Notes

- The first line is the most valuable one. If you keep only one, keep the check command.
- Do not put model names or effort levels here. They are session settings and they change; see
  [model data](../docs/model-data.md).
- **Do not put an ownership sentence here.** "You own this codebase" changes how freely the model
  restructures code on every task. Use it only inside one task's prompt, with a named boundary;
  see [ownership](../docs/04-authority-and-safety.md#ownership-maintenance-or-architecture).
- **Write "ask first before X", not "never X",** for actions you want to keep control of. The
  vendor reports that its current Maximum-tier model treats "never" as absolute. Keep "never" for
  things that must not happen at all.
- Name the actions that need approval instead of a broad category. A broad rule makes the model
  hold back routine work as well.
- Review the file when you change models, and remove cautions whose reason no longer holds. See
  [standing instructions](../docs/03-prompt-construction.md#keep-standing-instructions-current).
