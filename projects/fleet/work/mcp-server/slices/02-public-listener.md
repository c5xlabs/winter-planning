---
name: public-listener
depends-on:
  - server-switch
code:
  - blizzard/src/winter_fleet/hub/cli/runtime.py::_serve
  - blizzard/src/winter_fleet/cli/runtime.py::build_early_shutdown_server
  - blizzard/src/winter_fleet/hub/app.py::create_app
---

# The second listener

Serves the hub on `mcp.listen` as well, where only routes marked public answer, as spec [System](../spec.md#system) sets
out. Shaped by `decision:mcp-server/public-listener`. No route is marked yet, so the listener answers 404 to everything.

## Change

- The hub binds both sockets before it serves and hands them to one server over one app.
- A route can be marked public. The app's outermost middleware answers 404, on the second listener, to every route that
  is not.
- With `listen` unset, the hub serves as it does today.

## Acceptance

- On the second listener, an API route, the board, its sign-in, and an unknown path all answer 404, and a route a test
  marks public answers; the first listener serves them all (`blizzard:component-test-scoped`).
- The same holds when `listen` is a wildcard address (`blizzard:component-test-scoped`).
- A hosted hub with both listeners runs its lifespan once and stops cleanly, and a port already in use stops it at start
  (`blizzard:component-test-scoped`).
