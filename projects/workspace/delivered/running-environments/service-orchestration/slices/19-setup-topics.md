---
name: setup-topics
external: github:paul-gross/winter#430
depends-on:
  - service-up-command
  - service-down-command
  - service-status-command
  - service-catalog-command
---

# The service setup topics

Adds the `setup/service-discovery` and `setup/service-orchestration` topics that
`epic:agent-ready-operation/context-navigation`'s spec, Setup topics, assigns to this epic, so an agent setting up a
workspace learns how a provider is activated and how the `service` commands act on it. Their facts are those of
[provider-contract.md](../spec/provider-contract.md), Activation, Ownership, and Readiness, under
`decision:builtin-service-providers` and `decision:running-environments/service-orchestration/provider-activation`.

## Change

- `crates/core/topics/setup/service-orchestration.md`: choosing among docker, process-compose, and tmux, each activated
  by creating `.winter/config/service-<backend>/config.toml` and by nothing else; several active providers called in the
  order docker, process-compose, tmux; the old `winter-service-<backend>/` directory refused until moved; and
  `winter-workspace service up`, `status`, and `down` against the result. It holds one line per backend, `docker`,
  `process-compose`, and `tmux`, each saying that this build does not yet hold the backend, so its configuration
  activates nothing; each provider epic's guidance slice replaces its own backend's line with how to configure it.
- `crates/core/topics/setup/service-discovery.md`: what the walkthrough records about an application's services, each
  declared in one provider's configuration with its scope, a name declared by two providers refused before any action,
  and `winter-workspace service catalog` as where the declared services are listed.
- `crates/core/topics/setup.md` lists both, and `setup/walkthrough.md` refers to `setup/service-discovery` at the step
  that records the application's services.

## Acceptance

- Three topic tests, one per backend, each its own test function that the backend's guidance slice replaces with a check
  of its section: `setup/service-orchestration` holds exactly one line for `docker`, saying the build does not yet hold
  it; the same for `process-compose`; the same for `tmux`.
- The topic tests pass: both ids resolve and are reached from `root`, and every `winter-workspace` span in them parses
  to a command.
- `cargo dev gate slice` exits 0.

## Out of scope

- What each provider's configuration file holds: the provider epics, each documenting its own.
