# The web board and chunk page

How the board and every chunk surface read the header and concept routes, and how live events refresh them. Paths are
under `blizzard/web/projects/`, read on `master` at `15d04ff1e`.

## System

| Module                                                                                                      | Change                                                                                                                                                                                  |
| ----------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `hub/src/app/core/chunks.query.ts`                                                                          | None: the board drains `GET /api/chunks` as today                                                                                                                                       |
| `fleet/src/lib/chunk/chunk-page/chunk-detail.query.ts`                                                      | Replaced by `chunk-header.query.ts` and `chunk-concept.query.ts`                                                                                                                        |
| `fleet/src/lib/chunk/chunk-page/chunk-detail.translate.ts`                                                  | Split into one translate per view; `awaitingHuman` reads the Asks view and the header's `terminal`, `transcriptContext` the Movement view                                               |
| `hub/src/app/core/live/hub-live-updates.ts`                                                                 | `EVENT_INVALIDATION_REGISTRY` maps frames to concept keys                                                                                                                               |
| Runner-web (`runner/`)                                                                                      | Reads the header and concept routes through the runner proxy, alongside each other, instead of the whole detail                                                                         |
| `runner/src/app/core/live/runner-live-updates.ts`, `chunk-pause.mutations.ts`, `chunk-requeue.mutations.ts` | Invalidate the runner's header key and every concept key in place of `runnerChunkDetailKey`, never the bare chunk prefix, which would refetch the deliberately isolated work-items read |

The board, runners page, delivery page, glance, and tracks keep their one shared cache entry of the drained list.
Nothing about how they read changes; the list is cheaper on the hub ([loading.md](./loading.md)).

## Interfaces

### Query keys

```ts
// fleet/src/lib/chunk/chunk-page/chunk-concept.query.ts
export type ChunkConcept = 'movement' | 'asks' | 'delivery' | 'bounces' | 'spend' | 'artifact-history' | 'dependencies';

// root is 'hub' or a runner id, as chunkDetailKey's is today.
export const chunkHeaderKey = (root: string, id: string) => [root, 'chunk', id, 'header'] as const;
export const chunkConceptKey = (root: string, id: string, concept: ChunkConcept) => [root, 'chunk', id, concept] as const;
// On the hub, [root, 'chunk', id] prefixes every key for one chunk, work items and transcripts included, as today.

export function injectChunkHeaderQuery(target: ChunkTarget, id: Signal<string>): CreateQueryResult<ChunkHeader>;
export function injectChunkConceptQuery<C extends ChunkConcept>(
  target: ChunkTarget, id: Signal<string>, concept: C, enabled: Signal<boolean>,
): CreateQueryResult<ConceptView[C]>;
```

`enabled` is the panel's visibility: a collapsed panel or an unopened tab issues no request. The 45 s poll backstop (60
s on the runner plane) applies to the header and to every enabled concept query, as it applies to the detail today.

### Which surface reads what

| Surface                                                 | Header | Concepts, when shown                                                            |
| ------------------------------------------------------- | ------ | ------------------------------------------------------------------------------- |
| Page header, dock header, actions menu                  | yes    | `dependencies` for the delete copy, when the menu opens                         |
| General tab: asks, escalation                           | yes    | `asks`                                                                          |
| General tab: delivery panel                             | yes    | `delivery`; `hasDelivery` decides from the view, as today                       |
| General tab: facts panel                                | yes    | `dependencies`                                                                  |
| Node history tab, timeline                              | yes    | `movement`, `bounces`, `spend`, `artifact-history`                              |
| Dock timeline (cost only)                               | yes    | `movement`, `bounces`, `spend`                                                  |
| Dock body: asks, escalation, delivery, facts, artifacts | yes    | `asks`, `delivery`, `dependencies`, `artifact-history`                          |
| Artifacts tab, artifact page                            | no     | `artifact-history`                                                              |
| Transcripts tab                                         | yes    | `movement` (for `transcriptContext`), then `/transcripts` as today              |
| Delivery drawer                                         | yes    | `delivery`, `bounces`, `movement`, `artifact-history`                           |
| Step drawer                                             | yes    | `delivery`, `dependencies`, and `artifact-history` for the step's own artifacts |
| Board `linkedDetail` for a chunk off the list           | yes    | none                                                                            |

The work-items query is unchanged.

### Live invalidation

```ts
// hub/src/app/core/live/hub-live-updates.ts                       engineering:per-concept-invalidation
// Every concept each panel's view reads, including the state fields it shows: the Asks view's escalation closes on a
// lease mint, requeue, restart, or completion, and its decision closes on a movement.
const PANEL_READS: Record<Exclude<ChunkConcept, 'dependencies'>, WireChunkConcept[]> = {
  movement: ['movement', 'claim'],                 // latest_epoch is Claim's
  asks: ['asks', 'movement', 'claim', 'lifecycle'],
  delivery: ['delivery', 'movement', 'claim', 'lifecycle', 'asks'],   // pending hides while an escalation is open
  bounces: ['bounces'],
  spend: ['spend'],
  'artifact-history': ['movement', 'asks'],        // a completion, a runner gate decision, and an escalate-choice
                                                   // escalation write artifacts
};

function invalidateChunk(root: string, id: string, concepts: WireChunkConcept[] | null | undefined): QueryKey[] {
  if (concepts == null) return [[root, 'chunk', id]];              // an older hub: refresh every key of the chunk
  const named = new Set(concepts);
  const panels = Object.entries(PANEL_READS).filter(([, reads]) => reads.some((c) => named.has(c))).map(([p]) => p);
  // Dependencies always: a neighbour's blocked state follows from this chunk's status, which any concept may move.
  // Work items, transcripts, and the open transcript segment refresh on every frame naming the chunk, as the shared
  // prefix refreshes them today.
  return [chunkHeaderKey(root, id), chunkConceptKey(root, id, 'dependencies'), chunkWorkItemsKey(root, id),
          chunkTranscriptsKey(root, id), [root, 'chunk', id, 'transcript-segment'],   // every open segment
          ...panels.map((p) => chunkConceptKey(root, id, p as ChunkConcept))];
}
```

| Frame                          | Invalidates                                                                                                                          |
| ------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------ |
| `chunk-changed`                | board list and counts as today; `invalidateChunk('hub', id, frame.concepts)`; queue, urgencies, spend, events, env timeline as today |
| `question-*`, `decision-*`     | board list, questions or decisions as today; `invalidateChunk('hub', id, ['asks'])`                                                  |
| `flow-changed`                 | flows and board list as today; `invalidateChunk('hub', id, ['delivery'])`                                                            |
| `event-logged` with a chunk id | events as today; `invalidateChunk('hub', id, [])`: the header, dependencies, work items, and transcripts                             |

Invalidation refetches only active queries, so a concept whose panel is closed is marked stale and fetched when it next
opens.
