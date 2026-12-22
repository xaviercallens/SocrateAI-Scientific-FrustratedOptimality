# F45 stage B — tail bounds of the theta–Mellin integrals (22 Dec 2026)

Producer: Claude. Proved here from the series, not copied from f40.py. Used by `f45b.py` (`lam_coeffs`), where each bound is added
to the Taylor coefficient as a symmetric ball. Status: written by the producer, to be checked by the verifier. No tier promoted.

## Setting
θ_k(v) are the Jacobi theta constants of nome q = e^{−πv}, v > 0 real:
θ₃ = 1 + 2Σ_{n≥1} q^{n²}, θ₄ = 1 + 2Σ_{n≥1} (−1)ⁿ q^{n²}, θ₂ = 2Σ_{n≥0} q^{(n+1/2)²}.

Λ_X(s) = π^{−s}Γ(s)Z_X(s) = −1/s + K1(s) + I2(s), with
K1(s) = 4^{−s}∫_{1/4}^∞ v^{1/2−s} G1(v) dv and I2(s) = ∫_1^∞ t^{s−1} G2(t) dt,

| | G1(v) | G2(t) |
|---|---|---|
| CsCl | θ₃(v)³ − θ₄(v)³ | θ₃(4t)³ − θ₂(4t)³ − 1 |
| ZnS | (θ₃(v)³ + θ₂(v)³ − θ₄(v)³)/2 | (θ₃(4t)³ + θ₄(4t)³ − θ₂(4t)³)/2 − 1 |

(G1 comes from G2 on 0 < t < 1 by θ₃(4t) = (4t)^{−1/2}θ₃(1/4t), θ₂(4t) = (4t)^{−1/2}θ₄(1/4t), θ₄(4t) = (4t)^{−1/2}θ₂(1/4t) and v = 1/(4t).)
The j-th Taylor coefficient of Λ_X at c = σ + iτ is
a_j = −(−1)^j c^{−(j+1)} + (1/j!)[∫_{1/4}^∞ (−log 4v)^j (4v)^{−c} v^{1/2} G1(v) dv + ∫_1^∞ (log t)^j t^{c−1} G2(t) dt].
The script integrates on [1/4, Tc1] and [1, Tc2] and bounds the two tails. Only real v, t ≥ Tc ≥ 8 occur in the tails.

## 1. Theta bounds for real v ≥ 1 (q ≤ e^{−π} < 0.04322)
1. θ₃ − 1 = 2(q + q⁴ + q⁹ + …) ≤ 2q/(1 − q³) ≤ 2.0002 q, hence 1 < θ₃ ≤ 1.08645.
2. θ₄ is an alternating series with decreasing terms: 1 − 2q ≤ θ₄ ≤ 1 − 2q + 2q⁴ < 1, hence 0.913 < θ₄ < 1 and 0 ≤ 1 − θ₄ ≤ 2q.
3. θ₃ − θ₄ = 4(q + q⁹ + q²⁵ + …) ≤ 4q/(1 − q⁸) ≤ 4.0001 q.
4. 0 ≤ θ₃³ − θ₄³ = (θ₃ − θ₄)(θ₃² + θ₃θ₄ + θ₄²) ≤ 4.0001 q · 3 · 1.08645² ≤ **14.2 e^{−πv}**.
5. (n + 1/2)² = 1/4 + n(n + 1), so θ₂ = 2q^{1/4}(1 + q² + q⁶ + …) ≤ 2q^{1/4}/(1 − q²) ≤ 2.00375 q^{1/4}, hence 0 ≤ θ₂³ ≤ **8.05 e^{−3πv/4}**.

**G1.** CsCl: 0 ≤ G1 ≤ 14.2 e^{−πv}. ZnS: 0 ≤ G1 ≤ 7.1 e^{−πv} + 4.025 e^{−3πv/4} ≤ (7.1 e^{−π/4} + 4.025) e^{−3πv/4} ≤ 7.3 e^{−3πv/4}.
So |G1(v)| ≤ C1 e^{−a1 v} with (C1, a1) = (14.2, π) for CsCl and (7.3, 3π/4) for ZnS.

