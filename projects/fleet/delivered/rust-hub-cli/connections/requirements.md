# Maintain forge access without exposing secrets

For `epic:rust-hub-cli/connections`.

## Keep credential values private (product:connections-parity)

Operators can maintain the forge, its credentials and their secret references independently.

Acceptance:

- Creating or replacing a secret reads stdin. Only metadata appears in results, diagnostics and later reads.
- A credential check reports its findings without updating the credential. An unchanged edit keeps the same revision.
- Retirement conflicts identify dependent records. A credential backed by a retired secret cannot silently become
  usable.
