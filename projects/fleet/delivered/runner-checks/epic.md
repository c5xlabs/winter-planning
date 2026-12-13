---
epic: runner-checks
refinement: outline
status: delivered
---

# Run named checks as graph nodes

Product requirements: [Run named checks as graph nodes](./requirements.md).

## The problem

A graph author wants an agent to make a change, then wants the build to decide whether that change can move on. Today
the author puts commands and a working directory on the worker node. The runner checks the work as the worker exits, so
the graph ties verification to the agent's turn. Reusing the graph across projects means knowing how each repository
builds and where the runner checked it out.

## The outcome

The author connects an agent node to a shell node that asks for `[build, test]`. If every check passes, the graph
continues to review. If a check fails, the graph sends the chunk back to the agent with the failing command's output.
After the fix, the same shell node verifies the new work. Command exit results decide the route without an LLM call.

Repository maintainers define what `build` means. A project can adapt those commands and add checks for the whole
workspace. The same graph then works across projects, and the agent gets a short report even from a noisy build.

The author can also place a shell node before an agent and route a failed prerequisite elsewhere. Pre- and post-agent
shortcuts remain exploratory until explicit shell nodes are working (`decision:runner-checks/hooks`).
