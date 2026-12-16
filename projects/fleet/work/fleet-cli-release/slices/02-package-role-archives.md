---
name: package-role-archives
external: github:paul-gross/blizzard#2874
depends-on:
  - build-tagged-clients
---

# Produce and validate one component archive per role

Implement `pack` and `check` in [Fleet packaging commands](../spec.md#fleet-packaging-commands) to deliver the
[archive contract](../spec.md#archive-and-formula) for `engineering:client-archives` and `product:install-either-client`
under `decision:fleet-cli-release/native-packaging`.

## Change

- Package the final executables with the license, generated notices and role-specific static manifests. Emit the two
  archive and checksum pairs per target.
- Validate the exact file set, contents, modes and installer bounds before extracting. Keep validation independent of
  the host's ability to run the target binary.

## Acceptance

- `blizzard:unit-test-scoped`: fixture packages for both roles and all targets match the declared paths, input bytes and
  digests. The static manifests lack cache identity fields.
- `blizzard:unit-test-scoped`: missing or extra entries, links, traversal, duplicate names, wrong role, lost execute
  permission, damaged or oversized input and stale checksums fail before execution.
