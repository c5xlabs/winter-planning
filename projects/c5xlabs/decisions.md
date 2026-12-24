# C5X Labs decisions

## DNS service (decision:c5xlabs/dns-service)

**Decider:** product owner

**Open.** Whether the domain's DNS moves to Route 53 or stays with the registrar; it blocks `epic:studio-page`. The
recommendation is to move it, while the registration stays where it is: a Route 53 alias points the bare domain straight
at CloudFront, and Terraform then manages every record and certificate check, for about $0.50 a month.

## Who plans the documentation (decision:c5xlabs/product-boundary)

**Decider:** product owner

What a product's documentation and features need is planned in that product's own project, and `c5xlabs` plans the sites
that publish them: the look, structure, hosting, and publishing. `epic:fleet/documentation` is therefore Fleet's plan
for its own documentation, published through Winter's site rather than a separate one.

## Where the infrastructure code lives (decision:c5xlabs/infrastructure-repository)

**Decider:** product owner

The Terraform for the sites goes in a separate private repository, so it can reuse the owner's existing modules and no
pull request to a public repository can propose a change to DNS or permissions; the contract between the two stays
public in the project's [spec](./spec.md). Its working name is `c5xlabs/sites-infra`, which the owner confirms before it
is created.

## How the sites repository starts (decision:c5xlabs/repository-origin)

**Decider:** product owner

`c5xlabs/sites` starts as a copy of `paul-gross/winter-docs` with its full commit history, restructured so the
documentation is one part beside the studio page and Winter's front page. It is a new repository, not a rename or
transfer, because the documentation's current address works only while a repository named `winter-docs` exists under the
owner's account.

## When the documentation switches (decision:c5xlabs/documentation-switch)

**Decider:** product owner

The old documentation stays live, and `winter-docs` stays the only place it is edited, until `winter.c5xlabs.com/docs/`
is live; then `winter-docs` changes in one step to nothing but forwarding pages, and is made read-only once they are
checked. Until the switch the copy in `c5xlabs/sites` is seen only in previews, so readers and search engines never have
two versions to choose between.

## Hosting (decision:c5xlabs/hosting)

**Decider:** product owner

The sites are static files in S3 served by CloudFront, on the owner's own AWS infrastructure and defined in Terraform.
The owner wants to run it themselves, and it reuses a pattern they already run for another static host.

## Repositories (decision:c5xlabs/repositories)

**Decider:** product owner

Every public C5X Labs site lives in one repository, `c5xlabs/sites`, so they share components, styles, and one look. It
stays apart from the application repositories, and from any repository that later combines them, because the
documentation spans several products.

## Site framework (decision:c5xlabs/framework)

**Decider:** product owner

Both sites are built with Astro, because the documentation already uses it with Starlight, designed pages and
documentation can share its components, and its output is static files.
[Site stack](./research/site-stack/comparison.md) compares the alternatives.
