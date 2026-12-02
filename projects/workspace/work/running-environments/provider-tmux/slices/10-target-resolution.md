---
name: target-resolution
external: github:paul-gross/winter#456
depends-on:
  - tmux-client
---

# What a target or pattern list selects in a scope

Adds `Selected` and Target resolution of [sessions-and-launch.md](../spec/sessions-and-launch.md): a `Target` of `up`,
`down`, or `status`, and the pattern lists of `restart` and `logs`, become exact declared names in their scopes before
any action touches tmux. Delivers the tmux part of `product:precise-service-selection` and the glob bullet of
`product:tmux-owned-recovery`. Expanding a scope glob over this workspace's owned feature sessions alone, and resolving
each pattern against its own scope's list, are registered deviations under
`decision:running-environments/provider-tmux/recovery-identity`; `up` adding the transitive local `depends_on` is
`decision:running-environments/provider-tmux/session-reconciliation`'s. Globs are the fnmatchcase of
[provider-contract.md](../../../../delivered/running-environments/service-orchestration/spec/provider-contract.md),
Selection.

## Change

- `up` and `down`: an absent service or `*` is `Whole`; a glob selects the declared names it matches, in declaration
  order; none fails "pattern '<scope>/<glob>' matched no services" before any tmux call. `up` adds, transitively, every
  service a selected one names locally in `depends_on`. `Services` naming every declared service is `Whole`.
- `status`: an absent service counts as `*`; otherwise as `up` and `down`, without the dependencies.
- `restart` and `logs`: `workspace` selects the workspace scope; a scope glob selects the scopes of the `Owned` feature
  sessions of this workspace named `<prefix>-<scope>`, in `list-sessions` order, never `workspace`; a literal selects
  that scope. Each candidate scope gets the declared names its service segment matches, each once; scopes keep their
  first-selected order, `workspace` first for `restart`. Any pattern selecting nothing is one failure naming every such
  pattern, and nothing is read.
- `Selected` and the two resolutions are in `services/tmux/selection.rs`, `pub`, and re-exported by name from `lib.rs`
  as sessions-and-launch.md, Visibility, gives, permanently, `Selected` as `TmuxSelected`.

## Acceptance

- Unit tests: `api*` over `[api, api-worker, web]` selects `api` and `api-worker`; `*` is `Whole`; `x*` fails naming
  `alpha/x*`, and the recording shows no tmux call.
- A unit test: `up` of `web`, where `web` names `api` and `api` names `db`, over `[db, api, web, docs]`, selects `db`,
  `api`, and `web` in that order; over `[db, api, web]` it is `Whole`. A `depends_on` of `other/x` adds nothing.
- Unit tests of a scope glob: with owned sessions `winter-alpha` and `winter-beta`, another workspace's `winter-gamma`,
  and an unmarked `winter-delta`, `*/api` selects `alpha` and `beta` alone.
- Unit tests: `restart alpha/api workspace/db` orders `workspace` first; `restart alpha/nope beta/x` is one failure
  naming both patterns.
- `cargo dev gate slice` exits 0.
