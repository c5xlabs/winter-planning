---
name: home-tail-join
external: github:paul-gross/winter#728
depends-on:
  - epic:agent-ready-operation/extension-management
code:
  - winter-workspace/crates/core/src/config_model/space.rs::expand
---

# A `~` path's tail joins under the home whatever slashes lead it

Changes `config_model::space_dir`'s expansion of a leading `~` or `~user`, as [spec.md](../spec.md), Domain, gives the
shared edit: the tail after the name drops its leading `/`s before it is joined to the home, so `~//x` names `<home>/x`,
as the reference tool's `expanduser` gives it. Delivers the `~`-relative half of the second bullet of
`product:artifact-location-overrides` under `decision:visible-gap-policy`. The exclude lines of
[exclude-lines.md](../../../../delivered/agent-ready-operation/extension-management/spec/exclude-lines.md) read the same
`space_dir`, so they gain the same parity; an unknown `~user` keeps its registered handling there.

## Change

- `expand` strips every leading `/` from the tail before `home.join`; a tail that is empty after the strip answers the
  home itself.
- Nothing else of `space_dir` changes: an unknown home, an absolute value, and a relative value resolve as before.

## Acceptance

- Unit tests of `space_dir` (`workspace:unit-test`): `root = "~//art"` gives `<own home>/art/scores`;
  `kinds.scores = "~bob//x"` gives `<bob's home>/x`; `kinds.scores = "~//"` gives `<own home>`; `"~/x"`, `"~"`,
  `"/abs"`, `"rel"`, and `"~nobody/x"` with `nobody` unknown give what they gave before.
- A unit test of the exclude lines: with the own home at the workspace root, `[space] root = "~//art"` and an extension
  manifest's `[excludes] space_kinds = ["k"]` give the exclude line `/art/k/`, as `~/art` does; before the change
  `~//art` is `/art`, outside the root, and gives no line. The existing exclude-line tests pass unchanged.
- `cargo dev gate slice` exits 0 (`workspace:slice-gate`).

## Out of scope

- The lexical form of the printed path and the `space` command: `space-command`.
