# Sweep requirements

Requirements of `epic:config/sweep`.

## The inventory (product:constant-inventory)

One list holds every tuning knob still fixed in the hub, the runner, and graph execution, each with its name, where it
lives, its value today, and the level it will be set at. A reader looking for "can I change how long X waits" finds the
answer in the list instead of in the code. `decision:config/sweep/adapter-reach` decides how far the list reaches into
the harness adapters.

Acceptance:

- A reader finds every tuning knob in one list, each with its name, where it lives, its current value, and its level.

## Every knob configurable (product:constants-promoted)

Each knob in the inventory becomes a setting at its level, with today's value as its default and a plain account of what
moving it does. A knob whose right value differs per repository, forge, work source, or graph node is set there, not
once for the whole fleet (`decision:config/sweep/constant-owners`).

Acceptance:

- Each knob in the inventory can be set, and left unset it keeps today's value.
- Each knob's account says what moving it does.
- A knob set per repository, forge, work source, or graph node takes effect for that one alone.

## One resolution order (product:one-resolution-order)

Where a value may be stated in more than one place, such as a graph node and the daemon's default, or the config file
and a setting changed while the daemon runs, which one wins is written down once and holds everywhere, so "what is this
fleet actually running with" is a lookup rather than an investigation.

Acceptance:

- The precedence between the places a value may be stated is written down once.
- A value stated in two places resolves the same way wherever it is used.

## A worker's environment in the runner's config (product:worker-env-in-runner-config)

Environment variables a worker should see are set in the runner's config, or in an env file it names. Today
`worker_env_passthrough` only copies what is already set on the runner's own process, so tuning a worker, such as its
test parallelism through `PYTEST_XDIST_AUTO_NUM_WORKERS`, means setup scattered across systemd, a shell profile, and the
runner config.

Acceptance:

- A variable set in the runner's config, or in an env file it names, is seen by every worker it starts.
- Tuning a worker, such as its test parallelism, needs no setup outside the runner's config.
