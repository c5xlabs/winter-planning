---
epic: winter-rebrand/service-runtime
refinement: outline
status: planned
---

# Name and operate the Winter services

Part of `initiative:winter-rebrand`. Product requirements live in [requirements.md](./requirements.md).

## The problem

An operator with a stopped runner cannot start its daemon by calling `winter runner start`. That command releases a
pause on a running host. Some local operations still depend on the Python executable even after every live caller has
moved.

## The outcome

An operator knows which executable owns each local task and can recover a stopped service. A host can run the renamed
service alongside its Rust client and still give workers the credentials and settings they expect. The services'
settings and traces take Winter names, and the operator can map each old setting and trace name to its new one.

## Depends on

`epic:winter-rebrand/python-package` supplies the distribution that installs the service entry points.
