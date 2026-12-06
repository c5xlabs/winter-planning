# UI design language engineering

Engineering requirements for `epic:ui-design-language`.

## What already holds

- `epic:ui-toolkit` delivered the kit at `web/projects/fleet/src/lib/kit/`, and `blizzard-context`'s kit floor rule
  already says a screen's chrome comes from it. `KitPanel`, `KitSectionHead`, `KitFactList`, `KitProseBlock`,
  `KitButton`, and `KitDialog` are the parts this epic builds beside; `KitButton`'s `default` size is already the
  standard action size.
- `web/projects/fleet/src/lib/core/design/tokens.css` is the one owner of the palette, the type scale, and the surface
  ladder; every app lists it ahead of its own styles.
- `web:structural-gate` already sweeps the kit floor, so a check over stylesheets has a home.
- The `architecture` gardening axis's `web-suite` scope judges structural drift in the web suite, not how a screen
  reads.

## Brief requirements

- engineering:prose-measure — `KitProseBlock` and `KitMarkdown` cap themselves at one `--prose-measure` token, the panel
  staying full width, and a non-prose block capped today (a run's finding set, a routine's trend and last sweep) keeps
  its cap through the same token. Serves `epic:ui-design-language`.
- engineering:dialog-widths — `KitDialog` takes one of three named widths, and the per-dialog `--kit-dialog-width`
  override is retired. Serves `epic:ui-design-language`.

## Colour roles (engineering:colour-roles)

The token layer gains role tokens, each aliasing a palette token, and every stylesheet under `web/projects/` outside
`core/design/` and the kit names colour through them rather than a hue token (the `--snow`, `--text`, `--label`,
`--amber`, `--orange`, `--cyan`, `--red`, `--green`, and `--grey` families): `--c-name` (`--snow`), `--c-body`
(`--text`), `--c-ref` (a chunk, run, finding, commit, or branch identifier, gold), `--c-emphasis` (a row's own subject
or a headline number, gold), `--c-link` (cyan), `--c-selected`, `--c-meta` (`--label`), `--c-meta-dim` (`--label-dim`),
`--c-focus`, `--c-accent` (a lit or changed state that is neither a link nor a selection), `--c-neutral` (`--grey`), and
the status roles `--c-bad` (`--red`), `--c-good` (`--green`), and `--c-warn` (a warning hue of its own, added to the
palette), with a wash role for each dim cut a fill or edge draws. Gold is `--amber-hi`. Status is never decoration.
Surface and edge tokens, the `--overlay-*` washes, the `--tint-*` and `--surface-*` scales, `--hatch-paused`, and the
`--project-*` colours stay nameable everywhere, a hue naming a category (a graph node's kind, a transcript entry's kind,
the track timeline's shades and hues) moves into the token layer as a `--viz-*` token, and opaque black becomes
`--black`. Follows `decision:ui-design-language/colour-by-role` and `decision:ui-design-language/gold-is-emphasis`;
`--c-selected` is cyan per `decision:ui-design-language/selection-colour`, and `--c-warn` follows
`decision:ui-design-language/warn-hue`. Serves `epic:ui-design-language`.

Acceptance:

- No stylesheet under `web/projects/` outside `core/design/` and the kit names a hue token or a colour literal.
- Every kit selected or active state draws `--c-selected`, and the kit names gold only through `--c-ref` or
  `--c-emphasis`.

## Palette check (engineering:palette-check)

`web:structural-gate` fails a stylesheet under `web/projects/` outside `core/design/` and the kit that names a hue token
or a colour literal, so `engineering:colour-roles` holds after the migration rather than drifting back. It runs a
self-test over must-catch and must-pass shapes first, as the gate's other sweeps do. Serves `epic:ui-design-language`.

## Refs and links (engineering:ref-and-link)

The kit gains `fleetKitRef` and `fleetKitLink`, attribute components: a ref on a span or on an anchor the consumer
routes, a link on an anchor. A ref renders in `--c-ref` and a link in `--c-link`, an anchor underlined on hover and
drawing a visible focus ring on `:focus-visible` rather than suppressing the outline. Every chunk, run, finding, commit,
and branch ref on the board uses one, so a chunk id is gold everywhere by construction. Follows
`decision:ui-design-language/links-are-cyan`. Serves `epic:ui-design-language`.

## Panel inset (engineering:panel-inset)

The kit owns one panel body inset, 10px block and 12px inline, and no consumer pads its own panel body or undoes the
inset with a negative margin. Follows `decision:ui-design-language/kit-owns-inset`. Serves `epic:ui-design-language`.

## Panel stack (engineering:panel-stack)

`fleet-kit-panel-stack` stacks panels at their natural height with one gap, leaving the page column the one scroller and
every panel's own body unscrolled, in place of every detail pane's hand-typed column, the chunk page's general tab's
among them. Serves `epic:ui-design-language`.

## Divided list (engineering:divided-list)

`fleet-kit-divided-list` separates its items with one hairline at one inset, in place of every screen's own
adjacent-sibling border, the hub settings' dashed one among them. Serves `epic:ui-design-language`.

## Dot join (engineering:dot-join)

`fleet-kit-dot-join` joins its children with a middle dot in `--c-meta`, at one spacing on both sides, and wraps between
parts on a narrow screen without stranding a dot at a line's start. Serves `epic:ui-design-language`.

## Record header (engineering:record-head)

`fleet-kit-record-head` is the header of a record's detail: a leading slot (a project swatch), the record's name as a
heading, its meta parts dot-joined after it, and its actions at the trailing edge in `KitButton`'s default size,
wrapping below the name when the head is narrower than 560px, over one bottom hairline. The routine, cadence, scope,
finding, proposal, and run detail panes take their header from it. Serves `epic:ui-design-language`.

## Design guidance (engineering:design-guidance)

`blizzard-context` gains a design-language document, a spoke of `architecture/frontend-structure/` routed from
`architecture/frontend-structure.md` beside the kit floor rule, that states what no kit part enforces: the colour roles
and what earns gold, when a section earns its own panel rather than a section head, and that status in a dense row is
text or a glyph, never colour alone. It names the kit part for each repeated shape rather than restating the shape.
Follows `decision:ui-design-language/guidance-scope`. Serves `epic:ui-design-language`.

## Consistency axis (engineering:consistency-axis)

`blizzard-context`'s garden registry gains the `design-consistency` axis, scoped `hub` (the hub app), `runner` (the
runner app), and `kit` (the kit and its workshop stories). A run judges each screen in its scope against
`engineering:design-guidance` and the kit parts twice: in a real render, the feature env's running app as
`web:manual-board` and `web:manual-panel` stand it up, seeded with mock data, and the workshop for `kit`; and in source.
It drafts a finding per judged departure, citing the guidance or kit part departed from, and records per scope the
findings opened and the screens judged. Follows `decision:ui-design-language/consistency-axis`. Serves
`epic:ui-design-language`.
