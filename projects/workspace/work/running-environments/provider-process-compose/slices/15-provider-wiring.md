---
name: provider-wiring
external: github:paul-gross/winter#495
depends-on:
  - live-update
  - startup-wait
  - down-action
  - restart-action
  - status-action
  - log-follow
  - doctor-checks
  - epic:running-environments/service-orchestration
---

# The process-compose entry in `builtin()`

Adds `ProcessCompose` to `services::builtin()` of
[provider-contract.md](../../../../delivered/running-environments/service-orchestration/spec/provider-contract.md),
Provider set, so Activation reaches it whenever `<root>/.winter/config/service-process-compose/config.toml` exists, and
proves each action end to end through the `service` commands. Every method is wired by an earlier slice, under
`decision:running-environments/service-orchestration/provider-landing`. Delivers the no-Python bullet of
`product:process-compose-instances` through the binary, and `engineering:service-provider-conformance` for this
provider.

## Change

- `services::builtin()` gains `Box::new(ProcessCompose::default())` in provider order, after docker and before tmux, as
  provider-contract.md, Provider set, has each provider epic add its own entry. Each call answers a fresh value.
- `context/standards/testing.md` of `winter-workspace`, What a test never does, gains a narrow exception: a provider
  component test over the OS host may list `/proc` and read `/proc/<pid>/cmdline` and `/proc/<pid>/stat`, read-only, as
  Daemon identity's scan does after Launch, and sends no signal; instances.md, Daemon identity, records it. No assertion
  depends on what the scan finds there: the identity record is unit-tested in `stale-recovery`.
- No other production code changes.

## Acceptance

- Component tests in an isolated tree, its snapshot's `PATH` set to the tree's `bin/` and the base directories with
  `PinnedEnv::set`, with a stand-in `process-compose` in `bin/` that records its calls under `calls/` and answers
  `process list` from a file the test writes:
  - `winter service up alpha/api` with `.winter/config/service-process-compose/config.toml` present writes
    `alpha/.winter/process-compose/config.json` and makes the version, launch, and update calls;
  - `winter service status --json` prints the mapped document;
  - `winter service restart alpha/api` makes one `process restart api` call;
  - `winter service down alpha` makes the `down` call and removes the socket file and `state.json`;
  - `winter service logs alpha/api` prints the log file's lines;
  - `winter service catalog` lists `workspace/<name>` and `*/<name>`.
- A component test: without `config.toml`, no `service` command calls the stand-in.
- `cargo dev gate slice` exits 0.

## Out of scope

- How `winter doctor` collects the check: provider-contract.md, Doctor, and
  `epic:agent-ready-operation/workspace-diagnostics`.
- The service stop of `ws destroy`, which calls this provider's whole-scope `down` and then removes what `env_state`
  answers: `epic:running-environments/resource-provisioning`.
