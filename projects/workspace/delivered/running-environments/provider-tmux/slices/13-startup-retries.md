---
name: startup-retries
external: github:paul-gross/winter#459
depends-on:
  - up
---

# Startup retries of services that did not stay up

Adds Startup retries of [sessions-and-launch.md](../spec/sessions-and-launch.md) as step 11 of `up`: a launched service
whose pane process has no child after the settle is terminated and sent again, up to `startup.retries` times. Delivers
the exhausted-retries bullet of `product:tmux-launch-behavior`; each retry's termination is bounded to the pane's tree
under `engineering:tmux-process-ownership`; off Linux, read from `ProviderHost::os()`, it signals nothing and fails.

## Change

- Candidates are the selected services with `cmd` not `""`, `startup.retries > 0`, and a launched pane.
- One 0.5 s `call.host.sleep`, then each candidate in declaration order: a pane process with a child is up; otherwise,
  per attempt, `terminate` its pane, write a warning per unsent signal, write the notice "retrying <name> (attempt
  k/n)", send its line, and sleep `retry_delay`; a child then is up.
- A `TerminationFailure` or `ProcessError` ends that service's attempts without another `send`.
- Any service never up fails step 11 naming each, with its failure; the others keep running.

## Acceptance

- Unit tests over a recording `RunPrograms`, a process-table double, and the in-memory host of
  `epic:running-environments/service-orchestration` and its fake clock: a pane with a child is not retried; with
  `retries = 2` and never a child, two terminate-and-send cycles run with the notices `attempt 1/2` and `attempt 2/2`,
  and `up` fails naming the service; a child after the first attempt stops the retries and `up` is `Ok`.
- Unit tests: with the in-memory host's `os()` set to `macos`, `Unsupported` on the first attempt sends nothing more and
  fails naming the service and the failure; a `ProcessError` ends the attempts; an interactive service and one with
  `retries = 0` are not candidates.
- A unit test: a Partial up retries only the services it launched.
- `cargo dev gate slice` exits 0.
