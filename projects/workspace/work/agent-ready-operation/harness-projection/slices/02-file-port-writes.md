---
name: file-port-writes
external: github:paul-gross/winter#589
code:
  - winter-workspace/crates/core/src/files.rs::WriteFiles
  - winter-workspace/crates/core/src/files.rs::OsFiles
  - winter-workspace/crates/core/src/files.rs::replace
  - winter-workspace/crates/core/src/files.rs::writable_mode
---

# Links, renames, swaps, tree copies, and replacement in the file port

Extends the write side of the file port with the operations projection writes through: `symlink`, `rename`,
`rename_new`, `exchange`, `copy_tree`, `replace`, and `writable_mode` of [writes.md](../spec/writes.md), Domain. Each
change projection makes is one of these renames or the port's locked update, under
`decision:agent-ready-operation/write-recovery`. Part of `engineering:projection-failure-accounting` and
`engineering:projection-authority`; serves the torn-file and half-copy bullet of `product:projection-recovery`.

## Change

- `WriteFiles` gains the seven methods, and `OsFiles` implements them: `symlink` never replaces; `rename` replaces a
  file or a link itself, never its target; `rename_new` fails `EEXIST` when anything is at the destination, through
  Linux `renameat2` `RENAME_NOREPLACE` and macOS `renamex_np` `RENAME_EXCL`; `exchange` swaps two entries of one
  directory through `RENAME_EXCHANGE` and `RENAME_SWAP`, and returns the `EINVAL` or `ENOTSUP` of a filesystem that
  cannot swap as it is; `copy_tree` copies with links followed, permission bits and modification times kept, and fails
  on a dangling link; `replace` writes beside the target under the directory lock `update` takes and renames over
  whatever is there, a link replaced and never followed, with the given mode or the default bits.
- The private `replace` and `writable_mode` of `files.rs` become these port methods; `update` behaves as before.
- The `WriteFiles` doubles of the existing tests implement the new methods.
- `context/architecture/structure.md`'s description of the write side and the `files.rs` row name the new operations,
  and its Dependencies row of the crate the `renameat2` and `renamex_np` calls go through names `files.rs` among its
  users, with any feature the crate gains.
- No caller uses the new methods yet, apart from tests.

## Acceptance

- Unit tests of `OsFiles` in a temporary tree, one per method:
  - `symlink` writes the target text unresolved; over an existing file, directory, or link it fails and leaves the entry
    as it was.
  - `rename` of a file over a link to a file outside the tree replaces the link and leaves the outside file's bytes
    unchanged; over a non-empty directory it fails `ENOTEMPTY`.
  - `rename_new` to a free name succeeds; to an existing file, an empty directory, or a dangling link it fails `EEXIST`
    and both entries remain.
  - `exchange` of two directories swaps their contents, and of a directory and a missing name fails, changing nothing.
  - `copy_tree` of a tree holding a nested directory, a link to a file, and a file of mode 0750 gives a destination with
    the linked file's bytes as a regular file, mode 0750, and the source modification times to the second; a tree
    holding a dangling link fails; a destination that exists fails.
  - `replace` over a link to a file outside the tree leaves a regular file with the new bytes and the outside file
    unchanged; `Some(0o640)` gives mode 0640; `None` gives the mode of a plain create.
  - `writable_mode` of a file of mode 0644 is 0o644; of a file that cannot be opened for writing it is an error.
- A unit test: no temporary file of `replace` remains beside the target after a failed rename.
- Every existing test passes.
- `cargo dev gate slice` exits 0.

## Out of scope

- The staging names, the `rename_new` and `exchange` fallbacks, and their cleanup, which are the callers':
  `skill-link-install` and `skill-copy-install`.
