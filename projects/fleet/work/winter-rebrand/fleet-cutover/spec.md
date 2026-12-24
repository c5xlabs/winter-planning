# Installation names specification

For `epic:winter-rebrand/fleet-cutover`.

## Rename in place

`product:installation-names`: the [settings map](../../../delivered/winter-rebrand/service-runtime/spec.md#interfaces)
gives each old name its new one. 0.7 and 0.8 read both, so the hub and each host can be renamed on their own, in any
order, as part of an ordinary deploy.

```text
for the hub, then each runner host:
  stop the service
  back up its store, keys, configuration file and environment file together
  move the configuration file to its Winter name, keeping owner and mode; rename each setting where it is set
  # one name per setting: two names with different values, or two differing files, stop the process
  start the service and compare
for each account that calls the hub or a runner:
  rename its settings to WH_ and WR_ names; the clients carry the saved sign-in over themselves
```

Keys inside the files keep their names, and so do the data directories, the Compose project and its volumes. A setting
that names a secret's variable, such as `client_secret_env`, changes together with that variable.

Under `engineering:identity-boundary`, compare before and after: the hub's address, projects, queue and history, and
each host's and runner's id, registration and pause. A difference means that the service opened the wrong store or lost
a credential: stop it, put the old names and the backup back, and start it again. Restore a store only while the hub has
taken no new work since the backup; after that, put back the names alone.
