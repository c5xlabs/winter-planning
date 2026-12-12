# Winter release automation requirements

For `epic:release-automation`.

## Reuse the shared release path (product:shared-release-path)

A maintainer can adopt a common release lifecycle for the suite's command-line products in Platform, Workspace, and
Fleet while keeping each product's own artifacts and independent release versions under
`decision:shared-release-capability`, following the policy baseline of `decision:release-policy-baseline`.

Acceptance:

- The shared path covers release preparation, required verification, approval, publication, and confirmation of the
  published result for the platform, Workspace, and Fleet command-line products.
- Each product supplies its own artifacts and checks without inventing a separate versioning and approval policy.
- A release is published first as a candidate, and its stable release is promoted from the candidate's source with
  nothing changed but its version.
- A release's notes open with what a person upgrading must do, gathered from notes written in the same change as the
  code they describe, rather than reconstructed from the commit log at the cut.
- Every product's releases publish their archives in the same layout, so `winter install` fetches any of them without
  product-specific handling.
- Adopting the shared path does not require a simultaneous release of the other products.
- Existing Blizzard release procedures remain usable until their deliberate migration; feature development does not
  require release enablement to be delivered first.

## Publish an identifiable release (product:publish-platform-release)

A maintainer can publish a versioned platform executable that users can identify and obtain independently of the source
checkout. The initial supported targets are settled by `decision:release-automation/release-targets`, and the first
release is `0.1.0` under `decision:release-automation/first-release-acceptance`.

Acceptance:

- A documented release procedure publishes prebuilt executables for the supported operating-system and CPU targets.
- A downloaded release reports the version under which it was published.
- A maintainer can identify the source revision and verification results associated with the release, and anyone can
  check that a downloaded archive was built by the release workflow from that revision.
- Each archive carries the platform's license and the notices of the third-party code built into it.
- A person who downloads the macOS archive through a browser finds the one step needed to run it in the release's
  installation instructions.
- Publishing the platform does not require releasing or installing Workspace or Fleet.
- Published archives, Homebrew installations, and installed help exclude the development-only sample executable and
  command registration, even when a sample executable or development settings are present on the user's machine.

The release's Homebrew formula is ready for `epic:homebrew-tap` to publish under the suite's
`product:homebrew-installation` requirement.
