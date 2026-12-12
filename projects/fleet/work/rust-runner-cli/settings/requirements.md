# Configure a live host and its workspaces

For `epic:rust-runner-cli/settings`.

## Guard edits by scope and revision (product:settings-parity)

Agents can inspect and update supported settings under `decision:settings-cli-scopes` without writing the daemon store.

Acceptance:

- Host and runner reads, changes, set and unset preserve value types and defaults. Host export round-trips; dry-run
  apply does not persist.
- Workspace and subscription operations keep revision conflicts, retired visibility and re-enable behavior. Omitted
  fields remain unchanged.
- Prompt installation retains sample validation and overwrite protection. Clearing affects the selected workspace. An
  unavailable host cannot trigger a file-only installation.
