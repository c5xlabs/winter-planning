---
name: restart-action
external: github:paul-gross/winter#491
depends-on:
  - declaration-loader
  - socket-and-lock
  - supervisor-calls
---

# `restart`: checked operands, scope by scope

Adds the provider's `restart` of [lifecycle-and-recovery.md](../spec/lifecycle-and-recovery.md), Restart, with its
pattern parse, through the lock-or-warn entry of `socket-and-lock` for Unlocked actions. `ServiceProvider::restart`
calls it. Delivers the partial-restart bullet of `product:process-compose-recovery`, the wildcard-scope bullet of
`product:process-compose-feature-limits`, and the `restart` half of `product:precise-service-selection` and
`product:service-control-outcomes`, under
`decision:running-environments/provider-process-compose/reference-corrections`, which registers that every operand is
checked before any restart.

## Change

- `lifecycle::parse_pattern` reads a bare `<scope>` and `<scope>/` as `<scope>/*`; a scope segment empty or holding `*`,
  `?`, or `[` is `ScopeNotConcrete`. Every pattern is parsed before any call.
- `lifecycle::restart(call, patterns)`: the presence check; the declarations load; for every scope the declared names
  any of its globs match, a scope with none being `RestartNoMatch` before any lock or restart.
- Then per scope, in first-seen order: no root and no socket file is `NothingToRestart`; otherwise `lock_or_unlocked`;
  an instance not `Live` is `NothingToRestart`, `Malformed` being `PcFailure::Malformed`; the resolved names the
  instance lists, in list order, each get `process restart`, none being `RestartNoMatch`. The first failure ends the
  action.
- Every call carries `CallEnvironment::Base`; `restart` renders nothing and claims no readiness.
- `PcFailure` gains `ScopeNotConcrete`, `NothingToRestart` naming `winter service up <scope>`, and `RestartNoMatch`, and
  `Declarations` and `Malformed` where it lacks them, with `Declarations`' payloads `pub` and re-exported as
  `fresh-start` gives them.

## Acceptance

- Unit tests through `ServiceProvider` with a recording program port: `restart beta/api alpha/nosuch` is
  `RestartNoMatch` with no restart call made; `restart */api` and `restart /api` are `ScopeNotConcrete` with no call;
  `restart alpha` restarts every declared name the instance lists and no undeclared one.
- Unit tests: an absent instance is `NothingToRestart` naming `winter service up alpha`; two scopes restart in the order
  first given; a failed restart in the first scope leaves the second untouched; a stale `WINTER_ENV` in the snapshot
  does not reach a restart call; a scope whose root is gone and whose fallback socket exists writes the unlocked
  warning.
- `cargo dev gate slice` exits 0.
