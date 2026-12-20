---
name: package-baseline
depends-on:
  - epic:winter-rebrand/client-adoption
  - epic:winter-rebrand/automation-hold
---

# Compare isolated builds before changing names

Build the [comparison](../spec.md#data) around the [wheel and image build](../spec.md#flows) for
`product:package-continuity` and `engineering:package-equivalence` under `engineering:identity-boundary`. The baseline
builds from the revision after the Python live-client removal in `epic:feature-removal/python-clients`, so it waits
until that has shipped.

## Change

- Add `blizzard:package-comparison` to compare two isolated builds from specified revisions at the same version. Capture
  scripts, resources, contracts, migration history, image inputs and installed behavior, including the span names, trace
  attributes and instrumentation scope names the installed workflow emits.
- Restrict normalization to declared name and path positions. Run the current workflow on a copy of existing data, with
  its `hold.directory` setting, and run the [writer hold](../../automation-hold/spec.md#domain) probe against it.
- Refuse a baseline revision whose `tests/fleet-cli/<role>.json` ledger still has an `implemented` row.
- Keep a service environment holding the baseline wheel's hashed set, from which an in-place upgrade can start.

## Acceptance

- `blizzard:package-comparison` accepts equivalent inputs and detects a missing graph, asset, entry point, changed
  contract, revision parent, emitted trace name or failed writer-hold probe. Neither build sees the other environment.
- `blizzard:package-comparison` refuses a baseline revision with an `implemented` ledger row.
- `blizzard:wheel-smoke` and `blizzard:image-smoke` serve the bundled apps outside the checkout.
