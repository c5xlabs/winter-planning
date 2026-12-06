# Writes

How projection changes a harness directory so that no reader sees a torn file or a half-copied skill, and what an
interrupted or competing run leaves. Nothing excludes one run from another and no transaction spans harnesses
(`decision:agent-ready-operation/write-recovery`); every change below is a single rename or the port's locked update,
and a run that stops between them leaves what the next run repairs. Interruption here is the process stopping: written
file contents are flushed to the device, as the file port's update already does, but no directory is synced, so a crash
of the host can lose a rename.

## Domain

```rust
// crates/core/src/files.rs — changed by this epic: WriteFiles gains, and OsFiles implements
// engineering:projection-failure-accounting, engineering:projection-authority
/// A new symbolic link at `link` whose text is `target`, not resolved. An entry at `link`, even one that appeared
/// after the caller looked, is an error: symlink(2) never replaces.
fn symlink(&self, link: &Path, target: &Path) -> io::Result<()>;
/// rename(2) of `from` over `to`, in one step. A file or a symbolic link at `to` is replaced, the link itself and
/// never its target; an empty directory at `to` is replaced only by a directory; a non-empty one is ENOTEMPTY.
fn rename(&self, from: &Path, to: &Path) -> io::Result<()>;
/// rename of `from` to `to` that fails with EEXIST when anything is at `to`: Linux renameat2 RENAME_NOREPLACE,
/// macOS renamex_np RENAME_EXCL.
fn rename_new(&self, from: &Path, to: &Path) -> io::Result<()>;
/// Swaps two existing entries of one directory in one step: Linux renameat2 RENAME_EXCHANGE, macOS renamex_np
/// RENAME_SWAP. EINVAL or ENOTSUP where the filesystem cannot swap (NFS, older ZFS, FUSE and virtiofs, Docker bind
/// mounts on macOS, SMB, exFAT): the caller falls back, Interfaces.
fn exchange(&self, a: &Path, b: &Path) -> io::Result<()>;
/// Copies the tree at `source` to `dest`, which must not exist: links followed, permission bits and modification
/// times kept, as Python's shutil.copytree with copy2. A dangling link in the tree is an error.
fn copy_tree(&self, source: &Path, dest: &Path) -> io::Result<()>;
/// Writes `content` to a file created beside `target` and renames it over `target`, whatever is there, without
/// reading it: a symbolic link is replaced by the file, never followed. Taken under the directory lock update takes.
/// The new file gets `mode` when given, the caller's writable_mode of a file it cannot read, and the default
/// permission bits otherwise.
fn replace(&self, target: &Path, content: &[u8], mode: Option<u32>) -> io::Result<()>;
/// The permission bits of the file at `path`, opened for writing; an error when it cannot be. files.rs's private
/// writable_mode, which update uses, made a port method.
fn writable_mode(&self, path: &Path) -> io::Result<u32>;
```

## Interfaces

```text
# engineering:projection-failure-accounting
staging name  "<p>-.winter-staging-<suffix>" in the destination's own directory, p the pass's prefix, created
              exclusively: create_new or mkdir, and on EEXIST again with a new fastrand suffix, the exclusive retry
              of the file port's create_beside (files.rs:359), whose pid and sequence suffix alone repeats across
              containers
              # owned by p (skills.md, Owned names), so the exclude globs cover it; never a Skill* event, never live
              # every error path removes it before the RepoError returns: copy_tree, the transform, each rename
agent copy    the file port's update when the target is a file it can read; replace when it is a symbolic link, or a
              file it cannot read but can open for writing, whose mode it keeps (agents.md, One write)
skill link    replaced: a link made at a staging name, then rename over the destination: the old link or the new
              new:      symlink at the destination itself, so an entry that appeared after the check is an error
skill copy    new:      copy_tree to a staging name, transform its SKILL.md, then rename_new to the destination
              replaced: copy_tree to a staging name, transform, then exchange with the destination, and remove the
                        staging name, which now holds the old tree
              rename_new EINVAL or ENOTSUP, where the filesystem takes no rename flag: plain rename, which fails
                        ENOTEMPTY or ENOTDIR over an entry a competing run put there
              exchange EINVAL or ENOTSUP: rename the destination aside to a second staging name, rename the new tree
                        in, then remove the old one; between the two renames the destination is briefly absent
              the old tree that cannot be removed stays under its staging name, for the prune (skills.md)
removal       the file port's remove: a link itself, never its target
```

The reference deletes then recreates (`extension_skill_install.py:89-92,250-260`); a reader there can see a missing or
half-copied skill. The staged steps change no outcome a caller can observe on a run that completes, so they are no
registered deviation (`decision:visible-gap-policy`).

## Flows

### Interruption and competing runs

```text
# product:projection-recovery
stopped between harnesses     the harnesses before are current, the rest as they were; the next run finishes them
stopped inside a skill copy   the destination is the old tree or the new one, whole, or, where exchange fell back,
                              absent with the old tree under a staging name; a staging tree may remain, and the next
                              run's prune removes it
stopped between an agent's copies
                              some harnesses carry the new copy, others the old; the next run writes the rest
two runs at once              neither leaves a torn file or a half-copied tree. Links and agent copies: the later
                              rename wins. A new skill copy: the second rename_new fails EEXIST, a RepoError, while
                              the first tree stands. A replaced copy: each exchange swaps whole trees, so the later
                              wins. A run's prune can remove the other's staging tree, which fails that run's copy
                              as an io::Error, a RepoError the next run repairs
overlapping prefixes          "kit" and "kit-x" projected in one run: fan-out 1 runs them concurrently, and each
                              prunes the other's dashed entries (skills.md, Owned names), so the end state depends
                              on their order, as in the reference; neither prunes the other's staging names
```
