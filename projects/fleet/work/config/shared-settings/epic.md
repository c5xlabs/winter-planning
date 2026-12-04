---
epic: config/shared-settings
refinement: outline
status: planned
---

# Shared settings

Part of `initiative:config`.

## The problem

A few of the fleet's numbers only work as a pair, one half on the hub and one on every runner. The hub calls a runner
offline after five minutes of silence, which is right only while the runner checks in more often than that; the hub
accepts transcript records up to a size, which is right only while no runner sends bigger ones. Each daemon owns its own
settings, so an operator who moves the hub's half has to remember to move the other half on every runner, by hand, and
nothing tells them when the two have drifted apart. The first they hear of it is a runner shown offline that never
stopped working, or transcripts that quietly fail to arrive.

## The outcome

For a setting the runners must agree with, the operator sets it once on the hub and every runner follows. A runner picks
up a change within a known time, keeps working with the last value it heard while the hub is unreachable, and shows
which value it is following. `epic:config/sweep` names the pairs that need this; until this epic lands, each side of
them is its own setting with the rule between them written down.
