# Fleet command compatibility

For `epic:fleet-cli-parity`.

## Existing callers (product:existing-callers)

Agents can operate a running Hub or Runner over HTTP, including through hidden command aliases. Changing the entry point
from `blizzard` to `winter` does not require upgrading the service at the same time.

Acceptance:

- `winter hub` and `winter runner` work as separately installed roles. API calls need neither Python on the client nor
  an installation of the other role. Help and version work without a service or workspace.
- Calling a role without a command shows help and starts no process. Neither role claims the Python executable names.
- Scripts can replace the executable prefix alone. Optional inputs can be omitted, repeated values keep their order, and
  a command reading stdin does not prompt for the same value.
- Commands use only their live HTTP path. An absent daemon produces the command's connection failure without opening a
  store, starting a service or running a local pass.

## Observable results (product:agent-results)

An agent can make the same next decision from either client's result.

Acceptance:

- A caller can reuse existing parsers for JSON, line-oriented output, plain text and exported documents. Field names,
  types, nulls, omission, ordering, pagination, raw content, final newlines and the split between streams survive.
- Scripts can distinguish success (0), an operational failure (1) and invalid usage (2). Takeover passes through the
  interactive session's exit status after successful cleanup. Heartbeat and session-end warn and return success on
  missing worker identity, an unreachable runner or an HTTP refusal.
- Given the same starting state, both clients leave the same durable changes. A preview does not apply the proposed
  changes. A later refusal does not undo earlier accepted requests. A lost reply cannot cause a second submission.
- The caller still gets useful diagnostics where Python crashed, under `decision:reference-crashes`.

## Authority across handoffs (product:role-boundaries)

Operator sessions, host identities and injected worker credentials keep their distinct powers.

Acceptance:

- Changing hub, tenant, project, host, runner or lease cannot carry authority into an unrelated target. No command falls
  back from a rejected worker request to an operator session or from a remote request to a local store.
- Tokens appear only in the intended issuance result. Help, errors, traces and ordinary listings never reveal them.
- An existing agent workflow can submit work, observe a claim, read context, stage an artifact, ask for input, resume
  after an answer and report completion with either client on either side. A refused action stops that step.
