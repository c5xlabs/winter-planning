---
name: shared-probes
external: github:paul-gross/winter#762
depends-on:
  - terminal-port
code:
  - winter-workspace/crates/core/src/status.rs::probe
  - winter-workspace/crates/core/src/status.rs::standalone
  - winter-workspace/crates/core/src/status.rs::feature_branch
  - winter-workspace/crates/core/src/status.rs::resolved_layout
  - winter-workspace/crates/core/src/environments.rs::present
  - winter-workspace/crates/core/src/targets.rs::absence
  - winter-workspace/crates/core/src/repository_catalog.rs::list
  - winter-workspace/crates/core/src/services.rs::configuration
  - winter-workspace/crates/core/src/services/tmux/client.rs::TmuxClient
  - winter-workspace/crates/core/src/services/tmux/client.rs::session_name
---

# The probes the overview shares with `ws status` and the tmux provider

Opens the existing readings the overview needs to a worker, which holds no `WriteFiles` and no `Invocation`:
[collection.md](../spec/collection.md), What the library adds, and the rows of its Architecture changes for `status`,
`environments`, `targets`, `repository_catalog`, `services`, and `services/tmux/client`. Serves
`engineering:dashboard-observation-consistency`: the overview calls the same probes `ws status` and the tmux provider
call. Every existing caller keeps its behaviour.

## Change

- `status.rs`: `probe_with` over programs and a tracer, which `probe` delegates to; `followed`, which `feature_branch`
  becomes the first of; `tracked`, which `standalone`'s branch, dirty, ahead, and behind become a call to;
  `resolved_layout` made `pub(crate)`.
- `environments.rs`: `Candidate` and `candidates`, each directory candidate kept with its listing's result, of which
  `present` becomes a filter.
- `targets.rs`: `absence` made `pub(crate)`.
- `repository_catalog.rs`: `implicit`, the product and harness rule `list` applies, which `list` calls.
- `services.rs`: `configured`, true where `configuration` answers `Current` for that backend.
- `services/tmux/client.rs`: `TmuxClient::observer`, which `new` delegates to; `has_session` with its exact `=<name>:`
  target and a timeout, `run_args` taking the call's timeout and every other call passing `None`; `session_name_for`,
  which `session_name` delegates to.
- `structure.md`: the changed visibility and new items in the rows of those modules.
- `configured` and `has_session` have no caller until `overview-collection`; until then they carry the dashboard's
  temporary dead-code allowance of `terminal-port`, named in its `rust.md` paragraph, which `overview-collection`
  removes from them.

## Acceptance

- `workspace:unit-test` and `workspace:component-test`: the existing unit and component tests of `ws status`, the
  repository catalog, environments, targets, services, and the tmux client pass unchanged.
- `workspace:unit-test`: unit tests over a scripted `RunPrograms`: `probe_with` and `probe` answer the same `Probed` for
  the same git answers; `tracked` answers the branch, dirty, ahead, and behind of `standalone`'s row.
- `workspace:unit-test`: a unit test of `followed`: worktrees following `feature/a` (one of them pinned), `feature/a`,
  `feature/b`, and no branch answer `[feature/a, feature/b]`.
- `workspace:unit-test`: unit tests of `candidates` over `MemoryFiles`: a directory holding a project's directory is
  `Ok(true)`, one holding none `Ok(false)`, one whose listing fails `Err`; `present` answers the `Ok(true)` ones by
  ascending index.
- `workspace:unit-test`: unit tests of `implicit`: `<root>/product` a directory gives product;
  `<root>/context/harness/.git` present gives harness; neither gives nothing.
- `workspace:unit-test`: unit tests of `has_session` over a scripted `RunPrograms`: the call is
  `-L winter has-session -t =alpha-one:` with the timeout given; exit 0 is true; exit 1 with `can't find session` and
  with no server running is false; exit 1 with any other stderr is a failure naming the call and that stderr; the
  timeout ending is `tmux -L winter has-session gave no answer within 2 s`.
- `workspace:unit-test`: unit tests of `session_name_for`: a declared `session_prefix` wins over the service prefix;
  with neither set the failure is `session_name`'s.
- `workspace:slice-gate` passes.
