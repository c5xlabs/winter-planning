# Advanced mocking decisions

## Provisioning starts the env's services (decision:advanced-mocking/services-in-provision)

**Decider:** product

**Open.** Whether `winter provision` brings a feature env's hub, mock forge, and runner up itself, so the starter
command can follow it with no step in between. It waits on paul-gross/winter#628: a provisioning step's
`required_services` names a service as `workspace/<service>` or by the literal env name, so one workspace entry shared
by every env cannot name the provisioning env's own services. It blocks no requirement of this epic.

## Acting as someone in a fixture's world (decision:advanced-mocking/acting-as-someone)

**Decider:** product

**Open.** Whether a fixture can let a check act as one specific member of its world, or as a tenant superuser, or hold a
live lease or runner token, and by which means, given that a fixture's people never sign in
(`decision:advanced-mocking/people-without-sign-in`). Hub-wide settings, such as forge writes on close, already have a
public path, so a check sets those itself. It blocks no requirement of this epic.

## Findings in a fixture (decision:advanced-mocking/findings-kind)

**Decider:** product

**Open.** Which fixture kind holds findings, a garden run's and a review's, and the states they move through (live,
delivered, closed, reopened), so an engineer can walk the finding verbs against an env without first running a real
garden pass. It blocks no requirement of this epic; findings stay out of the starter world until it is made.

## A delivery line in a fixture (decision:advanced-mocking/delivery-line-kind)

**Decider:** product

**Open.** Which fixture kind holds a project's delivery line, its flow places and the submissions waiting in them, so a
chunk can be shown queued behind another delivery. It blocks no requirement of this epic; the starter world shows no
queued delivery until it is made.

## State defined by age (decision:advanced-mocking/age-defined-state)

**Decider:** engineering

**Open.** How a fixture declares state that is defined by age rather than content, such as a subscription that has
lapsed, a lease that has exited, or a heartbeat that has stopped, given that a fixture is the state a moment starts
from. It blocks no requirement of this epic.

## Seeding the upgrade rehearsal once `scenario` goes (decision:advanced-mocking/rehearsal-seeding)

**Decider:** product

`blizzard:rehearsal` seeds each baseline's hub and runner stores through that release's own blizzard-mock `create`
verbs, because they are the one seeding surface every supported release's mock ships and this epic keeps, and they take
store URLs, Postgres included: `fixture apply` refuses any store that is not a feature env's
(`engineering:env-only-targets`), and a mock released after the removal has no `scenario`. The cost is accepted: the
runner-store asks, takeovers, env bindings, and outbound facts that only `scenario fleet` wrote leave the rehearsal's
seeded set.

## A bare env's forge records on every up (decision:advanced-mocking/env-shell-on-up)

**Decider:** product

Every `winter service up` applies a small packaged shell fixture, the env shell, holding the mock forge and the sources
and repositories a bare env needs to ingest and land, while the full starter world stays on demand. Every feature env
holds those records today, and an apply never writes over a record, so bringing an env up again keeps that capability
without rewriting a world a developer has built on it.

## Seeded people do not sign in (decision:advanced-mocking/people-without-sign-in)

**Decider:** product

A fixture's people are hub users and tenant memberships with no way to sign in as them, because a feature env's hub runs
with authentication off, where there is no sign-in, and a fixture's people only need to appear as the authors, members,
and deciders of its world.

## The offline cutoff is a hub setting (decision:advanced-mocking/offline-cutoff-setting)

**Decider:** product

The hub's runner offline cutoff becomes one hub-wide setting in this epic, ahead of `epic:config/sweep`, because
`product:runner-presence` needs that one constant and the hub's settings registry makes promoting it a small change. It
settles the offline cutoff for `decision:config/sweep/constant-owners`.

## The starter world on demand (decision:advanced-mocking/starter-on-demand)

**Decider:** product

The starter world is applied by a command a developer or a check runs against an env whose services are up, not by
`winter provision`. In this workspace provision runs on every fleet acquire, right after the acquire takes the env's
services down, and the runner gives each winter command 120 seconds, so a reseed there would stall the fleet.
