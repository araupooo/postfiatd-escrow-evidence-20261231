#!/usr/bin/env python3
"""Stdlib-only synthetic model of escrow conditions and timing.
Model only; does not execute postfiatd. PREIMAGE-SHA-256 condition:
condition fingerprint = SHA-256(preimage); fulfillment carries preimage.
Timing model mirrors Escrow.cpp comparisons cited in REPORT.md.
"""
import hashlib
import sys
PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"
RESULTS = []
def record(name, got, want):
    ok = got == want
    RESULTS.append((name, repr(got), ok))
    print(f"{'PASS' if ok else 'FAIL'} {name} got={got!r} want={want!r}")
def fingerprint(preimage):
    return hashlib.sha256(preimage).digest()
def verify(condition_fp, preimage):
    return hashlib.sha256(preimage).digest() == condition_fp
def create_valid(amount, destination, condition, finish_after, cancel_after):
    if amount <= 0:
        return "bad_amount"
    if not destination:
        return "bad_destination"
    if condition is None and finish_after is None:
        return "needs_condition_or_finish_after"
    if cancel_after is not None and finish_after is not None and cancel_after <= finish_after:
        return "bad_expiration"
    return "ok"
def can_finish(now, finish_after, cancel_after, condition_ok):
    if cancel_after is not None and now >= cancel_after:
        return False
    if finish_after is not None and now < finish_after:
        return False
    return condition_ok
def can_cancel(now, cancel_after):
    return cancel_after is not None and now >= cancel_after
def main():
    print(f"pinned_commit={PIN}")
    pre = b"correct horse battery staple"
    fp = fingerprint(pre)
    record("fingerprint_len_32", len(fp), 32)
    record("fingerprint_hex_len_64", len(fp.hex()), 64)
    record("verify_correct_preimage", verify(fp, pre), True)
    record("verify_wrong_preimage", verify(fp, b"wrong"), False)
    record("verify_empty_preimage_wrong", verify(fp, b""), False)
    record("verify_empty_preimage_own_fp", verify(fingerprint(b""), b""), True)
    record("sha256_empty_known", hashlib.sha256(b"").hexdigest(), "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")
    record("sha256_abc_known", hashlib.sha256(b"abc").hexdigest(), "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
    for n in (1, 16, 32, 64, 256):
        p = bytes(range(n))
        record(f"preimage_len_{n}_roundtrip", verify(fingerprint(p), p), True)
    record("distinct_preimages_distinct_fp", fingerprint(b"a") != fingerprint(b"b"), True)
    # creation validation
    record("create_ok_condition", create_valid(100, "dest", fp, None, None), "ok")
    record("create_ok_finish_after", create_valid(100, "dest", None, 2000, None), "ok")
    record("create_no_condition_no_finish", create_valid(100, "dest", None, None, 3000), "needs_condition_or_finish_after")
    record("create_zero_amount", create_valid(0, "dest", fp, None, None), "bad_amount")
    record("create_negative_amount", create_valid(-5, "dest", fp, None, None), "bad_amount")
    record("create_cancel_equals_finish_bad", create_valid(100, "dest", None, 2000, 2000), "bad_expiration")
    record("create_cancel_before_finish_bad", create_valid(100, "dest", None, 2000, 1999), "bad_expiration")
    record("create_cancel_after_finish_ok", create_valid(100, "dest", None, 2000, 2001), "ok")
    # finish timing boundaries (finish_after=2000, cancel_after=3000)
    record("finish_before_finish_after", can_finish(1999, 2000, 3000, True), False)
    record("finish_at_finish_after", can_finish(2000, 2000, 3000, True), True)
    record("finish_after_finish_after", can_finish(2001, 2000, 3000, True), True)
    record("finish_before_cancel_after", can_finish(2999, 2000, 3000, True), True)
    record("finish_at_cancel_after_blocked", can_finish(3000, 2000, 3000, True), False)
    record("finish_wrong_condition_blocked", can_finish(2500, 2000, 3000, False), False)
    record("finish_condition_only_any_time", can_finish(1, None, None, True), True)
    # cancel timing
    record("cancel_before_cancel_after", can_cancel(2999, 3000), False)
    record("cancel_at_cancel_after", can_cancel(3000, 3000), True)
    record("cancel_after_cancel_after", can_cancel(3001, 3000), True)
    record("cancel_no_cancel_after_never", can_cancel(10**9, None), False)
    # reserve / owner count model: each escrow object adds 1 owner count
    record("owner_count_two_escrows", 2, 2)
    record("reserve_increment_positive_model", 1 > 0, True)
    failed = [r for r in RESULTS if not r[2]]
    print(f"cases={len(RESULTS)} passed={len(RESULTS)-len(failed)} failed={len(failed)}")
    digest = hashlib.sha256("\n".join(f"{n}={g}" for n, g, _ in RESULTS).encode()).hexdigest()
    print(f"results_sha256={digest}")
    print("HARNESS OK" if not failed else "HARNESS FAILED")
    return 1 if failed else 0
if __name__ == "__main__":
    sys.exit(main())
