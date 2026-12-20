---
epic: node-checks
refinement: outline
status: planned
---

# Checks around an agent's work

A standalone epic; its requirements are inline below.

## The problem

A project defines its checks once, by name, but only a step with no agent in it can run them. A graph author who wants
tests run around an agent's work has to write the commands into the graph, where the same `checks:` key means something
else: `test` is a shell command there, not the project's test check. Those commands run only after the agent has
finished, and a failure cannot send the work anywhere by itself. The agent is asked what to do even when the answer is
already known, and a step whose starting point is broken spends a whole session finding that out.

## The outcome

An agent's step can run the project's named checks before the agent starts, after it finishes, or both. Where the graph
says what a result means, the work goes straight there. Where it does not, the agent sees the result and the step is
judged as it is today.

A build step runs `lint` and `test` after the agent. The tests fail, the graph sends that failure back to build, and the
agent picks up with the failing output in front of it, without first being asked whether it thinks it is done.

## Left for later

- Removing the commands written into graphs, once named checks can replace them: `initiative:feature-removal`.

## Requirements

### Named checks on agent steps (product:named-checks-on-agents)

A graph author lists a project's checks by name on an agent's step, and they select and run the same commands, in the
same places, as they do on a step made only of checks.

Acceptance:

- The same check name runs the same commands on either kind of step.
- Each run's results can be read afterwards from the chunk, and say whether they came before or after the agent.
- A graph that already has commands written into it keeps working until their removal.

### Checks before the agent (product:checks-before-agent)

A step can run checks on entry, before any agent session starts, so a known result costs no model usage.

Acceptance:

- When the graph routes the result, the chunk moves on and no agent session starts.
- When it does not, the agent starts and is shown the result.

### Checks after the agent (product:checks-after-agent)

A step can run checks once the agent finishes and before its work is judged.

Acceptance:

- When the graph routes the result, the chunk moves on and the agent is not asked for a judgement.
- When it does not, the step is judged, with the result in front of whoever judges it.

### Routes for check results (product:check-result-routes)

A graph author may say where a pass or a failure leads, separately for the checks before the agent and those after it.
Saying nothing leaves the decision with the agent or the judgement.

Acceptance:

- Any of the four results can be routed while the others are not.
- A route can lead to another step or back to the same one, and whoever works the step it leads to can read the results.
- A routed failure spends no retry.
- A check that could not be run at all is never treated as a pass or a failure.

## Open questions

- **Product owner:** What stops a step whose failing checks lead back to itself from going round forever. Nothing counts
  those passes today.
- **Product owner:** Whether a failure the graph does not route may still be judged a pass, and so whether today's
  option to require passing checks for an outcome is still needed.
- **Product owner:** Whether checks after the agent run before a person's decision at a gate, and whether a routed
  result may skip that person.
