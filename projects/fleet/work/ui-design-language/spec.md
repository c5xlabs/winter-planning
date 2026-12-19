# UI design language spec

## System

| Layer                                     | Owns                                                                            | May name                                                                                                                                                                         |
| ----------------------------------------- | ------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `fleet/src/lib/core/design/`              | Palette, role tokens, data-visualisation hues, measures, scrollbars, brand mark | Anything                                                                                                                                                                         |
| `fleet/src/lib/kit/`                      | Every repeated shape: inset, separators, dot join, refs, links                  | Palette and role tokens                                                                                                                                                          |
| Every other `*.css` under `web/projects/` | Its own screen's arrangement                                                    | Role tokens, surface and edge tokens, `--overlay-*`, `--tint-*`, `--surface-*`, `--hatch-paused`, `--project-*`, `--viz-*`, `--black`, measures; no hue token, no colour literal |
| `web/scripts/palette-sweep.js`            | Refusing a hue token or colour literal in the third row                         | n/a                                                                                                                                                                              |

The third row covers the hub app, the runner app, and the fleet library outside `core/design/` and `kit/`.

## Domain

### Role tokens

```css
/* tokens.css — engineering:colour-roles. The palette gains one hue family, warning
   (decision:ui-design-language/warn-hue); every role aliases a palette token. */
:root {
  --orange: #ff8c42;               /* warning: apart from gold (--amber-hi) and failure (--red) */
  --orange-dim: #6e3a1c;
  --orange-faint: #3d2618;

  --c-name: var(--snow);           /* a record's own name */
  --c-body: var(--text);           /* body text, and a fact list's values */
  --c-ref: var(--amber-hi);        /* a chunk, run, finding, commit, or branch identifier */
  --c-emphasis: var(--amber-hi);   /* a row's own subject, a headline number */
  --c-link: var(--cyan);           /* a named link that is not a ref */
  --c-selected: var(--cyan);       /* every selected or active state, tabs and nav included */
  --c-meta: var(--label);          /* metadata, separators, timestamps, versions, dates */
  --c-meta-dim: var(--label-dim);  /* absent values, tertiary hints */
  --c-focus: var(--cyan);          /* the focus ring the kit already draws */
  --c-accent: var(--cyan);         /* a lit or changed state that is neither a link nor a selection */
  --c-neutral: var(--grey);        /* a gauge that must read apart from every hued one */
  --c-neutral-dim: var(--grey-dim);
  --c-bad: var(--red);
  --c-good: var(--green);
  --c-warn: var(--orange);
  /* Washes: the dim cut of a role, for a fill or an edge behind it. */
  --c-bad-wash: var(--red-dim);
  --c-bad-wash-text: var(--red-wash-text);
  --c-good-wash: var(--green-dim);
  --c-warn-wash: var(--orange-dim);
  --c-warn-faint: var(--orange-faint);
  --c-emphasis-wash: var(--amber-dim);
  --c-emphasis-faint: var(--amber-faint);
    --c-selected-wash: var(--cyan-dim);
  --c-accent-wash: var(--cyan-dim);
}
```

A `color-mix()` names the role it tints from, `color-mix(in srgb, var(--c-selected) 5%, transparent)`, never a hue
token.

What earns `--c-ref` or `--c-emphasis`, by surface; everything else takes `--c-body` or `--c-meta`:

| Surface                                 | Gold                                             | Not gold                                                           |
| --------------------------------------- | ------------------------------------------------ | ------------------------------------------------------------------ |
| Any                                     | Chunk ids; run, finding, commit, and branch refs | Versions and dates (`--c-meta`); `KitFactList` values (`--c-body`) |
| Side nav runner list, fleet runner rows | The runner's name (`--c-emphasis`)               |                                                                    |
| Chunk tile, chunk detail                | The chunk id                                     | The runner's name (`--c-meta`)                                     |
| Header bar, spend strip                 | Spend, needs-you and waiting counts              |                                                                    |
| Blocked, brake, awaiting-human, callout |                                                  | Status (`--c-warn`)                                                |
| Drawer and delivery ids                 | The id (`--c-ref`)                               |                                                                    |
| Side nav, tabs, TOC current link        |                                                  | Active state (`--c-selected`)                                      |
| Kit badges `waiting`, `takeover`        |                                                  | Status (`--c-warn`)                                                |
| Graph diagram                           |                                                  | Failure (`--c-bad`), selection (`--c-selected`)                    |

### Data-visualisation hues

A hue that names a category, such as a graph node's kind or a transcript entry's kind, is a `--viz-*` token: it reads as
that category wherever it is drawn and moves with no role.

