# Diagnose activity and recover exports

For `epic:rust-hub-cli/diagnostics`.

## Retain diagnostic detail and replay boundaries (product:diagnostics-parity)

Operators can inspect the evidence and target a bounded recovery without losing cursor information.

Acceptance:

- Event filters, JSON detail, transcript segment selection, analytics grouping and page limits match the requested view.
- Re-derivation keeps the distinction between a segment, chunk and bounded candidate set. Dry runs make no export
  changes.
- Trace replay and egress backfill preserve their windows and partial failures. Only an explicit reset moves the
  selected dataset cursor.
