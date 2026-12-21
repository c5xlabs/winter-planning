---
name: ref-and-link
external: github:paul-gross/blizzard#2919
depends-on:
  - role-tokens
code:
  - blizzard/web/projects/hub/src/app/garden/runs/run-delta.ts::FleetRunDelta
  - blizzard/web/projects/hub/src/app/garden/routines/routine-panel.ts::FleetRoutinePanel
  - blizzard/web/projects/hub/src/app/garden/cadences/cadence-panel.ts::FleetCadencePanel
  - blizzard/web/projects/hub/src/app/garden/scopes/scope-panel.ts::FleetScopePanel
  - blizzard/web/projects/hub/src/app/board/glance/glance-view.ts::GlanceView
---

# Kit ref and link components

Adds `KitRef` and `KitLink` per spec [Refs and links](../spec.md#refs-and-links), delivering `engineering:ref-and-link`;
follows `decision:ui-design-language/links-are-cyan`.

## Change

- The kit gains both attribute components, `[fleetKitRef]` on a span or a routed anchor and `a[fleetKitLink]`, with
  stories for a span ref, an anchor ref, and a link at rest, on hover, and on keyboard focus.
- Every chunk id and run, finding, commit, and branch ref takes `fleetKitRef`, whether a link or not; every named link
  that is not a ref takes `fleetKitLink`.
- Each screen's own ref and link classes (`.rd-ref`, `.rp-run-ref`, `.cp-ref`, `.cid`, `.cp-link`, `.rp-link`,
  `.sp-routine-link`, and their kin) are deleted, and with them the `outline: none` on focus.
- A stylesheet this change leaves with no hue token or colour literal leaves `PALETTE_EXEMPT_FILES`, if the list still
  stands.

## Acceptance

- `[fleetKitRef]` attaches to a span and an anchor and `a[fleetKitLink]` to an anchor only (`web:unit-test-scoped`).
- A span ref renders `--c-ref` with no underline or focus ring; an anchor ref and a link render their role colour,
  underline on hover, and draw the focus ring on keyboard focus (`web:manual-workshop`).
- Tabbing through a run's delta and a routine's recent runs shows a focus ring on every ref (`web:manual-board`).
- Chunk ids on the glance, the chunk tile, and the chunk detail render `--c-ref` and, where linked, draw a focus ring on
  keyboard focus (`web:manual-board`), as do the runner app's chunk and event refs (`web:manual-panel`).
- Every workshop story still renders (`web:story-render`).
