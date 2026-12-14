---
name: package-baseline
depends-on:
  - epic:winter-rebrand/client-adoption
---

# Compare isolated builds before changing names

Build the [comparison](../spec.md#data) around the [wheel and image build](../spec.md#flows) for
`product:package-continuity` and `engineering:package-equivalence` under `engineering:identity-boundary`.

## Change

- Add `blizzard:package-comparison` to compare two isolated builds from specified revisions at the same version. Capture
  scripts, resources, contracts, migration history, image inputs and installed behavior, including the span names, trace
  attributes and instrumentation scope names the installed workflow emits.
- Restrict normalization to declared name and path positions. Run the current workflow on a copy of existing data.
- Keep a service environment holding the baseline wheel's hashed set, from which an in-place upgrade can start.

## Acceptance

- `blizzard:package-comparison` accepts equivalent inputs and detects a missing graph, asset, entry point, changed
  contract, revision parent or emitted trace name. Neither build sees the other environment.
- `blizzard:wheel-smoke` and `blizzard:image-smoke` serve the bundled apps outside the checkout.
