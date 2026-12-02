# Advanced mocking requirements

The requirements of `epic:advanced-mocking`.

## Fixtures are data (product:fixture-files)

A world is declared in YAML files, never in code, so it can be written, reviewed, and versioned like any other document.

Acceptance:

- A new world, or a change to one, needs no change to the mock-data CLI's code.
- A fixture written on the spot, outside the library, applies the same way a committed one does.
- A fixture that names a concept, a field, or a reference the fleet does not have is refused with the place it occurs,
  before anything is written.

## Fixtures compose (product:fixture-composition)

A fixture holds one kind of thing, and a world is built by applying several fixtures to the same env, one after another,
rather than by writing it whole.

Acceptance:

- Applying a shell, a graphs, a gardening, and a backlog fixture to one env gives a tenant with all four.
- Applying a directory of fixtures applies them in the order their kinds depend on, whatever their file names.

## A fixture holds one kind of thing (product:fixture-modules)

Each fixture says which kind of thing it holds, so a reader knows what it represents from its first lines. The kinds are
a tenant's shell (its projects, urgencies and their order, tenant settings, people and invitations, forges, the
credentials and secrets the tenant reaches its forges with, sources, and repositories), a codebase (a repository's files
and history), a backlog (issues with their bodies, threads, and labels, and work items written on the hub), graphs,
gardening (scopes, routines, cadences, and the proposals routines made), runners (each host and runner added to the
tenant, with the subscriptions it declares and the brakes it holds), and activity (chunks and everything that happens to
them, and the event log). A fixture's people appear in its world as members, authors, and deciders, and nobody signs in
as them (`decision:advanced-mocking/people-without-sign-in`).

Acceptance:

- A fixture holding something its kind does not cover is refused, naming the kind.

## Copies of a fixture never collide (product:fixture-targets)

The same fixture can be applied to one env many times as separate copies, each told apart by a prefix given when it is
applied, so a fixture never needs editing to be reused.

Acceptance:

- One backlog fixture applied with two prefixes gives two copies, and neither apply touches the other.

## Runners online or offline (product:runner-presence)

A fixture says which of its runners and hosts are online, which are offline, and which never connected, and the board
shows each as declared. A feature env's hub keeps a runner online for four hours after it was last heard from, rather
than five minutes, so a seeded fleet stays readable for a working session; the env's own runner, once stopped, reads
online for that long too (`decision:advanced-mocking/offline-cutoff-setting`).

Acceptance:

- A runner declared online reads online for four hours after the apply.
- A runner declared offline reads offline from the moment of the apply.
- A seeded runner, online or not, takes no work: a ready chunk stays ready until a real runner claims it.

## Filler generated from a few numbers (product:generated-filler)

Where a fixture needs bulk that nobody will read closely, such as a transcript, a long thread, a usage history, or a
stream of events, it asks for it by shape (a transcript of forty turns, a week of hourly usage) instead of spelling it
out, and the filler is generated to look like the real thing at a glance.

Acceptance:

- A fixture asks for a transcript by its number of turns and gets one the board renders as a real conversation, with
  turns from both sides and tool use among them.
- The same fixture applied to two freshly reset envs gives the same filler, word for word.
- Changing a fixture's seed gives different filler of the same shape.
- A fixture can mix the two in one place: a transcript of generated turns that ends on a turn it spells out.

## Worlds at stress scale (product:fixture-scale)

An agent can grow a tenant to the size where the fleet's limits show, hundreds of projects or thousands of chunks and on
to a hundred thousand, by a short script that applies fixtures over and over while changing only a few values, such as
the prefix, the seed, and a count.

Acceptance:

- A script applying one fixture a thousand times, each with its own prefix and seed, gives a thousand distinct copies
  with no collisions.
- A tenant reaches a hundred thousand chunks this way, spread over hundreds of projects, each chunk tied to an issue on
  the mock forge.
- Rerunning the same script on the same env writes nothing new, so a run cut short is finished by running it again.
- How long the largest world takes to build is stated beside the library, so an agent knows what to expect before it
  starts.

## The starter world on demand (product:starter-world)

