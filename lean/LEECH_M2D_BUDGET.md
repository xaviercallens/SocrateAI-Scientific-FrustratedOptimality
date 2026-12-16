# M2d — error budget of the one-point certificate (Python dry run, no Lean)

Script: `lean/leech_m2d_budget.py`, run with
`taskset -c 2,3 nice -n 19 /mnt/data/xdev-cache/venv-arb/bin/python3 -I lean/leech_m2d_budget.py`
(python-flint 0.9.0, Arb at 200 bits). Date: 2026-12-16.

## What must be certified

With a(n) = `leechCoeff n` ≥ 0, a(1) = 0, a(2) = 196560 and σ = Re s ≥ σ₀:

‖Z(s)‖ ≥ a(2) 2^{−σ} − Σ_{n≠2} a(n) n^{−σ} ≥ 2^{−σ} (a(2) − Σ_{n≠2} a(n)(2/n)^{σ₀})
       = 2^{−σ} (2 a(2) − 2^{σ₀} Z(σ₀)),

because (2/n)^σ ≤ (2/n)^{σ₀} for n ≥ 2. So the only numerical fact needed is

**2^{σ₀} Z(σ₀) < 2 a(2) = 393120, i.e. Z(σ₀) < 393120 · 2^{−σ₀}**, at σ₀ = 3353/250 = 13.412.

Lean evaluation of Z(σ₀) (same machinery as `LeechZero1.zBall`, real point w = σ₀ − 11 = 603/250):
Z = (65520/691)(ζ(σ₀) ζ(w) − Σ_{n≤30} τ(n) n^{−σ₀} − tail), ζ by Euler–Maclaurin N = 30, order 10
(`emMain w 30 10`) with the rational remainder `emNum M / emDen`, tail of L(Δ, σ₀) ≤ 6/(25·30⁵) from
`norm_tau_le`. Number of terms: **30** (n^{−w} for n ≤ 30), well under the 100-term kill line.

## Numbers

| quantity | σ₀ = 13.412 | σ₀ = 13.42 (M2c, for reference) |
|---|---|---|
| ζ(σ₀) | 1.00009215346 | 1.00009164254 |
| ζ(σ₀ − 11) | 1.37796967998 | 1.37444370688 |
| Z(σ₀), Arb ζ + τ to 400 | 36.05104261210 ± 4.5e−12 | 35.71553365826 ± 6.4e−12 |
| Z(σ₀), Lean formula (EM 30/10, τ to 30), centre | 36.0510426120102 | 35.7155336581790 |
| Z(σ₀), direct Σ_{n≤300} a(n) n^{−σ₀} + crude tail | 36.0 ± 0.088 (consistent) | 35.7 ± 0.060 |
| 393120 · 2^{−σ₀} | 36.0670678867880 | 35.8676230849223 |
| Σ_{n≥3} a(n)(2/n)^{σ₀} (must be < 196560) | 196385.329 | 194893.054 |
| **margin** 393120·2^{−σ₀} − Z(σ₀) | **0.016025** (relative 4.4e−4) | 0.15209 (relative 4.2e−3) |
| EM remainder of ζ(σ₀), emNum 27 / emDen | 3.26e−9 | 3.26e−9 |
| EM remainder of ζ(w), emNum 24 / emDen | 1.19e−9 | 1.19e−9 |
| τ tail 6/(25·30⁵) | 9.88e−9 | 9.88e−9 |
| propagated error ×65520/691 | **1.48e−6** | 1.47e−6 |
| 100-bit ball rounding (generous: 10⁴ ops × 100 ulp) | 7.9e−25 | 7.9e−25 |
| ‖Lean formula centre − Arb reference‖ | 9e−11 | 9e−11 |
| **margin / total error** | **≈ 1.09 · 10⁴** | ≈ 1.03 · 10⁵ |

The enclosure of 2^{−w} (needed for 2^{σ₀} = 2^{11}/2^{−w}) comes from the same 100-bit powers list; its
radius is of order 2^{−90}, negligible.

## Decision

The budget fits at **13.412** with 30 terms and a factor ≈ 10⁴ between margin and error. No fallback to
13.42 (M2c). The roadmap estimate "margin 23 out of 196560" was for the N = 600 term-by-term route with
enclosure losses; the exact margin of the sum is 196560 − 196385.33 = 174.67 (8.9·10⁻⁴ relative).
`LEECH_TOOLS.md` §6c gave "≈ 0.016 out of 18.03" for 2a(2)2^{−σ₀} − Z(σ₀); with 2 a(2) 2^{−σ₀} = 36.067
(not 18.03; 18.03 is a(2) 2^{−σ₀}) the margin 0.016 is confirmed.
