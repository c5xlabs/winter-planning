# Runner check engineering requirements

Engineering requirements for `epic:runner-checks`.

## What already holds

- **Workers can run inline commands at exit.** Existing graphs may depend on their working directory, timeout and
  `requires_checks` choices. Preserve their command semantics. (`blizzard-context:/domain/graphs/nodes.md`)
- **Each project link can override the repository branch.** Change detection must use the same effective base as the
  chunk's workspace. (`blizzard-context:/domain/projects.md`)
- **A judged failure is distinct from a failed attempt.** Preserve the graph's retry budget for attempts that cannot
  return a result. (`blizzard-context:/domain/graphs/edges.md`)

## Existing graph compatibility (engineering:mode-compatibility)

Loading an existing graph must preserve its identity and execution semantics; only explicit shell mode interprets check
entries as names (`decision:runner-checks/activation`). Serves `product:runner-modes`.

Acceptance:

- A previously minted graph with inline commands, `checks_cwd`, `checks_timeout` and a `requires_checks` choice needs no
  remint and performs no named lookup.
- An existing runner that cannot interpret shell mode never receives a shell lease as an agent assignment.
- A shell visit neither creates nor advances an agent session. Returning to an agent node configured to resume preserves
  the agent's prior session lineage.

## Executable configuration (engineering:definition-scope)

Apply the owning resource's write permissions to check changes and tenant boundaries to reads and resolution. Serves
`product:repository-checks`, `product:link-checks` and `product:workspace-checks`.

Acceptance:

- Authority to edit a link alone cannot change repository defaults or another project's commands.
- Concurrent creates for the same owner and slug cannot leave two definitions. A failed edit preserves the old one.
- Reject ambiguous slug delimiters and invalid policies at definition time. Treat a node's slug as data throughout
  lookup; only a resolved definition supplies executable text.
- A repository and the workspace with identical display names cannot collide in resolution or result attribution.

## Consistent selection (engineering:selection-snapshot)

Resolve one consistent set of effective definitions and change states before starting the first command of an attempt,
so earlier commands cannot change later eligibility. Serves `product:check-selection`, `product:changed-repositories`,
`assume:default-selection` and `assume:check-order`.

Acceptance:

- Use the link definition in place of the entire same-slug base definition. Apply the default policy only to the winning
  definition. A missing override inherits the base policy with the base command.
- Resolve repeated names at their first occurrence. Finish all matches for one name before starting the next; use a
  stable order for reporting targets within a name.
- A generated file from `build` cannot make a previously clean repository eligible for `test` in the same attempt. A new
  visit resolves again, including changes to commands and links.
- A failed configuration read cannot produce an empty successful selection. If no definitions match, skip branch
  lookups. If no checks remain after filtering, launch no check commands.

## Repository state (engineering:effective-base)

Evaluate commits by reachability from the feature head and the effective base, independently of worktree status. Serves
`product:changed-repositories`.

Acceptance:

- Diverged histories qualify if at least one commit is reachable only on the feature side, even if the trees currently
  match. A clean feature head that is an ancestor of the base does not qualify.
- Detect staged and unstaged deletions and renames as well as additions and modifications.
- Missing base history or unreadable status needed for a decision fails the attempt with the affected repository
  identified. An `always` check alone requires no base comparison.
- A chunk captured on `release` continues comparing against `release` after a link changes to `main`, including on
  retries and restarts. New chunks capture `main`.

## Workspace execution (engineering:workspace-binding)

Bind execution to the current lease's project and feature environment through the runner's workspace adapter. Serves
`product:execution-location`.

Acceptance:

- Match the full configured forge origin. An identical owner and repository on another forge cannot qualify.
- If a migration into or out of a shell step would release the only copy of the workspace, escalate before release.
  Preserve the work and any completed report rather than verifying a new checkout (`decision:runner-checks/handoff`).

- Resolve repository locations from the adapter's bindings, never by treating a repository name as a path. A missing or
  ambiguous binding cannot fall back to the runner's current directory.
- The environment handed off to verification preserves staged, unstaged and untracked work. If the runner cannot
  establish that handoff, it cannot substitute a clean checkout.
- No shell attempt requires a model credential, model quota or agent subprocess.

## Attempt and command failures (engineering:failure-boundary)

Only a completed selection with known results can yield a graph outcome. Serves `product:check-routing`,
`product:empty-selection` and `assume:check-timeout`.

Acceptance:

- A nonzero shell exit, including command-not-found reported by the shell, or a command exceeding its time limit
  produces a failed check. Neither consumes an infrastructure retry.
- Apply the configured timeout independently to each command, defaulting to 600 seconds. Stop the timed-out process tree
  and retain its captured tails before continuing.
- Failure to start the shell, loss of workspace access or failure to collect a result follows the existing
  attempt-failure policy. No such case produces a pass or a fabricated command exit code.
- Cancellation or lease loss stops active processes and prevents further launches and stale completion.

## Output limits (engineering:bounded-capture)

Drain stdout and stderr concurrently with storage bounded independently of total bytes emitted, even while a command is
still running. Serves `product:output-tail` and `assume:stderr-tail`.

Acceptance:

- Retain at most 8,192 raw bytes per stream per command by default, before text decoding. Track truncation separately
  for each stream. At 8,193 bytes only the first byte is discarded.
- A split multibyte character or invalid byte sequence cannot prevent reporting the remaining tail or exit status.
- Increasing either stream from 1 MiB to 1 GiB does not increase the capture buffer bound or create a full spool.
  Discarded bytes never enter hub traffic, logs, traces or artifact storage through the capture path.
- A full stderr pipe cannot stall stdout collection or prevent timeout or cancellation.

## Durable outcome (engineering:visit-result)

Bind the artifact and routing outcome to the same accepted attempt so a successor cannot consume a stale report. Serves
`product:check-artifact`, `product:check-routing` and `product:empty-selection`.

Acceptance:

- Publish the report through the graph's artifact mechanism before the successor can run, including for a failed verdict
  or an empty selection. A failed publication cannot advance the chunk without evidence.
- Redelivery of the same completion creates neither a second artifact version nor a second transition. A late completion
  from a superseded attempt cannot replace the accepted result.
- A new visit appends a distinct result to the artifact history. A retry of result delivery alone does not rerun
  commands.
