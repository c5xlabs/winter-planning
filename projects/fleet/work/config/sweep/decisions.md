# Sweep decisions

## Where each knob is set (decision:config/sweep/constant-owners)

**Open.** The level each knob in the inventory is set at: the hub, a host, a workspace, a runner, a harness, a graph
node, a repository, a forge, or a work source. [spec/inventory.md](./spec/inventory.md) proposes one for each. The
runner offline cutoff is already settled as a hub-wide setting by `decision:advanced-mocking/offline-cutoff-setting`. It
blocks `product:constants-promoted`.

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
