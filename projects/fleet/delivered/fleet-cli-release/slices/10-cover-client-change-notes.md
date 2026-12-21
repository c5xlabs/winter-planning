---
name: cover-client-change-notes
external: github:paul-gross/blizzard#2882
code:
  - blizzard/src/blizzard/tools/change_notes/owed.py::is_watched
  - blizzard/src/blizzard/tools/change_notes/owed.py::_surface_trigger
  - blizzard/tests/unit/tools/change_notes/test_render.py::test_stable_tag_on_candidates_commit_does_not_repeat_its_flag
---

# Include Rust client changes in Fleet release notes

Extend the existing [release notes](../spec.md#release-notes) contract for `engineering:client-notes` and
`product:published-clients` under `decision:fleet-cli-release/release-unit`.

## Change

- Watch role and shared production inputs in the existing note judgment. Document their scope and reasoned waivers in
  `changes/README.md`.
- Exercise the shared cut and render path for changes affecting either or both roles alongside service notes.
- Add the promotion note selector against a fixture candidate tag and digest. Preserve the candidate's entire body after
  validating the stable compatibility report. Leave publication disconnected.

## Acceptance

- `blizzard:unit-test-scoped`: watched changes, including the prompt alone, need a note or allowed waiver, unrelated
  files stay outside the rule and the release-cut exemption holds. A breaking change still needs its upgrade text.
- `blizzard:change-notes` and `blizzard:unit-test-scoped`: enable a flag in a candidate with client, service and upgrade
  notes. The selected promotion body matches the candidate byte-for-byte even when the stable render omits the flag.
  Preserve unmarked rendering and reject a wrong tag, changed body or unnamed break.
