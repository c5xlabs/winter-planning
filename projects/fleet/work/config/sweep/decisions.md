# Sweep decisions

## The hub's node defaults are pass settings (decision:config/sweep/hub-defaults-pass)

**Decider:** engineering

`node_defaults.bounce_cap` is a `pass` key, although `epic:config/runtime` agreed `session` for `DEFAULT_BOUNCE_CAP`.
The hub has no session lifetime and refuses `session` keys as settings, and a bounce cap is read fresh at each bounce,
so `pass` is the lifetime the hub can give it. The other hub `node_defaults` keys are `pass` for the same reason.

## A worker past its time limit fails its attempt (decision:config/sweep/time-limit-spends-retry)

**Decider:** engineering

A worker that runs past its node's time limit fails its attempt the way a stalled worker does: the lease closes
`reaped`, a retry is spent, and the chunk escalates as `retries-exhausted` once the budget is gone. Escalating at once
was rejected because a fresh session is as likely to finish a run that went long as one that stalled, and the retry
budget already bounds the cost.

## Where each knob is set (decision:config/sweep/constant-owners)

**Decider:** product

Each knob is set at the level [spec/inventory.md](./spec/inventory.md) gives it: the hub, a host, a workspace, a
subscription, a runner, a harness, a graph node, a repository, a forge, or a work source. A knob sits at the narrowest
level whose right value can differ from its neighbours', so a slow forge, a repository with no CI, or a long-running
graph step gets its own value without moving everyone else's. The runner offline cutoff is promoted by
`epic:advanced-mocking` (`decision:advanced-mocking/offline-cutoff-setting`).

## Hub settings a runner follows (decision:config/sweep/hub-settings-runners-follow)

**Decider:** product

A setting made on the hub that runners fetch and follow is its own epic, `epic:config/shared-settings`, because it needs
plumbing this sweep does not otherwise build. Here each side of a pair whose hub and runner values only work together
([spec/inventory.md](./spec/inventory.md) §Hub and runner values that depend on each other) gets its own setting, and
each one's account states the rule it must keep with the other side.

## Reach into the harness adapters (decision:config/sweep/adapter-reach)

**Decider:** product

The inventory takes in every number blizzard chose inside the harness adapters: its waits, timeouts, polls, and read
limits, and the model it falls back to. Only numbers that must match a harness's own behaviour stay in code, because
moving one would make blizzard misread the harness: Claude Code's heartbeat period, the harness versions blizzard
admits, the error codes and messages it reads for overload and usage limits, the OpenCode compaction reserve, and the
Anthropic credential renewal lead. The harness's own settings stay with the harness.

## A run's configuration is not recorded (decision:config/sweep/run-config-recorded)

**Decider:** product

A run does not record the settings it used, because no one needs to look back at them, and a setting that must not
change under a running worker already says so through its lifetime, so the worker keeps the value it started with.
