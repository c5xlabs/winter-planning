# Fleet CLI compatibility checks

For `epic:fleet-cli-parity`.

## Verification prerequisites (engineering:verification-prerequisites)

Under `decision:fleet-cli-parity/verification-authority`, each method must be executable and registered before use. It
counts as evidence only after it accepts a passing case and rejects a deliberate failure.

Acceptance:

- The `fleet-cli` scope in `blizzard-context/verification/blizzard.md` lists each method's exact Blizzard-root command
  and links through `verification/blizzard/commands.md` to its setup, expected results and coverage limits.
- `fleet-cli:bootstrap` runs `cargo test --workspace --all-targets`. It proves only that the targets build and the
  available tests pass.
- `fleet-cli:slice` and `fleet-cli:full` run the respective commands in `engineering:command-evidence`. A missing
  required check fails the command. The method instructions include disposable fixture setup and a manual exercise for
  each role both directly and through the launcher.
- Once all checks run, require `./scripts/fleet-cli-check full` on every PR in `.github/workflows/gate.yml`, job
  `repo-checks`. Keep the required name `gate / spec drift + change notes + flag lifecycle + dprint`. Provision the
  pinned toolchain and fixtures. Cover each production path in the change that introduces it.
- Run the same command unconditionally in `scripts/ci-gate.sh` for `mise run gate`. Update the `blizzard:gate` detail in
  `blizzard-context/verification/blizzard/commands/packaging.md`. In an isolated copy, break one covered Rust path and
  verify that both the CI step and `mise run gate` fail on that check. Restore it and verify both pass.

## Independent role builds (engineering:role-builds)

Each Rust role builds from its own Python-generated OpenAPI document and the shared Rust library. This serves
`product:existing-callers` under `engineering:cli-runtime-baseline`.

Acceptance:

- `fleet-cli:bootstrap` builds both roles. A locked build of either package alone requires neither the other API
  document nor Python to generate its client.
- Clean generation twice from the same inputs produces identical bindings. A changed bound operation or reachable schema
  invalidates the build output. Check operation keys, generated signatures and wire fixtures for drift.
- Install each packaged role alone in a disposable cache. Exercise the existing Winter launcher with an exact pin and a
  user default, then run the binary directly without a workspace, Python or the other binary. Cover help, version, bare
  role, stdin, spaces, empty arguments, `--`, native paths, cwd, inherited environment, terminal signals and exit
  propagation. A mismatched manifest or missing executable reaches no service.
- For both roles, check usage prefixes before comparison normalization in root help, nested help and usage errors. With
  `WINTER_INVOKED_AS=team tools`, expect `team tools` directly and `winter <role>` through the launcher. With it unset
  or empty, expect `winter-<role>` directly. In every case verify identical role `--version` output and use a child
  probe to confirm the variable is absent while an unrelated environment entry survives.
- Final CLI acceptance proves packaging on the host only. Before release, release engineering runs each packaged role on
  all four shared baselines: static musl Linux and minimum supported macOS, each on x86_64 and aarch64.

## Differential coverage (engineering:command-evidence)

Run the reference and candidate against equivalent isolated inputs and compare observable results for
`product:agent-results` and `product:role-boundaries`. Keep the cases independent of the client implementation.

Acceptance:

- At every checkpoint and final acceptance, reconcile the entire reference inventory against the
  [command scope](spec/commands.md#data) by set equality for registered paths, hidden aliases, grammar and exclusions.
  Unknown paths, unexpected registrations, unclassified drift and duplicate ownership fail the check.
- Record implementation and case coverage separately. Add each command and its cases together. Fail on missing cases for
  any implemented command or enabled alias, removal of prior coverage or an implemented command marked pending.
- For each implemented leaf, cover each supported output mode, applicable usage errors, and each distinct request
  branch. Include refusals, invalid success, disconnects and compatibility inputs where applicable. Exercise enabled
  aliases and implemented hidden leaves directly. Check excluded spellings against Rust alone with no service or process
  access.
- From Blizzard root `./scripts/fleet-cli-check slice` builds, lints, runs unit checks and compares affected cases.
  Shared changes select both roles. Missing or uncertain selection widens coverage; empty selection cannot pass.
- `./scripts/fleet-cli-check full` runs all build, formatting, lint, unit, generation, inventory, differential,
  packaging, launcher and isolated service checks.
- Keep scripted peers in `tests/fleet-cli`. Run daemon acceptance through Playwright Test under `tests/service/`,
  including full-stack pairings under `tests/service/fleet/`, with the isolated mock-fleet fixtures.
- At each development checkpoint, run `full` and independent acceptance on the explicitly implemented inventory,
  initially Hub status and Runner start. Run all negative exclusions and applicable service scenarios. Report pending
  paths by name without requiring their implementation, and list scenarios awaiting pending commands.
- Final acceptance requires zero pending paths or scenarios, all 195 Hub and 60 Runner paths, 58 alias spellings, 22
  negative exclusions and all four agent flow pairings including refusal paths.
- The first cross-role cases include paginated Hub status and Runner start over socket and TCP, including failed
  selection, retained Hub pause and a lost write reply.
- Run the [agent flow](spec/commands.md#flows) on disposable services for all four reference/Rust operator and worker
  pairings. Correlate the claimed chunk and runner, parked question and resumed session, staged and published output,
  Runner's lease acknowledgement and Hub's terminal transition. Fail on a missing handoff or timeout.
- Refuse each write separately. Check the streams and exit, absence of the refused effect and no dependent action by the
  caller. A refused claim starts no worker on that runner; a refused answer leaves the question open. A skipped
  completion report cannot pass on exit code alone.
