# Python package specification

For `epic:winter-rebrand/python-package`.

## System

```text
P = Python project root (pyproject.toml) in the repository layout current when the move lands
D = distribution name; M = import package
D = winter-fleet, M = winter_fleet (decision:winter-rebrand/python-names)

P/pyproject.toml + uv.lock → Hatchling → one wheel with D metadata and M code
                                      ├─ clean service environment
                                      └─ packaging/docker/Dockerfile → hub image
```

`product:build-identity`, `engineering:namespace-integrity`: resolve paths from the owning project or manifest. Keep
repository and runtime names separate.

| Consumer        | Binding                                                                                                                                                                                                                                                                                                                       |
| --------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| uv and Hatch    | `project.name = D`, root lock record for D, wheel package `src/M`, artifacts under `src/M/static` and `src/M/hub/graphs`. Exclude migration tests, include revisions.                                                                                                                                                         |
| `M/__init__.py` | `distribution(D)` reads installed metadata. Preserve `direct_url.json` editable-train detection. An unknown version fails the build.                                                                                                                                                                                          |
| Python          | Move `src/blizzard` to `src/M` once. Resolve imports, lazy module strings, entry targets, package resources, Alembic environments and test patch targets through M. No forwarding namespace. Span names, trace attributes and instrumentation scope strings such as `blizzard.hub.fleet_spans` are not module paths and stay. |
| Tooling         | Point pytest roots, Pyright, architecture and import-boundary guards, coverage, mise tasks, CI path filters and generators at the active tree. Keep the same enforcement scope.                                                                                                                                               |
| Mock and Rust   | Update `blizzard-mock` store imports, module fixtures and wire-parity source reads, plus the `projects/runner-cli/src/settings.rs` compile-time include of `workspace-prompt.md`.                                                                                                                                             |

Historical readers use the inspected revision's project root and package metadata to locate the flag registry and
compatibility window, including pre-move paths. Only revisions predating a resource may use its absent-resource rule.
Reject ambiguous layouts and missing expected inputs; never silently skip a release. Rehearsal helpers executed by a
prior wheel's interpreter import that wheel's namespace, selected from the installed distribution, without importing the
candidate checkout.

The mock resolves the application layout from its project metadata and selects exactly one source and import root, so
its parity job (`mise run test -- -m needs_blizzard -n auto` in the mock checkout) runs unchanged against the original
and the renamed application. No import fallback or duplicate package.

## Interfaces

`product:package-continuity`: keep the console-script keys in `[project.scripts]`. Only their import targets move.

```text
blizzard                         → M.cli.entry:blizzard → M.cli.main:blizzard
blizzard-hub / blizzard-runner   → M.cli.entry:hub / runner → M.hub.cli:hub / M.runner.cli:runner
blizzard-export-openapi          → M.tools.openapi:main
blizzard-export-contracts        → M.tools.contracts:main
blizzard-compat                  → M.tools.compat.cli:main
change-note and flag tools       → corresponding M.tools modules
```

Reject a second distribution owning any of these scripts, in a fresh environment or after an in-place upgrade. The wheel
owns none of `winter`, `winter-hub`, `winter-runner`. The [service entry points](../service-runtime/spec.md#system)
extend this mapping separately.

`engineering:namespace-integrity`: start from a revision after the Python live-client removal under
`decision:winter-rebrand/compatibility`, where no
[ledger](../../../delivered/winter-rebrand/client-adoption/spec.md#interfaces) row in `tests/fleet-cli/<role>.json` is
`implemented`. Refuse the move from any other revision. `M.hub.cli:hub` and `M.runner.cli:runner` then register only
`excluded` local maintenance commands and the bare daemon start, and `contracts/cli/` lists the same commands before and
after the move.

## Flows

```text
scripts/build-wheel.sh
  Angular build → P/src/M/static/{hub,runner}/index.html + referenced bundles
  stamped project version → uv build --wheel → single wheel (normalized D and Python version)
  scripts/export-requirements.sh → hashed dependencies from lock, with and without postgres
  clean venv → hashed dependencies → that wheel without re-resolution
  Dockerfile → postgres dependencies without project line → identical wheel → installed hub

# engineering:package-equivalence; docs/deployment/install.md documents both paths
in-place upgrade, venv holding the pre-move wheel's hashed set
  uv pip sync --require-hashes <candidate requirements>      # sync removes the extraneous blizzard distribution
  or: pip uninstall -y blizzard                              # pip keeps a differently named distribution; removing
      pip install --require-hashes -r <candidate requirements>  # it afterwards would delete D's shared scripts
  → each console script owned by D alone; `import blizzard` fails; both services start on the installation copy
```

Resolve the wheel from build output and metadata, not a `blizzard-*.whl` glob. Reject missing or multiple matches. Run
installed entry points from outside the checkout with no source path injection or Node dependency. The image and wheel
report the same Python version, including the candidate number.

At the existing repository address, update `.github/workflows/release.yml`, `scripts/release-inventory.sh`,
`scripts/export-requirements.sh` and `scripts/verify-release.sh` together. Derive filenames from the single built wheel
and verify its normalized name and version against the tagged project's metadata. Both hashed requirement sets must name
that distribution and point to those bytes at the current release origin. Stage a candidate and run the verifier against
local release metadata, without publishing. Preserve the [tagged inventory](../../fleet-cli-release/spec.md#data) and
both client archives for each target. When the distribution changes, advance the root `fleet-cli-release.toml` to schema
2 with the explicit publisher `paul-gross/blizzard` and retain the launcher pins. Keep older tags verifiable. The
[transfer rehearsal](../repository-migration/spec.md#flows) switches the publisher later.

## Data

`engineering:package-equivalence`: compare isolated before/after builds at the same version and inputs. The baseline
builds from the post-removal revision the move starts from.

| Baseline                                                                                    | Allowed difference                                                                                                                                                                                                                                                                                                                                       |
| ------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Wheel inventory, metadata, script map                                                       | D and M at declared package, import and build-path positions; regenerated packaging hashes for changed files only.                                                                                                                                                                                                                                       |
| Static assets, graphs, prompts, migration trees                                             | Strip the package prefix for comparison. Match resource bytes, referenced bundles, revision ids, parents, heads and upgrade/downgrade behavior. Only module references in migration code move.                                                                                                                                                           |
| OpenAPI, generated clients, `contracts/` exports                                            | Match structured output, including extensions and trace names. Allow only individually identified build paths. Any other delta fails.                                                                                                                                                                                                                    |
| Span names, trace attributes, instrumentation scope names emitted by the installed workflow | None.                                                                                                                                                                                                                                                                                                                                                    |
| Existing installation copy                                                                  | Same settings, including `hold.directory`, stores, key material and graph pins; the [writer hold](../automation-hold/spec.md#domain) probe passes. Both roles serve their original work and embedded pages; the [client flow](../../../delivered/winter-rebrand/client-adoption/spec.md#flows) yields the same effects with the wheel and container hub. |

No schema revision, config rewrite or graph sync belongs to the move. Keep immutable release baselines intact.
