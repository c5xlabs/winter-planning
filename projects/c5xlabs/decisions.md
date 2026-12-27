# C5X Labs decisions

## One dark appearance (decision:c5xlabs/dark-only)

**Decider:** product owner

Both sites are dark for every visitor, documentation included, and have no light version, because the approved scenes
are a night. A device that asks for a light appearance gets the same page.

## Licence of the sites (decision:c5xlabs/sites-licence)

**Decider:** product owner

The code in `c5xlabs/sites` keeps the FSL-1.1-ALv2 licence of the sister Winter repositories. All rights are reserved on
the words, the designs, and the logo.

## Undoing a bad change (decision:c5xlabs/undo-by-revert)

**Decider:** product owner

A bad change to a site is reverted with a pull request, and the merge publishes the site again. The publish workflow
first had a way to restore an earlier release by hand; it was removed, so there is less to run and look after.

## Documentation comes with the release (decision:c5xlabs/docs-with-releases)

**Decider:** product owner

Whoever makes a stable release of Winter, Winter Workspace, or Winter Fleet publishes its documentation the same day, as
the last step of the release. There is no workflow that looks for releases and opens pull requests: it would leave the
owner with checks to approve and pages to correct.

## The approved designs (decision:c5xlabs/site-designs)

**Decider:** product owner

`c5xlabs.com` is built from the design named Gate and Winter's front page from the one named Headlight, both with their
words as written, because together they are one walk: through the C5X Labs mark and into Winter. The designs are kept in
the public sites repository, and so are the logo files the sites use.

Winter's front page is built whole, its features section included, rather than opening without the features and gaining
them later.

## DNS service (decision:c5xlabs/dns-service)

**Decider:** product owner

The domain's DNS moves to Route 53, while the registration stays where it is: an alias there points the bare domain
straight at CloudFront, and Terraform then manages every record and certificate check, for about $0.50 a month.

## Who plans the documentation (decision:c5xlabs/product-boundary)

**Decider:** product owner

What a product's documentation and features need is planned in that product's own project, and `c5xlabs` plans the sites
that publish them: the look, structure, hosting, and publishing. `epic:fleet/documentation` is therefore Fleet's plan
for its own documentation, published through Winter's site rather than a separate one.

## Where the infrastructure code lives (decision:c5xlabs/infrastructure-repository)

**Decider:** product owner

The Terraform for the sites goes in a separate private repository, so it can reuse the owner's existing modules and no
pull request to a public repository can propose a change to DNS or permissions; the contract between the two stays
public in the project's [spec](./spec.md). It is `c5xlabs/sites-infra`.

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