Any feature env can be brought to the starter world with one command, so an agent who wants a believable fleet with its
edge cases in place gets the same one every other agent gets, by asking for it. The command runs against an env whose
hub, mock forge, and runner are already up; provisioning an env does not apply the starter
(`decision:advanced-mocking/starter-on-demand`).

An env that never asks for the starter still works the way a feature env works today. From its first `service up`, its
hub holds the mock forge and a source and a repository for each of the env's two toy repositories, linked to its first
project, so an agent can file an issue, ingest it, and watch it land without applying a fixture. Bringing the env up
again adds whichever of those records is missing and changes none it finds
(`decision:advanced-mocking/env-shell-on-up`).

Acceptance:

- After the starter command, the env's board shows every chunk status, runners online and offline, and a backlog not yet
  ingested.
- After the starter command, the env's runner panel shows a parked ask and an open takeover.
- Running the starter command on an env that already holds state resets it first, so the env holds the starter world
  afterwards, on the second run and every later one as on the first.
- Run against an env whose hub, forge, or runner is not up, the starter command changes nothing and names the service to
  bring up.
- An agent that needs an empty env gets one by resetting it. A reset empties the hub and runner stores and the hub's
  event log, removes every issue and pull request on the mock forge, whoever opened them, returns the env's repositories
  to the two toy repositories as first created, and drops the record of what earlier applies created.
- A reset env holds what a freshly brought-up env holds: the packaged graphs, the mock forge and the toy repositories'
  sources and repositories, linked to the first project, and its own runner, joined to the hub, so the next apply and
  the next real chunk find them.
- What the hub holds above its tenants outlives a reset: its people, its tenants, and its hub-wide settings. So does
  each tenant's first project and urgency, as they were last edited.
- Bringing an env up again creates whichever of those forge records its hub no longer holds, leaves the rest as they
  are, and reports each field that differs from what the env starts with.

## A starter library (product:starter-library)

The library starts with at least one fixture of every kind, so a newcomer to fixtures copies a working example rather
than starting blank.

Acceptance:

- Each kind has a fixture that applies on top of the fixtures its kind depends on.
- The library holds a set whose backlog and activity read as a believable night of a team's work.

## Applying a fixture reconciles (product:fixture-reconcile)

A fixture is applied to an env, and whatever it declares that the env lacks is created; nothing the env already holds is
removed.

Acceptance:

- Applying the same fixture to the same env a second time writes nothing.
- After a fixture is extended, applying it again creates what was added without a reset.
- Nothing an apply finds that the fixture does not declare is removed, whether an earlier fixture or a person made it.
- A record the env already holds that the fixture declares differently is left as it is and reported unreconciled,
  naming the field. Changing a world's existing records is a reset and a fresh apply, or the product's own routes.
- Records the hub creates as a side effect are the one exception: those of a new tenant (its first project, its default
  urgency, and the setting naming that urgency) and the chunk the hub mints for a work item written on it. A fixture
  that declares one adopts it, and its first apply brings it to what the fixture declares.
- A person the hub already holds under the username a fixture declares is adopted rather than created again, and
  compared like any other record.
- An apply reports what it created, what it left alone, and what it could not reconcile.

## One world across every holder of state (product:one-world)

The fixtures of one apply keep the hub store, the runner store, the mock forge, and the git origins consistent with each
other.

Acceptance:

- A chunk a fixture ties to an issue shows that issue's title, body, and thread on the board.
- A chunk a fixture places in delivery has a pull request on the mock forge and a branch in the git origins that agree
  with it.
- A world outlives a restart of the env's services. On the mock forge that covers every record a fixture can create, its
  commit statuses included.

## Worlds read like real work (product:realistic-content)

A fixture's text reads like a real team's work, and the world it builds is the same on every apply.

Acceptance:

- The library's fixtures carry titles, bodies, questions, and threads written for their world, with no placeholder text.
- The fixture schema and a guide to writing fixtures are published beside the library, so an agent turns a short brief
  into a fixture that applies.
- Applying a fixture makes no model calls.

## Fixtures replace scenarios (product:scenario-retirement)

Fixtures are the one surface for whole worlds.

Acceptance:

- Every edge state `scenario board` and `scenario fleet` build, `--stress` included, is in the starter world.
- Once it is, the `scenario` verbs are removed.
