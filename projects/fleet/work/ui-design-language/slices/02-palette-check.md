---
name: palette-check
external: github:paul-gross/blizzard#2913
code:
  - blizzard/web/scripts/structural-gate.js::main
  - blizzard/web/scripts/structural-gate.js::assertKitFloorDetectorWorks
---

# Refuse hue tokens and colour literals in board stylesheets

Builds the sweep of spec [Palette sweep](../spec.md#palette-sweep), delivering `engineering:palette-check`, before the
migration, so each migration slice proves itself by shrinking `PALETTE_EXEMPT_FILES`.

## Change

- `web:structural-gate` reads the hue tokens from `tokens.css` by family and fails a swept stylesheet that names one,
  redefines one, or carries a colour literal in a declaration value.
- `PALETTE_EXEMPT_FILES` lists every stylesheet that offends today; the sweep fails a listed file that no longer
  offends.
- Kit stylesheets are swept for `--amber-hi` alone, with today's kit offenders in the exemption list.
- The sweep runs `assertPaletteDetectorWorks` over the spec's must-catch and must-pass shapes first, the planted fixture
  `tokens.css` among them, and refuses to run if its detector stops classifying.
- In `blizzard-context`, `verification/blizzard/commands/web/static-checks.md`'s `web:structural-gate` entry gains the
  palette sweep and its self-test.

## Acceptance

- Every must-catch shape fails the detector and every must-pass shape passes it, and a shade planted in a fixture
  `tokens.css` is refused in a swept fixture file (`web:structural-gate`).
- The gate passes over today's tree with the exemption list, and fails once a listed file is cleaned but left listed
  (`web:structural-gate`).
- The matrix entry passes `blizzard-context:markdown-lint` and `blizzard-context:reference-lint`.
