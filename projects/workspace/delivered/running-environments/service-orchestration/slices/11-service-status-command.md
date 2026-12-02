---
name: service-status-command
external: github:paul-gross/winter#422
depends-on:
  - collect-status
  - os-provider-host
code:
  - winter-workspace/crates/core/src/termination.rs::Termination
---

# The `service status` command

Adds `service status [PATTERNS]... [--json]`, its row of command-surface.md, over `collect_status` of
[provider-contract.md](../spec/provider-contract.md): the merged document printed as the JSON of Provider results with
`--json` and as the text of Provider results without it; one diagnostic per failed status call, naming the provider, the
`Target`, the code, and the message; the first failure's code in cell order as the exit; and an interrupt deferred for
the collection and ended with exit 130 and nothing printed. Delivers the status bullets of
`product:truthful-service-readiness`, the no-provider and old-layout bullets of `product:provider-binding` for `status`,
and the status half of `decision:running-environments/service-orchestration/fan-out-diagnostics`. As the first command,
it lands `builtin` of Provider set, answering no provider until a provider epic's closing slice adds one
(`decision:running-environments/service-orchestration/provider-landing`), and the two `Termination` endings
results-and-exit-codes.md, Domain, leaves to the first command that returns them.

## Change

- `services.rs` gains `builtin`, which answers a fresh, empty `Vec<Box<dyn ServiceProvider>>` on each call.
- `Termination` gains `Provider(u8)`, the provider's code as the exit, and `Interrupted`, exit 130 with nothing written;
  `error_type` answers each variant's name. `ProviderNotStarted` is not added: no provider is an entrypoint that can
  fail to start (Interfaces, Invocation).
- `services/commands.rs` holds `ServiceEnd` and `service_status` of provider-contract.md, Command entries; `lib.rs`
  gains `pub use services::commands::{ServiceEnd, service_status};`, permanent. `service_status` runs `active`, builds
  the index once with `ReadDeclared::WhenSeveral`, calls `collect_status`, and writes the document and every diagnostic
  below.
- `crates/core/src/commands/service/status.rs` builds `DispatchPorts` from its `Context`, its loaded workspace, and one
  `builtin()` call, makes its one domain call, `service_status`, and maps the `ServiceEnd` to a `Termination`: `Refused`
  to `Reported`, `Failed(code)` to `Provider(code)`, `Interrupted`, `BrokenPipe`, and `Success` to themselves.
- No active provider: one diagnostic on stderr naming the three `service-<backend>/config.toml` paths, exit 1, nothing
  on stdout. `DispatchError`: its one diagnostic, exit 1.
- `Ran`: the document on stdout; then, on stderr, one diagnostic per `Failed` or `Scope` cell in cell order; the exit is
  `Termination::Provider` with the first failure's code, a `Scope` cell counting as code 1, else success. A document
  printed with a non-zero exit is known to be incomplete.
- `--json` writes `{"envs": [...]}` with the fields and null rules of Provider results, `state` and `health` as
  lowercase strings. Without it, the text layout of Provider results, through `output::table`, or `no services`.
- The command defers the interrupt around `collect_status`; `interrupted` ends as `Termination::Interrupted` with
  nothing on stdout.
- One renderer in `services` writes the diagnostics the command entries share: a failed or `Scope` cell from its
  `CellOutcome`, no active provider, and a `DispatchError`.
- `crates/core/topics/service/status.md`, and the group topic `crates/core/topics/service.md`, referenced from `root`,
  listing it; each later command slice lists its own command there.

## Acceptance

- Component tests through `InProcess`: with no provider configuration, `service status` exits 1 naming the three paths
  and writes nothing on stdout; with `.winter/config/winter-service-tmux/config.toml` alone, it exits 1 naming both tmux
  paths.
- Unit tests of the rendering over constructed results: the JSON of the spec's example document is that document; a
  service with no ports, handle, log path, or since renders `[]` and nulls; the text of two envs is two header lines
  with `session=-` and `port_base=-` where null, a blank line between, and the six column headers; an empty document is
  `no services`.
- Unit tests of the failure lines: a `Failed` cell names the provider, `alpha/*`, the code, and the message; a `Scope`
  cell names the scope and the `EnvError`; the exit is the first failure's code in cell order.
- A unit test over a test implementation: a collection interrupted is `Termination::Interrupted` and nothing is written
  to stdout.
- A unit test: `Termination::Provider(3)` exits 3, `Termination::Interrupted` exits 130, and each `error_type` is its
  variant's name; `builtin()` is empty on two calls.
- Unit tests of `service_status` over test implementations: a failing cell answers `Failed` with its code and writes its
  one diagnostic; an empty provider list answers `Refused` with one diagnostic; a closed `out` answers `BrokenPipe`.
- The topic coverage test passes with `service/status`.
- `cargo dev gate slice` exits 0.
