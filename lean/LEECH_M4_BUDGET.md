# LEECH_M4_BUDGET — dry run of the M4 numbers (not part of any proof)

Written 16 Dec 2026, 22:20 CET, by Claude Code (producer of M4). Script: `lean/leech_m4_budget.py`
(python-flint, 200 bits, 5 s on cores 2,3). Floating point / Arb midpoints, used only to decide whether the
route can work; the Lean proof (`FrustratedOptimality/LeechM4.lean`) uses **none** of these numbers.

## Paper check of the route

Z(s) = Σ a(n) n^(−s), a(n) = `leechCoeff n` ≥ 0, absolutely convergent for Re s > 12 (`norm_leechCoeff_le`:
a(n) ≤ 259 n¹¹).

1. **Bohr step.** For n ≥ 1, term(s + iτ, n) = term(s, n) · n^(−iτ), and ‖term(s, n)‖ ≤ a(n) n^(−σ) for
   Re s ≥ σ. If ‖n^(−iτ) − 1‖ < η for every 1 ≤ n < M, then for all Re s ≥ σ
   ‖Z(s + iτ) − Z(s)‖ ≤ η · S(σ) + 2 · tail_M(σ), with S(σ) = Σ a(n) n^(−σ) = Z(σ) and
   tail_M(σ) = Σ_{n ≥ M} a(n) n^(−σ). Correct: the head uses the bound η per term, the tail uses
   ‖n^(−iτ) − 1‖ ≤ 2.
2. **Heights.** The vectors (n^(−iT))^q, q = 1, 2, …, lie in the compact unit polydisc of ℂ^M; a finite
   η/2-cover and pigeonhole give k < l with the same ball, so q = l − k ≥ 1 has ‖(n^(−iT))^q − 1‖ < η for all
   n < M (multiply by the unit (n^(−iT))^k). Then τ = qT ≥ T. Only primes would also do (n^(−iτ) is
   multiplicative), but all n < M is simpler in Lean and costs nothing since no bound on q is used.
   The prompt's "Σ_{n≤N} a(n) n^(−σ) · 2πη" variant (distance of τ log n / 2π to ℤ) is the same estimate
   with η replaced by 2πη; the Lean proof works directly with ‖n^(−iτ) − 1‖.
3. **Zero step.** `ZeroExist.exists_zero_of_approx_on_sphere` with g = Z, f = Z(· + iτ), centre z0 (the M3
   zero, g(z0) = 0) needs ‖f − g‖ ≤ δ on the closed disk and 2δ < min_{|z−z0|=ρ} ‖Z(z)‖ =: m. The disk must
   lie in Re s ≥ σ := Re z0 − ρ > 12. The zero found is z + iτ with |z − z0| < ρ, so its real part is within ρ
   of Re z0 ∈ (12.384, 12.385).

The route does not fail on paper. Nothing in it needs Kronecker, Rouché or an Euler product.

## Numbers (δ = m/6, i.e. 2δ = m/3: factor 3 of margin in the zero criterion)

z0 = 12.384014946450 + 23.329959574806 i (Newton from the M3 centre), |Z'(z0)| ≈ 19.80.
Error split: η·S ≤ δ/2 and 2·tail_M ≤ δ/2. "M (Lean bound)" uses tail ≤ 259 M^(12−σ)/(σ−12);
"M (average)" uses a(n) ≈ (65520/691) ζ(12) n¹¹ on average (heuristic only).

| ρ | m = min ‖Z‖ on circle (720 pts) | σ = Re z0 − ρ | S = Z(σ) | δ = m/6 | η | M (Lean bound) | M (average) |
|---|---|---|---|---|---|---|---|
| 0.0005 | 0.009896 | 12.38352 | 210.19 | 0.001649 | 3.92e−6 | 1.6e16 | 1.2e15 |
| 0.001 | 0.019782 | 12.38302 | 210.51 | 0.003297 | 7.83e−6 | 2.8e15 | 2.0e14 |
| 0.005 | 0.098524 | 12.37902 | 213.09 | 0.01642 | 3.85e−5 | 6.0e13 | 4.2e12 |
| 0.01 | 0.19608 | 12.37402 | 216.41 | 0.03268 | 7.55e−5 | 1.5e13 | 1.0e12 |

m ≈ |Z'(z0)|·ρ in every row, as expected for a simple zero. **Every row leaves the factor 3 margin**
(2δ = m/3 < m by construction, and the M, η needed exist). The kill rule does not fire.

What the numbers say about the *size* of the heights: the pigeonhole bound on q is about (4/η)^(2M), i.e.
log10 q up to ~10^14–10^17. The heights τ are therefore astronomically large and **not computable in
practice**; only their existence is proved. No density claim (≫ T zeros up to T) follows.

Consequence for Lean: since only existence is used, the proof does not fix ρ, M or η numerically. ρ comes
from the isolated-zeros theorem (Z is not identically 0 because of M2d at 13.412), m from compactness of the
circle, δ = m/3 (the criterion needs 2δ < m: margin 1.5 there, which is a strict inequality in Lean and
needs no numeric slack), M from the convergence of the tail, η = δ/(2(S+1)).
