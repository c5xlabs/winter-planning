---
name: ownership
external: github:paul-gross/winter#419
depends-on:
  - dispatch
---

# Ownership across two or more providers

Adds `DispatchError::Collision` and `ProviderIndex::collision` of [provider-contract.md](../spec/provider-contract.md),
Ownership, and wires Ownership into the dispatch over the index the caller hands it, with the two-provider rows of
Fan-out's cells: with two or more active providers, each provider's `declared` is read once per command, in provider
order, before any action; a name two providers declare is `DispatchError::Collision` naming the service and both
providers, and no provider action is called; a provider whose `declared` fails is warned about and owns nothing, yet
keeps a cell for every selected scope on `down`. Delivers the multi-provider ownership bullet of
`product:precise-service-selection` and both bullets of `product:service-declaration-continuity`, under
`decision:running-environments/service-orchestration/failed-load-ownership`, a registered deviation.

## Change

- `collision` answers `DispatchError::Collision` for the first name two providers declare, in provider order, then
  declaration order; its text names the service and both providers.
- With two or more active providers the dispatch routes by the index, before any action, and refuses with `collision`'s
  error; with one active provider it ignores the index for ownership, which owns every service.
- A provider whose index entry failed owns nothing for the command; its warning was written once, by `declared_index`,
  and the dispatch writes none. It still gets a cell for every selected scope on `Verb::Down`, so its own load failure
  is that call's failure.
- `DispatchError` gains `Collision`, re-exported on its existing `lib.rs` line.
- Cells: a provider gets an env cell only when it owns `Env` services and the workspace cell only when it owns
  `Workspace` services; when every pattern names a service, also only when one of its services matches a pattern
  segment-wise.
- Within one scope, providers are in provider order; the scope's environment is still computed once and shared by every
  provider's calls.

## Acceptance

- Unit tests over two test implementations, docker declaring `Workspace` `db` and tmux declaring `Env` `api`: `up alpha`
  calls tmux `alpha` alone; `up workspace` calls docker `workspace` alone; `up alpha/api` calls tmux alone;
  `up alpha/db` is `NoCell`.
- A unit test: both declaring `Env` `api` is `Collision` naming `api`, docker, and tmux, and no `up` or `down` is
  recorded.
- Unit tests: tmux's `declared` failing writes one warning naming tmux; `up alpha` makes no tmux call; `down alpha`
  makes a tmux call and its failure is that cell's `Failed`.
- A unit test: with docker and tmux each owning `Env` services, `down alpha` calls docker then tmux, and `compute` runs
  once for `alpha`.
- A unit test: with one active provider and an index read `WhenSeveral`, no `declared` call is recorded by `up` or
  `down`.
- Unit tests of `collision`: it names the first shared name in provider order, then declaration order, and is `None`
  when names are distinct or an entry is unread.
- A unit test: one index handed to `dispatch` twice writes its failed-`declared` warning once, at `declared_index`.
- `cargo dev gate slice` exits 0.
