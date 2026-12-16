# Winter component install decisions

## Release rehearsals by role (decision:component-install/workspace-rehearsal)

**Decider:** product owner and engineering

Only `winter install <role> <version>` can take a public GitHub `owner/repo` from `WINTER_<ROLE>_RELEASE_REPO`, deriving
the key from the registered role so hub and runner can be rehearsed independently even though both ship from Fleet. Give
each repository its own rehearsal cache home because the ordinary cache key cannot distinguish two builds of the same
role, version and target.

## HTTPS client (decision:component-install/https-client)

**Decider:** engineering and repository owner

`winter` fetches in process with `ureq` over `rustls` and `ring`, trusting the host's certificate store through
`rustls-native-certs`, and reads archives with `sha2`, `tar`, and `lzma-rust2`, whose streaming xz reader holds only its
dictionary in memory, so fetching needs no `curl`, `tar`, or `xz` on the host and a person behind a corporate
certificate authority is trusted as their system trusts it. The crates' permissive license families, `Apache-2.0`,
`ISC`, and `BSD-3-Clause`, are accepted into the platform's third-party notices under
`decision:release-automation/distribution-license`. `ring` is chosen over `aws-lc-rs` because it builds with only a C
compiler, with no CMake or Go: the static musl build compiles its C and assembly with the Linux host's own `gcc`, since
every musl release and check build runs on a host of its own architecture. `ring` offers no post-quantum key exchange,
and `rustls` marks its provider deprecated for that reason; moving to `aws-lc-rs` is the path when that matters.

## Component manifest (decision:component-install/component-manifest)

**Decider:** engineering and repository owner

Each component archive carries a static `component.toml` declaring only `handoff` and `executable`, identical for every
target and version, and `winter install` writes the full manifest that `decision:launcher-shim/component-discovery`
requires after verification, adding `role`, `version`, and `target` from the release it fetched. A static file is a
plain `cargo-dist` include, the identity fields come from the request the checksum was verified against, and the handoff
version still comes from the component's own release rather than an installer's guess.

## Release source (decision:component-install/release-source)

**Decider:** product owner and engineering

`winter install` fetches each component from its product repository's public GitHub Releases, using the archive and
`.sha256` asset laid out under `engineering:release-automation/release-asset-layout`, and accepts a download on its
SHA-256 checksum alone. Official Workspace releases come from `c5xlabs/winter-workspace`, and hub and runner releases
from `c5xlabs/winter-fleet` as one Fleet release unit under one `v{version}` tag, compiled into `winter`. These are the
`winter-<product>` repositories the suite's naming reserves for the Rust products. The only repository override is
`decision:component-install/workspace-rehearsal`. The Blizzard monorepo, where `initiative:fleet/rust-hub-cli` and
`initiative:fleet/rust-runner-cli` build the two CLIs, moves to `c5xlabs/winter-fleet` as Winter Fleet. Each executable
has its own archive under the shared tag, so a person fetches the hub without the runner, or the runner without the hub.
Reading each product's own releases avoids a suite-wide index that would be a second record to publish and keep in step,
and checking the build attestations each release carries under `decision:release-policy-baseline` waits for a later
epic.

## Cache write boundary (decision:component-install/cache-write-boundary)

**Decider:** engineering and repository owner

`winter install` is the launcher's first write outside its legacy adapters, and it writes only inside the version cache
of the chosen home, including the isolated home under `decision:component-install/workspace-rehearsal`: a release's
entry, its staging directory, and its lock file under `<role>/<version>/` of `decision:version-cache`. The write goes
through a `VersionCache` port whose host adapter owns every cache effect, beside a `ReleaseSource` port whose host
adapter owns every network request, each injected from `Host` as the launcher's other effects are. Dispatch keeps
writing nothing, and no route writes a selection file. A port keeps the cache protocol in one adapter that tests can
replace, rather than a second portless exception beside legacy setup.
