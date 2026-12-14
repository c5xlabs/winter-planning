# Switch agents and operators to the Rust clients: sequence

An interactive shell can find a client that a worker cannot. Check the installed roles and find old instructions before
switching the people and programs that issue them. Hold automated writers during the change and follow an assignment
through it. The six slices total **14 relative points** on a 1, 2, 3, 5, 8, 13, 20 scale.

## Slices

**1. stage-roles** (2)

Stage a local client and check which executable each caller selects. Rehearse reversing that selection before publishing
instructions that depend on it.

- Depends on: `epic:fleet-cli-parity` for launcher checks, `epic:cli-context` for installed guidance and
  `epic:fleet-cli-release` for staged archives only where the native build does not match the launcher's target.
- Check first: compare the compiler and launcher targets, including the Linux runtime.

**2. instruction-inventory** (2)

Find where commands come from and which work still carries them. The inventory needs to distinguish a new template from
a paused assignment that still uses an older version.

**3. writer-hold** (5)

Give the original hub a way to stop automatic work and confirm that outstanding writes finished. A runner pause alone
would leave scheduled work and delivery running.

**4. switch-producers** (3)

Rehearse switching hooks, prompts and scripts on an existing isolated host. Check automatic workflow changes before
publication. Even if the operator reverses the switch, keep both clients available to outstanding work.

- Depends on: stage-roles for verified clients, instruction-inventory for the list of callers and writer-hold for a
  stable publication window.

**5. mixed-role-proof** (1)

Follow a question and its answer across a resumed session. Check the result against the original workflow with each role
switched separately, then with both switched. Only after that proof can the operator drain hosts, refresh installed
hooks and activate the producers.

- Depends on: switch-producers for the commands each worker actually receives.

**6. deprecate-python-clients** (1)

Once the fleet runs on the Rust clients, mark the Python client commands deprecated and stop extending them. The next
minor can then remove them before the Python package moves.

- Depends on: mixed-role-proof, so nothing the fleet issues still needs a Python client.

## Story map

```mermaid
flowchart TD
  S1["1. Stage roles (2)"]
  S2["2. Inventory instructions (2)"]
  S3["3. Writer hold (5)"]
  S4["4. Switch producers (3)"]
  S5["5. Mixed roles (1)"]
  S6["6. Deprecate Python clients (1)"]
  %% Keep independent preparations in reading order.
  S1 ~~~ S2
  S2 ~~~ S3
  S1 --> S4
  S2 --> S4
  S3 --> S4
  S4 --> S5
  S5 --> S6
```

Staging clients, checking issued instructions and preparing the writer hold can proceed in parallel.
