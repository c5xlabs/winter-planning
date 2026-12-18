# Fleet CLI release spec

For `epic:fleet-cli-release`. Paths are relative to the Blizzard repository.

## System

```mermaid
flowchart LR
    tag["Maintainer pushes v*"] --> proof["proof"]
    proof --> wheel["wheel: validated version"]
    wheel --> clients["clients: four native jobs, both roles per job"]
    clients --> build["build: check all four bundles before GHCR"]
    wheel --> build
    gates["Existing release checks"] --> build
    build --> inventory["build: inventory, SHA256SUMS, provenance"]
    inventory --> publish["publish: one immutable release"]
    publish --> verify["verify: standalone verifier"]
    verify --> install["client-install: four native jobs, isolated roles"]
    clients -. identical staged bytes .-> install
```

| Boundary       | Fleet binding                                                                                                                                                                                                                                                                                                                                              |
| -------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Publisher      | `.github/workflows/release.yml`, existing signed maintainer tags and matching mock tags. Keep `push.yml` development artifacts separate.                                                                                                                                                                                                                   |
| Builds         | [Platform native matrix and deployment minimum](../../../platform/delivered/release-automation/spec.md#system). Pin actions to full commits, tools by version and digest, Linux test images by multi-architecture digest. No Winter source checkout in the new jobs.                                                                                       |
| Install        | [Exact source](../../../platform/delivered/component-install/spec.md#release-source), [rehearsal](../../../platform/delivered/component-install/spec.md#component-rehearsal) and [installed entry](../../../platform/delivered/component-install/spec.md#data) from `epic:platform/component-install`.                                                     |
| External calls | GitHub Releases, REST, Actions artifacts and attestations. Use the launcher's own download limits. Bound other new HTTP transfers to 10 s connect and 120 s total each; paginate GitHub listings through the last page. Fail the job on timeout, incomplete or malformed responses. Native packaging jobs: 60 minutes each; install jobs: 20 minutes each. |

## Domain

### Release identity

```text
# decision:fleet-cli-release/promotion, engineering:tagged-clients
T = github.ref_name, full match v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(-rc\.[1-9][0-9]*)?
V = T[1:]                 # e.g. 0.6.0-rc.2, never Python's normalized wheel version
S = tagged commit SHA     # peel annotated tags; check against checked-out HEAD
R = github.repository     # paul-gross/blizzard until the transfer, c5xlabs/winter-fleet afterwards
Q = one of the four target triples; role = hub | runner; E = "winter-" + role
A = E + "-" + Q + ".tar.xz"
pair(E,Q) = { A, A + ".sha256" }
bundle(Q) = pair(winter-hub,Q) ∪ pair(winter-runner,Q)
client_files = union of all four bundle(Q)
```

| Tag                            | `proof` result in `scripts/borrowed-proof.sh`                                                           | Native packages                               |
| ------------------------------ | ------------------------------------------------------------------------------------------------------- | --------------------------------------------- |
| Candidate                      | `borrowed=false`; run full suite and existing upgrade rehearsal                                         | Build for candidate `V`                       |
| Stable `vX.Y.0`                | Require the newest candidate proof below; `borrowed=true` only on success                               | Rebuild for stable `V` even on borrowed proof |
| Stable patch `vX.Y.P`, `P > 0` | Client-bearing tree: require `vX.Y.P-rc.N` proof. Unmarked tree: preserve Blizzard's direct patch path. | Build for patch `V` on marked lines           |

```text
proof(T,S) before wheel:
  reject malformed T or a published GitHub Release for T; fail closed on query error
  read the root tree of S per Data to determine client support, even in proof's sparse checkout
  for stable T, list refs/tags/T-rc.* in R; exact core, numeric maximum N, never lexical order
  when proof required:
    require candidate tag peeled to S and published, non-draft prerelease for that exact tag
    list release.yml push runs at S, filter by exact tag, never by success; require one completed successful run
    list that run's jobs, require completed success for "verify the published release from outside (scripts/verify-release.sh)"
    only on marked trees: require run_attempt == 1 and exactly one completed success for each "client-install (Q)"
    for marked promotions also export candidate_tag and notes_sha256 per Release notes
    no missing/skipped leg, incomplete page or fallback to an older candidate
  wheel still runs scripts/check-version-tag.sh against pyproject.toml and release-line ancestry
  clients and build consume needs.wheel.outputs.version; require it equals V
```

| Operator path                   | `engineering:promotion-proof`                                                                                                                                                                                                                                                     |
| ------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| New line                        | Keep Blizzard's signed tags, blocker checks and candidate bake.                                                                                                                                                                                                                   |
| Critical patch on a marked line | Keep the restricted patch scope and cut on `release/X.Y`. Tag the matching mock then Fleet at `vX.Y.P-rc.N`. After all candidate checks, including external verification, pass, the maintainer can immediately sign the stable tags on the same two commits. No minor-train bake. |
| Workflow routing                | Every candidate runs the full suite, rehearsal and store baseline. Keep the store baseline on stable patches, even when the candidate supplied the suite proof. Never borrow the native jobs.                                                                                     |

## Interfaces

### Fleet packaging commands

```text
scripts/fleet_release.py (Python 3.12, standard library; invoked from repository root)
  build    <V> <Q> <work>            -> <work>/bin/{winter-hub,winter-runner}, <work>/THIRD-PARTY-NOTICES.md
  pack     <V> <Q> <work> <out>      -> empty <out> becomes bundle(Q)
  check    <Q> <out>                 -> validate exact bundle and both archive layouts, no execution
  smoke    <V> <Q> <out>             -> check, extract in temporary directories, run native checks
  formula  <R> <V> <Q> <out>         -> exercise both roles in CI only
  collect  <run-id> <V> <S> <incoming> <dest> -> checked 16-file set in fresh <dest>, no execution
  launcher-pins <pins>               -> verified Platform release evidence, no execution
  preflight <R> <V> <Q> <out> <pins> -> pin validation and loopback install of staged packages
  install  <R> <V> <Q> <out> <pins>  -> separate clean install per role against the published tag
  exit 0 only on complete success; 2 usage, 1 check failure; stderr names stage, target, role/file and reason
```

`<work>`, `<out>` and `<dest>` are disjoint, disposable absolute paths outside the checkout. Subcommands never read a
development cache as input. Use subprocess argument arrays; never evaluate tag, file or workflow data as shell code.

### Tagged build

```text
# decision:fleet-cli-release/native-packaging
tagged tree → disposable copy including Cargo.toml, Cargo.lock, rust-toolchain.toml, projects/ and openapi/
  include src/blizzard/runner/harness/prompts/samples/winter/workspace-prompt.md at its original path
  keep projects/{hub,runner}-cli/build.rs inputs from the same revision; no export from a running service
  fetch locked dependencies for the original tree
  set only [workspace.package].version = V in the copy
  refresh local package versions offline; compare parsed locks allowing only workspace version changes
  require cargo metadata --locked --offline reports V for both executable packages
  build --release --frozen --target Q -p winter-hub -p winter-runner with a fresh CARGO_TARGET_DIR
  copy only target/Q/release/E from that build; keep env!("CARGO_PKG_VERSION") as the executable version
  render THIRD-PARTY-NOTICES.md from locked non-dev dependencies for both roles across supported targets
    pinned cargo-about, checked-in license policy and template, frozen/offline; unresolved license → fail
```

| Host                                | Build and smoke                                                                                                                                                                                                                                                                                  |
| ----------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Linux native x86_64 or ARM64        | Install matching Rust musl target, `musl-tools`, CMake and native build tools for `aws-lc-sys`; set target-specific C compiler and linker to `musl-gcc`. Check ELF machine, no `NEEDED` or `INTERP`. Repeat both commands in the two pinned containers from the native matrix, network disabled. |
| macOS native Intel or Apple silicon | Set `MACOSX_DEPLOYMENT_TARGET=15.0`, sign both final files ad hoc before archiving. Require the matching Mach-O architecture, minimum 15.0 and `codesign --verify` after extraction.                                                                                                             |

`smoke` runs extracted `E --help` and `E --version` from an empty directory with fresh homes and no service settings.
Both exit zero, help identifies the role and version stdout is exactly `E V\n`. Neither `scripts/fleet-cli-package` nor
`scripts/fleet-cli-setup` produces release assets.

### Parity launcher

```text
# engineering:parity-launcher
gate.yml, upper-tiers.yml, isolation-cross-check.yml (both placements):
  tag event with root pins, or explicit PR parity exercise with the same root pins:
    scripts/fleet-cli-setup under existing setup.lock:
      resolve the pinned launcher for the native runner (Linux x86_64 → x86_64-unknown-linux-musl)
      verify archive before use; atomically install at target/fleet/launcher/debug/winter
      store Q beside it in target/fleet/launcher/debug/target-triple
      on repeated calls check installed bytes against verified input, no git/source fallback
      keep locked development clients and setup stdout (the Cargo workspace version)
    scripts/fleet-cli-package reads the adjacent triple for both cache path and manifest
    use the same launcher path for compare.py, handoff.py and tests/harness/fleet-cli.ts::prepareFleet
  local source mode: retain existing setup and write rustc host triple instead
  reject stale or missing triple after setup; keep fixture cache separate from native packaging
```

Use a job-local opt-in for the root-pinned PR parity exercise in `gate.yml`'s `repo-checks`; with no root pins it
refuses, never falling back to another pin file. Resolve marked tag mode from the tag event in all setup calls,
including lazy workers. Set `WINTER_OFFLINE=1` on parity launches with a version-management launcher so a deliberate
miss in `tests/fleet-cli/handoff.py` cannot start an acquisition.

### Archive and formula

```text
# engineering:client-archives; one USTAR tree, xz preset 6
E-Q/                         directory 0755
  E                          regular 0755
  LICENSE                    regular 0644, repository license
  THIRD-PARTY-NOTICES.md     regular 0644, generated
  component.toml             regular 0644, exactly handoff = 1 and executable = "E" (substitute role)
A.sha256 = lowercase_hex(sha256(A)) + "  " + A + "\n"
```

Check exact paths and types before extracting. Reject duplicates, links, extra entries, empty files, wrong manifest or
mode, corrupt streams and violations of `engineering:platform/component-install/archive-confinement`. Compare staged
license, notices and executable to the build inputs before upload. Use the launcher's
[static declaration](../../../platform/delivered/component-install/spec.md#data), never the five-field cache manifest.

| Formula input               | Contract                                                                                                                                                                                                                                                                                                                                                               |
| --------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Per-target temporary `E.rb` | `WinterHub` or `WinterRunner`, version `V`, URL `https://github.com/R/releases/download/vV/A`, SHA-256 from the checked pair, install only `bin/E`.                                                                                                                                                                                                                    |
| Exercise                    | Follow [the isolated lifecycle](../../../platform/delivered/release-automation/spec.md#scriptsrelease-formulash) for each `E` with Fleet's own fixture and pinned setup. Rewrite only that URL to the staged file, check the digest unchanged, upgrade from `0.0.1`, check installed help/version, uninstall and retain the cache marker. Refuse outside ephemeral CI. |
| Output                      | No formula in `client_files`, no tap credentials or writes to a shared tap. Standalone proof only, pending `decision:platform/homebrew-components`.                                                                                                                                                                                                                    |

### Release notes

| Input             | Contract under `engineering:client-notes`                                                                                                                                                                                                                                                                             |
| ----------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Client changes    | Extend `src/blizzard/tools/change_notes/owed.py::is_watched` to cover production sources, manifests, build inputs and catalogs under `projects/{hub-cli,runner-cli,fleet-cli-core,fleet-cli-domain}/`, root Cargo files and the embedded Runner prompt. Keep existing waivers, cut exemption and breaking-note rules. |
| Before activation | In the first preparation change, if `changes/unreleased/native-fleet-clients.md` is pending, describe the source build only. Never edit an already cut note.                                                                                                                                                          |
| Activation        | Update that pending note or add a fresh one if it already shipped. Describe separate downloads and link to `docs/install.md` without promising a default source before transfer.                                                                                                                                      |
| Output            | `changes/unreleased/` → `blizzard-change-notes cut` → `changes/X.Y.Z/` → `render` with `compat-breaks.json`. One note can cover both roles. Include upgrade steps with a break.                                                                                                                                       |

```text
# engineering:client-notes — build still renders the current tag against its own compat-breaks.json
candidate or unmarked tree → publish the renderer's release-notes.md
marked promotion:
  proof → candidate_tag = exact verified candidate, notes_sha256 = SHA-256 of its nonempty UTF-8 release body
  build → require the stable render succeeds (including named breaks), then replace its output before image push
    GET /repos/R/releases/tags/{candidate_tag} with contents:read
    require that exact published prerelease; write decoded body bytes unchanged to release-notes.md
    require matching notes_sha256; no shell interpolation, newline conversion or fallback to the stable render
  verify → compare published body bytes with the candidate digest; fail on missing or changed notes
```

`flags.py::turned_on` can omit newly enabled flags on same-commit promotion. The candidate body preserves the original
flag summaries, upgrade links and commit range together.

## Flows

### Staged proof

```text
.github/workflows/client-packages.yml
  workflow_call(version: required string) from release.yml → V
  pull_request on packaging, release workflows, pin, driver, license, Rust toolchain or tagged build inputs
    (including the embedded Runner prompt) → synthetic 0.1.0-rc.1
  contents: read; no inherited secrets; checkout event SHA without persisted credentials
  matrix include: (Q, native runner) from System; fail-fast: false; no continue-on-error
  per Q: build → pack → smoke → formula → preflight → upload exactly bundle(Q)
  artifact name = fleet-clients-{github.run_id}-{S}-{V}-{Q}; missing files fail
  pull_request only: aggregate all bundles with collect using github.run_id, no publisher or image push
```

PR proof uses only the PR's artifacts. Only PRs may replace their own staged Actions artifacts on rerun. The release
workflow never overwrites artifacts or consumes files from another run.

### Publication

```text
# engineering:combined-inventory; decision:fleet-cli-release/publication
release.yml:
  clients: needs [wheel]; call client-packages.yml with wheel.version; contents: read
  build: append clients to existing needs; retain existing scopes and conditional skips for borrowed proof
    if: !cancelled() && !failure() && needs.clients.result == 'success' && needs.wheel.result == 'success'
    download same-run fleet-clients-* into RUNNER_TEMP/incoming, one directory per artifact (no merging)
    collect github.run_id V S RUNNER_TEMP/incoming RUNNER_TEMP/checked
      require exactly the four expected names for this run, S and V
      check each bundle(Q); reject collisions, wrong targets and missing/extra files
    immediately before image push: require first run attempt and no published Release for T
    retain image build, signature, SBOMs and compatibility report; leave checked files outside Docker context
    after image push copy all verified pairs unchanged from RUNNER_TEMP/checked into inventory/ without overwrite
    compare bytes, then invoke scripts/release-inventory.sh as today
    require final inventory matches Data; sign build provenance over inventory/* including SHA256SUMS
    upload release-files as before; expose the selected notes digest through build and publish job outputs
  publish: sole contents:write job; require first attempt and list releases including drafts with this job's token
    refuse any matching draft or published release, fail closed on lookup errors
    gh release create once with inventory/* and rendered notes
  verify: existing sparse checkout of scripts/verify-release.sh alone, copied and run outside the checkout
    on marked promotion also check the public body against needs.publish.outputs.notes_sha256
  client-install: needs [verify], if !cancelled() && needs.verify.result == 'success'
    contents: read; four native targets named "client-install (Q)"; download same-run bundle(Q) by exact name
    derive V from T and S from the tag checkout; invoke install with the tagged script and pins
```

Keep `proof` the only job with `actions: read`. Pass GitHub credentials only to steps that need them. New jobs that
follow skipped ancestors must explicitly test success of their direct prerequisites. Preserve the independent `compat`,
`flag-lifecycle`, `store-baseline` and `rehearsal` conditions and the existing latest/prerelease flags.

On marked tags check `GITHUB_RUN_ATTEMPT == 1` **inside** `build`, `publish`, `verify` and `client-install` before their
effects. A partial rerun can reuse an earlier successful `proof`. Fail rather than skip on retry. The read-only jobs
cannot rule out drafts; a draft conflict in `publish` follows image-only recovery.

### Published verification

```text
scripts/verify-release.sh <tag>  # standalone; keep image, wheel, SBOM, compatibility and venv checks
  retain the v0.2.0-rc.2 verification floor; refuse earlier tags by name before network access
  resolve tag to commit S and root tree via GitHub REST /repos/lookup/commits/{tag}
  GET /repos/lookup/git/trees/{root-tree-sha} → complete, non-truncated root entries
  apply Data inventory rule; retain existing independent compat-breaks ancestry check
  require exact release page names, then download; check SHA256SUMS covers each other asset exactly once
  validate all client sidecars against actual archive bytes and expected names
  for each client file require successful gh attestation verify:
    Actions OIDC issuer, exact https://github.com/publisher/.github/workflows/release.yml@refs/tags/T
    source digest S, build provenance; reject mismatched source even if another tag has a valid signature
  any missing evidence, lookup or verification error → fail, never infer a legacy tag from missing assets
```

| Identity    | Source                                                                                                                                                                                                                                                                                       |
| ----------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `lookup`    | Current repository for tag resolution and release downloads. Changes at transfer, including for historical tags.                                                                                                                                                                             |
| `publisher` | Original repository for signing identity, embedded wheel URLs and image naming. Absent pins or schema 1 mean `paul-gross/blizzard`, with Blizzard's existing wheel, image and requirements conventions. Never substitute the current owner into original signed bytes.                       |
| Transfer    | `initiative:winter-rebrand` introduces a distinct tagged schema for renamed assets and publisher, preserves lookup of original attestations and images, and exercises both historical shapes and the new shape from the moved repository. No transfer between a candidate and its promotion. |

### Clean install

```text
# engineering:client-installation; from outside the checkout
download winter-Q.tar.xz from c5xlabs/winter at the pinned launcher tag; verify pinned hash before extracting
for each role separately:
  fresh HOME, absolute temporary XDG_CONFIG_HOME and XDG_CACHE_HOME B, empty working directory
  use absolute executable paths and an empty directory as PATH; allow only the new homes, locale and OS essentials
  write .winterrc: [versions] with only role = "V"; snapshot it and user config
  if R == paul-gross/blizzard:
    WINTER_{ROLE}_RELEASE_REPO=R winter install role V        # override on this process only
    H = B/winter/rehearsals/R; require stderr identifies R and H; B/winter/versions absent
  if R == c5xlabs/winter-fleet:
    winter install role V                                    # no overrides
    H = B
  otherwise: fail
  require exit 0 and stdout "role V fetched\n"; parse stderr as data, never evaluate it
  check H/winter/versions/role/V/Q/ against the staged archive, except the installed manifest
  validate expanded manifest and executable mode; other role absent
  run installed E and XDG_CACHE_HOME=H winter role with --help and --version; use --offline when supported
  require exit 0, "Usage: E " or "Usage: winter role " respectively, and "E V\n" for both versions
  compare selection files byte-for-byte including absence before and after launch; confirm cache isolation again
  emit the role's install record to the Actions job summary only after all checks pass
  remove temporary homes on success or failure
```

`R` switches with `epic:winter-rebrand/repository-migration`, including the existing wheel, GHCR and provenance
identities. Before transfer, the published rehearsal is the install proof.

| Mode        | Source for the same clean install routine                                                                                                                                                                                                                                                                                                                                       |
| ----------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `preflight` | Validate pins, fetch the pinned launcher, run both `R` branches against a temporary server on `127.0.0.1:0` with both [installer fixture bases](../../../platform/delivered/component-install/spec.md#interfaces) set to its origin. Only serve the expected repository, tag and pair from the staged bundle. Require the matching requests and close the server on every exit. |
| `install`   | Public endpoints only. Verify the launcher pin again. Check the fresh download's installed bytes against the same-run bundle, not against a second copy fetched from the same URL.                                                                                                                                                                                              |

### Failure and recovery

| Failure                                                                           | Result                                                                                                                                                                                                                                                     |
| --------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Any native job skipped, cancelled or failed, incomplete collection or invalid pin | Stop before GHCR push and publication. Report target and step.                                                                                                                                                                                             |
| After GHCR push, before GitHub publication                                        | Report digest and all moved aliases. Treat the version as spent, pin deployments to the last verified digest, inspect floating tags before resuming deployment, and cut a new version or next candidate. Never rerun publication or reuse the version tag. |
| After publication, including install failure                                      | Mark the release run failed. Retain immutable assets and tag. Block promotion; supersede a failed candidate with a new candidate, or a failed stable with a new version under Blizzard's release policy.                                                   |

### Operator handoff

```text
# Register `fleet-cli:release-evidence` in the blizzard-context verification matrix and Fleet CLI command detail.
install record = (run URL, commit, V, Q, role, launcher version, R, mode, archive SHA-256, direct and launched results)
mode = loopback | published
evidence(PR, tag run or recorded fixture history):
  unmarked tag → original verification rules
  PR → four successful native jobs, successful collection, 8 loopback records per repository
  marked tag → four successful native jobs, publication, verifier and four successful install jobs
    require 8 loopback records per repository from preflight
    require 8 published records for the tagged repository, plus blizzard:manual-release-verify outside CI
  require one record per expected (mode, R, Q, role), matching run, revision, version and checked archive digest
  transfer → require a successful public Blizzard cut AND no pending promotion on any line
    for each outstanding candidate record its successful same-commit promotion or the maintainer's decision
    to set it aside permanently; a green candidate awaiting promotion still blocks transfer
    retain tag, run URL, commit, verified assets, published records and disposition with the delivery evidence
    repeat installation from the first official cut without overrides under epic:winter-rebrand/repository-migration
```

| Owner                                                                                                                  | Operator contract                                                                                                     |
| ---------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------- |
| `blizzard/docs/install.md`                                                                                             | Both exact commands, selection and rehearsal homes.                                                                   |
| `blizzard/docs/verifying.md`                                                                                           | Inventory, verification flags and minimum `gh` version.                                                               |
| `blizzard/docs/ci.md`                                                                                                  | Required jobs, recorded results and recovery.                                                                         |
| `blizzard/docs/versioning.md`                                                                                          | Patch rules by tagged tree.                                                                                           |
| `blizzard/docs/deployment/recovery.md` and `blizzard-context/verification/blizzard/commands/test-tiers/crash-sweep.md` | Only unmarked patches may run the full crash sweep in lieu of a candidate. Marked patches require candidate proof.    |
| `blizzard-workspace/context/project/workflows/{release,release-patch}.md`                                              | Matching mock tags, patch procedure, recovery and confirmation through the last install before promotion or transfer. |

## Data

```text
# Register `fleet-cli:launcher-pins` in the blizzard-context verification matrix and Fleet CLI command detail.
launcher-pins <pins> → verify new or changed pins before merge, independently of Fleet's native jobs
  resolve c5xlabs/winter tag v{launcher} to source_sha and require its published release
  resolve run to a successful first-attempt release.yml tag run in that repository at that exact tag and commit
  for every Q download winter-Q.tar.xz, its .sha256 and the release's sha256.sum
    require identical archive hashes in both checksum sources, computed bytes and the proposed pin
    verify provenance of the archive and checksum sources against that repository, tag, commit and workflow run
  retain the run URL, peeled SHA and four verified archive digests with the pin change
  any missing or mismatched evidence → fail without running the downloaded binaries
```

Platform maintainers publish a launcher with exact role overrides after `epic:platform/component-install`. Fleet
maintainers check pins against
[Platform release verification](../../../platform/delivered/release-automation/spec.md#scriptsrelease-verifysh). The
pins moved from their PR-only staged path to the root atomically with publication; no job reads any other pin file.

```text
# decision:fleet-cli-release/inventory-cutover
fleet-cli-release.toml (root, tracked regular file; introduced with publication)
  schema = 1
  launcher = "<exact released winter version supporting both role overrides>"
  source_sha = "<launcher tag commit>"
  run = "<successful Platform release run URL>"
  offline = <true if this launcher supports --offline, false for the install-only generation>
  [sha256]
  "<Q>" = "<64 lowercase hexadecimal digits of winter-Q.tar.xz>"  # exactly four entries

root entry absent  → original inventory for that tagged tree
root entry present → original inventory ∪ client_files
unknown tree, wrong entry type or mode → fail
```

Validate pin contents and verify all four launcher downloads before image publication. Keep the file through the
repository move. Reject removal in the workflow guards. For a regular marker read its blob by SHA and require known
schema before selecting publisher identity. `scripts/release-inventory.sh` already sums pre-staged files; include all 16
client files before it writes `SHA256SUMS`. Never infer the file set from a fixed first version.
