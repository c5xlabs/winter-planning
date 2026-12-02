---
name: service-restart-command
external: github:paul-gross/winter#425
depends-on:
  - ownership
  - os-provider-host
  - service-status-command
---

# The `service restart` command and pattern routing

Adds `service restart PATTERNS...`, its row of command-surface.md, with Restart routing of
[provider-contract.md](../spec/provider-contract.md): no cells, each provider called at most once with every pattern
routed to it as given, every pattern checked before any call, and no scope environment computed. The routing of patterns
to the providers that own a matching service is the one `service-logs-backlog` reuses. Delivers the restart bullets of
`product:service-control-outcomes` and the invalid-operand bullet of `product:precise-service-selection`.

## Change

- `services/route.rs` holds `Routed`, `Routing`, and `route`, and `services/restart.rs` holds `RestartCall`,
  `Restarted`, and `restart`, as provider-contract.md gives them; `lib.rs` gains
  `pub use services::route::{Routed, Routing, route};` and
  `pub use services::restart::{RestartCall, Restarted, restart as service_restart};`, permanent. `structure.md` gains
  both rows. The logs entry calls `route` too, so no command file calls another.
- `crates/core/src/commands/service/restart.rs` registers `restart` with required `PATTERNS`; its one domain call is
  `service_restart`, which runs `active`, builds the index once with `ReadDeclared::WhenSeveral`, routes, calls, and
  writes every diagnostic; the command file maps the answer to a `Termination`.
- With two or more providers, routing reads the index: a name two providers declare gives the `Collision` diagnostic,
  exit 1, and no call; a failed `declared` gives the index's one warning, and that provider owns nothing, so it is
  routed no pattern.
- Scope check: a pattern's scope segment, the whole token when bare, is `workspace`, `*`, or matches an env scope of
  Fan-out as a glob in either direction; a literal naming a directory `<root>/<name>` the registry does not record
  passes, as it gets a cell. One provider: any failing pattern gives one diagnostic naming each, exit 1, and no call;
  otherwise one call with every pattern in the given order.
- Two or more: a pattern matches a service segment-wise, each segment a glob in either direction, `workspace` only
  exactly, a bare pattern as `<scope>/*`; each provider is routed the patterns that match a service it owns, in the
  given order, each once. A pattern failing the scope check, or a `<scope>/<service>` matching no owned service, gives
  one diagnostic naming each, exit 1, and no call. A provider routed nothing is not called; the others are called in
  provider order whatever the earlier ones returned.
- Each failure gives the Fan-out diagnostic; the exit is the first failure's code. An interrupt: the running call
  returns, no later provider is called, `Termination::Aborted { interrupted: true }`.
- `restart` passes no scope values; `crates/core/topics/service/restart.md`, listed in `service.md`, says that a restart
  does not reload runtime values unless the provider runs `winter env SCOPE --resolve`, and verifies no readiness.

## Acceptance

- Component tests through `InProcess`: `service restart` with no pattern exits 2; over no provider configuration it
  exits 1 naming the three paths.
- Unit tests over one test implementation: `restart alpha/api 'b*'` makes one call with both patterns in order;
  `restart ghost/api` gives one diagnostic naming it and records no call; no `compute` runs.
- Unit tests over two: docker owning `workspace/db` and tmux `*/api`: `restart alpha/api workspace/db` routes
  `alpha/api` to tmux and `workspace/db` to docker; `restart alpha/nope` is refused before any call; a failing docker
  call still calls tmux, and the exit is docker's code.
- Unit tests over two: both declaring `Env` `api` gives the collision diagnostic and records no `restart`; tmux's
  `declared` failing writes its one warning, and `restart alpha/api` is then refused as matching no owned service.
- A unit test: `restart gamma/api`, `<root>/gamma` an unrecorded directory, passes the scope check and makes the call.
- A unit test: an interrupt noted during the first provider's call leaves the second uncalled and ends aborted.
- The topic coverage test passes with `service/restart`.
- `cargo dev gate slice` exits 0.
