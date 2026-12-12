---
name: wire-fleet-cli-gate
depends-on: []
code:
  - blizzard/scripts/ci-gate.sh::step
---

# Gate the first two Rust Fleet commands

Require [Hub status](../../rust-hub-cli/queue/spec.md#winter-hub-status) and
[Runner start](../../rust-runner-cli/pause/spec.md#winter-runner-start) in the same change that ships them. Their
[runtime flows](../spec/runtime.md#flows) exercise `product:existing-callers`, `product:agent-results` and
`product:role-boundaries`. Under `decision:fleet-cli-parity/verification-authority`,
`engineering:verification-prerequisites` makes the checks for `engineering:role-builds` and
`engineering:command-evidence` part of the change.

## Change

1. In `blizzard`, add `Cargo.toml`, `Cargo.lock` and `rust-toolchain.toml`. Build `projects/{hub-cli,runner-cli}` on
   `projects/fleet-cli-core` per [System](../spec/runtime.md#system). Each role's `build.rs` compiles the shared
   `codegen/` against only its own `openapi/{role}.openapi.json` and adapter bindings. Keep generated code in `OUT_DIR`.
2. Register only these two leaves in the role roots. Bind [handler ports](../spec/runtime.md#handler-ports) to generated
   operations via the shared transport. Apply [input and authority rules](../spec/commands.md#interfaces) before calls
   and the [result boundary](../spec/runtime.md#result-boundary) afterwards. Package each role for the existing
   launcher. Leave the Python clients and daemons in place.
3. Add the [inventory and scripted comparisons](../spec/comparison.md#data) in `tests/fleet-cli/` and
   [Playwright acceptance](../spec/comparison.md#flows) in `tests/service/{hub,runner,fleet}/`. Provide executable
   `slice` and `full` modes in `scripts/fleet-cli-check`. Share one idempotent setup for the pinned launcher and both
   locked clients between `full` and a lazy worker fixture in `tests/harness/runner-world.ts`. Both `test` and
   `runnerTest` inherit it through `fixtures.ts` (`bzh:service-fixtures-only`). Prepare binaries automatically on first
   use, safe across parallel workers; keep homes and state test-local. Discovery needs no binaries.
4. In sibling `blizzard-context`, amend `architecture/system-shape/fleet-wire.md` (`bzh:clients-decode-answers`): retain
   Python's `decode_answer` wrapper and name the generated role decoder as its Rust equivalent for single JSON answers.
   Update detection for both. Register each method before relying on it. Route `verification/blizzard.md` through
   `verification/blizzard/commands.md` to `verification/blizzard/commands/fleet-cli.md` for setup, expected results,
   limits and direct and launched manual exercises. In the `fleet-cli:full` method details, register the clean-runner
   recipe from `upper-tiers.yml` and `isolation-cross-check.yml`, including shard selection, both isolation invocations
   and the workflow's comparison of JSON reports.
5. Supply pinned tools and mock-fleet prerequisites on each fresh Blizzard runner: `gate.yml` → `repo-checks`,
   `upper-tiers.yml` → every `service-playwright` shard and `isolation-cross-check.yml` → `declared` and `raised`
   (required by `release.yml`). Once green, run `full` unconditionally in `repo-checks`. In `scripts/ci-gate.sh`, use
   `step` only to print the heading. Immediately afterward, run `./scripts/fleet-cli-check full` unconditionally as a
   separate command and propagate any nonzero exit status. Preserve the required check name. Document all consumers and
   local setup in `docs/ci.md` and sibling `blizzard-context/verification/blizzard/commands/packaging.md`. Align
   `pr.yml`, `gate.yml`, `push.yml`, `blizzard-context/workflows/branch-naming.md` and
   `blizzard-context/verification/blizzard/commands/test-tiers/crash-sweep.md`: same-repo `hotfix/` PRs into `master`
   skip upper tiers, including the crash sweep, but still run full Fleet acceptance
   (`engineering:verification-prerequisites`).

## Acceptance

- `blizzard-context:reference-lint`, `blizzard-context:manual-reference-check`: follow the index to every row and
  detail; verify triggers, links, anchors, identifiers, counts and code pointers against their owners. Run the
  documented invocations in sibling Blizzard. Trace both languages' success reads to the served models. Check CI, branch
  and crash-sweep descriptions against PR, push and release routing, runner setup and the local script. Verify
  `crash-sweep.md` describes the hotfix sweep exemption without calling the lane lint-only.
  `blizzard-context:markdown-format`, `blizzard-context:markdown-lint`, `blizzard-context:markdown-prose-lint` and
  `blizzard:markdown-format` pass in their respective repositories.
- `blizzard-context:manual-cold-eval`: give fresh agents only task cues and the production discovery chain. Require
  `reached` and `behaved` for selecting bootstrap, affected and full checks and applying the decoder rule in each
  language. Record registration checks before counting results from the new methods as evidence.
- `fleet-cli:bootstrap` builds both targets and runs available tests. `fleet-cli:full` proves independent locked builds
  without Python or the other document, reproducible bindings and drift detection for operations, reachable schemas,
  signatures and wire fixtures (`engineering:role-builds`).
- `fleet-cli:full` verifies the [component handoff](../spec/runtime.md#component-handoff) for each host package alone:
  pin and default, direct and launched prefixes before normalization, child environment, native arguments, cwd, stdio,
  signals and exits. Bare role, help, version and invalid installations reach no service.
- `fleet-cli:slice` builds, lints, runs unit checks and compares affected branches. Shared or uncertain selection covers
  both roles. Empty selection fails. `fleet-cli:full` also checks formatting and all cases. Compare ordered requests,
  both streams, exits, traces and effects in fresh isolated worlds under the
  [comparison protocol](../spec/comparison.md#flows). Require usage, refusal, malformed success and transport failures
  for both commands. For Python and Rust verify typed reads against the served models, raw JSON preservation where
  exposed and rejection of invalid JSON and model violations with one sanitized line naming operation and daemon.
- `fleet-cli:slice` checks status text and raw JSON across pages, project filtering, session and tenant isolation,
  conditional tenant lookup and failure without partial output. Enforce
  [refusal precedence](../spec/commands.md#refusal-precedence) including conflicting and absent discriminators; untyped,
  uncoded 401/403 responses give no inferred hints.
- `fleet-cli:slice` checks socket and TCP selection, actor and pause notes. Failed discovery or selection sends no
  write. A lost reply after commit fails with exactly one PATCH, no Hub call, process launch or store access.
- `blizzard:playwright-static` checks harness and specs; `blizzard:harness-check` proves shared fixture setup, reuse and
  isolation in both worlds. `blizzard:service-test-scoped` through `fleet-cli:full`: compare both clients on real Hub
  (`service-hub` → `service/hub/fleet-cli.spec.ts`), real Runner with mock Hub (`service-runner` →
  `service/runner/fleet-cli.spec.ts`) and enrolled Runner with real Hub (`service-fleet` →
  `service/fleet/fleet-cli.spec.ts`), relative to `tests/`. Check status against seeded state and reread both brakes
  after start; repeating it produces no duplicate resume. Use only isolated mock-fleet fixtures and synthetic
  identities.
- `fleet-cli:full` reconciles live registrations, grammar, ownership and aliases against
  [Data](../spec/commands.md#data). Run all 22 exclusions against Rust alone. Require exactly the two implemented paths
  with branch coverage; reject coverage loss, unexpected registration or false pending labels. List remaining paths by
  name and blocked scenarios.
- `blizzard:ci-workflows` checks all workflows. After wiring, `fleet-cli:full` checks ordinary and hotfix PR routing,
  release dependencies and prerequisites for all four jobs. Repeat the three `blizzard:service-test-scoped` selections
  from clean runners without gate artifacts. Each selected case must pass on exactly one upper-tier shard. All three
  specs must pass in both `declared` and `raised` isolation runs with identical sets of passing cases.
- In an isolated copy prove `fleet-cli:bootstrap`, `fleet-cli:slice` and `fleet-cli:full` each pass and reject a
  deliberate fault within their scope. Missing required checks fail closed. Break a covered Rust branch and capture the
  failing assertion in the exact required CI step. A developer working by hand in a provisioned feature environment must
  also reproduce that assertion through `blizzard:gate` before integration. Restore and rerun green. Fleet nodes record
  only scoped checks and hand off the whole-gate proof (`bzh:ci-job-local-command`).

## Out of scope

Remaining commands and the four [agent flow](../spec/commands.md#flows) pairings belong to later work under
`engineering:command-evidence`. Host acceptance leaves execution on both architectures of static musl Linux and minimum
macOS to release engineering before release (`engineering:cli-runtime-baseline`).
