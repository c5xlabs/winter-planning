# Executable contribution engineering requirements

For `epic:agent-ready-operation/executable-extensions`.

## What already holds

`engineering:external-code-boundary` excludes in-process extension imports and first-party Python delegation.
`engineering:process-execution` supplies argument-vector and explicit-shell rules; `engineering:observability-isolation`
constrains tracing and secret handling. No extension supplies a service provider (`decision:builtin-service-providers`)
or a provision handler (`decision:workspace-provision-handlers`), so the executable contributions here are hooks and
checks.

## External participation (engineering:external-participation)

Executable contributions cross a subprocess boundary using serializable context and results, not host-language objects,
mutable domain references, or UI callbacks, in the manifest format
`decision:agent-ready-operation/executable-extensions/protocol-integration` keeps; no production API shape is selected
here. Serves `product:read-without-execution`.

## Execution authority (engineering:invocation-authority)

Every executable contribution has explicit cwd, environment inheritance, stdin, interaction, and process-tree cleanup
policies, and no deadline or output limit of Workspace's own, under
`decision:agent-ready-operation/executable-extensions/execution-policy`. Every child starts from a copy of the binary's
own environment, so a managed variable the caller already set, such as an ambient `WINTER_ENV`, reaches a
workspace-scope invocation as in the reference tool; execution failure cannot contaminate the structured result channel.
Serves `product:controlled-execution`.

Acceptance:

- Escaping or symlink-redirected executable paths are refused before launch according to the declared trust boundary.
- An invalid response record is reported as an invalid response, never read as a partial result.
- Tests inject ambient feature-scope variables into workspace-scope invocations and verify they pass through unchanged.

## Hook prerequisites and repeatability (engineering:hook-phase-accounting)

Hook dispatch reports each hook's result alongside, not in place of, structural and provisioning results; no
prerequisite is recorded or checked, as in the reference tool. Automatic retries are prohibited until the hook's
repeatability contract permits them, and strict teardown cannot erase already-completed earlier effects from its report.
Serves `product:lifecycle-contributions`.

Its `on_env_destroy` phase reads `Options.strict` of
[destroy.md](../../../delivered/parallel-workspaces/environment-lifecycle/spec/destroy.md), Domain, which
`epic:running-environments/resource-provisioning` registers with `--strict`.

Acceptance:

- With `--strict`, a failed `on_env_destroy` hook ends the target with `StrictAbort` naming the hook phase and keeps the
  env's worktrees; without it, the failure is reported and the teardown continues.

## Program calls in recorded scenarios (engineering:program-call-capture)

A recorded scenario whose command starts another program replaces that program with a recording stub, and replay
compares the calls the stub received with the reference tool's. The harness is built to the `[[stub]]` table and Program
calls of [scenario-format.md](../../../delivered/rust-adoption/parity-validation/spec/scenario-format.md) and the
`Calls` row of [record-and-replay.md](../../../delivered/rust-adoption/parity-validation/spec/record-and-replay.md),
under `decision:rust-adoption/parity-validation/program-capture-placement`, before the first command of this epic that
starts a program. A script seam starts its declared script by its absolute resolved path, which no `PATH` stub
intercepts, so a scenario captures it with a fixture script that execs a `[[stub]]` program: the record holds the
script's working directory and environment, and not its argv[0]. Serves `product:controlled-execution`.

Acceptance:

- Where the invocation hands work to another program, the record also stores the argument vector, working directory, and
  contract environment variables each such program received.
- Where a command hands work to another program, replay fails on a different argument vector, working directory, or
  contract environment variable given to that program.
