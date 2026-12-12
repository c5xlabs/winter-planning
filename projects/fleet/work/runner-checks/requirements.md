# Run named checks as graph nodes

Product requirements for `epic:runner-checks`.

## Repository checks (product:repository-checks)

A repository maintainer gives a command a short name, or slug, that graph authors can use across projects.

Acceptance:

- A maintainer can list, add, edit and remove checks on a repository. A slug and a command suffice.
- Defining `test` as `npm run test` on a repository named `web` gives it the identity `web:test`, following
  `{repo-name}:{slug}`, even if its repository slug is `web-client`. Show the repository slug alongside duplicate names
  so operators can tell the results apart.
- Check slugs start with a lowercase ASCII letter or digit and contain only those characters, hyphens and underscores.
  The editor identifies invalid names before saving.
- A blank name, a blank command or a second definition of the same slug on the same repository is refused with the
  offending field identified. Editing an existing command preserves its identity.

## Project overrides (product:link-checks)

A project maintainer can adapt a shared repository's checks on the project's link to that repository.

Acceptance:

- The maintainer can see the effective checks and distinguish inherited commands from link overrides and additions.
- If `web` defines `build` and `test`, a link can replace `test` and add `lint`. The project gets the inherited `build`,
  the replacement `test` and the added `lint`. Only the replacement runs as `web:test`.
- Editing the base `test` affects inheriting projects. Removing the override reveals the current base command. Removing
  a link-only check removes it from that project alone.
- A link accepts the same definition fields and enforces the same within-link uniqueness as a repository.

## Whole-workspace checks (product:workspace-checks)

A project maintainer can define a command once for the feature environment as a whole, such as a cross-repository lint.

Acceptance:

- The maintainer can list, add, edit and remove named commands on the project without choosing a repository.
- A project can define `lint` once alongside `web:lint` and `api:lint`. Requesting `lint` runs the workspace command
  once in addition to both eligible repository commands, and the report distinguishes all three.
- A project check needs no matching repository definition and never applies to another project.

## Runner modes (product:runner-modes)

A graph author chooses between asking an agent to do work and asking the runner to verify it directly.

Acceptance:

- An omitted mode and explicit `agent` both run the node's prompt. Existing graphs that omit the mode keep working.
- A `shell` node accepts an array of check slugs such as `[build, test]`. It needs no prompt, agent session, model or
  LLM judgement. The author can place it before or after an agent or run it independently.
- Graph validation identifies the offending node for an unknown mode, a shell node with a prompt, a missing or malformed
  check list, or shell mode on a hub node. Validation does not require a project to define the slugs.
- An author can use the same node definition on projects with different toolchains and directory layouts.

## Matching by name (product:check-selection)

The graph names the work to verify. The current project supplies the commands.

Acceptance:

- Requesting `build` selects every effective `build` on linked repositories and the project's own `build`, if any. It
  excludes unlinked repositories, other projects' overrides and differently named commands such as `rebuild`.
- For `[build, test]`, a repository defining only `test` still contributes `test`. A repository defining neither
  contributes nothing.
- A graph name is a lookup only. It cannot supply an inline shell command or choose a working directory.

## Only changed repositories (product:changed-repositories)

Maintainers can choose `always` or `changed` for a repository check, including a project-specific override
(`decision:runner-checks/changed`).

Acceptance:

- `always` runs a matching check even on a clean checkout at its base. `changed` evaluates each repository separately.
- A commit on the feature branch absent from the base qualifies even with a clean worktree. The chunk captures the
  link's branch or, if absent, the repository's default. Editing that setting between visits does not switch the chunk's
  base. Being behind the base alone does not qualify.
- Staged edits, unstaged edits and new untracked, non-ignored files each qualify without a commit. Ignored files alone
  do not qualify.
- A later visit reconsiders the current work. Reverting the only uncommitted edit makes that repository clean again.

## Nothing to check (product:empty-selection)

Authors can share a graph across projects that lack some or all requested checks (`decision:runner-checks/empty`).

Acceptance:

- An unmatched name does nothing. Other matches still run and determine the outcome.
- If no commands apply, the node passes and records exactly `No checks run` in its artifact. This holds for an empty
  array, no matching definitions, all matches filtered out, or any combination of those cases.
- A command that ran silently still counts as run. A failed attempt to inspect or execute a check never counts as an
  empty selection.

## Check the agent's actual work (product:execution-location)

The runner runs commands against the chunk's feature environment. The hub never runs them.

Acceptance:

- Each repository command starts in that repository's worktree. A workspace command starts at the feature environment
  root. Both see the agent's uncommitted edits.
- Two chunks working on the same repository in different environments check their own files. Neither runs in the source
  checkout or the other chunk's environment.
- If the runner cannot locate the required worktree or determine whether it changed, the operator sees which target
  could not be checked and why. The graph cannot advance on a pass.

## Route on results (product:check-routing)

The author connects pass and fail outcomes to graph destinations. The commands decide which route the chunk takes.

Acceptance:

- When every selected command exits zero, the node passes. Any nonzero exit or check timeout fails the node, even if
  another check later succeeds. Output text cannot change the result.
- A failed command does not suppress the remaining selected checks. The agent receives all failures in one visit.
- A failure can return the chunk to the implementing agent. After a fix, the graph can revisit the shell node and
  advance to review on a fresh pass without asking the agent to judge its own work.
- A failed prerequisite can take a different edge before the agent runs. The shell node never chooses a retry or a
  destination on the author's behalf.

## Evidence for the next node (product:check-artifact)

Each completed shell visit produces a result artifact that an operator can inspect and the next agent can use.

Acceptance:

- The report names the overall outcome and identifies each executed check by repository and slug or by workspace and
  slug. Each result includes its exit code or timeout, pass or fail, and captured output.
- Both routes have access to the report. On return to the agent, `api:test` failing is distinguishable from `web:test`
  passing even if both commands print the same text.
- After a fix, the next node can read the new result, and the operator can still inspect the earlier failure.

## Bounded output (product:output-tail)

The agent gets the end of each command's stdout by default, so a maintainer can put a summary last.

Acceptance:

- Up to and including 8 KiB of stdout is retained in full. For longer output the report marks truncation and retains
  only the final 8 KiB, including when the command writes gigabytes without a newline.
- The allowance is per command. A noisy successful build cannot displace another check's failure details.
- A command with no stdout still has a visible result. Truncation never changes pass or fail.
