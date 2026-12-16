---
epic: cli-context
refinement: final
status: delivered
external: github:paul-gross/blizzard#2853
---

# Operating guidance in the Winter Fleet clients

A standalone epic; product requirements live in [requirements.md](./requirements.md).

## The problem

A person asks an agent in a participating workspace why a change has stayed in delivery. The workspace does not explain
its relationship to the factory, and the installed CLI offers no route into the operating guidance. The agent searches
for a development checkout, confuses a local test hub with the real fleet, or acts without knowing which machine and
role can perform the operation. An agent should be able to answer the question from the tools it already uses.

## The outcome

An agent on an operator's laptop runs `winter hub context`. A worker on a runner host runs `winter runner context`.
Either Rust client answers “How do I use Winter Fleet?” offline, one topic at a time, even outside a Winter workspace.
The guidance explains where to read live records without returning those records itself.

A workspace supplies its own connection and participation facts and a short instruction leading into that guidance. An
interactive agent can inspect the right fleet without assuming it is a leased worker or that it may administer the
runner host.

## What this epic is not

- A separate context repository or an installation of Blizzard's developer conventions into customer workspaces.
- A router over arbitrary local files, project documents, or installed extensions.
- A saved-connection feature, authentication redesign, or source of live fleet state.
- A replacement for artifact reads, graph declarations, workspace-prompt management, or runtime worker assignments.
- A Python context command or a change to either service.
- Automatic edits to participating workspaces, deployment changes, or a new documentation website; the website is owned
  by `epic:documentation`.
