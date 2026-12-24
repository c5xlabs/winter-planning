# Workspace release spec

For `epic:rust-adoption/workspace-release`.

## System

```mermaid
flowchart LR
    tag["Maintainer pushes v…"] --> plan["Workspace release.yml"]
    plan --> build["cargo-dist: native builds"]
    build --> check["Check staged assets on each target"]
    check --> announce["Attest and publish GitHub Release"]
    announce --> verify["Verify published assets"]
    verify --> smoke["Clean install on each target"]
    smoke -->|official candidate or stable| official["c5xlabs/winter-workspace"]
    smoke -->|exact candidate with repository override| fork["Public rehearsal fork"]
    official -->|default cache| cache["Check installed entry against verified archive"]
    fork -->|reported rehearsal cache| cache
    cache --> direct["winter-workspace"]
    cache --> routed["winter workspace"]
    routed --> bundled["Built-in context and provider declarations"]
```

| Boundary                                                                                     | Workspace binding                                                                                                                                                                                                                                                                           |
| -------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [Installer role table](../../../../platform/delivered/component-install/spec.md#system)      | The `workspace` role points to `c5xlabs/winter-workspace`, the destination of the planned transfer and rename of `paul-gross/winter`.                                                                                                                                                       |
| [Platform release model](../../../../platform/delivered/release-automation/spec.md#system)   | Workspace owns the workflows, scripts, tests and tool pins in its repository. Use the native runner matrix and build settings there. No checkout or workflow call into Platform.                                                                                                            |
| [Release downloads](../../../../platform/delivered/component-install/spec.md#release-source) | Use the launcher's default public endpoints, [download limits](../../../../platform/delivered/component-install/spec.md#domain) and extraction rules. Neither the package nor the project selects a repository.                                                                             |
| Launcher for the install job                                                                 | Pin a released `winter` supporting handoff 1 and [exact installs from a fork](../../../../platform/delivered/component-install/spec.md#component-rehearsal). Record its version and archive SHA-256 per target in Workspace. Verify the native archive against the pin before executing it. |

## Domain

### Release repository

```text
# engineering:fork-publication — release-check-plan and release-check both enforce this before announce
R = lowercase(github.repository)                         # repository receiving the tag push
require push of a release tag and package repository URL equal to https://github.com/{R} (case-insensitive)
require event.repository.fork and event.repository.private to be present JSON booleans
R == paul-gross/winter                                  → reject publication; staged checks and fixtures only
R == c5xlabs/winter-workspace:
  event.repository.fork == false                        → official; candidate or stable
  otherwise                                             → reject publication; never fall through to rehearsal
event.repository.fork == true && event.repository.private == false
  && tag is vX.Y.Z-rc.N                                 → rehearsal(R)
otherwise                                               → reject publication
```

Every job uses the same tag event. Scope Workspace release reads, writes and provenance checks to `R`. Only the clean
install step passes a repository override to the launcher.

## Interfaces

### Workspace build

```toml
# Cargo.toml — official metadata; see Fork rehearsal for the fork-only change
[workspace.package]
repository = "https://github.com/c5xlabs/winter-workspace"
publish = false

[profile.dist]
inherits = "release"
```

| File                                                 | Contract for `engineering:release-consumer`                                                                                                                                                                                                                                                                                   |
| ---------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `crates/*/Cargo.toml`                                | Inherit repository and version. Disable crates.io publication for all four packages. Set `[package.metadata.dist] dist = true` only for `crates/cli`; explicitly exclude core, dev and test-support.                                                                                                                          |
| `crates/cli/src/main.rs`, `crates/cli/tests/root.rs` | Keep the executable identity from `env!("CARGO_PKG_VERSION")`. Derive the executable test's expected version from the package, including `-rc.N`. Leave scripted identities in library fixtures alone.                                                                                                                        |
| `crates/dev`, `changes/`, `CHANGELOG.md`             | Implement the [change note format](../../../../platform/delivered/release-automation/spec.md#change-note) and [notes commands](../../../../platform/delivered/release-automation/spec.md#cargo-dev-notes) in the existing driver. Cut notes under the stable version; link installation instructions to the Workspace README. |
| `about.toml`, `about.hbs`, `THIRD-PARTY-NOTICES.md`  | `cargo dev notices` renders notices from the locked production dependency graph with pinned `cargo-about` offline. Include dependencies used on any release target; exclude private packages and test tools.                                                                                                                  |
| `.github/workflows/check.yml`                        | Keep `cargo dev gate full` on branch and PR builds. Validate notes, generated notices and `dist generate --check` with pinned tools. Check notes owed over the PR range. Exercise failing release checks with local assets and fake GitHub responses, without publication credentials.                                        |

### Distribution

Workspace-specific inputs to the
[cargo-dist configuration](../../../../platform/delivered/release-automation/spec.md#cargo-dist):

```toml
# dist-workspace.toml — [dist] overrides and job bindings
[dist]
formula = "winter-workspace"
include = ["component.toml", "THIRD-PARTY-NOTICES.md"]
plan-jobs = ["./release-check-plan"]
publish-jobs = ["./release-check", "./release-smoke", "./release-formula"]
post-announce-jobs = ["./release-verify", "./release-body"]
```

| Workspace job                         | Inputs → result                                                                                                                                                                                                                                                                                                                              |
| ------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `release-check-plan`, `release-check` | `github.ref_name`, tagged commit, Cargo metadata, notes, GitHub release and run history → [tag checks](../../../../platform/delivered/release-automation/spec.md#scriptsrelease-checksh) for package `winter-workspace`. Require a successful verification run for the promoted candidate's tag **and** commit. Missing results fail closed. |
| `release-smoke`                       | Staged assets, target, tag → compare the archive against the [package](#data) before extraction. Apply [native binary checks](../../../../platform/delivered/release-automation/spec.md#scriptsrelease-smokesh) to the extracted `winter-workspace`, including `--help` and `--version`. Workspace has no launcher sample.                   |
| `release-formula`                     | Generated `winter-workspace.rb`, staged assets → exercise the standalone binary in a throwaway tap under `wctx:release-required-checks`. No tap write or cache integration while `decision:platform/homebrew-components` is open.                                                                                                            |
| `release-body`                        | Replace the unpublished tap hint with the exact [install command](#fork-rehearsal) for this repository. Preserve the notes and downloads. Repeating the edit leaves the body unchanged.                                                                                                                                                      |
| `release-verify`                      | `R`, tag and source SHA → run the [published asset checks](../../../../platform/delivered/release-automation/spec.md#scriptsrelease-verifysh) against `R` and the announcing run under `wctx:release-attestations`, then run the [install job](#clean-install) on the native matrix.                                                         |

`dist generate` owns `.github/workflows/release.yml`. Each custom job is a local reusable workflow. Use the
[Platform tool bootstrap](../../../../platform/delivered/release-automation/spec.md#system) and
[job inputs](../../../../platform/delivered/release-automation/spec.md#cargo-dist) with Workspace's driver and native
build dependencies. Only a tag push enters the generated workflow. Both tag checks reject an incomplete job list. The
publish check guards announce even when a failed plan skips builds. The generated announce condition permits skipped
publish jobs. The [pre-tag checks](#candidate-and-promotion) therefore require `publish-prereleases = true` in the
distribution plan. The full Rust gate alone cannot qualify a revision for tagging.

```text
release-check-plan, release-check   contents: read, actions: read   # candidate run lookup
release-smoke, release-formula      contents: read
announce                            contents: write, id-token: write, attestations: write
release-body                        contents: write
release-verify                      contents: read, attestations: read
```

### Verification inputs

The existing `workspace:architecture` method runs all driver tests. Keep its description current with the fixtures it
runs. Each new manual exercise declares its setup, execution location and success evidence in the matrix and in the
driver's corresponding assertions.

| Boundary                                                 | Inputs → result                                                                                                                                                                                                                |
| -------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `crates/dev` tests under `workspace:architecture`        | Scratch repositories, local archives and stand-ins for GitHub, Homebrew, release tools and the launcher → release check results. No real credentials, network, workstation installs or changes to the checkout.                |
| Contributor checks                                       | The driver's workflow and documented-command rules cover the release checks and commands. Keep the ordinary Rust gates independent of release tools. Run pinned release checks separately in read-only `check.yml` jobs.       |
| Notices                                                  | Check the actual pinned offline renderer against a locked graph with a target-specific production dependency, a private member and a test-only dependency. Only the production dependency belongs in the notices.              |
| Native jobs                                              | Run packaged binaries only in disposable directories outside any real workspace. Only the isolated CI formula job installs into Homebrew. The install job writes only to its temporary homes.                                  |
| Staged assets → `release-smoke`                          | Take the archive and sidecar from the target build and `sha256.sum` from the global build for the same run. Neither a missing aggregate nor a missing entry for the target can pass.                                           |
| GitHub Release → `release-verify`                        | Match the complete list of uploaded assets for the repository and tag to [Data](#data). Require the manifest's list to agree, excluding the manifest itself. Download and verify every uploaded asset, including the manifest. |
| `release-verify` → native install jobs                   | Pass the verified archive digest for each target. Check the local copy against that digest before using it as the reference for installed bytes. A failed verification skips installation.                                     |
| `README.md`, `context/tooling/`, `context/verification/` | Installation and runtime prerequisites for users; release preparation in a scratch checkout and repeatable fork and official exercises for maintainers. Record live results in the tagged run.                                 |

## Flows

### Fork rehearsal

```text
# product:rehearse-workspace-release — before the transfer of paul-gross/winter
public fork R with Actions enabled
  prepare a candidate on the fork; set workspace.package.repository to https://github.com/{R} there only
  regenerate release.yml with the pinned dist generate; commit metadata and generated changes
  run the full gate and require the pre-tag checks below on that exact commit in R
  maintainer pushes vX.Y.Z-rc.N to R → same candidate workflow and native matrix as production
  check generated formula and asset links point to R at this tag; use only the throwaway tap
  announce a prerelease on R with the fork's own token and attestations
  verify public assets on R → clean install on every target → record results in the workflow summary

release-body, substituting R and V:
  rehearsal  "Rehearsal from {R}" + `WINTER_WORKSPACE_RELEASE_REPO={R} winter install workspace {V}`
             stop if installation fails; confirm the reported fork is {R} and use its reported cache home
             with version management: `XDG_CACHE_HOME="<reported-home>" winter --offline run workspace {V} -- --version`
             earlier launchers: select {V} in a disposable project, then run
               `XDG_CACHE_HOME="<reported-home>" winter workspace --version` (dispatch is already offline)
             require `winter-workspace {V}`; a cache miss fails the rehearsal
  official   `winter install workspace {V}`

after transfer
  use the official metadata and generated workflow; cut a candidate in c5xlabs/winter-workspace
  never copy a fork release, tag or successful run as evidence for promotion
```

`check.yml` exercises both routes with fixture events and local assets. At the official name, reject both candidate and
stable tags when the repository is a fork or its fork flag is missing. Reject an upstream tag before transfer, a private
fork, a stable fork tag, a mismatched Cargo URL, a formula pointing upstream and an official promotion with only a fork
run for the same tag and commit.

Check the rendered rehearsal instructions with a stand-in launcher: a failed install stops before launch; a missing
entry in the reported home fails without a download. The clean install job must reject a wrong home or different
installed bytes before dispatch. Only a maintainer's tag push performs a live rehearsal.

### Candidate and promotion

```text
# product:publish-workspace
V = X.Y.Z-rc.N | X.Y.Z          tag = v{V}         source = peeled tag commit

candidate   cargo dev notes cut X.Y.Z → set workspace version V → refresh Cargo.lock → full gate
stable      official only; start from highest official rc.N for X.Y.Z → set stable version → refresh Cargo.lock → full gate
            require official prerelease and successful release.yml run in R for its tag and commit → compare source trees
            allow only workspace.package.version and matching workspace package versions in Cargo.lock
            reject changed notes, dependencies, files, modes or any other source change

before tagging (fork candidate, official candidate or stable)
  push the prepared commit to a branch in R
  require successful check.yml results in R for this exact commit:
    pinned dist generate --check → release.yml matches its inputs
    pinned distribution plan for v{V} → publish_prereleases == true and expected asset set
  missing, skipped, failed or mismatched results → stop before tagging
  any change to the prepared commit → repeat the checks; tag only the checked commit

maintainer tag push                             # wctx:release-tag-approval
  plan → build → stage assets → all publish jobs pass
  announce → GitHub Release {tag_name: "v{V}", draft: false, prerelease: V has an rc suffix}
  release-body + release-verify → both succeed → run complete
  candidate and stable pages → release notes from the same CHANGELOG.md section for X.Y.Z,
                               including breaking changes and required upgrade steps

failure before announce   stop; publish nothing
failure during/after it   report R, tag, source, job, target and failing asset or command
                          retain published assets; never overwrite or move the tag
failed candidate          ineligible for promotion; cut a new rc.N
failed stable             supersede with a new version starting at candidate
```

| Launcher request                                                                                    | Release used                                                                                                                                                |
| --------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [`winter install workspace V`](../../../../platform/delivered/component-install/spec.md#interfaces) | Exact `V` without the `v` prefix, including a candidate suffix when present.                                                                                |
| `winter install workspace` on a launcher with version management                                    | The selected version, otherwise the highest stable version with an uploaded archive for the target. A candidate alone cannot satisfy an unselected install. |

Both requests default to official assets. Only an explicit exact version can select a fork under the launcher's
[repository and cache binding](../../../../platform/delivered/component-version-management/spec.md#repository-and-cache-binding).
No separate catalog is published.

### Clean install

```text
# engineering:compatibility-evidence — one invocation per (tag, target) after publication
scripts/release-install.sh <absolute-winter-path> <version> <target> <verified-archive> [--rehearsal-repo <R>]
  release-verify supplies --rehearsal-repo R only for rehearsal(R)
  allocate a new temporary root outside the checkout; remove on exit
  cwd = root/project; HOME, XDG_CONFIG_HOME and XDG_CACHE_HOME = distinct empty directories under root
  run children with only these paths, system PATH, locale and required OS settings
  no inherited credentials, release URL or repository overrides, toolchain paths or launcher configuration
  write project/.winterrc as below; capture its bytes

  base = XDG_CACHE_HOME
  official:
    <winter> install workspace <version>
    home = base
  rehearsal(R):
    WINTER_WORKSPACE_RELEASE_REPO={R} <winter> install workspace <version>
    require the launcher's rehearsal line naming R and the expected isolated home under base
    home = verified reported home                       # do not evaluate stderr as shell input
  both: require exit 0 and stdout "workspace <version> fetched\n"; no retry against another repository
  entry = home/winter/versions/workspace/<version>/<target>
  exe = entry/winter-workspace
  assert exe is an executable regular file matching the binary in <verified-archive>
  assert installed manifest identifies workspace, <version>, <target>, handoff 1 and winter-workspace
  set XDG_CACHE_HOME = home for all launches; leave WINTER_WORKSPACE_RELEASE_REPO unset
  routed = [<winter>, --offline, workspace] for a version-management launcher, else [<winter>, workspace]
  for command in ([exe], routed):
      command --help                                  → exit 0, nonempty help listing context
      command --version                               → exit 0, stdout "winter-workspace <version>\n"
  routed context --json                                → exit 0, object with id "root", nonempty title and text
  in the disposable project, write an empty .winter/config.toml and one distinct workspace service
    in each built-in provider's configuration under decision:builtin-service-providers
  routed service catalog                               → exit 0, exactly the three fixture names, no warnings
                                                         read declarations only; no backend programs or services
  assert .winterrc unchanged and no user default written
  rehearsal only: assert base/winter/versions remains absent or empty
  record R, tag, commit, target, verified archive SHA-256, launcher version and direct/routed results
  exit 0 on success; first failure → exit 1 naming target, version, failed step and observed result
```

Check the cache entry **before** dispatch: a launcher that fetches on first run could otherwise hide a failed install.
Use the exact version even for stable releases so concurrent publication cannot change what the job exercises.

## Data

```text
# engineering:artifact-completeness — one pair per target T from wctx:release-runtime-baseline
winter-workspace-{T}.tar.xz.sha256     # SHA-256 of the compressed bytes, first 64 hex characters
winter-workspace-{T}.tar.xz
└── winter-workspace-{T}/
    ├── winter-workspace               # executable; built-in context and providers compiled in
    ├── component.toml
    ├── LICENSE
    ├── THIRD-PARTY-NOTICES.md
    ├── README.md
    └── CHANGELOG.md

# once per tag, listed alongside the target pairs in the distribution plan
sha256.sum
winter-workspace.rb

# uploaded separately; the manifest does not list itself as an artifact
dist-manifest.json
```

Reject extra, duplicate, linked or non-regular files and paths outside the single archive root. Check the sidecar and
`sha256.sum` against the same bytes. Validate the archive against the
[installer's extraction contract](../../../../platform/delivered/component-install/spec.md#flows) before publication.

```toml
# component.toml — repository root, included verbatim in every archive
handoff = 1
executable = "winter-workspace"
```

Only the [installer](../../../../platform/delivered/component-install/spec.md#data) adds the role, version and target to
the cached manifest. The Workspace binary does not read it.

```toml
# project/.winterrc — smoke fixture, substituting the exact version without the tag prefix
[versions]
workspace = "0.1.0-rc.1"
```
