# Use an existing Hub identity

For `epic:rust-hub-cli/access`.

## Select the principal and tenant (product:access-parity)

An agent can reuse the operator's saved session for the selected Hub URL without signing in again.

Acceptance:

- Explicit selectors win over environment defaults. A tenant refusal identifies available choices without retrying the
  action in another tenant.
- Browser, no-browser and paste-code login remain distinct. Cancelling login leaves the previous usable session intact.
- Logout clears the intended local session. Signing-key rotation requires `user:manage` and does not log out other
  callers.
