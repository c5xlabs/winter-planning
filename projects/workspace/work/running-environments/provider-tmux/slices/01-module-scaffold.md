---
name: module-scaffold
external: github:paul-gross/winter#447
depends-on:
  - epic:running-environments/service-orchestration
---

# The tmux provider type and its module files

Lands the first step of `decision:running-environments/service-orchestration/provider-landing` for tmux: `Tmux` and its
`ServiceProvider` impl of
[provider-contract.md](../../../../delivered/running-environments/service-orchestration/spec/provider-contract.md),
Domain, with every action not yet built, and the shared edits `context/architecture/changes.md` of `winter-workspace`
requires first of work built as parallel changes: every file of the Files table of
[sessions-and-launch.md](../spec/sessions-and-launch.md), System, declared, present and empty, so each later slice fills
the file it alone owns. Visibility is that of sessions-and-launch.md. `env_state` of
[stop-and-recovery.md](../spec/stop-and-recovery.md), Destroy integration, is pure and lands whole. Serves
`engineering:tmux-native-workflow` under `decision:builtin-service-providers`.

## Change

- `services.rs` declares `tmux`; `services/tmux.rs` declares `declarations`, `client`, `selection`, `launch`, `up`,
  `processes`, `stop`, `restart`, `status`, `logs`, and `doctor`, each a file under `services/tmux/`.
- `services/tmux.rs` holds `pub struct Tmux`, which `lib.rs` re-exports by name; the constants arrive with their first
  reader, `tmux-client`.
- `impl ServiceProvider for Tmux`: `backend` answers `Backend::Tmux`; `env_state(root, env)` answers
  `<root>/<env>/.winter/logs` alone; `declared`, `up`, `down`, `status`, `restart`, and `logs` answer
  `ProviderFailure { exit: 1 }` naming the action; `doctor` answers no check. Each method is one call, so the slice that
  builds a flow changes that method's body alone.
- `context/architecture/structure.md` gains the rows of `services/tmux` and each child, with what each may call.
- `builtin()` does not hold `Tmux`; no command reaches it.

## Acceptance

- Unit tests through `ServiceProvider`: `backend` is `Tmux`; `env_state(root, "alpha")` is `[<root>/alpha/.winter/logs]`
  and never names `<root>/.winter/logs`; each unbuilt action fails with exit 1 and a message naming it; `doctor` answers
  an empty list.
- `cargo dev gate slice` exits 0.

## Out of scope

- Adding `Tmux` to `builtin()`: `tmux-provider`.
