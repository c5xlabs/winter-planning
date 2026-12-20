---
epic: winter-rebrand/automation-hold
refinement: outline
status: planned
---

# Hold the fleet still while it moves

Part of `initiative:winter-rebrand`. Product requirements live in [requirements.md](./requirements.md).

## The problem

Pausing every runner does not stop the hub. It still starts scheduled work and delivers to the forge, so a repository or
an installation could move underneath a write. Older assignments can also still call a command the move is about to
withdraw, and nothing lists them.

## The outcome

Before a move, an operator can stop the hub's own work, see that everything outstanding has finished, and release it
deliberately afterwards. The operator can also see which assignments still depend on older commands.

## Depends on

- `epic:winter-rebrand/client-adoption`, which switched the fleet to the Winter commands without needing either.
