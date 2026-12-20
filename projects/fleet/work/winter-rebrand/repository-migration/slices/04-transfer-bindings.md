---

name: transfer-bindings depends-on:

- transfer-inventory
- release-rehearsal

---

# Reconcile the transfer without recreating work

Implement the [owner procedure](../spec.md#system), [conditional edits](../spec.md#interfaces) and
[checkout reconciliation](../spec.md#data) under `engineering:identity-boundary`. Deliver
`product:repository-continuity`, `product:companion-references`, `engineering:forge-continuity` and
`engineering:reference-inventory`.

## Change

- Prepare direct references and the owner-run transfer procedure. Finish affected deliveries, turn off the schedules,
  stop Blizzard under `decision:winter-rebrand/down-for-moves`, refresh the baseline and postpone on unresolved old
  coordinates or pending promotions. Verify the transferred project at the new address before applying conditional
  edits.
- Rebind existing source and repository ids, credentials and links. Reconcile extensions, workflows, permissions,
  remotes and worktrees. Stop on partial or conflicting edits and re-read before continuing. Keep the runners paused and
  the schedules off through binding and access verification; restore them only after reconciling all writes.
- Under both runner pauses, reconcile stored basic workspace URLs with matching seeds and remotes. Verify the effective
  record and a disposable acquisition before reopening.

## Acceptance

- `blizzard:manual-transfer-rehearsal` checks old and new issues, an open PR, revision conflicts and a repeated run with
  no duplicated work. A fresh checkout and an existing dirty worktree retain the intended upstream and local edits. Both
  resolve the canonical conventions, architecture and verification guidance without redirects before retiring the
  previous source.
- `blizzard:manual-transfer-rehearsal` records the owners' direct clone, fetch, push, PR and controlled write checks at
  the destination. Missing permissions keep affected automation paused.
- `blizzard:manual-transfer-rehearsal` requires the public Blizzard handoff and blocks on an outstanding candidate on
  any line until promoted or permanently set aside.
- `blizzard:manual-transfer-rehearsal` blocks on an outstanding commit, a partially landed multi-repository delivery or
  a running hub or host. After completion at the original address, transfer preserves evidence and repeats no merge.
- `blizzard:manual-transfer-rehearsal` catches a stale seeded record after a file-only edit. Interrupt between record
  and remote updates, resume safely and acquire the expected branch without disturbing a held worktree or subscription.
