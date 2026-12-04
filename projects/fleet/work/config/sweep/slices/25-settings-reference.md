---
name: settings-reference
depends-on:
  - hub-sweep-intervals
  - hub-delivery-tick
  - hub-usage-staleness
  - hub-session-lengths
  - hub-node-defaults
  - hub-node-keys
  - ci-reruns
  - runner-node-defaults
  - produces-nudges
  - worker-time-limit
  - repository-no-ci-grace
  - forge-call-timeouts
  - forge-rate-reserve
  - work-source-reads
  - host-loop-timeouts
  - runner-page-session
  - worker-liveness
  - host-retention
  - workspace-timeouts
  - subscription-usage-floor
  - runner-judgement-tuning
  - overload-backoff
  - harness-tuning
  - worker-env
code:
  - blizzard/src/blizzard/hub/config.py::TranscriptCapsConfig
---

# Settings reference

Publishes the one resolution order and the list of every tuning knob, and removes the one rule that disagreed with it.
It is the closing step, so it follows every slice that promotes a knob ([resolution.md](../spec/resolution.md)).
Delivers `product:one-resolution-order` and `product:constant-inventory`.

## Change

- `docs/deployment/settings-resolution.md` states the order for every place a value may be stated, and lists every
  tuning knob by level with a link to its account; `hub-settings.md`, `runner-settings.md`, and each record's page link
  it.
- `TranscriptCapsConfig.transcript_caps` gives the default only to an absent cap.

## Acceptance

- A stated cap is used as stated: `blizzard:unit-test-scoped`.
- The page names every key the epic promotes, and every link resolves: `blizzard:docs-references`.