```css
/* tokens.css — moved unchanged, so their stylesheets name tokens rather than literals or hue tokens. */
:root {
  /* The track timeline's step shades and run hues, from node-shades.css and tracks-timeline.css. */
  --viz-track-shade-1: #2a3140;
  /* … --viz-track-shade-2 through --viz-track-shade-7 … */
  --viz-track-shade-8: #cfd0cc;
  --viz-track-hue-0: #3f8fd8;
  --viz-track-hue-1: #e3913a;
  --viz-track-hue-2: #4fb59a;
  --viz-track-hue-3: #a879d8;
  /* Categories drawn in palette hues today, from graph-diagram-node-shape.css, graph-diagram.css,
     transcript-viewer.css, graph-diagram-migration.css, and board-column.css. */
  --viz-graph-exec-hub: var(--amber);
  --viz-graph-exec-runner: var(--violet);
  --viz-graph-exec-shell: var(--magenta);
  --viz-graph-incident: var(--cyan-dim);
  --viz-graph-retry: var(--amber);
  --viz-transcript-env: var(--cyan);
  --viz-transcript-env-wash: var(--cyan-dim);
  --viz-transcript-tool: var(--green);
  --viz-transcript-tool-wash: var(--green-dim);
  --viz-transcript-thinking: var(--amber);
  --viz-transcript-thinking-wash: var(--amber-dim);
  --viz-transcript-sidechain: var(--amber);
  --viz-transcript-sidechain-wash: var(--amber-dim);
    --viz-lane-ready: var(--cyan);
  --viz-graph-migration: var(--cyan);
  --viz-graph-migration-wash: var(--cyan-dim);
}
```

### Black

```css
/* tokens.css — a surface token: the opaque black that tints and shadows mix toward, and the 45% scrim. */
:root {
  --black: #000;
  --overlay-45: rgba(0, 0, 0, 0.45);
}
```

### Measures

```css
/* tokens.css — engineering:prose-measure, engineering:panel-inset, engineering:panel-stack, engineering:dot-join */
:root {
  --prose-measure: 1200px;          /* KitProseBlock and KitMarkdown cap themselves at it */
  --panel-inset-block: 10px;
  --panel-inset-inline: 12px;
  --stack-gap: 12px;
  --join-gap: 8px;                  /* on both sides of the dot */
}
```

## Interfaces

### Refs and links

```ts
// engineering:ref-and-link — attribute components; the kit never imports the router. A ref sits on a span, or on an
// <a> the consumer routes (routerLink or href); a link always on an <a>. Their styles are :host styles, as KitTab
// styles its caller's element.
@Component({ selector: '[fleetKitRef]', template: '<ng-content />', styleUrl: './kit-ref.css' })
export class KitRef {}

@Component({ selector: 'a[fleetKitLink]', template: '<ng-content />', styleUrl: './kit-link.css' })
export class KitLink {}
```

```css
/* kit-ref.css; kit-link.css is the same with --c-link */
:host { color: var(--c-ref); text-decoration: none; }
:host(a:hover) { text-decoration: underline; }
:host(a:focus-visible) {
  text-decoration: underline;
  outline: 1px solid var(--c-focus);
  outline-offset: 2px;
}
```

### Dialog widths

```ts
// engineering:dialog-widths — KitDialog; the --kit-dialog-width override is retired, so a width is one of three.
readonly width = input<'narrow' | 'form' | 'wide'>('narrow'); // 560px | 640px | 1120px, clamped to the viewport
```

Today's 560px dialogs take `narrow`, the 640px and 700px ones `form`, and the 1120px one `wide`.

### Layout parts

