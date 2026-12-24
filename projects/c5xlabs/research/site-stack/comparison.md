# Site stack

What the sites could be built with and served from, checked against the vendors' documentation in December 2026. The
choices are in the project's [decisions](../../decisions.md).

## What the documentation is today

`paul-gross/winter-docs` is an Astro 6 site using the Starlight documentation theme, published to
<https://paul-gross.github.io/winter-docs/> by a GitHub Actions workflow on each push to `master`.

- **Names and tools:** it covers Winter, Winter Workspace, and Winter Fleet and their current command-line tools. The
  retired Python tool has its own legacy section.
- **Versions:** it describes Winter 0.3.0 and Fleet 0.7.0, both the latest releases, and Workspace 0.1.0-rc.1, while
  0.1.0-rc.4 is out. Reference pages are imported from a pinned release, but a person has to move the pin.
- **Leftovers:** some Fleet pages, links, and the import address still use the product's earlier name or repository.
- **Previews:** pages have titles and descriptions but no preview picture.
- **Ready to move:** the site's address is set in one place, and its checks already build it under `/docs` too.

## What a move breaks

The documentation continues in `c5xlabs/sites` and is served at `winter.c5xlabs.com/docs/`.

- **Old addresses:** `paul-gross.github.io` belongs to GitHub, so only GitHub Pages can answer there. The old repository
  stays, unmoved and publishing, with its pages replaced by forwarding ones, each leading to the same page and section
  under `/docs/`. Transferring it would lose the address, because GitHub
  [does not redirect Pages](https://docs.github.com/en/repositories/creating-and-managing-repositories/transferring-a-repository).
- **Files that agents read:** a text file such as `llms.txt` cannot forward, so each old one is replaced by a short text
  giving its new address.
- **History:** about a hundred commits and 1 MB, so the new repository can start as a full copy. Because the two then
  share their history, later changes to the old one can be merged across, and Git follows the files to their new
  folders.
- **Making the old repository read-only:** GitHub's
  [archiving page](https://docs.github.com/en/repositories/archiving-a-github-repository/archiving-repositories) does
  not say what happens to a published site. Others report that it stays up, so check the forwarding pages again
  afterwards; archiving can be undone.
- **Links elsewhere:** READMEs point at the old address in at least `winter`, `winter-fleet`, `winter-fleet-usage`,
  `winter-nvim`, and `winter-workflow`.

## Frameworks

| Option                | For                                                                                         | Against                                                              |
| --------------------- | ------------------------------------------------------------------------------------------- | -------------------------------------------------------------------- |
| Astro, with Starlight | Runs the documentation today; custom pages and documentation share a project; static output | Upgrades to follow                                                   |
| Plain HTML and CSS    | Nothing to upgrade; enough for one page                                                     | A second way of working, and nothing shared with Winter's site       |
| Quartz                | Runs `grosscode.net`                                                                        | Made for linked notes, not designed pages or versioned documentation |

Starlight [supports custom pages](https://starlight.astro.build/guides/pages/) in the same project as documentation.

## Hosting

The sites use S3 and CloudFront under `decision:c5xlabs/hosting`. The other hosts considered were GitHub Pages, which
publishes one site per repository, and Cloudflare Pages, which needs the domain's DNS moved to Cloudflare before it can
serve the bare domain. Both would leave less to look after; neither is the owner's own infrastructure.

### Pointing the bare domain at CloudFront

CloudFront gives a site a host name, not a fixed address, and DNS does not allow a CNAME on a bare domain such as
`c5xlabs.com`. There are two ways around that:

| Option                             | How the bare domain works                                                                                                           | Trade-off                                                                                                          |
| ---------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| Route 53 for DNS (recommended)     | An [alias record](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-to-cloudfront-distribution.html), made for this | $0.50 a month; the name servers change once at the registrar; Terraform then manages every record                  |
| The registrar's DNS, with an ANAME | The registrar looks up CloudFront's address and answers with it; its help pages describe ANAME records                              | Free; records and certificate checks are kept by hand, and visitors may be sent to a less near CloudFront location |

The registration itself stays with the registrar either way. Before the name servers change, every record still wanted,
email included, has to exist in the new zone.

### Rough monthly cost

| Item          | Price                                                                                                                                                             | Expected here        |
| ------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------- |
| Route 53 zone | [$0.50 a zone](https://aws.amazon.com/route53/pricing/); lookups of alias records to CloudFront are free                                                          | $0.50                |
| CloudFront    | [Free each month](https://aws.amazon.com/cloudfront/pricing/pay-as-you-go/) up to 1 TB, 10 million requests, 2 million function runs, and 1,000 invalidated paths | $0                   |
| S3            | A few cents per GB stored; [no charge](https://aws.amazon.com/s3/pricing/) for transfer to CloudFront                                                             | Under $0.25          |
| Certificate   | Included                                                                                                                                                          | $0                   |
| **Total**     |                                                                                                                                                                   | **About $1 or less** |

The free allowance is shared by every site on the same AWS bill. Past it, transfer in the United States starts at $0.085
a GB, and a budget alert says so early. AWS also sells flat monthly plans with no overage charges, including a free one;
the sites can move to one if traffic ever becomes hard to predict.

### Deploying without stored keys

GitHub can give a workflow a signed token that AWS
[exchanges for short-lived credentials](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws).
The AWS role names the repository and environment it trusts, so there is no key to leak or rotate.
