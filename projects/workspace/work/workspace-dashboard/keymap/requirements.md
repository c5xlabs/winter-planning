# Dashboard keymap requirements

For `epic:workspace-dashboard/keymap`.

## Navigate with a recoverable keymap (product:dashboard-keyboard-control)

An engineer can adapt the dashboard's keys to their own habits without a broken binding locking them out.

Acceptance:

- Every remappable dashboard action has a stable, documented name and a default key, and the engineer can bind it to an
  ordinary key, a modifier chord, a leader key they choose, or a multi-key sequence whose wait between keys they set.
- A binding that is both a complete action and the start of a longer sequence runs when the wait runs out without
  another key.
- An invalid binding is reported when its screen opens and leaves that action on its default key; an unknown action name
  is reported and ignored, except an extension action's, which is ignored without a report under
  `decision:workspace-dashboard/contribution-scope`; two actions bound to the same key where both are active are
  reported. None of these discards the engineer's other bindings.
- Ctrl+C quits the dashboard whatever the keymap holds.
- Bindings are read when the dashboard opens; a changed binding takes effect after a restart, under
  `decision:workspace-dashboard/freshness-boundary`.
- The failure history's keys and the agent view's back key are fixed and are not among the remappable actions.
