# Site decisions

## Where the infrastructure code lives (decision:sites/infrastructure-repository)

**Decider:** product owner

**Open.** Whether the Terraform for the sites sits in the public `c5xlabs/sites` repository or in a private
infrastructure repository; it blocks `epic:studio-page`. The recommendation is private: it can reuse the owner's
existing modules, and no pull request to a public repository can then propose a change to DNS or permissions. The
contract between the two stays public in the project's [spec](./spec.md).

## DNS service (decision:sites/dns-service)

**Decider:** product owner

**Open.** Whether the domain's DNS moves to Route 53 or stays with the registrar; it blocks `epic:studio-page`. The
recommendation is to move it, while the registration stays where it is: a Route 53 alias points the bare domain straight
at CloudFront, and Terraform then manages every record and certificate check, for about $0.50 a month.

## The planned Fleet documentation site (decision:sites/fleet-documentation-site)

**Decider:** product owner

**Open.** Whether `epic:fleet/documentation`, which plans a separate documentation site for Winter Fleet, is rewritten
to target Winter's one site or dropped; it blocks no epic here. The recommendation is to keep only the parts today's
Fleet section lacks and point them at Winter's site.

## Hosting (decision:sites/hosting)

**Decider:** product owner

The sites are static files in S3 served by CloudFront, on the owner's own AWS infrastructure and defined in Terraform.
The owner wants to run it themselves, and it reuses a pattern they already run for another static host.

## Repositories (decision:sites/repositories)

**Decider:** product owner

Every public C5X Labs site lives in one repository, `c5xlabs/sites`, so they share components, styles, and one look. It
stays apart from the application repositories, and from any repository that later combines them, because the
documentation spans several products.

## Site framework (decision:sites/framework)

**Decider:** product owner

Both sites are built with Astro, because the documentation already uses it with Starlight, designed pages and
documentation can share its components, and its output is static files.
[Site stack](./research/site-stack/comparison.md) compares the alternatives.
