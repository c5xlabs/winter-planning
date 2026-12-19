# Agents that act on the hub engineering

Engineering for `epic:agent-access`.

## Brief requirements

- engineering:runner-token-unchanged — The runner's own credential keeps exactly the reach it has today; an
  agent-operator's credential is a separate, short-lived one the hub issues per work. Serves `product:work-identity` and
  `product:scoped-credential`.
- engineering:checked-at-the-hub — The agent's grant and the queuer's bound are enforced by the hub on every act the
  credential makes, through the same check a member's session passes (`engineering:access-model/one-check`), never by
  the runner or the agent. Serves `product:run-modes` and `product:bounded-by-queuer`.
- engineering:hub-steps-apart — A step that acts on the hub never shares or resumes a session with one that does not, so
  a builder's session is never handed the credential. Serves `product:work-identity`.
- engineering:fleet-session-credential — The CLI knows when it runs inside a session a runner launched, and there takes
  only the credential the runner passed it, failing without one rather than falling back to the machine's stored session
  or key. Serves `product:work-identity`.
- engineering:hub-acts-in-step-trace — An agent-operator's commands, and the hub requests they make, nest in the trace
  of its step as a builder's do. The spans go out through the runner, so the session never holds a trace backend's
  credential.

## Open questions

- **Engineering:** Whether the agent acts through the blizzard CLI with the issued credential, the same surface a person
  uses, or through a narrower one.
