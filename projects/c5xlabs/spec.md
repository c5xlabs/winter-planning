# Site contracts

What the epics that publish to the sites share: the repository, the hosting, and the way a change goes live.

## System

```text
c5xlabs/sites                     public repository
  packages/look/                  shared components, styles, fonts, and marks
  sites/studio/                   c5xlabs.com
  sites/winter/                   winter.c5xlabs.com: designed pages at /, Starlight documentation at /docs/
                                  built and previewed from the start, published only from decision:c5xlabs/documentation-switch

c5xlabs/sites-infra               private repository, working name; the Terraform for:
  Route 53 hosted zone            c5xlabs.com; choice: decision:c5xlabs/dns-service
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

| Name                             | DNS record                                            |
| -------------------------------- | ----------------------------------------------------- |
| `c5xlabs.com`, `www.c5xlabs.com` | Alias A and AAAA to the studio distribution           |
| `winter.c5xlabs.com`             | Alias A and AAAA to the Winter distribution           |
| `*.preview.c5xlabs.com`          | Alias A and AAAA to the preview distribution          |
| Certificate validation           | CNAME records that ACM supplies, written by Terraform |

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
# The role's trust policy matches the token's audience (sts.amazonaws.com) and its exact subject, never a wildcard.
# A repository created now gets subjects that carry the owner and repository ids; the policy uses that form.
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
Rollback   run the publish workflow with an earlier commit: it copies releases/COMMIT/ to live/ without building.
           Terraform is not involved. The last 20 releases are kept; bucket versioning covers a bad copy.
Terraform  planned and applied by the owner, not by the sites' workflows.
```
