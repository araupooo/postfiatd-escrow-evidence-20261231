# Escrow conditions and timing in postfiatd — technical report

Pinned commit `0085a1ff885d6a446369cf73a4430f75af22be55`.
Synthetic model only; does not execute postfiatd.

## Source map at the pin

- `src/xrpld/app/tx/detail/Escrow.cpp:157-159` — creation rejects
  `CancelAfter <= FinishAfter` with `temBAD_EXPIRATION`.
- `Escrow.cpp:162-164` — without FinishAfter an escrow can be
  finished immediately (comment), motivating condition/finish rules.
- `include/xrpl/protocol/detail/transactions.macro:74-75` —
  EscrowCreate optional CancelAfter/FinishAfter fields.
- `include/xrpl/protocol/detail/ledger_entries.macro:347-354` —
  ltESCROW (0x0075) ledger entry with optional timing fields;
  each escrow object contributes owner count/reserve.
- `include/xrpl/protocol/detail/sfields.macro:104-105` —
  sfCancelAfter UINT32 36, sfFinishAfter UINT32 37.

## Claims modelled

1. PREIMAGE-SHA-256 fingerprint is 32 bytes / 64 hex; correct
   preimage verifies, wrong/empty do not; known SHA-256 vectors.
2. Creation validation: positive amount, destination, condition or
   FinishAfter required, CancelAfter must exceed FinishAfter.
3. Finish timing: blocked before FinishAfter, allowed at/after it,
   blocked at/after CancelAfter, blocked on wrong condition.
4. Cancel timing: allowed at/after CancelAfter, never without it.
5. Owner-count model: one increment per escrow object.

Evidence: logs/, MANIFEST.sha256, INDEX.md, ci-evidence.md,
bash verify_upstream.sh, CI incl. expected-failure tamper workflow.
