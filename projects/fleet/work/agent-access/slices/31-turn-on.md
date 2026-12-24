---
name: turn-on
depends-on:
  - operator-docs
  - harness-rules
  - agent-usage
  - key-boundary
  - token-redaction
---

# Turn agent access on

Sets `agent-access` on by default, under `bzh:flags-procedure`. The change is that one line, its note, and the sentence
that called the capability off. From here the epic's outcome reaches operators (`decision:agent-access/one-flag`).

## Change

- `agent-access` defaults to on. Work that names no choice still runs as a builder (`product:run-as-chosen`).
- Builders' sessions begin to carry `WR_FLEET`, so a hub command in one no longer uses the machine's sign-in, nor a hub
  address set for workers (`product:work-identity`). The note says so, since some operators' workers may rely on it.
- The note also says that runners should be upgraded before such work is queued, and the operator pages drop the
  sentence that it is not yet on.
- Every off-path test stays until the flag retires.

## Acceptance

- The note names the flag, and the lifecycle check passes (`blizzard:flag-lifecycle`, `blizzard:change-notes`).
- With no override, the on-path tests run on the default path, the proof scenario included
  (`blizzard:service-test-scoped`).
- A hub with the flag on and a runner of the previous release go on running builders, and the runner is never offered
  work it cannot serve (`blizzard:compat`, `blizzard:service-test-scoped`).
