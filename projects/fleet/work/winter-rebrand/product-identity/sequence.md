# Present one Winter Fleet product: sequence

The name in a browser tab and the command in a recovery hint can disagree. Change the product labels and the
instructions at their respective sources, then check each in the shipped product. The two slices total **5 relative
points** on a 1, 2, 3, 5, 8, 13, 20 scale.

## Slices

**1. role-labels** (2)

Identify the hub and runner before and after the page loads. Keep a user's own project name intact.

- Depends on: `epic:winter-rebrand/client-adoption` for the product roles now in use.

**2. action-examples** (3)

Make every current example lead to an available command or installed topic. Check it against the release it describes.

- Depends on: `epic:winter-rebrand/client-adoption` for the available commands.

## Story map

```mermaid
flowchart TD
  S1["1. Role labels (2)"]
  S2["2. Action examples (3)"]
  %% Keep independent changes in reading order.
  S1 ~~~ S2
```

Labels and command examples can change in parallel.
