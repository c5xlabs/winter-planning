# Hold the fleet still while it moves: sequence

The two pieces stand alone and can be built side by side. They total **7 relative points** on a 1, 2, 3, 5, 8, 13, 20
scale.

## Slices

**1. writer-hold** (5)

Give the original hub a way to stop automatic work and confirm that outstanding writes finished. A runner pause alone
would leave scheduled work and delivery running.

**2. instruction-inventory** (2)

Find where commands come from and which work still carries them. The inventory needs to distinguish a new template from
a paused assignment that still uses an older version.

## Story map

```mermaid
flowchart TD
  S1["1. Writer hold (5)"]
  S2["2. Inventory instructions (2)"]
  S1 ~~~ S2
```
