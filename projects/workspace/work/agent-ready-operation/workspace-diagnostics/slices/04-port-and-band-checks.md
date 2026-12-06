---
name: port-and-band-checks
external: github:paul-gross/winter#710
depends-on:
  - doctor-run
  - doctor-command
  - epic:parallel-workspaces/environment-lifecycle
---

# Port and env-band checks: the port invariant, registry drift, and dormant env bands

Adds `doctor::envs::port` and `doctor::envs::env_bands` and calls them as steps 2 and 3 of `run`, between `core` and the
probes. Builds [core-checks.md](../spec/core-checks.md), Port and Env bands, over the `Registry` and `env_dirs` of
`doctor-run`. Delivers the `port` and `env-vars` sources of the first bullet of `product:workspace-health-inventory`,
and their part of `engineering:health-result-isolation` and `engineering:builtin-diagnostic-authority`. The index bands
are the environment registry's. A `Registry` or `env_dirs` that is `Err` is a registered deviation of
`decision:reference-crashes`, or of `decision:parallel-workspaces/workspace-configuration/state-read-failures` for a
state file that does not parse.

## Change

- `run` passes its `_dirs` binding to `port` and `env_bands` and drops the underscore.
- `port` answers `port config invariant`, always one `pass` with message
  `envs_per_workspace=<n> >= len(env_aliases)+2=<a+2>`; the reference's `fail` row is not built, since the load refuses
  `n < a + 2`.
- `port` then answers one `registry drift` `fail` when `Registry` is `Err`, with the `ConfigError` as message, or when
  `env_dirs` is `Err`, with `cannot list <root>: <cause>`, and nothing more. Otherwise it runs passes (a) to (d) of
  Registry drift, each hit one `warn` named `registry: <name>` with that pass's message and remediation, and gives one
  `pass` named `registry drift` with `<registry.len()> registered, <dirs.len()> on disk — consistent` when nothing is
  hit.
- One name hit by several passes gets one row per pass. A boolean recorded index reads as 1 or 0. An alias recorded off
  its position is no finding.
- `env_bands` answers no row when `config.env.named` is empty. A `Registry` or `env_dirs` that is `Err` gives one
  `env bands` `fail` with the error and no band row. Otherwise each named band, in ascending code point order, that is
  neither an env directory nor a recorded name gives one `warn` named `env band: <name>` with Env bands' message and
  remediation.
- An unknown band is never a `fail`, and no band is compared with `env_aliases`.
- Both read files and the registry alone and write nothing.

## Acceptance

- Unit tests of `port` (`workspace:unit-test`) over `MemoryFiles`, with `env_aliases` of length 2 and
  `envs_per_workspace = 10`: the first row is `port config invariant`, `pass`,
  `envs_per_workspace=10 >= len(env_aliases)+2=4`; a recorded env with no directory gives the stale-entry `warn` and its
  remediation; an env directory not recorded gives the no-registry-entry `warn`; indexes 0, 3, and 11 give the reserved,
  buffer-slot, and out-of-range `warn`s, and -1 the out-of-range one; two names on index 5 give the shared `warn` on the
  later name in code point order, naming the earlier; a name hit by passes (a) and (c) has two rows; a consistent
  registry gives `pass` `registry drift` with its counts.
- Unit tests: a state file that does not parse gives one `registry drift` `fail` with the `ConfigError` and no
  `registry:` row; a `<root>` whose listing fails gives one `registry drift` `fail` `cannot list <root>: <cause>`;
  `true` recorded as an index reads as 1.
- Unit tests of `env_bands`: no `[env.<name>.vars]` gives no row; a band naming an env directory, and one naming only a
  recorded env, give no row; a band naming neither gives the `warn` with its message and remediation; a band named as an
  alias with no directory and no record still warns; with a declared `[env.<name>.vars]` band, a registry or listing
  failure gives one `env bands` `fail` and no band row.
- A unit test of `run`, with a declared `[env.<name>.vars]` band: a state file that does not parse gives the
  `registry drift` and `env bands` `fail`s, and the results of steps 4 to 6 still follow.
- A component test (`workspace:component-test`) of `doctor --json` over a fixture workspace holding an env directory
  whose name is not UTF-8 and a dormant `[env.<name>.vars]` band: its `registry:` `warn` names it lossily, and the
  `port` and `env-vars` rows come after every `core` row and before the `services` row.
- `cargo dev gate slice` exits 0 (`workspace:slice-gate`).
