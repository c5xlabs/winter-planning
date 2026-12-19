---
name: version-fixtures
external: github:c5xlabs/winter#83
depends-on:
  - epic:component-install
code:
  - winter/crates/test-harness/src/dispatch.rs::write_cached_component
  - winter/crates/test-harness/src/lib.rs::RuntimeFixture
---

# Extend the release and process fixtures

Build the isolated inputs for `product:versionless-install` and `product:first-run-install` under
`engineering:version-fixtures`. Follow [Host and fixture bindings](../spec.md#host-and-fixture-bindings) and
[Release collection](../spec.md#release-collection) so the first online tests can run entirely on loopback.

## Change

- Extend the install fixture with ordered pages per repository, response headers, per-request failures and held
  responses. Record collection, tag, checksum and archive requests separately.
- Provide an isolated invocation with both release endpoints set, the ancestor guard and only explicit credentials and
  proxy inputs. Keep temporary homes, cache and configuration inside the fixture.
- Copy the process recorder into valid modern entries as an executable regular file. Retain deliberate link cases and
  the legacy stand-ins. Update the stand-in table in `context/standards/testing.md`.

## Acceptance

- The fixture can vary page order, repeat or corrupt a page, withhold a response until signalled and account for every
  requested path and header: `winter:unit-test`.
- Official and fork collections can advertise different latest versions while serving distinguishable stand-ins for the
  same exact release: `winter:unit-test`.
- A fixture invocation contains only the chosen inputs and loopback endpoints; valid modern entries are regular files
  and the refusal fixture remains a symlink: `winter:unit-test`.
- Existing cached dispatch, native handoff, exact installation and legacy lease cases pass with the recorder in its new
  location and no external release traffic: `winter:service-test`.
- Production has no dependency on fixture code: `winter:architecture`.
