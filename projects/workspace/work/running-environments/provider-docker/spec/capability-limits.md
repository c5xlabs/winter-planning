# Docker capability limits

What the docker provider does with each shape of declaration, the prerequisites it checks without starting a container,
and the platform dimensions its behaviour varies along. Reference locations are paths under `src/` of the
`winter-service-docker` repository at `3d3f692`; `workflow/` paths are from that repository's root.

## System

```text
prerequisites   a Docker daemon the user can reach, and the Compose v2 plugin as `docker compose`
                (product:docker-compose-scopes); no Python, no extension checkout
supported set   decision:supported-systems, open at the project level, names the supported systems and Compose
                versions; until it is made, `docker compose version` exiting 0 is the compose check's pass, as in the
                reference
```

| Dimension       | Varies by                                                                   | What the provider assumes                                                                                 |
| --------------- | --------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| Daemon access   | socket permissions and group, rootless mode, Docker Desktop's context       | the `docker` CLI's own context selection; the provider sets no `DOCKER_HOST` and reads no socket          |
| Port publishing | Linux bridge publishing, Docker Desktop's forwarder, IPv4 and IPv6 bindings | status reports `PublishedPort` as docker reports it, once per port number, without the host address       |
| Compose         | the plugin's version                                                        | `ps --format json` as one JSON array or one object per line; `up -d`, `down`, `stop`, `rm -f`, `ps --all` |

## Interfaces

### Declaration shapes

```text
# product:docker-capability-limits, engineering:docker-declaration-conformance; reference: status.py:217-258,
# lifecycle.py:87-98,433-444, restart.py:39-81, logs.py:209-243
# decision:running-environments/provider-docker/service-declaration-support: declared services are the supported
# set; an undeclared one is reported with a warning and is never selected, routed, or covered; no shape is refused
# registered deviation under it and decision:running-environments/provider-docker/readiness-coverage: the
# reference's status reported only the first replica, and its gate covered undeclared containers
```

| Shape                                       | Catalog, ownership | `up` Whole            | `up`, `down` Partial                              | `down` Whole  | `status`                                                | Native gate                                                            | `restart`, `logs`                    |
| ------------------------------------------- | ------------------ | --------------------- | ------------------------------------------------- | ------------- | ------------------------------------------------------- | ---------------------------------------------------------------------- | ------------------------------------ |
| declared, in the compose file               | yes                | started               | selectable                                        | removed       | reported                                                | covered                                                                | selectable                           |
| declared, not in the compose file           | yes                | not started           | compose fails, naming the service; the call fails | —             | reported `stopped`                                      | Partial: no gate, `up` fails; Whole: not ready, as it has no container | selectable; no container, so nothing |
| in the compose file, not declared           | no                 | started               | never matched                                     | removed       | reported after the declared ones, with one warning each | not covered                                                            | never matched                        |
| a declared service with several replicas    | yes, once          | every replica started | every replica                                     | removed       | one entry per replica, in ps order                      | every replica                                                          | every replica                        |
| a scope with no service and no compose file | —                  | nothing, `Ok`         | nothing, `Ok`                                     | nothing, `Ok` | an entry with no service                                | —                                                                      | no target, so refused                |

```text
routing      with two or more active providers, only declared services route to docker (provider-contract.md,
             Ownership); an undeclared compose service is reachable through docker only by a Whole target, and only
             when docker owns a service of that scope
exception    a Whole up or down acting on undeclared compose services departs from provider-contract.md, Selection
             (a provider acts on exactly the resources it derives for each resolved service); the decision keeps
             it, since compose runs and removes its whole file, and the warning of status names what it ran
discovery    every row is visible without starting a container: `service catalog` lists the declared services,
             `service status` lists declared and undeclared ones with their containers' states, and an unknown key
             in config.toml is named on stderr by every load, and one file named for both scopes fails the load
             (configuration.md, config.toml)
```

### Doctor

```text
# product:docker-capability-limits; reference: workflow/doctor.sh:46-67
# implements ServiceProvider::doctor (provider-contract.md, Domain and Doctor); starts no container, reads no
# configuration, signals nothing; both checks run, through call.programs, the daemon check first
doctor(call) -> Vec<DoctorCheck>, two entries:
  name "docker daemon"       `docker info` exits 0
                                 -> Pass, message Some("docker daemon is reachable"), remediation None
                             otherwise, or cannot start
                                 -> Fail, message Some("docker daemon is not reachable: <first output line>"),
                                    remediation Some(start the daemon, or check permissions on its socket, e.g. the
                                    user's membership of the docker group)
  name "docker compose v2"   `docker compose version` exits 0
                                 -> Pass, message Some(its stdout, trimmed), remediation None
                             otherwise, or cannot start
                                 -> Fail, message Some("docker compose v2 not available: <first output line>"),
                                    remediation Some(install the Docker Compose v2 plugin, or Docker Desktop)
<first output line>  the first line of stderr, else of stdout; the start error's cause when the call could not start
no check answers Warn
```
