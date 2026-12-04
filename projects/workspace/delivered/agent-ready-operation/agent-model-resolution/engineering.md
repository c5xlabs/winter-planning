# Agent model resolution engineering requirements

For `epic:agent-ready-operation/agent-model-resolution`.

## What already holds

`engineering:domain-io-boundaries` keeps model policy independent of harness filesystem writes. Configuration layering
belongs to `epic:parallel-workspaces/workspace-configuration`; resolution needs neither installed artifacts nor a live
vendor connection.

## One attributed resolution (engineering:attributed-resolution)

Rendering, inspection, and override-target diagnostics consume the same deterministic model and effort semantics,
including contributing values and their source attribution. Model and effort failures remain typed per-agent/per-harness
results rather than fallback strings. Serves `product:model-precedence`, `product:effort-precedence`, and
`product:resolution-provenance`.

## Distinct override meanings (engineering:override-kinds)

Tier selection, concrete per-harness identifiers, and effort-only profiles remain distinct through resolution; no
content-based guessing converts a concrete identifier into a tier. Native effort is omitted when inherited, and a
profile that changes only the model cannot erase canonical effort. Serves `product:model-precedence` and
`product:effort-precedence`.

## Account for native fields (engineering:native-field-accounting)

Canonical parsing and rendering classify supported common fields, vendor-only fields, ignored or rejected input, and
unsupported permission intent explicitly. Other vendors' override blocks cannot leak into the target artifact, and the
tool-list warning follows `decision:agent-ready-operation/agent-model-resolution/permission-policy`. Serves
`product:canonical-agent-input` and `product:permission-loss`.

## YAML 1.1 reading (engineering:yaml-reading)

Canonical frontmatter is read with the YAML 1.1 resolution of PyYAML 6.0's `safe_load`, which the common Rust YAML
crates do not give: Workspace takes a YAML library's event stream, with no type resolution of its own, and owns the
resolver over it, and harness-projection's YAML writer is checked against the same resolver. Serves
`product:canonical-agent-input`.

Acceptance:

- Tests cover each implicit resolver, merge keys, the explicit standard tags, and one key for `true`, `1`, and `1.0`.
