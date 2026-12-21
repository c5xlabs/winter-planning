# UI design language

## Design-consistency axis (decision:ui-design-language/consistency-axis)

**Decider:** product owner

The axis is `design-consistency`, scoped `hub`, `runner`, and `kit` as the web suite already divides, and a run judges
each screen both from a real render (the feature env's running app and the workshop) and from source, drafting judged
findings rather than counting patterns, since a pattern count misses what reads wrong; a scripted walk is deferred.

## Warning hue (decision:ui-design-language/warn-hue)

**Decider:** product owner

Warning takes a hue of its own, added to the palette in `tokens.css`, because `--amber` beside the gold that now means
emphasis would read as importance rather than caution; one definition there leaves the operator free to tune it.

## Selection colour (decision:ui-design-language/selection-colour)

**Decider:** product owner

Selection is cyan everywhere, the active tab, nav item, and table-of-contents link included, with no split by kind, so
gold is never a state; the selected states move from gold to cyan within this epic.

## Gold is emphasis (decision:ui-design-language/gold-is-emphasis)

**Decider:** product owner

Gold marks what matters, spent only where the operator's eye should land: a chunk, run, finding, commit, or branch
identifier wherever it appears, a row's own subject, and a headline number. A rule naming what earns gold replaces the
bare "important", because every agent judges its own field important, which is how dates, versions, and fact-list values
turned gold.

## Links are cyan (decision:ui-design-language/links-are-cyan)

**Decider:** product owner

A link is cyan unless it is itself a ref, which stays gold. That gold may or may not be a link is accepted: an
identifier reading as the important thing matters more than its colour saying it is clickable.

## Colour by role (decision:ui-design-language/colour-by-role)

**Decider:** product owner

Board code picks a colour by its role through role tokens, never a palette token, so an agent's choice is the role (ref,
emphasis, link, selected, metadata), which is the decision that matters, and a redesign recolours the board in the token
layer rather than in every screen.

## The kit carries the shapes (decision:ui-design-language/kit-carries-shapes)

**Decider:** product owner

Every shape the board repeats becomes a kit part rather than a written convention: a record header, a panel stack, a
divided list, a dot-join, ref and link styling, a prose measure, and named dialog widths. A part enforces its spacing
and separators by construction, where a written rule only asks.

## The kit owns the panel inset (decision:ui-design-language/kit-owns-inset)

**Decider:** product owner

The space between a panel's border and its content is the kit's, one value for every panel, so no consumer pads its own
panel body. The routine panel pads 8px and the cadence and scope panels 12px today, for panels that look alike.

## Guidance covers what the kit cannot (decision:ui-design-language/guidance-scope)

**Decider:** product owner

Written design guidance states only what no component enforces: which role a piece of text plays, when a section earns
its own panel, and status as text in dense rows. A rule the kit enforces is not restated, so guidance stays short enough
to be read, and correct enough that an agent's pushback from it is worth hearing; the operator overrules it in an
interactive session when a design change needs to.

## Before the redesign (decision:ui-design-language/before-redesign)

**Decider:** product owner

This is its own epic and lands before `epic:ui-redesign` rather than inside it. Consolidating the screens onto role
tokens and kit parts is what makes a redesign cheap, and it is worth having whichever direction the redesign takes.
