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
    smoke -->|winter install workspace VERSION| github["c5xlabs/winter-workspace"]
    github -->|archive + checksum| cache["Isolated launcher cache"]
    cache --> direct["winter-workspace"]
    cache --> routed["winter workspace"]
```

| Boundary                                                                                   | Workspace binding                                                                                                                                                                                                     |
| ------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [Installer role table](../../../../platform/work/component-install/spec.md#system)         | The `workspace` role points to `c5xlabs/winter-workspace`, the destination of the planned transfer and rename of `paul-gross/winter`.                                                                                 |
| [Platform release model](../../../../platform/delivered/release-automation/spec.md#system) | Workspace owns the workflows, scripts, tests and tool pins in its repository. Use the native runner matrix and build settings there. No checkout or workflow call into Platform.                                      |
| [Release downloads](../../../../platform/work/component-install/spec.md#release-source)    | Use the launcher's default public endpoints, [download limits](../../../../platform/work/component-install/spec.md#domain) and extraction rules. Neither the package nor the project selects a repository.            |
| Launcher for the install job                                                               | Pin an already released `winter` that supports `install` and handoff 1. Record its version and archive SHA-256 per target in the Workspace repository. Verify the native archive against the pin before executing it. |

```text
before transfer    paul-gross/winter
                   build and check staged packages; exercise release scripts against fixtures
                   no live publication or public install check
after transfer     c5xlabs/winter-workspace
                   production plan requires GITHUB_REPOSITORY and Cargo repository metadata to match this identity
                   publish there and run the public install check against the same assets
```

## Interfaces

### Workspace build

```toml
# Cargo.toml — additions to the existing workspace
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
| `release-body`                        | Replace the unpublished tap hint with `winter install workspace <version>` using the exact tag version. Preserve the notes and downloads. Repeating the edit leaves the body unchanged.                                                                                                                                                      |
| `release-verify`                      | Public tag and source SHA → verify downloaded checksums and provenance against the announcing run under `wctx:release-attestations`, then run the [install job](#clean-install) on the native matrix.                                                                                                                                        |

`dist generate` owns `.github/workflows/release.yml`. Each custom job is a local reusable workflow.

```text
release-check-plan, release-check   contents: read, actions: read   # candidate run lookup
release-smoke, release-formula      contents: read
announce                            contents: write, id-token: write, attestations: write
release-body                        contents: write
release-verify                      contents: read, attestations: read
```

## Flows

### Candidate and promotion

```text
# product:publish-workspace
V = X.Y.Z-rc.N | X.Y.Z          tag = v{V}         source = peeled tag commit

candidate   cargo dev notes cut X.Y.Z → set workspace version V → refresh Cargo.lock → full gate
stable      start from highest rc.N for X.Y.Z → set stable version → refresh Cargo.lock → full gate
            require successful candidate run → compare source trees
            allow only workspace.package.version and matching workspace package versions in Cargo.lock
            reject changed notes, dependencies, files, modes or any other source change

maintainer tag push                             # wctx:release-tag-approval
  plan → build → stage assets → all publish jobs pass
  announce → GitHub Release {tag_name: "v{V}", draft: false, prerelease: V has an rc suffix}
  release-body + release-verify → both succeed → run complete

failure before announce   stop; publish nothing
failure during/after it   report tag, source, job, target and failing asset or command
                          retain published assets; never overwrite or move the tag
failed candidate          ineligible for promotion; cut a new rc.N
failed stable             supersede with a new version starting at candidate
```

| Launcher request                                                                               | Release used                                                                                                                                                |
| ---------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [`winter install workspace V`](../../../../platform/work/component-install/spec.md#interfaces) | Exact `V` without the `v` prefix, including a candidate suffix when present.                                                                                |
| `winter install workspace` on a launcher with version management                               | The selected version, otherwise the highest stable version with an uploaded archive for the target. A candidate alone cannot satisfy an unselected install. |

Both requests use the same assets. No separate catalog is published.

### Clean install

```text
# engineering:compatibility-evidence — one invocation per (tag, target) after publication
scripts/release-install.sh <absolute-winter-path> <version> <target> <verified-archive>
  allocate a new temporary root outside the checkout; remove on exit
  cwd = root/project; HOME, XDG_CONFIG_HOME and XDG_CACHE_HOME = distinct empty directories under root
  run children with only these paths, system PATH, locale and required OS settings
  no inherited credentials, release URL overrides, toolchain paths or launcher configuration
  write project/.winterrc as below; capture its bytes

  <winter> install workspace <version>                 → exit 0
  entry = $XDG_CACHE_HOME/winter/versions/workspace/<version>/<target>
  exe = entry/winter-workspace
  assert exe is an executable regular file matching the binary in <verified-archive>
  assert installed manifest identifies workspace, <version>, <target>, handoff 1 and winter-workspace
  assert .winterrc unchanged and no user default written

  for command in ([exe], [<winter>, workspace]):
      command --help                                  → exit 0, nonempty help listing context
      command --version                               → exit 0, stdout "winter-workspace <version>\n"
  <winter> workspace context --json                    → exit 0, object with id "root", nonempty title and text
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

# once per tag
sha256.sum
dist-manifest.json
winter-workspace.rb
```

Reject extra, duplicate, linked or non-regular files and paths outside the single archive root. Check the sidecar and
`sha256.sum` against the same bytes. Validate the archive against the
[installer's extraction contract](../../../../platform/work/component-install/spec.md#flows) before publication.

```toml
# component.toml — repository root, included verbatim in every archive
handoff = 1
executable = "winter-workspace"
```

Only the [installer](../../../../platform/work/component-install/spec.md#data) adds the role, version and target to the
cached manifest. The Workspace binary does not read it.

```toml
# project/.winterrc — smoke fixture, substituting the exact version without the tag prefix
[versions]
workspace = "0.1.0-rc.1"
```
