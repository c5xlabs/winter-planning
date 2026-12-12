# Publish the outputs of a leased step

For `epic:rust-runner-cli/artifacts`.

## Keep staged and published outputs distinct (product:artifacts-parity)

Workers can submit declared node outputs and inspect published artifacts without expanding their lease authority.

Acceptance:

- Names with slashes are literal. Scope, node, epoch, all-epochs and raw-content selection retain ambiguity and
  wrong-kind errors.
- The list marks staged entries. Empty stdin leaves a prior submission untouched.
- A refused published read keeps the original error without a staged lookup or hint, even when the same name is staged.
  Workers can read their submissions directly with `artifact staged` (`decision:fleet-cli-parity/refusal-identity`).
- Create and its deprecated alias accept stdin. Commit records the supplied repository, branch, SHA and optional
  environment; it neither pushes nor completes the chunk.
