# Present one Winter Fleet product: sequence

The name in a browser tab and the command in a recovery hint can disagree. Change the product labels and the
instructions at their respective sources, then check each in the shipped product. The three slices total **8 relative
points** on a 1, 2, 3, 5, 8, 13, 20 scale.

## Slices

**1. role-labels** (2)

Identify the hub and runner before and after the page loads. Keep a user's own project name and hub address intact.

- Depends on: `epic:winter-rebrand/client-adoption` for the product roles now in use.

**2. board-action-targets** (3)

The board does not know its own public address today, so it cannot name the hub in a command. Serve it, and render every
hub command on the board with its hub and tenant. When either is unknown, the board shows a placeholder and names the
setting or selection that supplies it.

- Depends on: `epic:winter-rebrand/client-adoption` for the available commands.

**3. action-examples** (3)

Make every current example lead to an available command or installed topic, and check it against the release it
describes. It comes last because the checker covers the board's rendered commands.

- Depends on: board-action-targets, for board commands that name their target; `epic:winter-rebrand/client-adoption` for
  the available commands.

## Story map

```mermaid
flowchart TD
  S1["1. Role labels (2)"]
  S2["2. Board action targets (3)"]
  S3["3. Action examples (3)"]
  S2 --> S3
  %% Keep independent changes in reading order.
  S1 ~~~ S2
```

Role labels can change in parallel with the command work.
