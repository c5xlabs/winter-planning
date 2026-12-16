---
name: use-command
external: github:c5xlabs/winter#97
depends-on:
  - default-store
  - default-commit
  - list-command
code:
  - winter/crates/platform/src/cli.rs::command
  - winter/crates/platform/src/cli.rs::select_route
  - winter/crates/cli/src/main.rs::Host
  - winter/crates/cli/src/main.rs::run
---

# Set or clear one user default

Wire `winter use` to [Default changes](../spec.md#default-changes) and [Replies and exits](../spec.md#replies-and-exits)
for `product:component-default` and `engineering:default-publication`. `decision:component-version-management/use-scope`
limits writes to the user's configuration.

## Change

- Add the set, latest and clear forms with help and an added note. Bind `HostUserDefaults` on the binary's host and
  record the new write boundary under [Ownership](../spec.md#ownership).
- Observe both selections, pass the original default to the commit flow and report the exact saved version or clear.
  Render local override, durability, stale and busy notices with their recovery steps.
- Permit cached exact set and clear offline. Require discovery for latest, without guessing from the local inventory.

## Acceptance

- Help and all three forms parse. `--local`, ambiguous clear plus version and malformed operands exit `2` without setup.
  A successful unchanged set or clear still reports the overriding local file and version: `winter:unit-test`.
- Invalid required inputs, installation failure and a competing edit leave the newer or previous choice intact.
  Conflicts point to the role's listing and retry; a committed warning is not rendered as failure:
  `winter:component-test`.
- Exact and latest set install before publication and store only exact versions. A cached exact set works offline; an
  offline miss names the install command and offline latest makes no request: `winter:service-test`.
- Valid and malformed repository overrides change neither exact nor latest `use`. On a miss, requests and installed
  bytes are official and the default contains no repository: `winter:service-test`.
- Pin and directory overrides still win. Clearing only the requested key retains installations, other roles and local
  files. A subsequent listing shows the independent winner and default: `winter:service-test`.
- The write adapter stays inside the package boundary and the note is valid: `winter:architecture`,
  `winter:notes-check`.
