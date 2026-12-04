---
name: dependency-waits
external: github:paul-gross/winter#458
depends-on:
  - up
  - epic:parallel-workspaces/nested-workspaces
---

# Waiting for each dependency before a service is sent

Adds Dependencies of [sessions-and-launch.md](../spec/sessions-and-launch.md) to step 9 of `up`: each `depends_on` entry
is polled with `winter service status <pattern> --json` until it is ready or its deadline passes. The poll runs as
`Program::Winter`, which `epic:parallel-workspaces/nested-workspaces` adds
([invocation.md](../../../../delivered/parallel-workspaces/nested-workspaces/spec/invocation.md)). Delivers the
cross-provider readiness, explicit cross-scope topology, and dependency-timeout bullets of
`product:tmux-launch-behavior`; under `engineering:tmux-capture-boundaries`, an interrupt kills the poll child and
nothing else.

## Change

- Per service, each entry in declared order: the pattern is the entry when it holds `/`, else `<scope>/<entry>`; one
  notice "waiting for dependency <pattern>"; a deadline of now plus the budget, or 120 s when the budget is zero.
- The poll: `["service", "status", <pattern>, "--json"]`, cwd the root, stdin null, env `B`, output captured,
  `Group::Shared` with `call.interrupts`; at least one poll, then one per 1.0 s through `call.host.sleep`. Ready is
  health `healthy`, or health `unknown` with state `running`, in the `services[]` entry whose env and name match the
  pattern. A non-zero exit, a stdout that is no status document, or no matching entry is not ready.
- A poll that cannot be started fails at once, naming `winter` and the pattern.
- At the deadline, `up` fails naming the waiting service, the dependency, the services already sent, and those not sent;
  nothing is torn down.
- `up` defers interrupts around each poll only; an interrupt pending after a poll returns at once, and the dispatch ends
  the invocation.

## Acceptance

- Unit tests over a recording `RunPrograms` and the in-memory host of `epic:running-environments/service-orchestration`
  and its fake clock: a dependency healthy on the second poll is followed by its dependent's `send`, with one 1.0 s
  sleep between the polls.
- Unit tests of readiness: `unknown` and `running` is ready; `unknown` and `stopped`, exit 1, and unparseable stdout are
  not.
- Unit tests: with a 2 s budget and no ready answer, `up` fails naming the service, the dependency, and the sent and
  unsent services, and records no kill or terminate; a zero budget sets a 120 s deadline.
- Unit tests: `workspace/db` from a feature service is polled as given; no `winter` on `PATH` fails at once naming the
  pattern; an interrupt pending after a poll returns without another `send`.
- `cargo dev gate slice` exits 0.
