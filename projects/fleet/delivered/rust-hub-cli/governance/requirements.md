# Administer tenants and membership

For `epic:rust-hub-cli/governance`.

## Keep grants at their intended level (product:governance-parity)

An administrator can inspect and change membership without crossing an authority boundary.

Acceptance:

- Renaming keeps the tenant ID returned at creation. Deletion requires confirmation unless `--yes` is given, refuses the
  last open tenant and distinguishes a closed tenant awaiting cleanup from a completed deletion.
- Inviting, inspecting and revoking distinguish accepted, live and expired invitations. Revocation does not undo an
  accepted membership.
- Removing the final hub administrator is refused. A hub grant alone confers no tenant role.
