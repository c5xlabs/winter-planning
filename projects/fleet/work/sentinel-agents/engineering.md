# Sentinel agents engineering

Engineering for `epic:sentinel-agents`.

## Brief requirements

- engineering:no-hub-model — The hub schedules sentinel agents and never runs one; every session runs on a volunteered
  runner. Serves `product:runner-volunteers`.
- engineering:named-lease — The hub offers a general lease: a named thing has at most one holder, who takes, renews, and
  releases it, and loses it when it is not renewed in time. Each change of holder raises a version, and a write carrying
  an older one is refused. The lease knows nothing of sentinels; its name is opaque. Serves `product:exclusive-role`.
- engineering:sentinel-lease — A sentinel's conversation runs under one lease named for the sentinel, and for the
  project as well when its lifetime scope is `project`. The agent's hub credential is tied to the lease's version, so
  losing the lease ends what the agent can do on the hub. Acts outside the hub cannot be refused this way. Serves
  `product:exclusive-role` and `product:turn-at-a-time`.
- engineering:chunk-claims-unchanged — Chunk claims keep their own lease and fencing, and do not move to the general
  one. Serves `product:exclusive-role`.
- engineering:session-settings-shared — A sentinel's settings are the keys of a graph's `sessions:` entry, `model`,
  `effort`, `rotate`, `compaction_window`, and `harnesses`, read by one definition and one parser, so the two cannot
  drift. `epic:worker-profiles` names a bundle of the same keys. Serves `product:inline-settings` and
  `product:bounded-conversation`.
- engineering:turn-commit — The runner drives a sentinel turn by turn rather than letting the harness run free, and
  commits each turn to the hub before starting the next. Serves `product:every-turn-recorded`.
- engineering:sentinel-binding — A `[[runner]]` in the host file carries which sentinels it serves as a key beside
  `projects`, with no workspace, stored and changed like the runner's other settings. Each entry names the tenant, a
  project, or all projects, and whether its sentinels count toward `agents`. Serves `product:runner-volunteers` and
  `product:runner-limits`.
- engineering:sentinel-throttle — The gate asked before a chunk's agent step, the subscription floor and then the
  runner's throttles, is asked before taking a sentinel's lease and before each wake in its queue. A decline releases
  the lease, whatever `on_decline` says, since a sentinel holds no environment worth keeping. Serves
  `product:runner-limits`.
- engineering:empty-workdir — A sentinel's session starts in an empty directory made for the conversation and removed
  after it, with no environment claimed. Serves `product:no-workspace`.
- engineering:definition-parser — The board's form, the file, and the CLI all pass through one parser and one set of
  checks, with file references inlined as a graph's prompts are when it is minted. Serves `product:definition-file`.
- engineering:wake-queue — Wakes are queued per sentinel and scope and drained by the holder of its lease. A wake leaves
  the queue when a conversation takes it, and is never delivered twice. Serves `product:event-time-limit` and
  `product:turn-at-a-time`.
- engineering:wake-recorded — A wake is written in the same transaction as the fact that causes it, never read off the
  live event stream, which keeps only recent frames in memory. Serves `product:wake-react-stop`.
- engineering:sentinel-tools — The harness refuses a sentinel every tool but the blizzard CLI and web lookup, under
  every value of the runner's `autonomy`. Serves `product:sentinel-tools`.

## Open questions

- **Engineering:** Whether the turn driver the OpenCode 2 binding already uses generalizes to driving every harness one
  turn at a time, or whether some harness cannot be driven that way.
- **Engineering:** How each harness is held to one command, since the blizzard CLI is run through a shell.
- **Engineering:** Whether an interval wake rides `epic:cadence`'s scheduling or needs its own.
