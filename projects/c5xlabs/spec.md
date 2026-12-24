# Site contracts

What the epics that publish to the sites share: the repository, the hosting, and the way a change goes live.

## System

```text
c5xlabs/sites                     public repository
  packages/look/                  shared components, styles, fonts, and marks
  design/studio/, design/winter/  the approved designs (decision:c5xlabs/site-designs); no site imports from them
  sites/studio/                   c5xlabs.com
  sites/winter/                   winter.c5xlabs.com: designed pages at /, Starlight documentation at /docs/
                                  built and previewed from the start, published once WINTER_SITE is open

c5xlabs/sites-infra               private repository; the Terraform for:
  Route 53 hosted zone            c5xlabs.com; applied on its own, before the rest
  ACM certificate                 us-east-1, the only region CloudFront reads; validated by DNS, renewed by ACM
                                  names: c5xlabs.com, *.c5xlabs.com, *.preview.c5xlabs.com
  per site: S3 bucket             private, versioned; readable only by its distribution (origin access control)
            CloudFront            HTTPS only, IPv6, compression, security headers, not-found page
            CloudFront Function   adds index.html to folder addresses; on the studio site, redirects www
  previews: S3 bucket             objects expire after 30 days
            CloudFront            *.preview.c5xlabs.com; every response carries X-Robots-Tag: noindex
            CloudFront Function   maps the host name to that preview's folder
  IAM                             GitHub's OIDC provider, and one role each for publishing and previews
  AWS Budgets                     an email to the owner when a month passes $5
```

| Name                             | DNS record                                                                         |
| -------------------------------- | ---------------------------------------------------------------------------------- |
| `c5xlabs.com`, `www.c5xlabs.com` | Alias A and AAAA to the studio distribution                                        |
| `winter.c5xlabs.com`             | Alias A and AAAA to the Winter distribution                                        |
| `*.preview.c5xlabs.com`          | Alias A and AAAA to the preview distribution                                       |
| Mail for `c5xlabs.com`           | MX and TXT records of the provider that forwards it; the domain is in use for mail |
| Certificate validation           | CNAME records that ACM supplies, written by Terraform                              |

## Interfaces

| Role      | GitHub may assume it from                                                        | It may                                                            |
| --------- | -------------------------------------------------------------------------------- | ----------------------------------------------------------------- |
| `publish` | `c5xlabs/sites`, environment `production`, which accepts only the default branch | Write the two site buckets and invalidate their two distributions |
| `preview` | `c5xlabs/sites`, environment `preview`                                           | Write the preview bucket and invalidate its distribution          |

```yaml
# Both workflows. There is no AWS key in the repository, its secrets, or its settings.
permissions:
  contents: read
  id-token: write # exchanged for credentials that expire within the hour
# The preview workflow's comment is written by a job of its own, with pull-requests: write and no AWS access.
# The role's trust policy matches the token's audience (sts.amazonaws.com) and its exact subject, never a wildcard.
# A repository created now gets subjects that carry the owner and repository ids; the policy uses that form.
```

```yaml
# Names in the sites repository's GitHub environments, written by the hosting repository after an apply. They are
# secrets, although none is a key, because workflow logs are public and the values contain the AWS account id.
production: [AWS_ROLE_ARN, STUDIO_BUCKET, STUDIO_DISTRIBUTION_ID, WINTER_BUCKET, WINTER_DISTRIBUTION_ID]
preview: [AWS_ROLE_ARN, PREVIEW_BUCKET, PREVIEW_DISTRIBUTION_ID]
region: us-east-2
# A repository variable, set by the same step. While it is missing, both workflows end with a notice and publish nothing.
HOSTING: ready
# A repository variable the owner sets when the documentation switches (decision:docs-home/opening). While it is
# missing, Winter's site is built, checked, and previewed, and the publish workflow says it was not published.
WINTER_SITE: open
```

```html
<!-- On every page of both sites, so a published page says which commit it is. "development" in a local build. -->
<meta name="release" content="COMMIT">
```

### Where the two front pages meet

