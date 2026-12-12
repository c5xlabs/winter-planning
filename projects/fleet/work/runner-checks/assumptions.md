# Runner check assumptions

## Default selection (assume:default-selection)

We assume a maintainer who supplies only a name and command wants `always`, since `product:changed-repositories` does
not specify a default. Workspace checks always run when requested because they have no single repository base.

## Order and repetition (assume:check-order)

We assume authors who write `[build, test]` expect every build to finish before testing starts and each target to run
only once even if a name repeats. `product:check-selection` specifies membership but not order or repetition.

## Diagnostics on stderr (assume:stderr-tail)

We assume agents need a separate, equally bounded tail of stderr because many failing tools write diagnostics only there
and `product:output-tail` reserves the full stdout allowance for the maintainer's summary.

## Time limits (assume:check-timeout)

We assume authors expect the same configurable per-command timeout and 600-second default as existing worker checks.
`product:check-routing` covers the outcome of a timeout but does not set its duration.
