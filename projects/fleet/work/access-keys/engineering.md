# Access keys engineering

Engineering for `epic:access-keys`.

## Brief requirements

- engineering:key-hashed-at-rest — The hub stores only a hash of a key, and no log, trace, or API response after
  creation contains its value. Serves `product:named-keys`.
- engineering:key-recognizable — A key's value opens with a fixed, documented prefix, so secret scanners can detect a
  leaked one.
- engineering:key-checked-every-call — The hub resolves a key's expiry, revocation, grant, and person on every request,
  through `engineering:access-model/one-check`. Serves `product:key-bounded-by-person` and `product:key-oversight`.
- engineering:key-ends-streams — Revoking a key or its expiry closes every event stream opened with it. Serves
  `product:key-oversight`.

## Open questions

- **Engineering:** How the CLI chooses between a key and a stored session when a machine holds both.
