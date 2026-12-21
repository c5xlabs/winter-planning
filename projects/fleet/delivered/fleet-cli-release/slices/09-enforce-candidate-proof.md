---
name: enforce-candidate-proof
external: github:paul-gross/blizzard#2881
code:
  - blizzard/tests/guards/test_borrowed_proof.py::test_a_promotion_without_a_candidate_run_is_refused
  - blizzard/tests/guards/test_release_workflow.py::test_proof_runs_first_and_alone_holds_the_actions_scope
---

# Bind stable promotion to the newest verified candidate

Implement [release identity](../spec.md#release-identity) and [failure handling](../spec.md#failure-and-recovery) in
`scripts/borrowed-proof.sh` for `engineering:tagged-clients`, `engineering:promotion-proof` and
`product:published-clients` under `decision:fleet-cli-release/patch-candidates`.

## Change

- Validate tag grammar and refuse previously published tags. Resolve the highest candidate number across matching tags
  before checking the exact prerelease, commit and latest workflow conclusion.
- Keep `borrowed` and the direct patch route for unmarked trees. Only marked trees require patch candidates and the
  added install jobs. Check the named verifier on both paths, with no dependency on a future workflow job for an
  intervening cut.
- Expose the verified candidate tag and body digest for [release notes](../spec.md#release-notes) on marked promotions.
  Extend the exact output guards without changing which jobs can query Actions.

## Acceptance

- `blizzard:unit-test-scoped`: mocked paginated responses select `rc.10` ahead of `rc.9`. A missing, unpublished,
  wrong-commit, cancelled or failing newest candidate is never masked by an older successful run.
- `blizzard:unit-test-scoped`: candidates and legacy direct patches run the suite. An unmarked promotion needs no client
  jobs. Marked promotions, including patches, fail for absent proof, skipped targets or failed-then-green reruns.
  Invalid tags, duplicate published releases and failed API calls stop before build.
- `blizzard:unit-test-scoped`: marked promotions supply the exact selected candidate and digest of its full body; an
  empty body fails the proof.
