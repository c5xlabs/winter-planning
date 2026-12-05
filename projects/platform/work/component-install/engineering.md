# Winter component install engineering requirements

For `epic:component-install`.

## What already holds

- `engineering:release-automation/release-asset-layout` fixes the tag, archive, and checksum asset names every release
  publishes to GitHub Releases, on the four targets of `decision:release-automation/release-targets`, and puts each
  archive's files under one top-level `{executable}-{target}/` directory with the executable at its root.
- `decision:release-versioning` gives executables released together one version, which
  `decision:component-install/release-source` applies to hub and runner as one Fleet release unit.
- `decision:launcher-shim/component-discovery` runs a component only from `<role>/<version>/<target>/` in the version
  cache under `decision:version-cache`, after its `component.toml` confirms role, version, target, handoff `1`, and an
  executable path inside that directory. A directory without a valid manifest is never run.
- The launcher shim's spec resolves a role's selection from the nearest `.winter/config.toml` pin, the ancestor
  `.winterrc` files, and the user `config.toml` under `decision:launcher-shim/version-scope`. Installation reads
  selections through that resolution and writes none of those files.
- Modern dispatch writes nothing, and the `winter` repository treats any launcher write outside its legacy adapters as
  an architectural change; installation is the first such write, under
  `decision:component-install/cache-write-boundary`.

## Brief requirements

- engineering:shared-selection — `winter install` with no component resolves each role through the launcher's own
  selection code, not a second implementation. Serves `product:install-selected-versions`.
- engineering:cached-fetch-offline — Fetching a release already in the cache makes no network request. Serves
  `product:install-component-version`.
- engineering:no-component-run — `winter install` never executes a fetched executable or any other file from an archive.
  Serves `product:verified-install`.
- engineering:no-quarantine — No file `winter install` writes carries `com.apple.quarantine` or any extended attribute
  from the archive, as `decision:release-automation/macos-release-signing` relies on. Serves
  `product:install-component-version`.

## Verified installation (engineering:verified-install)

A release becomes a cache entry only after its archive's SHA-256 matches the published checksum, under
`decision:component-install/release-source`, and the entry appears by one atomic rename of a fully extracted directory
holding its written manifest. A release is present when its entry directory exists and its manifest passes the
launcher's validation; an entry that exists and fails it is reported, never replaced or removed. Concurrent fetches of
the same missing release download it at most once while it succeeds, and a fetch that finds the work of an interrupted
one removes it before starting. Serves `product:verified-install` and `product:install-component-version`.

Acceptance:

- A checksum mismatch, truncated download, or failed extraction exits `1` and leaves no entry and no temporary files in
  the cache.
- Interrupting a fetch with `SIGINT`, `SIGTERM`, or `SIGKILL` mid-download leaves no entry; the next fetch of that
  release removes what it left and downloads again.
- Eight concurrent fetches of a missing release against a counting fixture release source produce one archive download
  and one entry.
- When the fetch that went first fails, a fetch that was waiting for it downloads the release itself.
- A fetch started after another fetch's process has exited does not wait for it.
- Another fetch still running after 300 s makes a waiting fetch fail, naming the release.
- An entry with no manifest, or one dispatch rejects, fails the fetch naming the entry and is left as it was.
- An existing entry is never rewritten or deleted by a fetch of any release or component.

## Installed manifest (engineering:installed-manifest)

The installer writes the entry's `component.toml` before the publishing rename, under
`decision:component-install/component-manifest`: `role`, `version`, and `target` of the release it fetched, and
`handoff` and `executable` from the archive's own `component.toml`. A handoff newer than this `winter` supports rejects
the release as one that needs a newer `winter`, naming both handoff versions. A missing or malformed declaration, any
other unsupported handoff, or an executable that is not a regular file inside the entry, rejects it as not a usable
component. Either leaves no entry. Serves `product:install-component-version` and `product:explain-install-failure`.

Acceptance:

- Every entry an install publishes passes the launcher's manifest validation, and `winter <role>` runs it when selected.
- A declaration of handoff `2` against a launcher supporting only `1` is refused at install with both numbers named.
- An archive whose declaration names an executable outside the entry, or a missing one, publishes nothing.

## Archive confinement (engineering:archive-confinement)

Extraction writes only inside the release's staging directory. It accepts only regular files and directories under the
archive's single `{executable}-{target}/` directory; an absolute path, a `..` component, a symbolic or hard link, a
device or FIFO entry, or a second top-level entry rejects the release. Extracted files keep their owner execute bit and
lose setuid, setgid, sticky, and group or world write bits. An archive is refused past 512 MiB downloaded or 1 GiB
extracted, or when decoding it would need more than 256 MiB of memory. Serves `product:verified-install`.

Acceptance:

- A fixture archive holding each refused entry kind, or exceeding any of those bounds, fails extraction and leaves no
  file outside staging and no entry.
- An extracted executable is mode `0755` or narrower and runs from the entry.

## HTTPS transport (engineering:https-transport)

Every request uses HTTPS and follows at most five redirects, each to HTTPS. The release and API base URLs can be
replaced through the environment for verification fixtures, and a plain `http://` base is accepted only for a loopback
host; the product promises no mirror support. The GitHub API is called only after an asset answers `404`, to tell an
unknown version from a missing target; a rate-limited answer fails as a network failure naming the limit and
`GITHUB_TOKEN`. `GITHUB_TOKEN` is sent only to the default API host, never on a download or after a redirect, and never
appears in output. A proxy named by `HTTPS_PROXY` is used for every host that `NO_PROXY` does not exclude. Serves
`product:install-component-version` and `product:explain-install-failure`.

Acceptance:

- A redirect to `http://` fails as a network failure naming the URL, and no byte is written to staging.
- A fixture API host other than the default never receives an `Authorization` header, with `GITHUB_TOKEN` set.
- A fetch of a present archive makes no API request.
- A fixture API answering `403` with `x-ratelimit-remaining: 0` fails as a network failure naming the rate limit.
- With `HTTPS_PROXY` naming a fixture proxy, requests reach the proxy unless `NO_PROXY` matches their host.

## Download bounds (engineering:download-bounds)

A release download fails if resolving or connecting to a host takes over 10 s or no bytes arrive for 30 s, and a waiter
gives up on another fetch's lock after 300 s. Each failure names the release, the source URL, and the bound reached.
Serves `product:explain-install-failure`.

## Controlled install verification (engineering:fixture-release-source)

Install verification uses a fixture release source and fixture cache, configuration, and workspace directories; it never
contacts GitHub, and never reads or modifies the user's real version cache, `.winterrc`, or user `config.toml`. Serves
`product:install-component-version`, `product:install-selected-versions`, and `product:verified-install`.

Acceptance:

- The fixture release source serves archives and checksums for several components, versions, and targets over loopback
  HTTP and, with a fixture certificate authority the fetch trusts through `SSL_CERT_FILE`, over loopback HTTPS, can
  serve a corrupted or truncated archive, can stall, and counts requests.
- The fixture release source can answer an unknown version and a version with no archive for the host target, and the
  two produce different errors.
- Fixture archives cover the refused entry kinds of `engineering:archive-confinement` and a missing, malformed, or
  unsupported component declaration.
