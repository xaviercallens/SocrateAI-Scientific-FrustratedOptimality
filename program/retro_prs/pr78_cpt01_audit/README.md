# Support · CP-T01: which edits its assertions catch, three that survive, and Number exactness

Contributed under CC BY 4.0. Status: **reproducibility support**. Not new mathematics, and not a review of the statements CP-T01 samples;
it measures what `computations/CP-T01/check.js` catches. Base SHA `d743baab`; checker blob `daa0b2b6739a2eb818c74caa5c6e46ddf6c3788a`,
`output.json` blob `639a4f544b4660a799069fd5d1bf6bec2da33bec`.
No existing file is modified; both scripts work on temporary copies.

This follows [the CP-T03 audit](../cp-t03-mutation-and-exactness-audit/README.md) and takes up the three points made when it was integrated: the runner now separates a failure at an
assertion from a process error, counts only applied edits, fails on skipped or unexpectedly surviving edits and sets no CPU affinity;
the Number probe states what it does not instrument; and a diversity control is included.

## Result

`assertion_audit.py` replays the unmodified checker and applies 18 single edits. Counters are compared with `output.json` by name,
JavaScript type and value: the temporary copy logs each counter with its `typeof`, and three control edits of the logged object only
(a fractional counter, a `BigInt` counter, an extra key) are each reported as a difference.
Every `ok()` in CP-T01 throws the same message, so the failing site is read from the stack frame, not from the text.

| Outcome | Edits |
|---|---|
| fails at the expected `ok()` (lines 15, 20, 26, 36, 37, 40, 49, 55: all eight call sites) | 13 |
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

Line 37 (`ok(!first && rn*N >= rd)`): its second half follows from line 36. Each update there sets `rn = v` after `ok(v >= 1)` and
`rd = N - i` with `1 <= N - i <= N`, so `rn*N >= N >= rd` whenever `first` is false. On this input the line can therefore fail only
through `!first` (no nonzero coefficient); it does fail when the bound is made strict (`rn*N > rd`), so equality occurs.

## Number arithmetic, on this input only

`number_probe.py` wraps the following in a function that throws on any `Number` that is not a safe integer: every argument and result
of `mod` and `gcd`; at line 15, `s+t`, `s+t-u` and `N*Math.floor((s+t)/N)`; `sep + max` and `m*(N-g)`; the slope products `v*rd`,
`rn*(N-i)`, `rn*N` and `rn*(s-N+1)`; `u0*u0` and `5*(N-1)`; in the Fourier block `N - N/p`, the index `k - phi + z*N/p`, every value
written to `hist` and `N*N`; and `2*a`. All are safe integers, and the largest magnitude is **27,648** (= 24·24·48, the product
`D*a*(k+l)` at `N = 25`).

One `Number` operation is **not** an integer operation: the quotient `(s+t)/N` at line 15 is not an integer on 369,370 of its 467,796
evaluations. The probe checks, on every evaluation, that `Math.floor` of the binary64 quotient equals the exact integer quotient
computed with `BigInt`; it does on all of them. (`N/p` in the Fourier block is different: `N` is a power of `p` there, and the probe
checks that it is a safe integer.)

The five logged counters are `Number`s too; they are checked to be safe integers (largest: 467,796).

Not instrumented, read in the code: loop variables and array indices, including `s-N+i` (at most 154) and `N *= p` (at most 125);
the unit list `1+p`, `1+p*p`, `2*p+1` (at most 50); `n+1-i` in `binom` and `N-i`, `N-gs` (at most 32); `Math.max` of small sets; and
the division counter of `vp`. `vp` returns `Infinity` for zero; it is only compared, never multiplied, because of the
`v !== Infinity` and `v === Infinity ||` guards. The polynomial, power, binomial and recursion values (`U`, `ua`, `c`, `b`, `lam`,
`P`, `p2`, `u`) are `BigInt`. This is a statement about one pinned run, not a bound for other inputs.

## Reproduce

```sh
node --version    # tested with v22.22.1
REPO=. python3 -I research/independent/cp-t01-assertion-audit/assertion_audit.py   # about 20 s, exit 0
REPO=. python3 -I research/independent/cp-t01-assertion-audit/number_probe.py      # about 3 s, exit 0
```

## Limits

The 18 edits were chosen by reading the file and are not exhaustive. A quantity wrong in the same way in the checker and in the
statement it samples would pass. The survivors show what the checker does not test; they do not show that anything is wrong.
No claim is made about any other checker.

Produced with AI assistance (Claude, Anthropic). A model of a second family (Gemini, Google) re-ran both scripts and reimplemented
17 of the edits; the comparison controls, the wider probe, the quotient check and the remark on line 37 answer what it found. No human review.
Offered as optional support material.
