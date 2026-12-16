# C4: the frozen rule (written before any new Rust run)

Timestamp: 2026-12-16, before touching any new (a, u) pair.

Source: `experiments/F12_tropical/H1/RESULT.md` section 5 ("Part (c)"), the line starting
"N(L*) - N(L) = log(u)/(pi a - Gamma)", and its exact computation in `it08_partc.py` (`P_lin`,
variable `ts`). This is the ONLY rule tested here. Gamma and the functional form below are copied
character-for-character from that fit; nothing is re-derived or re-fit in this track.

## Functional form

Arc parametrisation, t = c/a in [1, sqrt2] (BCT lattice family that contains BCC at t=1, mcc at
t = 2^(1/4), FCC at t = sqrt2 in a different branch — only 1 <= t <= sqrt2 is used here, the branch
with 8 minimal vectors for both L and L*):

    N(t)  = (2/t)^(2/3) * (1/2 + t^2/4)
    N*(t) = (t/2)^(2/3) * (1 + 1/t^2)

Frozen rule (P_lin of F12-H1 it08_partc.py):

    N*(t) - N(t) = log(u) / (pi * a - Gamma)

Gamma is a closed form, not refit:

    r2 = sqrt(2), p = 2*r2 - 8/3, f2 = 12*r2 - 16, m0 = (1 + r2)/2
    Gamma = (1 + f2/p^2) / m0 = 31.556349186103986...   (reproduced here: p=0.16176045807952377,
    f2=0.9705627484771426, m0=1.2071067811865475)

Prediction procedure for a given (a, u): solve the scalar equation above for t in [1, sqrt2] (single
root in all 28 original points, found by sign change of (N*-N) - log(u)/(pi*a-Gamma) on a fine grid,
exactly as it08_partc.py's `solve()`). The predicted c/a is this t. Requires pi*a > Gamma, i.e.
a > Gamma/pi = 10.045...; all test points below have a >= 13, so this holds.

## What is NOT frozen / NOT claimed

- The rule is a post hoc fit (found after seeing the 28-point dataset), fit-free in the sense that
  Gamma has a closed form, but that closed form was derived by linearizing the two-shell energy
  stationarity condition AT mcc after looking at the mismatch pattern. This track treats Gamma as a
  fixed number from here on; it is not re-estimated from the new data under any circumstance.
- The rule only claims to predict c/a of the lowest-energy BCT ("other") phase, when and only when
  that phase actually is the Rust-solver ground state. If the Rust solver finds FCC, BCC or mcc as
  ground state at a test (a, u), that point is not a valid test of this rule (it is reported as such,
  not silently dropped).
- Baseline to beat: the original fit's own residual, max |c/a error| = 0.0011 (reported in
  F12-H1 RESULT.md section 5, restricted set 3e-5 for 0.5 <= u <= 2 at a=40).
- Kill criterion (from PREREG.md C4): max relative error in c/a over the new pairs > 0.01, confirmed
  by an independent re-solve, refutes the rule in its current form.

## New (a, u) test set (chosen BEFORE running the solver)

Original 28-phase dataset (`experiments/F11_rust_phase/runs/family_v2.jsonl`, checked by script,
see LOG.md it00) uses exactly a in {12, 16, 24, 40}, with specific u values at each. To stay clear of
any overlap, this track uses DIFFERENT a values entirely (none of 12, 16, 24, 40), spanning
[13, 90] within the prereg's [12, 100] window, most of them not multiples of 4, with u on both sides
of 1 at every a (window narrowed near the a_s = 13.75 edge, widened at large a, by analogy with the
original dataset's own window, since the ground state must actually BE the BCT phase for the test to
apply):

a = 13, 14, 18, 22, 30, 50, 70, 90; two u values at each (one < 1, one > 1): 16 pairs total.

    (13, 0.93) (13, 1.07)
    (14, 0.90) (14, 1.10)
    (18, 0.85) (18, 1.15)
    (22, 0.75) (22, 1.30)
    (30, 0.55) (30, 1.90)
    (50, 0.30) (50, 3.00)
    (70, 0.20) (70, 4.00)
    (90, 0.15) (90, 4.50)

If some of these turn out not to land on the BCT ("other") phase, they are reported as non-applicable,
not replaced retroactively with cherry-picked values; the metric is computed over whichever subset
does land on BCT, with the count stated.
