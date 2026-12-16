---
name: github-release-source
depends-on:
  - install-contract
  - release-fixtures
  - tls-build-prerequisites
external: github:c5xlabs/winter#68
---

# Build the GitHub release source

Build `GitHubReleases` in `crates/platform/src/install/github.rs` by [Release source](../spec.md#release-source), the
inputs table and base rules of [Domain](../spec.md#domain), and the role table of [System](../spec.md#system), under
`decision:component-install/release-source` and `decision:component-install/https-client`. It delivers
`engineering:https-transport`, the connect and stall bounds of `engineering:download-bounds`, and the source's part of
`product:explain-install-failure`.

## Change

- Add `GitHubReleases`, re-exported from `lib.rs`, whose facade doc names it among the platform's effects.
- Derive the bases, `GITHUB_TOKEN`, proxy, and `NO_PROXY` from the snapshot, and the default repository and asset names
  from the role table, with `User-Agent: winter/{version}`; an invalid base or proxy fails every call before connecting
  as `Network` naming the variable, never its value.
- `from_environment` ignores all `WINTER_<ROLE>_RELEASE_REPO` variables. Only `with_release_fork` binds the validated
  slug to its role under `engineering:workspace-rehearsal`. Use it for the checksum, archive, tag lookup and diagnostics
  without changing the executable name, verification or transport rules. Return the requested archive URL from
  `download`, before any redirects. Never retry against the official repository.
- Always set the agent's proxy explicitly, from the snapshot or `None`, with trimmed, non-empty `NO_PROXY` entries.
- Give `ureq` the `ring` provider, the one deprecated call carrying `#[allow(deprecated)]` and a comment naming the
  decision, and the host's roots from `rustls-native-certs`, loaded only when a request first needs TLS.
- `checksum` fetches and parses the `.sha256`, and `download` streams the archive under `Limits.archive`; follow at most
  five redirects itself, allowing HTTP only between loopback HTTP fixtures before any HTTPS hop. Strip `Authorization`
  on every redirect.
- Call the tag lookup only after a `404`, sending the token only to the default API base, retrying a `401` once without
  it, and mapping a rate-limited answer to a `Network` naming the limit and `GITHUB_TOKEN`.
- Apply `Limits.connect` to resolving and connecting and `Limits.stall` to each read, each mapped to its `Bound`.
- In `context/architecture/structure.md`, add the Release source seam and its host adapter, and record the
  `SSL_CERT_FILE`, `SSL_CERT_DIR`, and `ureq` proxy reads as the reads of `std::env` outside `main.rs`. Add the test
  subjects to `context/standards/testing.md`.
- The change lands with `Change-Note: none`: nothing a person runs changes.

## Acceptance

- Against the HTTP fixture source with small `Limits`: a published release's checksum and archive arrive; a checksum in
  either case parses; a malformed checksum or a body over 4 KiB fails as `MalformedChecksum`; a stalled body fails with
  `Bound::Stall` and an oversized archive with `Bound::Size`: `winter:component-test`.
- An unknown version and a missing target yield `UnknownVersion` and `NotPublishedForTarget`; a present archive makes no
  API request; a rate-limited lookup fails naming the limit and `GITHUB_TOKEN`: `winter:component-test`.
- By default each role's requests use its repository from the role table and the `{executable}-{target}.tar.xz` and
  `.sha256` names, and carry `User-Agent: winter/{version}`: `winter:component-test`.
- A bound fork changes only the matching role's paths, even for hub and runner sharing an official repository. The
  fixture observes the same slug on both downloads and on a `404` lookup; both lookup errors name the fork. Even when
  the official release exists, there is no fallback. A plain client built from the same snapshot still requests the
  official repository: `winter:component-test`.
- With `GITHUB_TOKEN` in the snapshot, no fixture request, lookup, download, or redirect target receives an
  `Authorization` header, and no error text contains the token: `winter:component-test`.
- Up to five loopback HTTP redirects are followed and `download` returns the original URL, not a redirect target. A
  sixth fails. A redirect to non-loopback HTTP fails naming the URL before connecting or writing body bytes:
  `winter:component-test`.
- Redirect validation rejects HTTPS to HTTP even when both hosts are loopback and the chain began on loopback HTTP:
  `winter:unit-test`.
- With the snapshot's `HTTPS_PROXY` naming the proxy fixture, requests are tunnelled unless a `NO_PROXY` entry matches
  their host: `winter:component-test`.
- The token-attachment rule for the default base, the single retry without the token after a `401`, the base and proxy
  validation, the agent's explicit proxy, and the mapping of `ureq`'s resolve and connect timeouts to `Bound::Connect`
  hold: `winter:unit-test`.

## Out of scope

- HTTPS against a fixture CA through `SSL_CERT_FILE`, and when roots load, need a launched process and belong to
  `prove-install-boundaries`.
