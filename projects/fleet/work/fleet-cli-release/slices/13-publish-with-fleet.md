---
name: publish-with-fleet
external: github:paul-gross/blizzard#2885
depends-on:
  - verify-tagged-inventory
  - rehearse-native-matrix
  - enforce-candidate-proof
  - cover-client-change-notes
  - use-released-launcher
  - document-release-cutover
code:
  - blizzard/tests/guards/test_release_workflow.py::test_build_waits_for_the_rehearsal_and_runs_past_it_only_when_skipped
  - blizzard/tests/guards/test_release_workflow.py::test_the_release_is_published_once_and_never_edited
  - blizzard/tests/guards/test_release_workflow.py::test_verify_runs_last_and_proves_the_tag_it_just_published
  - blizzard/tests/guards/test_release_workflow.py::test_release_notes_are_generated_not_auto_generated
  - blizzard/tests/guards/test_release_client_publication.py::test_a_client_leg_that_did_not_succeed_stops_the_push_and_the_publication
  - blizzard/tests/guards/test_release_client_publication.py::test_every_protected_boundary_refuses_a_rerun
  - blizzard/tests/guards/test_release_publication.py::test_a_draft_or_published_release_for_the_tag_is_refused
  - blizzard/tests/guards/test_verify_release.py::test_changed_or_missing_public_notes_fail_the_notes_check
  - blizzard/tests/unit/tools/change_notes/test_client_availability_note.py
---

# Publish and verify the clients in the existing Fleet release

Connect [publication](../spec.md#publication), [clean install](../spec.md#clean-install) and
[recovery](../spec.md#failure-and-recovery) for `engineering:combined-inventory`, `engineering:client-installation` and
`engineering:client-notes`. Deliver `product:published-clients` and `product:install-either-client` together under
`decision:fleet-cli-release/inventory-cutover`.

## Change

- Move the staged pins to the [root marker](../spec.md#data) and update their consumers in the same change that connects
  the matrix to `release.yml`. Require success on every tag, including borrowed promotions.
- Collect outside the Docker context before image push. Transfer identical bytes after the push, check the final
  inventory before attestation and retain a single immutable publication. Put rerun and duplicate checks at each
  protected boundary. Follow the standalone verifier with all four native install jobs.
- Update workflow guards and add the [availability note](../spec.md#release-notes), accounting for any intervening cut.
- Wire the promotion note selector to the candidate proof and pass the digest through to the public body check.

## Acceptance

- `blizzard:ci-workflows` and `blizzard:unit-test-scoped`: simulate candidate, promotion and patch paths. A missing
  marker or any failed, skipped or cancelled mandatory client check prevents image push and publication. Review the
  exact permissions, inventory transfer, notes, latest flags and one publish call.
- `blizzard:unit-test-scoped`: partial reruns cannot push an image, publish over a draft or repair failed verification.
  A rejected publish after image push reports the digest. A failed verifier or install leaves the release untouched.
  Existing wheel and image proofs, historical inventories and the development channel still pass.
- `blizzard:change-notes`, `blizzard:unit-test-scoped` and `blizzard:compat`: with and without an intervening cut, one
  availability note renders alongside service notes and the addition preserves supported service contracts.
- `blizzard:unit-test-scoped`: stable publication uses the verified candidate body, including newly enabled flag
  summaries. Changed notes before publication block image push; a mismatch on the public page fails verification.
- `blizzard:ci` and `fleet-cli:release-evidence`: the PR rehearsal passes with the root pins and no staged fallback.