**G2.** Put w = 4t ≥ 4, q_w = e^{−4πt} < 3.5·10⁻⁶. By 1: 0 ≤ θ₃(w)³ − 1 = (θ₃ − 1)(θ₃² + θ₃ + 1) ≤ 6.01 e^{−4πt}.
By 2: 0 ≤ 1 − θ₄(w)³ = (1 − θ₄)(1 + θ₄ + θ₄²) ≤ 6 e^{−4πt}. By 5: 0 ≤ θ₂(w)³ ≤ 8.05 e^{−3πt}. With e^{−4πt} ≤ e^{−π} e^{−3πt}:
CsCl: |G2| ≤ 6.01 e^{−4πt} + 8.05 e^{−3πt} ≤ 8.4 e^{−3πt}. ZnS: |G2| ≤ (6.01 + 6)/2 · e^{−4πt} + 4.025 e^{−3πt} ≤ 4.3 e^{−3πt}.
So |G2(t)| ≤ C2 e^{−3πt} with C2 = 8.4 (CsCl), 4.3 (ZnS).

## 2. Tail of the first integral (σ ≥ 3/2, Tc ≥ 1)
For real v ≥ 1: |(4v)^{−c} v^{1/2}| = 4^{−σ} v^{1/2−σ} ≤ 1/8. The function φ(v) = j·log log(4v) is concave on v > 1/4
(φ″ = −j(log 4v + 1)/(v log 4v)² < 0), so for v ≥ Tc: (log 4v)^j ≤ (log 4Tc)^j e^{b(v−Tc)}, b = φ′(Tc) = j/(Tc·log 4Tc). Therefore, if a1 > b,

|tail1_j| ≤ (1/j!)·(1/8)·C1 (log 4Tc)^j ∫_{Tc}^∞ e^{b(v−Tc)} e^{−a1 v} dv = **C1 (log 4Tc)^j e^{−a1 Tc} / (8 · j! · (a1 − b))**.

## 3. Tail of the second integral (1.5 < σ, e ≥ σ − 1, Tc > 1)
For real t ≥ 1: |t^{c−1}| = t^{σ−1} ≤ t^e. The function ψ(t) = e·log t + j·log log t is concave on t > 1
(ψ″ = −e/t² − j(log t + 1)/(t log t)² < 0), so for t ≥ Tc: t^e (log t)^j ≤ Tc^e (log Tc)^j e^{b2(t−Tc)}, b2 = e/Tc + j/(Tc·log Tc). If 3π > b2,

|tail2_j| ≤ **C2 Tc^e (log Tc)^j e^{−3πTc} / (j! · (3π − b2))**.

The script takes e = the upper endpoint of the ball σ − 1 and asserts a1 − b > 1 and 3π − b2 > 1 (true for Tc ≥ 8, j ≤ 24).

## 4. Cut-offs
Any cut-off is rigorous, because the tail is enclosed. The script uses Tc1, Tc2 ≥ t/2 + 30 (instruction), raised when needed so that
e^{−a1·Tc1} and e^{−3π·Tc2} are below e^{−πt/2 − 115}: the size of Λ_X at height t is about e^{−πt/2}, so the tails stay about
50 decimal orders below it. For ZnS a1 = 3π/4, and t/2 + 30 alone would not be enough (e^{−3π(t/2+30)/4} is larger than
e^{−πt/2} for t > 180): the cut-off becomes 2t/3 + 49.

## 5. What is not proved here
The integrals on the finite ranges are enclosed by `acb.integral` (Arb, python-flint 0.9.0), with an integrand that returns a
non-finite ball when Re v ≤ 0 or when a logarithm is not analytic on the ball. The theta values come from `acb.modular_theta`.
These library routines are part of the trust base. The constants are also compared with Arb values at v = 1, 1.5, 3, 10, 40
(control `tail_constants_*`): a sanity check, not a proof.
