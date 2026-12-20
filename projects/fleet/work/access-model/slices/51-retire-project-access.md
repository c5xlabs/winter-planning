---
name: retire-project-access
depends-on:
  - turn-on-project-access
---

# Retire the project access flag

Removes `project-access` and its off path, under `decision:access-model/landing`. It merges once a stable release later
than the one that turned the flag on has shipped with it.

## Change

- Every read of the flag, its 404 answers, the board's guards, and the off-path tests go. The surfaces stay as released.
- The name moves to the registry's retired list.

## Acceptance

- Nothing names the flag but the retired list, and the retirement is due. Verify with `blizzard:unit-test-scoped` and
  `blizzard:flag-lifecycle`.
- No released surface changed. Verify with `blizzard:compat`.
