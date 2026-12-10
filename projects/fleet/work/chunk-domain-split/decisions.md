# Chunk domain split decisions

## Claim as a concept (decision:chunk-domain-split/claim-concept)

**Decider:** engineering

**Open.** Whether leases, epoch owners, routes, and route tokens form a Claim concept of their own or belong to
Movement. Status reads live route and newest lease mint, the fence reads epochs, and Movement reads neither; a separate
Claim keeps Movement free of runner tenure but adds a fourth summary to every status load. It blocks
`engineering:concepts`.

## Retiring ChunkDetail (decision:chunk-domain-split/chunk-detail-retirement)

**Decider:** product owner

**Open.** Whether `GET /api/chunks/{id}` and `GET /api/fleet/chunks/{id}` keep serving the composed `ChunkDetail` for
external scripts once every first-party consumer reads per-concept routes, or are deprecated and removed on the usual
compatibility schedule. It blocks the last slice of `engineering:per-concept-reads`.

## One statement per summary (decision:chunk-domain-split/summary-statements)

**Decider:** engineering

**Open.** Whether each concept's summary queries merge into one `UNION ALL` statement per concept. It would bring
`states_for` from 21 statements to 4 and `cards_for` from 29 to 8, lowering each budget in `engineering:query-budgets`
by 17 for every state and 21 for every card the route loads ([loading.md](./spec/loading.md#statements-per-load)), at
the cost of a padded column list generated from the registry. It is decided once the budgets are measured against the
first implementation, and blocks nothing before then.

## Summaries counted, rules decided in the domain (decision:chunk-domain-split/counted-not-concluded)

A summary query may select newest rows, count, sum, and take maxima, and the domain decides what they mean, rather than
the query filtering to open escalations or live routes, because a rule written in SQL is a second copy of the rule in
Python and the two drift. `UsageTotal.of_grouped_sums` is the pattern. A query may still filter on a key relation the
schema records, such as a decision some movement carries, because that is a recorded fact rather than a rule.

## Distinct summary and full types (decision:chunk-domain-split/distinct-shapes)

Each concept's summary and full form are separate types, chosen over narrowing one `ChunkFacts` by the families loaded,
because a narrowed `ChunkFacts` looks complete and answers wrong for the families it skipped, and only review catches
it. Services accept the smallest shape they read as a protocol, so a larger shape still satisfies them.

## Concepts over layers (decision:chunk-domain-split/concepts-over-layers)

A chunk splits by concept, each with a summary and a full form, rather than into nested layers such as status, progress,
and history, because status reads a little of four concepts and none of their history. A layer stack would make the
status layer carry those four concepts' types anyway, and the history layer would remain one object holding everything.
