# Access keys engineering

Engineering for `epic:access-keys`.

## Brief requirements

- engineering:key-hashed-at-rest — The hub stores only a hash of a key, and no log, trace, or API response after
  creation contains its value. Serves `product:named-keys`.
- engineering:key-recognizable — A key's value opens with a fixed, documented prefix, so secret scanners can detect a
  leaked one.
- engineering:key-checked-every-call — The hub resolves a key's expiry, revocation, grant, and person on every request,
  through `engineering:access-model/one-check`. Serves `product:key-bounded-by-person` and `product:key-oversight`.
- engineering:session-before-key — When a machine holds both a live signed-in session and a key, and the command names
  no key, the CLI uses the session; signing out, or the session lapsing, leaves the key in use. Inside a session the
  fleet runs neither applies (`engineering:agent-access/fleet-session-credential`). Serves `product:manage-keys`.
- engineering:key-install-hidden-input — Installing a key reads it from a prompt or standard input, never from a command
  argument, and stores it readable by its owner alone. Serves `product:manage-keys`.
- engineering:standard-device-grant — Approval by code follows the OAuth device authorization grant, RFC 8628, polling
  interval included. Attempts to enter a code are rate-limited, so a live one cannot be found by guessing. Serves
  `product:approve-by-code`.
- engineering:machine-name-unverified — The name a machine gives itself is shown as its own claim, beside the address
  the request came from. Serves `product:approve-by-code`.
- engineering:key-ends-streams — Revoking a key or its expiry closes every event stream opened with it. Serves
  `product:key-oversight`.
