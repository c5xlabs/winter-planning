---
name: runner-sentinels-page
external: github:c5xlabs/winter-fleet#3202
depends-on:
  - take-up-sentinels
code:
  - blizzard/web/projects/runner/src/app/shell/app.routes.ts::routes
---

# Sentinels on the runner's page

Shows on a runner's own page which sentinels it serves, runs, and ran. Delivers the runner bullets of
`product:manage-sentinels`. Spec [surfaces.md](../spec/surfaces.md#board-and-runner-page);
[mockup](../mockups/runner.html). Behind the flag.

## Change

- The runner's `GET /api/sentinels` and `GET /api/sentinels/conversations/{id}` answer from its own store, the last
  answer to `take`, and the transcript.
- The page shows the served entries, what waits and why, the running conversation turn by turn, and earlier ones.

## Acceptance

- A running conversation's turns show with the hub unreachable (`blizzard:component-test-scoped`,
  `web:unit-test-scoped`).
- Someone without `transcript:read` sees what runs and gets no turns (`blizzard:component-test-scoped`).
- The routes are additions to the runner's document (`blizzard:openapi-drift`, `blizzard:compat`, `web:client-drift`).
- Serving none, idle, running, and held back each have a story (`web:story-render`).
