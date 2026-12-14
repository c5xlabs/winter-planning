---
name: mock-layout
code:
  - blizzard-mock/tests/test_wire_parity.py::_BLIZZARD
  - blizzard-mock/tests/test_fixture_contract.py::_BLIZZARD
  - blizzard-mock/tests/test_opencode2_wire_parity.py::_BLIZZARD
---

# Resolve the application package in the mock from project metadata

Make the mock's application reads follow the [mock binding](../spec.md#system) for `engineering:namespace-integrity` and
the sibling parity in `engineering:package-equivalence`, so the application move needs no simultaneous mock change.

## Change

- The mock's store imports, module fixtures and wire-parity source reads take one source and import root from the
  sibling application's project metadata instead of a fixed `blizzard` path or module.
- It adds no import fallback or duplicate package, and leaves the application and the mock's own package alone.

## Acceptance

- `blizzard-mock:unit-test` selects one root from original and renamed project metadata, and fails when none or more
  than one matches.
- `blizzard-mock:ci` passes its `needs_blizzard` parity job against the original application.
