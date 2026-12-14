---
name: namespace-move
depends-on:
  - package-baseline
  - mock-layout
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
`product:package-continuity`, `engineering:namespace-integrity` and `engineering:package-equivalence`. It starts from
the post-removal revision the baseline builds from, so it carries no Python live-client command.

## Change

- Move the active source tree, imports, dynamic lookups, resources, build metadata, locks, exports, tests and guards.
  Move the Rust include with the same tree. Preserve console keys, runtime settings, and span names, trace attributes
  and instrumentation scope strings such as `blizzard.hub.fleet_spans`.
- Build editable and distribution installs from clean environments and reject ambiguous wheel or script ownership.
- Document both in-place upgrade paths in `docs/deployment/install.md`; the pip path removes the previous distribution
  before installing the candidate set.
- Resolve historical inputs by revision. Bind rehearsal helpers to the distribution in the invoking interpreter.
- Update wheel selection, release inventory, requirement exports and verification at the current origin. Record the
  publisher in the new tagged schema and retain the client inventory and launcher pins.

## Acceptance

- `blizzard:gate` and `fleet-cli:full` resolve one namespace and the same commands without the previous package,
  including lazy targets and the embedded workspace prompt.
- `blizzard:cli-contract` passes before and after the move with the same `contracts/cli/` commands, none of them a
  Python live-client command. `blizzard:package-comparison` accepts the baseline revision only with no `implemented`
  ledger row.
- `blizzard-mock:ci` passes its `needs_blizzard` parity job against the merged application.
- `blizzard:unit-test` stages a renamed candidate and verifies it under the original release origin. A missing or second
  wheel, or an incorrect wheel name, project line, URL or hash in either dependency set, fails before upload; an older
  tag still verifies. `blizzard:ci-workflows` accepts the release workflow.
- `blizzard:package-comparison`, `blizzard:openapi-drift`, `blizzard:contract-drift` and `blizzard:trace-contract` limit
  changes to the agreed names and paths, with trace names unchanged. `blizzard:wheel-smoke` and `blizzard:image-smoke`
  serve the bundled apps from the renamed wheel and image, which report the same release and serve the original workflow
  and data.
- `blizzard:package-comparison` upgrades the baseline environment in place by each documented path. Each console script
  belongs to the renamed distribution alone, `import blizzard` fails, and both services start on the installation copy
  and pass the writer-hold probe.
- `blizzard:flag-lifecycle`, `blizzard:compat` and `blizzard:rehearsal` cover a pre-move tag against the candidate.
  Check the expected release set, window and prior-wheel helper results; a missing expected registry fails the check.