```ts
// engineering:panel-inset — KitPanel's body takes --panel-inset-block / --panel-inset-inline on every side, and its
// header bar takes --panel-inset-inline so the label lines up with the body. `inset` false is for an edge-to-edge
// body: a divided list, a master list, or a bodyScroll-false body whose content scrolls itself.
readonly inset = input(true);

// engineering:panel-stack — children are fleet-kit-panel or any block; :host is
// `display: grid; grid-template-columns: minmax(0, 1fr); align-content: start; gap: var(--stack-gap)`, so each child
// sits at natural height with no per-child rule. The track is minmax(0, 1fr), not the bare grid's auto track, which
// grows to its widest content and would widen a phone page.
@Component({ selector: 'fleet-kit-panel-stack', template: '<ng-content />' })
export class KitPanelStack {}

// engineering:divided-list — renders <ul> with no explicit role; each [fleetKitDividedItem] becomes an <li> it owns,
// separated by a --line hairline, as KitFactList owns its <dt>/<dd>. An empty list renders nothing. Its inline inset is
// --kit-divided-list-inset-inline, defaulting to --panel-inset-inline: KitPanel sets it to 0 on an inset body, so a
// list inside it is not inset twice, and a list whose rows carry their own full-width background and padding sets it
// to 0 itself.
@Component({ selector: 'fleet-kit-divided-list' })
export class KitDividedList {
  readonly label = input<string | null>(null); // the list's aria-label
}
@Directive({ selector: 'ng-template[fleetKitDividedItem]' })
export class KitDividedItem {}

// engineering:dot-join — renders each part with an aria-hidden `·` in --c-meta after every part but the last,
// --join-gap either side, unbreakable with the part before it, so a wrapped line can end with a dot but never starts
// with one.
@Component({ selector: 'fleet-kit-dot-join' })
export class KitDotJoin {
  // When set, used in place of the projected fleetKitJoinPart templates: a content query sees only templates declared
  // in the template that hosts it, so a kit part re-joining its own consumer's parts passes them here.
  readonly parts = input<readonly TemplateRef<unknown>[] | null>(null);
}
@Directive({ selector: 'ng-template[fleetKitJoinPart]' })
export class KitJoinPart {}
```

### Record header

```ts
// engineering:record-head
@Component({ selector: 'fleet-kit-record-head' })
export class KitRecordHead {
  readonly name = input.required<string>();
  readonly level = input<2 | 3>(3);
  readonly nameRole = input<'name' | 'ref'>('name'); // 'ref' where the record's name is its id, as a chunk's is
  protected readonly parts = contentChildren(KitJoinPart, { read: TemplateRef }); // bound into KitDotJoin [parts]
}
// Slots:
//   [fleetKitRecordLead]           before the name: a project swatch
//   ng-template[fleetKitJoinPart]  meta parts after the name, dot-joined, with a dot between the name and the first
//   [fleetKitRecordActions]        trailing KitButtons, default size
// The head is a size container; below an inline size of 560px the actions wrap onto their own row, trailing-aligned.
// It heads the routine, cadence, scope, finding, proposal, and run detail panes; the chunk headers are another shape.
// Its hairline spans the head's own width, inside the panel inset.
```

```text
≥ 560px:  [swatch] Routine name · slug · active                      [Run] [Edit] [Retire]
< 560px:  [swatch] Routine name · slug · active
                                                 [Run] [Edit] [Retire]
          ──────────────────────────────────────────────────────────── hairline, --line
```

### Palette sweep

```js
// engineering:palette-check — web/scripts/palette-sweep.js, run by structural-gate.js
// Hue tokens are read from tokens.css, not listed here: every custom property whose value is a colour literal and
// whose name is in a hue family, so a new shade of a family is refused without editing the sweep.
const HUE_FAMILIES = ['snow', 'text', 'label', 'amber', 'orange', 'cyan', 'red', 'green', 'grey'];
function hueTokens(tokensCss) {} // → Set of names, e.g. 'amber-hi', 'red-wash-text'

// Refused in a swept file:
//   var(--<hue>) in any value, fallbacks included, and a redefinition `--<hue>:` of a hue token;
//   in a declaration value only, a colour literal: #rgb[a] / #rrggbb[aa], rgb(a)(), hsl(a)(), oklch(), oklab(),
//   lab(), lch(), hwb(), color(), or black or white as a whole value token.
// Swept: every *.css under web/projects/ except fleet/src/lib/core/design/ and fleet/src/lib/kit/.
// A file not yet migrated is named in PALETTE_EXEMPT_FILES, which only shrinks; the sweep fails a listed file that
// no longer offends, so any change that leaves a listed file clean removes it from the list in the same change.
// Retired, list and check together, once the board is migrated.
// The kit is swept for gold alone: a kit stylesheet naming --amber-hi fails, so the kit reaches gold only through
// --c-ref or --c-emphasis.
const PALETTE_EXEMPT_FILES = [];
function assertPaletteDetectorWorks() {}
// must-catch: var(--amber-hi); var(--red, #c33); #f2b25c; rgba(0, 0, 0, 0.4); oklch(70% 0.1 200);
//             a shade planted in a fixture tokens.css that no family had, named in a swept fixture file;
//             color-mix(in srgb, var(--cyan) 5%, black); --text: var(--cyan)
// must-pass:  var(--c-ref); var(--overlay-25); var(--line); var(--chrome-line); var(--panel-inset-inline);
//             var(--project-teal); var(--project-amber); var(--viz-track-hue-0); var(--black);
//             white-space: nowrap; a #panel-id selector
```
