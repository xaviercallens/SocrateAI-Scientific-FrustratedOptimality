# Support · CP-T03: mutation audit of the checker's assertions, and float64 exactness

Contributed under CC BY 4.0. Status: **reproducibility support**. This is not new mathematics, and it is not an
independent review of the mathematical statements behind CP-T03; it only measures what the existing checker
`computations/CP-T03/check.js` actually catches, and whether its non-BigInt arithmetic is exact.

Base SHA: `36f08e18` (`Compare different native images and retain original source cuts`).
No existing file is modified. Both scripts read `computations/CP-T03/check.js` and work on temporary copies.

## Why

`check.js` is one of the few checkers written in JavaScript rather than Python, and it mixes two arithmetics: `BigInt`
in the determinant, Bézout and digit sections, and plain `Number` (IEEE 754 binary64) elsewhere. Two questions follow
that a reader cannot settle by rerunning it: (1) do its `ok(...)` assertions actually discriminate, or would a wrong
constant still pass? (2) is the binary64 arithmetic exact throughout, or could a large intermediate silently round?

## 1. Mutation audit of the assertions

`mutation_audit.py` (Python standard library only) runs the unmodified checker, compares its JSON with
`computations/CP-T03/output.json` **type-strictly** (so `true` is not accepted for `1`, nor `1.0` for `1`), then applies
sixteen single mutations to quantities the file asserts and requires each mutant to be caught — either by an assertion
throwing, or by the counters differing from `output.json`.

The mutations touch the valuation relation `10a + 4b − 2 ≡ 0`, the grading vector `Ds`, the third unit `u₃`, the
`top` and `c` maps (swap of `a` and `b`, a shift, a dropped sign), the Bareiss update (`−` to `+`), the fibre-component
count, the cotangent order `e = max(0, a − t)`, the depth rounding (`ceil` to `floor`), the Bockstein `R = M N₂ − (G−1)v`,
the centre-digit bound `2|c| ≤ B`, the constant `C² = max(15A², 10B²)/6`, and the square-family `gcd(a−b, a+b) = 2`.
A sixteenth mutation changes only the sampling density for `M = 625` (3200 to 3100), which no assertion covers.

Result (`mutation_audit_output.txt`): **16 of 16 caught, 0 survived.** Fifteen were caught by an assertion throwing;
the sampling change was caught by the counters, which is the role `output.json` plays. So every mathematical quantity
tried here is load-bearing, and the committed counter file is doing real work alongside the assertions.

## 2. Float64 exactness

`exactness_probe.py` instruments the three `Number` helpers (`mod`, `add`, `scale`) in a temporary copy so that every
value passing through them is tested with `Number.isSafeInteger`, and records the largest magnitude seen.

Result (`exactness_output.txt`): no value fails the test, the counters are unchanged, and the maximum magnitude is
**173 980 815**, about 5·10⁷ times below `Number.MAX_SAFE_INTEGER = 9 007 199 254 740 991`. The binary64 sections of
`check.js` are therefore exact integer arithmetic on this input, with a wide margin; the `BigInt` sections are exact by
construction.

## Reproduce

```sh
node --version                     # tested with v22.22.1
REPO=. python3 -I research/independent/cp-t03-mutation-and-exactness-audit/mutation_audit.py     # ~110 s, 17 node runs
REPO=. python3 -I research/independent/cp-t03-mutation-and-exactness-audit/exactness_probe.py    # ~10 s
```
`node computations/CP-T03/check.js` alone takes about 6 s and reproduces `output.json` exactly.

## Limits, stated

- This measures the checker, not the mathematics. A quantity that is wrong **in the same way** in both `check.js` and
  the statement it is meant to test would pass every mutant here.
- The sixteen mutations were chosen by reading the file; they are not exhaustive, and a surviving mutant elsewhere is
  not excluded. The honest claim is "no mutant among these sixteen survived", not "the checker is complete".
- Exactness is verified **on this input only**. It is an empirical bound on the values actually reached, not a proof
  that no input could exceed 2⁵³.
- The probe instruments `mod`, `add` and `scale`. Arithmetic written inline in the body (for instance `t[0]+a*t[2]`
  inside `top`) is covered only where it flows through those helpers; the reported maximum is a lower bound on the
  true maximum, though the margin of 5·10⁷ leaves ample room.
- No claim is made about any other CP-* checker.

## Provenance

Produced with AI assistance (Claude, Anthropic) in a single session on 22 December 2026, and reviewed only by the same
model family; **no independent review by a second model family or by a human has taken place**. Toolchain:
`node v22.22.1`, `python3` standard library only, Linux x86-64. Offered as optional support material; the maintainer
decides whether it is useful.
