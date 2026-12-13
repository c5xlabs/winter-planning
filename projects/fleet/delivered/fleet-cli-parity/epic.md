---
epic: fleet-cli-parity
refinement: outline
status: delivered
---

# Run existing Fleet agent workflows through Winter

Supports `initiative:rust-hub-cli` and `initiative:rust-runner-cli`. Product requirements are in
[requirements.md](./requirements.md).

## The problem

An agent takes the chunk ID from one command, passes it to another and reacts to the exit status. A renamed field, a
warning on stdout or a retry after a lost reply can break a whole run even when each command works in isolation. Workers
also receive literal Blizzard commands inside assignments that can outlive a client upgrade.

## The outcome

An operator can switch one role at a time. Existing agent workflows can submit work, follow it onto a runner, answer a
question and inspect the resulting artifacts through the running daemons' HTTP interfaces.

## What this epic is not

Daemon lifecycle, initialization, store operations, stopped-host fallbacks, local-only tools and `blizzard dev` are
outside both clients. A bare role shows help. `runner start` only clears a running runner's local pause.
