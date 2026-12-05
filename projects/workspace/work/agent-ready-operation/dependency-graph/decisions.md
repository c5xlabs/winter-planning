# Dependency graph decisions

## Incomplete graph inputs (decision:agent-ready-operation/dependency-graph/incomplete-inputs)

**Decider:** product owner

As in the reference tool, a module whose manifest fails to load is left out of the graph with a warning on stderr and
the command exits 0. The warning names the cause, and refusing the whole graph would hide every healthy module from the
tools that read it.
