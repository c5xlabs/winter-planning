---
name: namespace-move
depends-on:
  - package-baseline
code:
  - blizzard/projects/runner-cli/src/settings.rs::prompt
  - blizzard/src/blizzard/cli/entry.py::hub
  - blizzard/src/blizzard/cli/entry.py::runner
  - blizzard/src/blizzard/tools/flag_lifecycle.py::snapshots_at
  - blizzard/src/blizzard/tools/compat/cli.py::_read_base_window
---

# Move the namespace and its consumers together

Apply the [build bindings](../spec.md#system), [entry point map](../spec.md#interfaces) and
[release checks](../spec.md#flows) after `decision:winter-rebrand/python-names`. Deliver `product:build-identity`,
`product:package-continuity`, `engineering:namespace-integrity` and `engineering:package-equivalence`.

## Change

- Move the active source tree, imports, dynamic lookups, resources, build metadata, locks, exports, tests and guards.
  Coordinate mock consumers and Rust includes with the same tree. Preserve console keys and runtime settings.
- Build editable and distribution installs from clean environments and reject ambiguous wheel or script ownership.
- Resolve historical inputs by revision. Bind rehearsal helpers to the distribution in the invoking interpreter.
- Land the layout-aware mock consumer first, checking it against both sibling revisions. With the application move,
  update wheel selection, release inventory, requirement exports and verification at the current origin. Record the
  publisher in the new tagged schema and retain the client inventory and launcher pins.

## Acceptance

- `blizzard:gate`, `blizzard-mock:gate` and `fleet-cli:full` resolve one namespace and the same commands without the
  previous package, including lazy targets and the embedded workspace prompt.
- Run the separate `needs_blizzard` parity job against both layouts. Confirm `blizzard-mock:ci` passes against the
  original application before moving it and rerun parity against the merged application.
- Extend `blizzard:package-comparison` to stage and verify a renamed candidate under the original release origin.
  Incorrect wheel names, project lines, URLs and hashes in either dependency set fail before upload.
- `blizzard:package-comparison`, `blizzard:openapi-drift` and `blizzard:contract-drift` limit changes to the agreed
  names and paths. The new image and wheel report the same release and serve the original workflow and data.
- `blizzard:flag-lifecycle`, `blizzard:compat` and `blizzard:rehearsal` cover a pre-move tag against the candidate.
  Check the expected release set, window and prior-wheel helper results; a missing expected registry fails the check.
