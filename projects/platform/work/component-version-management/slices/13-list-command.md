---
name: list-command
external: github:c5xlabs/winter#94
depends-on:
  - which-command
  - release-catalog
code:
  - winter/crates/platform/src/cli.rs::command
  - winter/crates/platform/src/cli.rs::select_route
  - winter/crates/cli/src/main.rs::Host
  - winter/crates/cli/src/main.rs::run
---

# List local and published versions

Deliver `product:component-inventory` through [Inspection and removal](../spec.md#inspection-and-removal) and
[Replies and exits](../spec.md#replies-and-exits). `engineering:selection-view` and `engineering:catalog-completeness`
keep local selection reporting independent of the published release list.

## Change

- Register `list`, its optional role and role-scoped `--available`, with help and an added note. Bind the host's online
  catalog and exact source to one lazy client under [Host and fixture bindings](../spec.md#host-and-fixture-bindings).
- Locally merge target entries, winner and default once per version. Report the source and both flags independently.
- For available versions use only the catalog and local inspection. Render stable or prerelease and installation state
  in descending order. Never fetch an asset or modify local state.

## Acceptance

- Help and valid forms route correctly. `--available` without a role, bad roles and extra arguments exit `2`; role and
  version order and empty states match the reply contract: `winter:unit-test`.
- Local reports share one observation, inspect each entry once and distinguish a hidden default, a missing winner, no
  selection and none installed. Invalid entries give an invalid row and failure without losing other roles:
  `winter:component-test`.
- A named local listing includes only that role, works offline and leaves empty roots untouched. The available listing
  ignores broken selections, annotates installed versions and distinguishes an empty result from a later page failure.
  Offline discovery fails; neither mode requests assets or writes a selection: `winter:service-test`.
- With a fork override set, the ordinary listing excludes rehearsal entries. Pointing `XDG_CACHE_HOME` at the reported
  home changes local inventory but not the official `--available` collection: `winter:service-test`.
- The collection request over fixture HTTPS succeeds with the fixture CA and fails without it. A rate-limited traversal
  identifies the repository, page and token setting without exposing its value: `winter:service-test`.
- The command note passes `winter:notes-check`.
