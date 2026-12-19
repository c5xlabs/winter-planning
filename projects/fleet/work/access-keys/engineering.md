# Access keys engineering

Engineering for `epic:access-keys`.

## Brief requirements

- engineering:key-hashed-at-rest — The hub stores only a hash of a key, and no log, trace, or API response after
  creation contains its value. Serves `product:named-keys`.
- engineering:key-recognizable — A key's value opens with a fixed, documented prefix, so secret scanners can detect a
  leaked one.
- engineering:key-checked-every-call — The hub resolves a key's expiry, revocation, grant, and person on every request,
  through `engineering:access-model/one-check`. Serves `product:key-bounded-by-person` and `product:key-oversight`.
- engineering:session-before-key — When a machine holds both a live signed-in session and a key, the CLI uses the
  session; signing out, or the session lapsing, leaves the key in use. A person can always sign out to reach the key,
  where nothing comparable would set a key aside. Serves `product:key-acts-as`.
- engineering:key-install-hidden-input — Installing a key reads it from a prompt or standard input, never from a command
  argument, and stores it readable by its owner alone. Serves `product:manage-keys`.
- engineering:key-ends-streams — Revoking a key or its expiry closes every event stream opened with it. Serves
  `product:key-oversight`.
