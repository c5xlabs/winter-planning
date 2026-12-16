---
name: versionless-install
external: github:c5xlabs/winter#95
depends-on:
  - release-resolution
  - list-command
code:
  - winter/crates/platform/src/cli.rs::command
  - winter/crates/platform/src/cli.rs::select_route
  - winter/crates/platform/src/cli.rs::Request
  - winter/crates/cli/src/main.rs::run
---

# Resolve role-only and latest installs

Extend `winter install` under `decision:component-version-management/install-scope` for `product:versionless-install`
and `engineering:release-access`. Use [Exact installation and launch](../spec.md#exact-installation-and-launch) and
[Replies and exits](../spec.md#replies-and-exits) to retain the exact install report.

## Change

- Map all four forms to `InstallTarget`. Update the role-only usage regression, help, capture rules and note. Use one
  selection view for the existing all-selected walk. Keep named exact independent of cwd and selection.
- Preserve [Repository and cache binding](../spec.md#repository-and-cache-binding) across the parser change. Pass the
  installer's `InstallRequest` to `ReleaseFork::for_request` only for `Named(role, Exact(v))`.
- Observe effective selection for both new forms. Resolve an exact request, using the host catalog only for explicit
  latest or an unselected role. Pass the result to the existing installer.
- Render resolution failures without a version, including the available-list hint for no stable candidate. On explicit
  latest success report a different surviving selection and its source separately.

## Acceptance

- Argument forms, invalid roles and versions, surplus tokens, help and capture counts follow
  [Command grammar](../spec.md#command-grammar). Failure rows carry `-` and the responsible cause: `winter:unit-test`.
- Role-only install honours pin, directory or default without discovery. Invalid input never becomes latest. Exact
  installation skips selections; all-selected skips unset roles, aggregates errors and preserves the no-selection reply:
  `winter:component-test`.
- With all three overrides set, only a literal exact install uses its matching fork and reported home. Bare, role-only
  and latest installs use official paths and the ordinary cache even when the resolved version is identical. Malformed
  overrides fail only matching explicit installs: `winter:service-test`.
- Both latest paths use the highest stable target release. Lack of stable candidates, partial discovery or a missing
  winning checksum cannot install a lower release. Offline cached selections succeed and discovery fails without
  traffic: `winter:service-test`.
- Exact result rows and explicit latest notices distinguish the installed version from a differing pin, directory choice
  or user default. Selection files stay byte-identical; no component starts: `winter:service-test`.
- A committed fetch warning preserves the successful row and exit status alongside the explicit latest selection notice
  or the exact rehearsal source line: `winter:unit-test`.
- The updated interface has a valid note: `winter:notes-check`.
