# Reconcile findings and proposals after a run

For `epic:rust-hub-cli/findings`.

## Preserve review history (product:findings-parity)

An agent can inspect a run and manage its findings and proposal links without reconstructing state from text.

Acceptance:

- Run lists retain project and time filters. Detail shows the recorded outcome and changes in the finding set.
- Resolve, confirm gone, withdraw, supersede and reopen retain their distinct reasons and affected IDs. A default list
  and a list including gone findings remain distinct.
- Creating, editing and linking proposals preserves unrelated links. Passing records a reason; accepting retains the
  returned work references.
