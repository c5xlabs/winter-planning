---
name: release-fixtures
external: github:c5xlabs/winter#64
---

# Serve fixture releases over loopback

Build the fixture release source, `CONNECT` proxy, and archive builder of `engineering:fixture-release-source` in the
`winter-test-harness` library, where the spec's [System](../spec.md#system) table places them, so every later slice
verifies installation without contacting GitHub or reading the user's real cache or configuration. Nothing in production
uses them.

## Change

- Add a fixture archive builder: an `{executable}-{target}.tar.xz` laid out under
  `engineering:release-automation/release-asset-layout`, holding the static `component.toml` of
  `decision:component-install/component-manifest` and an executable given by the test, which can be the
  `winter-process-fixture` stand-in, with its `.sha256` asset.
- Give the builder variants for each refused entry kind of `engineering:archive-confinement` (absolute path, `..`,
  symbolic link, hard link, device, FIFO, second top-level entry), for entries carrying PAX extended-attribute records
  (a `user.` attribute and `com.apple.quarantine`), for an archive over a given number of downloaded or extracted bytes
  or with a given xz dictionary size, and for a missing, malformed, or unsupported declaration and an executable outside
  the archive directory or absent.
- Add a loopback fixture release source serving the asset and API paths of [Release source](../spec.md#release-source)
  over HTTP, and over HTTPS with a checked-in, long-lived fixture CA and server certificate. Per release, and per
  request in a configured sequence so a first request can fail and a later one succeed, it can corrupt, truncate, or
  stall a body, or hold one until the test releases it, redirect (to HTTPS, to a non-loopback `http://` host, or more
  than five times), answer the tag lookup as an unknown version or as a release without this target, and answer as rate
  limited. It counts requests and records their paths and headers.
- Add a loopback `CONNECT` proxy fixture that records each host it tunnels.
- The harness `Cargo.toml` gains `tar` and `rustls` without default features, `rustls` with `ring`, `lzma-rust2` with
  its encoder, and `sha2`; no production crate gains a dependency.
- Add the fixtures to the stand-in table of `context/standards/testing.md`.

## Acceptance

- A built archive lists exactly the declared layout when decoded by the host's `xz` and `tar`, and its `.sha256` matches
  its bytes: `winter:unit-test`.
- Each refused-kind and declaration variant holds exactly the entry or declaration it names: `winter:unit-test`.
- Against the fixture source, an unknown version and a missing target answer the tag lookup differently, corrupted,
  truncated, stalled, held, and redirected bodies behave as configured, a request sequence answers in order, and request
  counts and headers are recorded: `winter:unit-test`.
- A client trusting only the fixture CA completes an HTTPS request to the fixture, and one trusting no root fails the
  handshake: `winter:unit-test`.
- The proxy fixture tunnels a `CONNECT` and records its host: `winter:unit-test`.
- The release graph and its notices are unchanged: `winter:check`.

## Out of scope

- Installing anything belongs to `version-cache-adapter`, `github-release-source`, and `install-command`.