```css
/* product:studio-to-winter. The last screen of the studio page's walk and the first of Winter's front page. */
.scene {
  /* The picture is 1800 x 1000, centred in the first screen. The studio page reaches this size by moving its camera. */
  width: min(calc(100vw / 0.66), max(calc(100vw / 0.97), calc(100svh * 1.8 / 0.97)));
  aspect-ratio: 9 / 5;
}
.heading { /* "Winter runs many coding agents at once, each on its own piece of the work." */
  font: 600 clamp(28px, 3.1vw, 50px) / 1.14 Sora;
  max-width: 17em;
}
.screen { /* the heading at the top; a line of text and one gold link at the bottom */
  min-height: 100svh;
  padding-inline: clamp(20px, 4.4vw, 72px);
  padding-block: clamp(80px, 13vh, 130px) clamp(28px, 6vh, 64px);
}
```

### Old documentation addresses

```text
old      https://paul-gross.github.io/winter-docs/PATH/#SECTION
new      https://winter.c5xlabs.com/docs/PATH/#SECTION
         when the old page was itself a forwarding page, the page it led to, in one step
list     sites/winter/old-addresses.txt: one PATH a line, sorted, for every page in a build of winter-docs,
         its forwarding pages included and its not-found page left out
page     one static HTML file for each PATH:
           a script replaces the address with the new one and keeps the query and the section
           without scripts, a refresh after 0 seconds leads to the new page
           a canonical link, and a visible link, to the new page
others   an unknown address: a not-found page that links to https://winter.c5xlabs.com/docs/
         llms.txt, llms-small.txt, llms-full.txt: one line that gives the file's new address
```

## Flows

```mermaid
sequenceDiagram
  participant O as Owner
  participant G as GitHub Actions
  participant P as Preview
  participant S as Site bucket
  participant C as CloudFront
  O->>G: open a pull request
  G->>G: build both sites, run the checks
  G->>P: copy to pr-N-studio and pr-N-winter
  G-->>O: preview addresses on the pull request
  O->>G: merge
  G->>G: build the merged commit, run the checks
  G->>S: keep a copy under releases/COMMIT/
  G->>S: copy to live/: hashed files first, then pages, then delete what is gone
  G->>C: invalidate every path
  G->>C: fetch each front page; fail loudly if it is not the new one
```

```text
Preview    https://pr-12-studio.preview.c5xlabs.com and https://pr-12-winter.preview.c5xlabs.com
           A pull request from a fork gets the checks but no preview, because it is given no AWS access.
Caching    hashed files: one year, immutable. Pages: revalidated by the browser on every visit.
Checks     every page a change would publish, at 390 and 1440 px wide:
             accessibility  axe finds no WCAG 2.2 A or AA violation; pages have one, dark appearance
             speed          the front page's main content within 2.5 s, on Lighthouse's simulated mid-range phone
             link preview   its own title and description, and a picture that loads from the site
             requests       none to another host; words and links all present with scripts blocked
Rollback   run the publish workflow with an earlier commit: it copies releases/COMMIT/ to live/ without building.
           Terraform is not involved. The last 20 releases are kept; bucket versioning covers a bad copy.
Terraform  planned and applied by the owner, not by the sites' workflows.
```

## Data

```text
site bucket
  live/                      what visitors see
  releases/COMMIT/           a whole copy of one release
  releases/COMMIT.json       {"commit", "published_at"}, written after the copy is complete
                             only a release that has this file can be put back or counted

cleanup                      after a publish, keep the 20 newest by published_at and always the live one

live/ upload order           _astro/, then other files, then pages, then delete what the release lacks
Cache-Control                _astro/: public, max-age=31536000, immutable
                             everything else: public, max-age=0, must-revalidate
Content-Type                 stated by the uploader for .avif, .webp, .woff2, .mjs, .txt and .xml, never guessed;
                             application/octet-stream for the search index's own file types

preview bucket
  pr-N-studio/, pr-N-winter/ replaced by each push to the pull request; expire after 30 days
```
