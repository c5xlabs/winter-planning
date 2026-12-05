# Artifact space decisions

## Trailing line break in a kind (decision:agent-ready-operation/artifact-space/kind-line-break)

**Decider:** product owner

A kind ending in a line break is refused like any other malformed kind. The reference tool's pattern let one through, as
Python's `$` matches before a final newline, and printed a path split over two lines, which breaks the one-line answer a
caller captures.

## Path normalization (decision:agent-ready-operation/artifact-space/path-normalization)

**Decider:** product owner

The printed path is joined lexically, as the reference tool joins it: `.` segments and repeated separators drop out,
`..` is kept, and nothing is resolved against the filesystem. The directory named is the same either way, and a lexical
answer needs no existing destination.
