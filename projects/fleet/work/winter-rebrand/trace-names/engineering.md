# Trace name engineering requirements

For `epic:winter-rebrand/trace-names`.

## Break trace names once (engineering:trace-schema)

For `product:trace-names`, rename the trace contract in the release that removes the old command names, so a backend can
tell the two shapes apart.

Acceptance:

- That release raises the trace schema version and the instrumentation scope version together. Each renamed attribute
  keeps its type and meaning, and no assembled span carries a Blizzard service or attribute name. Trace and span ids
  derive as before, so work open across the upgrade keeps one trace.
- Fleet's span receiver accepts spans from a client of the previous release and forwards them under Winter names only.
