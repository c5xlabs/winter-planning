# Operating guidance in the Winter Fleet clients: sequence

An agent should be able to diagnose a delivery wait using the role already installed. Give both clients the same offline
reader, add guidance for each side of the workflow and then follow a real question through the combined topics. The four
slices total **18 relative points** on a 1, 2, 3, 5, 8, 13, 20 scale.

## Slices

**1. context-command** (5)

Both clients can answer a context request without contacting a service. Start with the root, the overview and the
connection instructions, so a reader can already identify the right fleet. The same build checks the source documents
and the commands they advertise.

**2. work-guidance** (5)

An operator can follow the work index to inspect a chunk, prepare work, intervene or answer a question. The pages can
ship before the delivery branch by linking only to topics the build contains.

- Depends on: context-command, for the reader and example checks.

**3. execution-guidance** (5)

The agent can distinguish a delivery wait from a worker problem and tell when only the runner host's operator can act.
These topics use the same reader and do not need the work pages to stand alone.

- Depends on: context-command, for the reader and example checks.

**4. adoption-walkthrough** (3)

Start with just the workspace's instructions and a hub client. Follow the topics to inspect the right chunk and explain
a delivery wait against a controlled hub. A runner-only installation must still let the worker navigate the guidance
without a lease.

- Depends on: work-guidance, for inspection; execution-guidance, for delivery and worker topics.

## Story map

```mermaid
flowchart TD
  S1["1. Context command (5)"]
  S2["2. Work guidance (5)"]
  S3["3. Execution guidance (5)"]
  S4["4. Adoption walkthrough (3)"]
  S1 --> S2
  S1 --> S3
  %% Stack the independent branches in reading order.
  S2 ~~~ S3
  S2 --> S4
  S3 --> S4
```

Work guidance and execution guidance can proceed in parallel after the shared reader lands.
