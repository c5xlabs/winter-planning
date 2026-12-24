---
name: tag-checks
external: github:paul-gross/winter#847
depends-on:
  - component-metadata
  - note-validation
---

# Bind a release tag to its repository

Build the [release repository check](../spec.md#release-repository) for `product:publish-workspace`,
`product:rehearse-workspace-release` and `engineering:fork-publication`. Apply
`decision:platform/component-install/workspace-rehearsal` at both [distribution](../spec.md#distribution) checks.

## Change

- Classify the tag push from the event's repository flags and Cargo URL. Use the normalized event repository for release
  lookups. Only a public fork outside the reserved names can rehearse, and only with a candidate.
- Check tag syntax, package versions, cut notes, absence of an existing release and the required job list. Reject a live
  tap publisher. Keep stable publication closed until `promotion-check` supplies its proof.
- Add the local plan and publish workflows calling the same check. Add scratch release fixtures with fake GitHub replies
  to the driver tests under [Verification inputs](../spec.md#verification-inputs).

## Acceptance

- `workspace:architecture` runs the check with fixture events. A matching official non-fork and a matching public fork
  accept candidates. The pre-transfer upstream, a private fork, a stable fork tag and a mismatched URL fail.
- `workspace:architecture` rejects missing or non-boolean flags and either tag form at the official name with a true or
  unknown fork flag. No rejected event falls through to another source.
- `workspace:architecture` observes a named failure at both boundaries for a malformed or mismatched version, pending or
  missing notes, an existing release, an incomplete workflow or an inconclusive release lookup.
