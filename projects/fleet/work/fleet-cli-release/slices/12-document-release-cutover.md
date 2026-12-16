---
name: document-release-cutover
external: github:paul-gross/blizzard#2884
depends-on:
  - rehearse-native-matrix
  - enforce-candidate-proof
  - verify-tagged-inventory
---

# Prepare the release and recovery instructions for the cutover

Apply [operator handoff](../spec.md#operator-handoff) and [failure and recovery](../spec.md#failure-and-recovery) to
`product:published-clients` and `product:install-either-client` under `engineering:promotion-proof` and
`engineering:client-installation`. Scope the procedure to [marked trees](../spec.md#data).

## Change

- Document the two inventory shapes, exact role commands, launcher selection, source overrides and isolated homes in the
  Blizzard operator docs. Distinguish staged proof from public availability.
- Update the companion `blizzard-workspace` release and patch procedures to use the marker, matching mock tags and
  candidate evidence, including for patches. Keep the unmarked branch usable.
- Align Blizzard's `docs/deployment/recovery.md` and the `blizzard-context` crash-sweep instructions: only unmarked
  patches can substitute a full sweep for a candidate.
- Include recovery for image-only publication, failed installs and superseded candidates. Require complete native
  results before transfer and name the first official proof owned by `epic:winter-rebrand/repository-migration`.

## Acceptance

- `blizzard:docs-references` and `blizzard:change-notes`: the operator pages resolve and agree with the note format.
- `fleet-cli:release-evidence`: walk the instructions with staged results and fixture job histories for unmarked and
  marked cuts. Missing legs, failed post-publication evidence or a partial rerun cannot authorize promotion. A verified
  candidate still awaiting promotion blocks transfer until promoted or explicitly set aside.
