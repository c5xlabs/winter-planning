---
name: prove-key-journey
external: github:c5xlabs/winter-fleet#3170
depends-on:
  - redact-keys
  - cli-login-code
---

# Prove a key from code to revocation

Proves the whole path with a real hub and the real client, which no entrypoint's slice crosses: `product:named-keys`,
`product:approve-by-code`, and `product:key-oversight` together.

## Change

- The service tier gains a spec, on a hub with sign-in and the flag on, whose machine has an empty home and no browser.
- Any fault it finds is fixed here.

## Acceptance

- The machine asks for a code, a person's session approves it as a key, and the machine reads the queue with no sign-in
  (`blizzard:service-test-scoped`).
- Approved as a sign-in instead, the next command works (`blizzard:service-test-scoped`).
- A pasted key does the same with nobody to approve a code (`blizzard:service-test-scoped`).
- The machine moves to a replacement while the old key works; after the old one is revoked the machine goes on, and
  after its own is revoked it is refused (`blizzard:service-test-scoped`).
- The hub's logs and exported spans from the run hold no key's value (`blizzard:service-test-scoped`).
