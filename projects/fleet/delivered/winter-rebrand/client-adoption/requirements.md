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

## Point everyone at one client (product:python-client-deprecation)

Once the fleet's own callers have switched, an operator can see that the Python `blizzard hub` and `blizzard runner`
client commands are going away and what replaces each, under `decision:winter-rebrand/compatibility`.

Acceptance:

- Every Python live-client command is marked deprecated and names its `winter hub` or `winter runner` replacement. A
  script still calling one keeps working and gets the notice off its data stream.
- Release notes pair each deprecated command with its replacement and the release that removes it.
- Local maintenance commands are not deprecated here; they move under
  `product:winter-rebrand/service-runtime/service-commands`.
