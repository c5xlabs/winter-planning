---
epic: ui-design-language
refinement: final
status: in-progress
external: github:paul-gross/blizzard#2634
---

# UI design language

A standalone epic with no product requirements yet; its calls are in [`decisions.md`](./decisions.md).

## The problem

The operator, `persona:application-architect`, reads the board to see what landed, what is stuck, and what it cost, and
the fleet builds most of the screens they read. The board already speaks one visual language across its routine,
cadence, scope, run-delta, and fleet screens, but nothing names it, and the kit lacks the parts a record's detail
repeats. An agent building a new screen copies whichever panel it saw last, so every screen is a fresh copy, and the
copies drift: the middle dot that joins a header line is drawn five ways in three spacings and two colours, a record's
header is hand-built three times, panel insets differ underneath panels that look alike, and the same ref link is
restyled per screen, two of them with no visible keyboard focus.

Colour has drifted furthest. Gold began as the board's mark for what matters, a chunk id or the spend in the header, and
has since spread to dates, versions, values in fact lists, the active tab, and failure in graphs, while a runner's name
is gold in the sidebar and plain in a chunk's tile, and nothing says which is right. A colour that marks everything
stops marking anything, and an agent has no way to tell which use was meant.

The operator notices each inconsistency only after it ships, as a regression no gate caught. Nothing writes the language
down, so no reviewer can hold a change to it, and no gardening pass looks at how a finished screen reads.

## The outcome

The board's repeated shapes come from the kit. An agent building a record's detail reaches for a record header, a panel
stack, a divided list, and a ref, and gets the spacing, separators, actions, focus ring, and colour by construction
rather than by copying, so a new screen matches the old ones without its author having seen them
(`decision:ui-design-language/kit-carries-shapes`).

Colour is chosen by role: an agent says a span is a ref, an emphasis, a link, or metadata, and the token layer decides
what that looks like (`decision:ui-design-language/colour-by-role`). Gold goes back to meaning what matters, spent where
the operator's eye should land (`decision:ui-design-language/gold-is-emphasis`), and a check refuses raw palette colours
outside the token layer and the kit.

What no component can enforce, such as which role a piece of text plays or when a section earns its own panel, is
written down as guidance in `blizzard-context`, and only that (`decision:ui-design-language/guidance-scope`). Agents
building on their own follow it; the operator, at the board in an interactive session, can still overrule it to try
something new.

A `design-consistency` gardening axis judges the board's screens, rendered and in source, against the language, so drift
is caught as a trend rather than found by the operator one screen at a time.

The epic lands before `epic:ui-redesign`. Once every screen draws its colour from roles and its shapes from the kit, a
redesign changes the token layer and the kit rather than every screen (`decision:ui-design-language/before-redesign`).

## What this epic is not

- It sets no rule about what a board surface offers: create versus read, inline edit versus dialog, or label copy.
- It adds one hue to the palette, for warning (`decision:ui-design-language/warn-hue`), and changes no other; choosing
  new colours is `epic:ui-redesign`'s.
