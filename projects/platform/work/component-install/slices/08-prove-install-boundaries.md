---
name: prove-install-boundaries
depends-on:
  - install-command
external: github:c5xlabs/winter#71
---

# Prove installation across processes

Add the service cases that only separate `winter` processes can show: the cross-process acceptance of
`engineering:verified-install`, the TLS and proxy behaviour of `engineering:https-transport` and
`decision:component-install/https-client`, `engineering:cached-fetch-offline`, `engineering:no-quarantine`, and
`engineering:fixture-release-source`'s isolation, and the cases `version-cache-adapter` leaves to separate processes. No
production code changes unless a case fails.

## Change

- The harness's `TestSignal` gains `Kill`.
- Extend `tests/service/install.rs`, run on both configurations and on macOS, using `isolated()` trees and `start`
  handles.
- Add its rows to `context/standards/testing.md`.

## Acceptance

- Eight concurrent `winter install` processes of one missing release make one archive download and leave one entry, all
  exiting `0`: `winter:service-test`.
- `SIGINT`, `SIGTERM`, or `SIGKILL` during a stalled download leaves no entry, and the next install removes the dead
  staging and fetches: `winter:service-test`.
- When the first process's held download is released corrupted, a process already waiting on its lock fetches the
  release itself; a lock file left by an exited process delays no one: `winter:service-test`.
- Served over HTTPS, reached through one redirect, with `SSL_CERT_FILE` naming the fixture CA, a release is fetched;
  without it, the fetch fails as a network failure with no entry; with `SSL_CERT_FILE` naming an empty file, a fetch
  over loopback `http://` succeeds and one over HTTPS fails as a network failure: `winter:service-test`.
- With `HTTPS_PROXY` naming the proxy fixture, requests are tunnelled unless `NO_PROXY` matches; `ALL_PROXY` or
  `HTTP_PROXY` alone tunnels nothing: `winter:service-test`.
- With every base pointing at a closed port, a present release reports `already-present` and `winter <role>` runs it:
  `winter:service-test`.
- Installing an archive whose entries carry PAX attribute records leaves no file with an attribute the archive named,
  and on macOS none with `com.apple.quarantine`: `winter:service-test`, observed on macOS by the macOS jobs of
  `winter:manual-ci`.
- After every case, the tree's selection files are unchanged, nothing was written outside the fixture cache, and every
  request went to a loopback fixture: `winter:service-test`.
