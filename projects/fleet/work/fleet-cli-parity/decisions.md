# Fleet CLI parity decisions

## Refusal identity (decision:fleet-cli-parity/refusal-identity)

**Decider:** product owner

Both Rust clients dispatch on problem `type`, consulting legacy `detail.code` only when `type` is absent. Different
refusals share statuses and wording can change, so the clients do not inherit Python's status-only hints.

## Verification authority (decision:fleet-cli-parity/verification-authority)

**Decider:** product owner

Register Rust checks in Blizzard's authoritative verification matrix before using them as evidence. A separate README
cannot tell reviewers following the matrix which checks establish parity.
