---
name: provider-scaffold
external: github:paul-gross/winter#481
depends-on:
  - epic:running-environments/service-orchestration
---

# The process-compose provider value and its module

Adds `ProcessCompose`, the `ServiceProvider` of [instances.md](../spec/instances.md), System, for
`Backend::ProcessCompose`, with `env_state` of [lifecycle-and-recovery.md](../spec/lifecycle-and-recovery.md), Destroy
integration, whole, with the spec's body. Every other method answers a failure until the slice that builds it wires it,
under `decision:running-environments/service-orchestration/provider-landing`. It builds on `ServiceProvider`,
`ProviderInvocation`, and `ProviderFailure` of
[provider-contract.md](../../../../delivered/running-environments/service-orchestration/spec/provider-contract.md),
Domain. No command reaches it until `provider-wiring` adds it to `builtin()`. Shaped by
`engineering:process-compose-native-control`.

## Change

- `services.rs` declares `process_compose`; `services/process_compose.rs` declares the `pub(crate)` submodules
  `declarations`, `config`, `instance`, `lifecycle`, `status`, `logs`, and `doctor` of instances.md, System, each an
  empty file under `services/process_compose/`, so each later slice adds to its own file only what its code reads or
  constructs (instances.md, System, Visibility).
- `process_compose.rs` holds `pub struct ProcessCompose`, `Default`, implementing `ServiceProvider`; `lib.rs` re-exports
  `ProcessCompose` by name and nothing else of the module (instances.md, System, Visibility).
- `backend` answers `Backend::ProcessCompose`. `env_state(root, env)` answers
  `vec![root.join(env).join(".winter/process-compose")]`, never the fallback socket directory.
- Until their slices wire them, `declared`, `up`, `down`, `status`, `restart`, and `logs` answer
  `ProviderFailure { exit: 1 }` naming the action, and `doctor` answers no check.
- `context/architecture/structure.md` of `winter-workspace` gains the row of `services/process_compose` and what it may
  call.

## Acceptance

- Unit tests through `ServiceProvider` with a `ProviderInvocation` over the in-memory host of
  `epic:running-environments/service-orchestration` and a recording program port: `backend` is `ProcessCompose`;
  `env_state(root, "alpha")` is `[<root>/alpha/.winter/process-compose]`; each unbuilt action fails with exit 1 and a
  message naming it, and starts no program; `doctor` answers no check.
- `cargo dev gate slice` exits 0.
