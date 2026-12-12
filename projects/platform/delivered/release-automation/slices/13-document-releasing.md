---
name: document-releasing
external: github:c5xlabs/winter#48
depends-on:
  - change-note-owed-gate
  - rehearse-release
  - release-governance
---

# Document the release procedure and installation

Write the maintainer procedure and the install instructions, and route agents and contributors to them. Delivers the
documented procedure of `product:publish-platform-release`, the browser-download step, and the documentation parts of
`engineering:homebrew-distribution` and `engineering:release-integration`, following the [flows](../spec.md#flows).

## Change

- `context/tooling/releasing.md` covers prerequisites (repository settings, the attestation permission, the absence of
  tap credentials), the target matrix, cutting a candidate, promoting it, reading a failed run, and superseding a
  release that failed verification. A candidate that did not announce or failed verification is replaced by the next
  candidate, never promoted. It cites the `winter-context` release governance rather than restating it.
- `README.md` gains `## Install`: downloading the archive for a target, checking it with `sha256sum` and
  `gh attestation verify`, and the `xattr -d com.apple.quarantine` step for a browser-downloaded macOS archive.
- `changes/README.md` and `AGENTS.md` route anyone landing a change to the note format and the owed gate; `AGENTS.md`
  routes release tasks to `releasing.md`.
- `context/verification/matrix.md` lists the `cargo dev notes` and `cargo dev notices` methods and the release scripts'
  tests.

## Acceptance

- `cargo dev check` passes, including rumdl and dprint over the new Markdown.
- Every command in `releasing.md` and `## Install` exists in the tree it documents, and `README.md`'s `#install` anchor
  resolves from the release notes' Installing link.
