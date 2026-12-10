---
epic: chunk-domain-split
refinement: outline
status: planned
---

# Chunk domain split

A standalone epic. It carries no product requirements of its own: nothing a person sees changes except how long they
wait.

## The problem

A product manager (`persona:product-manager`) opens the board to answer "where is everything?", and waits. Every card on
the board is built from the whole of its chunk: every move it made, every question it asked, every token it spent, every
bounce and poll since it was ingested. A card shows a status, a station, a cost, and whether it landed, but the hub
reads a chunk's entire history to draw it, and it reads several of those histories more than once for the same page. The
same is true of a chunk's own page, which loads everything about the chunk at once whether or not the panel showing it
is open, and of a worker asking the hub about the chunk it holds. The board slows as the fleet ages, because old chunks
carry long histories and the board keeps reading them.

The cost lands on the people building the hub as well. There is one chunk model, and every reader takes it. A reader
that loads only part of a chunk, to stay fast, gets back an object that looks complete and quietly answers wrong when
asked about the part it skipped. Nothing stops that mistake except a reviewer who notices. So each attempt to make one
screen faster either reads too much or risks reading too little.

No milestone waits on this epic. It is justified by the hub's own operation: a board page today runs 87 queries, which
between them return every recorded fact of every chunk on it, and a worker's single completion runs 121, so what each
request reads grows with the age of the fleet rather than with what it shows.

## The outcome

The board, a chunk's page, and a worker's view of its chunk show exactly what they show today, sooner. The board reads
only the short summary each card needs. A chunk's page shows its header at once and fills each panel from its own
smaller read. A worker's step envelope reads only what the step needs.

For the people building the hub, a chunk is no longer one model. It is a small record plus a handful of separate
concepts: whether it is promoted, paused, stopped, or completed, how it moved through its graph, who holds it, what it
asked people, how it was delivered, how often it bounced, and what it cost. Making one screen faster no longer risks a
reader that quietly answers wrong: a reader that asked for part of a chunk cannot be handed, or ask about, the rest.

## What this epic is not

It does not change what any screen, command, or worker sees, what a chunk's status means, or how status is derived. A
chunk's status stays derived from its facts, never stored. It does not change how a chunk's facts are recorded.
