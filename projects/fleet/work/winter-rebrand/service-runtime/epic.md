---
epic: winter-rebrand/service-runtime
refinement: final
status: in-progress
---

# Name and operate the Winter services

Part of `initiative:winter-rebrand`. Product requirements live in [requirements.md](./requirements.md).

## The problem

Operators run the services with `winter-fleet`, but the settings and files behind that command still carry the old
product's name. An operator with a stopped runner also needs to know which local operations work without it.

## The outcome

An operator knows which executable owns each local task and can recover a stopped service. A host can run the service
alongside its Rust client and still give workers the credentials and settings they expect. The services' settings take
Winter names, and the operator can map each old setting to its new one. The traces keep their names until
`epic:winter-rebrand/trace-names`.

## Depends on

`epic:winter-rebrand/python-package` supplies the distribution and its `winter-fleet` command.
