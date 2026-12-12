# Connect work sources and landing repositories

For `epic:rust-hub-cli/projects`.

## Preserve project bindings (product:projects-parity)

A project read supplies the stable identity and the same linked records used to prepare work.

Acceptance:

- Lookups by supported ID, current slug and former slug agree. Listing and re-enabling a retired record retain its
  identity.
- A partial edit preserves omitted fields. Refused links, retirement or stale edits leave other records untouched.
- Link, unlink, base, whole-order and single-position changes are visible on the next project read, including unranked
  repositories.
