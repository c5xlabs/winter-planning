---
name: collect-client-inventory
external: github:paul-gross/blizzard#2877
depends-on:
  - package-role-archives
code:
  - blizzard/tests/guards/test_release_inventory.py::test_checksums_cover_every_other_file_sorted_and_verify
---

# Collect four checked bundles without changing publication

Implement `collect` and the [inventory contract](../spec.md#data) at the [publication boundary](../spec.md#publication)
for `engineering:combined-inventory` and `product:published-clients` under `decision:fleet-cli-release/publication`.

## Change

- Require the supplied run ID, commit, version and target in each incoming directory name. Check all four bundles before
  copying any pair into the checked directory outside the Docker build context.
- Exercise the existing inventory assembler on the pre-staged files and the existing wheel, image and report inputs.
  Keep its invocation and the live tag workflow unchanged.

## Acceptance

- `blizzard:unit-test-scoped`: mismatched provenance in a directory name, duplicate, incomplete or corrupt bundles,
  collisions and extra files leave no usable collection.
- `blizzard:unit-test-scoped`: the expanded fixture retains the original assets and adds exactly 16 unchanged files,
  each summed once. The original fixture still passes without client inputs.
