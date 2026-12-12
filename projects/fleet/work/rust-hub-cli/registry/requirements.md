# Manage the Hub registry of hosts and runners

For `epic:rust-hub-cli/registry`.

## Control remote eligibility and identity (product:registry-parity)

The Hub remains the authority for registrations, assignments and remote pauses.

Acceptance:

- Add and enroll expose a newly issued token exactly once. Revoke leaves the record; reinstating a retired runner still
  requires enrollment.
- Adoption is all or none. Release preserves runner identity. Retiring a host revokes its token and retires every runner
  under it. Held chunks block retirement unless `--force` releases them and reports their IDs.
- The next-claim view explains skipped work. Pausing at the Hub leaves current work running and does not clear the local
  pause.
