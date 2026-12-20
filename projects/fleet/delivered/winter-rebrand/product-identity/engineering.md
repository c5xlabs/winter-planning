# Product identity engineering requirements

For `epic:winter-rebrand/product-identity`.

## Separate product copy from payloads (engineering:display-boundary)

For `product:fleet-identity`, change owned presentation strings without rewriting data rendered alongside them. Check
both frontend builds and their embedded distributions.

Acceptance:

- A fixture with identical words in a product label and a user value changes only the label. Routes, selectors used as
  public automation contracts, storage keys and machine-readable error discriminators keep their meanings.
- Both packaged apps expose the intended document title and accessible shell name before and after loading.

## Validate suggested actions (engineering:example-accuracy)

Check actionable examples against the version and role they claim to address, and render each board example with an
explicit target, for `product:actionable-guidance`.

Acceptance:

- Distinguish current examples from historical text, versioned migration instructions and machine identifiers. Validate
  commands and options without executing mutations.
- A broken context route or a suggested live operation absent from the named role fails validation. Locally executed
  maintenance examples are checked against their service tooling, not the Rust HTTP clients.
- A board example names its hub and tenant explicitly, so a client with conflicting defaults queries only the shown
  work. With either unknown, the board offers no runnable command. No rendered example contains a credential.
