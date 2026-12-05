# Artifact space engineering requirements

For `epic:agent-ready-operation/artifact-space`.

## What already holds

`config_model::space_dir`, delivered by `epic:agent-ready-operation/extension-management`, is the pure lookup from the
loaded `[space]`, the workspace root, and the home directories, including its registered handling of an unknown `~user`;
`winter space` prints it and rebuilds none of it.

## Brief requirements

- engineering:artifact-resolution-purity — The command reads only loaded configuration and the home directories, and
  touches no file at the destination. Serves `product:artifact-destination`.
- engineering:artifact-lexical-path — The command normalizes `space_dir`'s answer lexically before printing it, since
  that lookup joins without normalizing. Serves `product:artifact-location-overrides`.
- engineering:artifact-operand-check — The kind is matched in full before any join, with no character after the last
  allowed one. Serves `product:artifact-kind-safety`.
