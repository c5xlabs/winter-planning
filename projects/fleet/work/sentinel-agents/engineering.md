# Sentinel agents engineering

Engineering for `epic:sentinel-agents`.

## What already holds

- **Every step trace is keyed by a chunk and its epoch.** The hub and the runner derive the same ids from that key, and
  the runner's span receiver drops any span outside the presenting lease's step. A sentinel has no chunk, so it needs a
  key of its own and a receiver that accepts it. (`epic:tracing/fleet-spans`, `epic:tracing/platform-spans`)

## Brief requirements

- engineering:no-hub-model — The hub schedules sentinel agents and never runs one; every session runs on a volunteered
  runner. Serves `product:runner-volunteers`.
- engineering:named-lease — The hub offers a general lease: a named thing has at most one holder, who takes, renews, and
  releases it, and loses it when it is not renewed in time. Each change of holder raises a version, and a write carrying
  an older one is refused. The lease knows nothing of sentinels; its name is opaque. Serves `product:exclusive-role`.
- engineering:sentinel-lease — A sentinel's conversation runs under one lease named for the sentinel, and for the
  project as well when its lifetime scope is `project`. The agent's hub credential is tied to the lease's version, so
  losing the lease ends what the agent can do on the hub. Acts outside the hub cannot be refused this way. Serves
  `product:exclusive-role`.
- engineering:chunk-claims-unchanged — Chunk claims keep their own lease and fencing, and do not move to the general
  one. Serves `product:exclusive-role`.
- engineering:session-settings-shared — A sentinel's settings are the keys of a graph's `sessions:` entry, `model`,
  `effort`, `rotate`, `compaction_window`, and `harnesses`, read by one definition and one parser, so the two cannot
  drift. `epic:worker-profiles` names a bundle of the same keys. Serves `product:inline-settings` and
  `product:bounded-conversation`.
- engineering:turns-streamed — The runner sends a sentinel's transcript to the hub while it runs, whether or not the
  runner ships chunk transcripts. The harness runs freely and waits for no save. Serves `product:every-turn-recorded`.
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
  the queue when the model's first reply to it arrives, not when its session is launched, and is never delivered twice
  after that. An interval wake replaces one already waiting. Serves `product:event-time-limit` and
  `product:wake-react-stop`.
- engineering:wake-recorded — A wake is written in the same transaction as the fact that causes it, never read off the
  live event stream, which keeps only recent frames in memory. Serves `product:wake-react-stop`.
- engineering:sentinel-tools — The harness refuses a sentinel every tool but the blizzard CLI and web lookup, under
  every value of the runner's `autonomy`. Serves `product:sentinel-tools`.
- engineering:sentinel-cli — Inside a sentinel's session the CLI offers only the hub's commands, for the one hub and
  credential it was given, and takes text from the command or standard input, never from a path. Otherwise an option
  such as `--body-file` would read any file on the machine. Serves `product:sentinel-tools`.
- engineering:wake-trace — A wake's trace and span ids are derived from the wake's id, under a prefix of their own, so
  the hub and the runner fill in one trace with no message between them. The hub tells the root once the wake closes, so
  a lost runner still leaves one, and links it to the step that caused the wake. Serves `product:sentinel-traces`.
- engineering:wake-trace-context — The trace context handed to the CLI is the current wake's, replaced at each wake and
  never fixed for the conversation, and the runner accepts only spans of the wake in hand. Serves
  `product:sentinel-traces`.
- engineering:wake-trace-contract — Sentinel spans join the published trace contract, with the sentinel's name, scope,
  wake kind, and outcome as attributes. Invocations reuse the chunk's invocation span, and tokens and cost sit on the
  root once. Serves `product:sentinel-traces`.

## Open questions

- **Engineering:** How each harness is held to one command, since the blizzard CLI is run through a shell.
- **Engineering:** Whether an interval wake rides `epic:cadence`'s scheduling or needs its own.
