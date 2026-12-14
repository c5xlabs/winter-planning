# Agent and operator adoption

For `epic:winter-rebrand/client-adoption`.

## Switch one role at a time (product:stable-agent-commands)

An operator can use the Rust clients against the existing services before any repository transfer or daemon rename,
under `decision:winter-rebrand/client-first`.

Acceptance:

- The operator can stage a selected build on a client or runner host, confirm which role and version run there and
  switch new calls for that role back independently. Queued and resumed assignments keep access to the commands they
  already require in either direction. No public release from the new repository is needed for this rehearsal.
- With the existing login, `winter hub` submits and follows a chunk in the intended tenant and project. A worker uses
  `winter runner` to read its assignment, ask for input, resume, stage an artifact and report session exit.
- Scripts make the same next decision from output and exit status. A missing client or rejected credential stops a
  requested operation with a useful diagnosis, without switching target, changing authority or resubmitting work.
  Best-effort heartbeat and session-end hooks retain their warning and exit behavior.

## Give every new worker runnable instructions (product:worker-entry)

An agent following a new assignment and its automatic hooks uses the client available on that machine. The agent can
reach the installed guidance from either role under `decision:winter-rebrand/context-entry`.

Acceptance:

- Packaged and locally maintained workflow prompts, workspace instructions, usage guidance and operator automation name
  the Winter commands for live operations. Local-only tasks tell the reader which host must perform them.
- A leased worker can send heartbeats, ask for input and end its session without a Python client on its command path. A
  worker cannot borrow an operator's login.
- An existing host can switch without reinitialization. New and resumed sessions use the refreshed hooks, and an
  operator can restore the prior setup without losing custom settings or interrupting an active worker.

## Account for old instructions (product:outstanding-assignments)

Before withdrawing a command, an operator can find work that might still invoke it and choose how to finish it.

Acceptance:

- The operator can distinguish a current workflow from older queued, paused or active assignments and recurring sources
  that still issue Blizzard commands.
- Before publishing a workflow, the operator can tell which existing assignments might switch automatically and defer
  publication until each affected assignment has a safe destination.
- Affected work can finish with the old command available or be deliberately replaced once. The operator can tell which
  assignments still need attention; previous attempts and evidence remain readable.

## Hold automatic work during a switch (product:automation-hold)

The operator can temporarily prevent the hub from issuing scheduled work or acting on the forge while clients, workflows
or repository addresses change. The hold is available on the original installation before the rename.

Acceptance:

- The operator can distinguish a pending hold from a confirmed one. Already running operations may finish; unknown
  outcomes require reconciliation. Operator inspection and deliberate binding changes remain available.
- Once confirmed, a restart cannot start a scheduled job or repeat a pending delivery. Releasing the hold restores the
  previous automation settings and resumes outstanding work once.

## Point everyone at one client (product:python-client-deprecation)

Once the fleet's own callers have switched, an operator can see that the Python `blizzard hub` and `blizzard runner`
client commands are going away and what replaces each, under `decision:winter-rebrand/compatibility`.

Acceptance:

- The release that activates the switched producers marks every Python live-client command deprecated and names its
  `winter hub` or `winter runner` replacement. A script still calling one keeps working and gets the notice off its data
  stream.
- Release notes pair each deprecated command with its replacement and the release that removes it.
- Local maintenance commands are not deprecated here; they move under
  `product:winter-rebrand/service-runtime/service-commands`.
