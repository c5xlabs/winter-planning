---
name: hosting-check
external: github:c5xlabs/sites-infra#1
code:
  - sites-infra/functions/site.js::handler
  - sites-infra/functions/preview.js::handler
---

# Check the live hosting with one command

Repository: `c5xlabs/sites-infra`. The hosting is configured and tested against a mocked AWS, but nothing checks what a
visitor meets once the owner has applied it. Add a script that asks the public addresses and compares the answers with
the [site contracts](../../../spec.md). It proves the hosting's half of `product:studio-address` and
`product:change-preview`, and is the first ticket the fleet lands in this repository for
`product:sites-workspace-setup`.

## Change

- `scripts/check-hosting.sh` checks, over plain HTTP requests and DNS lookups and without AWS credentials:
  - `c5xlabs.com` over `http` redirects to `https`, and `www` redirects to the same path of the bare domain;
  - each name has an A and an AAAA record, and its certificate is valid and names it;
  - every answer carries the security headers that `terraform/sites/cdn.tf` sets;
  - an address that does not exist answers 404, and a preview host answers with `X-Robots-Tag: noindex`.
- It prints one line per check, runs them all even after one fails, and exits non-zero if any failed.
- `--published` also expects the front page to answer 200. Without it, a front page that is not published yet passes.
- `docs/apply.md` uses it in place of the `curl` commands it covers, and the verification matrix lists it.
- No Terraform changes.

## Acceptance

- A test runs the script against a local server that answers as the contracts say, and every check passes. With one
  answer wrong at a time, exactly that check fails and the exit code is non-zero (`sites-infra:hosting-check-test`,
  which this slice adds to `scripts/check.sh`).
- The script and the test run without AWS credentials or a deployed site (`sites-infra:terraform`, in CI).
