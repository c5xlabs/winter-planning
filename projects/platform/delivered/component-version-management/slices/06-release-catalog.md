---
name: release-catalog
external: github:c5xlabs/winter#87
depends-on:
  - version-fixtures
  - version-ports
---

# Enumerate eligible GitHub releases

Implement [Release collection](../spec.md#release-collection) on the installer's `GitHubReleases` under
`decision:component-version-management/release-catalog`. `product:versionless-install` and `product:component-inventory`
need a complete per-target result under `engineering:catalog-completeness`.

## Change

- Bind `ReleaseCatalog` to the existing API transport. Decode bounded pages into private types, validate pagination and
  construct requests only from the original collection and increasing page number.
- Filter uploaded archives by role and target, classify prereleases and deduplicate. Keep only matching metadata for
  this invocation. Discard the entire traversal on error.
- Add the [Ownership](../spec.md#ownership) JSON dependencies, lockfile entries and notices. Leave tag lookup and
  checksum enforcement with the exact source.

## Acceptance

- Drafts, malformed tags, wrong targets, non-uploaded assets and Fleet tags missing one role are excluded. Either
  prerelease signal suffices. A missing checksum does not remove the highest archive: `winter:unit-test`.
- Equivalent duplicates collapse; conflicts, missing fields, invalid JSON, bad next links, empty intermediate pages and
  page, item or decoded-byte overflow fail with repository and page. Empty success stays distinct: `winter:unit-test`.
- Reordered loopback pages yield identical results. Later failure returns no partial set. Requests use the original
  collection, headers and page sequence, never response URLs, tag lookup or assets: `winter:component-test`.
- With valid and malformed role overrides, every page and diagnostic still names the official repository under
  [Repository and cache binding](../spec.md#repository-and-cache-binding). A higher fork-only version is absent:
  `winter:component-test`.
- Only the default API base receives a token. A token rejection causes one unauthenticated retry. Timeouts map to the
  installer's bounds: `winter:unit-test`.
- Repository absence, rate limiting, redirects, proxy and stalls follow installer policy. No credential reaches a
  redirect, fixture or diagnostic: `winter:component-test`.
- Both build configurations and generated notices pass: `winter:check`.

## Out of scope

`list-command` exercises TLS trust with the fixture CA in the launched process.
