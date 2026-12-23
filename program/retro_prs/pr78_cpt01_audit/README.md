# Support · CP-T01: which edits its assertions catch, and two they cannot

Contributed under CC BY 4.0. Status: **reproducibility support**. Not new mathematics, and not a review of the statements CP-T01 samples;
it measures what `computations/CP-T01/check.js` catches. Base SHA `d743baab`; checker blob `daa0b2b6739a2eb818c74caa5c6e46ddf6c3788a`.
No existing file is modified; both scripts work on temporary copies.

This follows the CP-T03 audit and takes up the three points made when it was integrated: the runner now separates a failure at an
assertion from a process error, counts only applied edits, fails on skipped or unexpectedly surviving edits and sets no CPU affinity;
the Number probe states what it does not instrument; and a diversity control is included.

## Result

`assertion_audit.py` replays the unmodified checker (counters identical to `output.json`, type-strict) and applies 17 single edits.
Every `ok()` in CP-T01 throws the same message, so the failing site is read from the stack frame, not from the text.

| Outcome | Edits |
|---|---|
| fails at the expected `ok()` (lines 15, 20, 26, 36, 40, 49, 55) | 12 |
| caught by the logged counters only | 2 (modulus 25 dropped; all units set to 1, which changes how many are skipped) |
| **survives** | 3 |

The three survivors are the useful part.

1. **The sign of the recursion** `lam.push(-b.reduce(...))` can be flipped, and
2. **every term can be multiplied by 5**, with all assertions and counters unchanged. This is arithmetic, not an accident of the
   sample: line 40 bounds p-adic valuations, `v_p(lam[s]) * rd >= rn * (s - N + 1)`, and that bound follows by induction from the
   valuations of the `b_i` alone (each term `b_i * lam[s-N+i]` already satisfies it, and the ultrametric inequality does the rest).
   So the "coefficients" block certifies a Newton-slope lower bound for *any* sequence built with these `b_i` up to integer
   multipliers; it does not test that the recursion is the intended one. The second edit was written to check this explanation by
   computation, and it survives as predicted. Both edits were first declared "caught"; the declaration was wrong and was corrected.
3. **Diversity control**: replacing the units `[1, 2, 1+p, 1+p*p, 2*p+1]` by `[1, 2, 1, 1, 1]` (same skip pattern for `p = 2`)
   leaves everything unchanged. As for CP-T03, the transcript records how many cases ran, not that they were distinct.

Line 37 (`ok(!first && rn*N >= rd)`) was not reached by any edit here; nothing is claimed about it.

## Number arithmetic, on this input only

`number_probe.py` instruments every argument and result of `mod` and `gcd`, the valuation products of the slope tests, `u0*u0` and
the histogram updates: all are safe integers and the largest magnitude is **27 648** (= 24·24·48, the product `D*a*(k+l)` at `N = 25`).
Not instrumented, bounded by reading the code: `s+t-u` and `N*Math.floor((s+t)/N)` (below 50), `sep + max` and `m*(N-g)` (below 75),
`N - N/p`, `k - phi + z*N/p` (below 10; `N/p` is an exact division because `N` is a power of `p` in that block) and `2*a` (below 40).
`vp` returns `Infinity` for zero; it is only compared, never multiplied, because of the `v !== Infinity` and `v === Infinity ||` guards.
Everything else is `BigInt`. This is a statement about one pinned run, not a bound for other inputs.

## Reproduce

```sh
node --version    # tested with v22.22.1
REPO=. python3 -I research/independent/cp-t01-assertion-audit/assertion_audit.py   # about 20 s, exit 0
REPO=. python3 -I research/independent/cp-t01-assertion-audit/number_probe.py      # about 2 s
```

## Limits

The 17 edits were chosen by reading the file and are not exhaustive. A quantity wrong in the same way in the checker and in the
statement it samples would pass. The survivors show what the checker does not test; they do not show that anything is wrong.
No claim is made about any other checker.

Produced with AI assistance (Claude, Anthropic), reviewed only by the same model family; no independent review by a second model
family or by a human. Offered as optional support material.
