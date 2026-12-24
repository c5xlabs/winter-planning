---
name: release-guidance
external: github:paul-gross/winter#856
depends-on:
  - notes-owed
  - cut-notes
  - release-workflow
code:
  - winter-workspace/crates/dev/src/architecture.rs::documented_commands
  - winter-workspace/crates/dev/src/architecture.rs::reachable
  - winter-workspace/crates/dev/tests/architecture.rs::the_matrix_declares_its_manual_methods_each_with_its_setup_its_success_and_where_it_runs
---

# Document installation, rehearsal and promotion

Write the [user and maintainer guidance](../spec.md#verification-inputs) for `product:complete-workspace-install`,
`product:publish-workspace` and `engineering:release-consumer`. Keep provider prerequisites distinct from
`engineering:cli-runtime-baseline` and parity review separate under `decision:parity-review`.

## Change

- Give the README an install destination for the changelog. Explain exact install, existing selections, direct and
  routed execution, supported CLI targets and known runtime prerequisites. Keep the provider combinations still open
  under `decision:supported-systems` separate from release support. Distinguish released packages from local builds.
- Route contributors to note preparation and the [fork procedure](../spec.md#fork-rehearsal). Keep fork metadata and
  generated changes on the fork. Document the released launcher pin and where to find each target's evidence.
- Document [candidate preparation and promotion](../spec.md#candidate-and-promotion), the maintainer tag boundary and
  recovery. Before any tag, match both successful release checks to the publishing repository and prepared commit. A
  failed candidate needs a higher candidate number. A failed stable release needs a new version starting with a
  candidate.
- Add a release preparation walkthrough in a scratch checkout. Update contributor command checks, the verification
  matrix and its assertions for method ids, setup, location and success evidence.

## Acceptance

- `workspace:architecture` checks that tooling guidance is reachable, links resolve and the documented commands match
  the driver. Unrelated unknown commands still fail.
- The release preparation walkthrough added here takes a scratch checkout from a pending breaking note through a
  candidate cut and the full gate. It finds the upgrade steps and Workspace install link, stops before a tag push and
  identifies the recovery path for failures on either side of announce.
- The same walkthrough stops before tagging when prerelease publishing is disabled despite a current generated workflow
  and a passing Rust gate. Missing or skipped checks, or a success from another commit or repository, also stop the cut.
