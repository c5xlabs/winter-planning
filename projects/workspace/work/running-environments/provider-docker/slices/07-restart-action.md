---
name: restart-action
external: github:paul-gross/winter#474
depends-on:
  - project-ownership
---

# `restart` of docker services by container

Builds `restart` of [lifecycle.md](../spec/lifecycle.md), Restart, with the containers row of
[compose-calls.md](../spec/compose-calls.md), Calls, whose collection `logs` reuses: patterns resolved to
`(scope, service)` pairs, each pair's containers found by compose labels, every container's ownership checked before any
restart, then `docker restart` per pair. It interpolates no compose file and demands no launch-time value; a wildcard
scope refuses the whole call, and a signal-ended restart counts as `256 - n`; each is a registered deviation under
`decision:running-environments/provider-docker/reference-corrections`. Delivers the restart and cross-environment
bullets of `product:docker-targeted-lifecycle`, the restart half of the launch-value bullet of
`product:docker-port-values`, and the restart outcome of `product:service-control-outcomes`.

## Change

- After the load, an empty prefix is exit 1 with no call; a pattern whose scope segment, the whole token when bare,
  holds `*`, `?`, or `[` is exit 1 naming each such pattern, with no call.
- Pairs: per distinct scope segment in pattern order, the declared services whose `<scope>/<name>` matches some pattern
  segment-wise as a glob, a bare pattern read as `<scope>/*`, in declaration order, each pair once; none is exit 1
  naming the patterns.
- Collection, per pair in order, before any restart: `NoComposeFile` or `ComposeFileMissing` is code 1 for the pair;
  otherwise the containers call with Env `none`, null stdin, and `Group::Inherit`, each line `<id> <number> <label>`
  ordered by number ascending, a missing or non-integer number last in output order; a line that does not read so, or
  the call's failure, is its code for the pair.
- Any collected container `Foreign` is exit 1 naming each foreign project, with no restart.
- Per pair that collected containers: none is one note naming the pair; otherwise `restart ID…` by its row of
  compose-calls.md, Calls: Env `none`, stdin inherited, `Group::Shared` with `call.interrupts`, `stream` → stderr; each
  attempted whatever the earlier ones returned. The exit is the largest code of both phases; an interrupt pending after
  a restart stops the calls and answers `interrupted`.

## Acceptance

- Unit tests over a recording program port: `alpha/api` and `beta` over declared `api` and `db` restart the pairs
  `alpha/api`, `beta/api`, `beta/db` in that order; `alpha/api alpha/a*` restarts `alpha/api` once; `*/api` and
  `alpha/api a?pha/db` are exit 1 naming the wildcard pattern, with no call; `alpha/zz` alone is exit 1.
- Unit tests: containers numbered `2`, `1`, and `x` restart as `1 2 x`; a first restart exiting 1 still records the
  second and the call is 1; a restart ended by signal 9 is 247; a pair whose scope has no compose file is code 1 and the
  next pair still restarts; a foreign container in the second pair refuses before any restart.
- A unit test: the restart call carries stdin inherited and `Group::Shared` with the call's interrupts; an interrupt
  noted while the first of two restarts runs answers `interrupted`, and the second is not recorded.
- `cargo dev gate slice` exits 0.
