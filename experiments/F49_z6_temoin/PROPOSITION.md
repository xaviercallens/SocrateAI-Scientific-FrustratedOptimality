# F49 — statement and proof (producer text, read by nobody else yet)

Transcribed from the round-9 text of the public repository `SocrateAI-Scientific-Agora-RamanujanNeuroSymbolic`
(`docs/elenchus/autoresearch/paper_principles/round9.tex`, hypotheses H101 and H102 there). **Status: tier C.** The
proof below is not in Lean and has been read by no human and by no model of another family. Nothing here is claimed
to be new: see "Literature" in `PREREG.md`.

## Setting
For Re s > 3, with χ = χ₋₄ the non-principal character mod 4 and r₆(n) the number of v ∈ Z⁶ with |v|² = n,

    F(s) = Σ_{0≠v∈Z⁶} (−1)^{v₁+…+v₆} |v|^{−2s} = Σ_{n≥1} (−1)ⁿ r₆(n) n^{−s}
         = −16 (1 − 2^{3−s}) L(s,χ) ζ(s−2) + 4 (1 − 2^{1−s}) ζ(s) L(s−2,χ).

The second line is Jacobi's six-square formula Σ r₆(n) n^{−s} = 16 ζ(s−2)L(s,χ) − 4 ζ(s)L(s−2,χ) (tier L), together
with: for a Dirichlet series whose Euler factor at 2 is (1 − c·2^{−s})^{−1}, the part over even n is c·2^{−s} times
the whole, so Σ(−1)ⁿa(n)n^{−s} = −(1 − 2c·2^{−s}) Σ a(n)n^{−s} (c = 4 for the first product, c = 1 for the second).

For real σ > 3 put

    M(σ) = (1 − 2^{1−σ}) (1 − 2^{2−σ})² ζ(σ−2) L(σ,χ) / ( (1 − 2^{3−σ}) (1 − 2^{−σ})² L(σ−2,χ) ζ(σ) ).

## Proposition
M is continuous and strictly decreasing on (3, ∞), from +∞ to 1. Let σ* be the solution of M(σ) = 4. Then F has no
zero with Re s ≥ σ*, and for every ε > 0 it has a zero with Re s > σ* − ε. So σ* is the supremum of the real parts of
the zeros of F, and it is not attained.

## Proof
**1. A quotient of Euler products.** For Re s > 3 the factor (1 − 2^{3−s}) L(s,χ) ζ(s−2) does not vanish, so
F(s) = 0 exactly when Q(s) = 4, where

    Q(s) = (1 − 2^{1−s}) ζ(s) L(s−2,χ) / ( (1 − 2^{3−s}) L(s,χ) ζ(s−2) ).

In the Euler products the factors at a prime p ≡ 1 (mod 4) cancel. At 2 the character vanishes, and the factors of
the two zeta functions with those written in front give f₂(2^{−s}); at p ≡ 3 (mod 4) they give g_p(−p^{−s}), where

    f₂(z) = (1−2z)(1−4z) / ((1−8z)(1−z))     = 1 + Σ_{n≥1} 3(8ⁿ − 1)/7 · zⁿ,
    g_p(y) = (1−y)(1+p²y) / ((1+y)(1−p²y))   = 1 + 2(p²−1) Σ_{n≥1} (p^{2n} − (−1)ⁿ)/(p²+1) · yⁿ.

(First expansion: 1/((1−8z)(1−z)) = Σ (8^{n+1}−1)/7 · zⁿ, multiplied by 1 − 6z + 8z². Second: numerator minus
denominator is 2(p²−1)y, and 1/((1+y)(1−p²y)) = Σ (p^{2n+2} + (−1)ⁿ)/(p²+1) · yⁿ.) So
Q(s) = f₂(2^{−s}) Π_{p≡3(4)} g_p(−p^{−s}); every coefficient of f₂ and of the g_p beyond the constant term is
positive; the series converge for |z| < 1/8 and |y| < p^{−2}; the product converges absolutely for Re s > 3, where
g_p(p^{−σ}) − 1 = O(p^{2−σ}).

**2. The majorant.** Hence |Q(σ + it)| ≤ f₂(2^{−σ}) Π_p g_p(p^{−σ}), and the same computation of Euler factors read
backwards shows that the right side is M(σ). Each factor is a continuous, strictly decreasing function of σ that
tends to 1, and the product converges uniformly on [σ₀, ∞) for every σ₀ > 3; so M is continuous and strictly
decreasing with limit 1 at infinity, and M(σ) ≥ f₂(2^{−σ}) → +∞ as σ → 3. This gives σ*, and
|Q(s)| ≤ M(Re s) < 4 when Re s > σ*.

**3. The line Re s = σ*.** There |Q(s)| ≤ 4, and Q(s) = 4 would require equality in the triangle inequality for
each factor: 2^{−it} = 1 and p^{−it} = −1 for every p ≡ 3 (mod 4), since all coefficients are positive. The first
gives t log 2 = 2πa, the second t log 3 = (2b+1)π with integers a, b; then t ≠ 0 and 3^{2a} = 2^{2b+1}, impossible.

**4. Zeros near σ*.** Let Q*(s) = f₂(2^{−s}) Π_p g_p(p^{−s}), holomorphic for Re s > 3, equal to M on the real axis,
not constant, with Q*(σ*) = 4. Fix a closed disc D centred at σ*, of radius less than ε, inside Re s > 3, on whose
boundary Q* − 4 does not vanish, and let η > 0 be the minimum of |Q* − 4| on that boundary. The numbers log 2 and
log p, for the primes p ≡ 3 (mod 4) below a bound P, are linearly independent over Q, so by Kronecker's theorem
there is, for every δ > 0, a real T with |2^{−iT} − 1| < δ and |p^{−iT} + 1| < δ for all these p. On D the factors
with p > P of Q(s + iT) and of Q*(s) are within O(Σ_{p>P} p^{2−σ₀}) of 1, uniformly in T, where σ₀ > 3 is the least
real part on D; the finitely many other factors of Q(s + iT) tend to those of Q*(s) uniformly on D as δ → 0.
Choosing P and then δ, |Q(s + iT) − Q*(s)| < η on the boundary of D, and Rouché's theorem gives a zero of
Q(s + iT) − 4 in D: a zero of F with real part greater than σ* − ε. ∎

## What each step rests on
| step | rests on | checked by a computation of this folder |
|---|---|---|
| Jacobi's formula | literature (tier L) | r₆(n) by convolution = divisor formula, n ≤ 3000 (search binary) and against the direct count of Z⁶, n ≤ 40 (checker unit test); F(9) against the direct sum (E1) |
| 1, 2 | elementary | first 40 coefficients of f₂ and of g_p for 24 primes, exact rationals; product form of M against the closed form at σ = 5 and 3.48 (E1) |
| 3 | elementary | not tested |
| 4 | Kronecker, Rouché | **not tested as such**; E2 only looks for zeros at well-aligned heights |

## Complements after the cross-family reading (27 Dec 2026)
The reading by a model of another family (`V2_agy/proof/REPORT.md`) found no error and asked for the fills below.
The text above is left as it was. **These complements are producer text again: the verifier has not read them.**

**Notation.** In steps 2 and 4, Π_p means the product over the primes p ≡ 3 (mod 4), as in step 1.

**Step 2, the factor at 2 and strict monotonicity.** With z = 2^{−σ}, the factors at 2 of M(σ) are those written in
front, (1−2z)(1−4z)² / ((1−8z)(1−z)²), times the factor (1−4z)^{−1} of ζ(σ−2) over the factor (1−z)^{−1} of ζ(σ)
(L has no factor at 2): together (1−2z)(1−4z) / ((1−8z)(1−z)) = f₂(z). At p ≡ 3 (mod 4), with y = p^{−σ}, the
factors of ζ(σ−2)L(σ,χ) / (L(σ−2,χ)ζ(σ)) are (1−y)(1+p²y) / ((1+y)(1−p²y)) = g_p(y); at p ≡ 1 (mod 4) they cancel.
Every factor f₂(2^{−σ}), g_p(p^{−σ}) is greater than 1 and strictly decreasing. So for 3 < σ₁ < σ₂ the quotient
M(σ₁)/M(σ₂) is a product of numbers ≥ 1 whose first one is > 1: M is strictly decreasing. (Uniform convergence is
used for continuity and for the limit 1 only.)

**Step 3, the equality case for an infinite product.** Write Q(s) = Π_k u_k and M(σ) = Π_k v_k, the index k running
over 2 and the primes p ≡ 3 (mod 4), with |u_k| ≤ v_k and v_k > 1. On the line Re s = σ*, the product Π_k v_k = 4 is
finite and positive. If Q(s) = 4, then for each index k₀

    4 = |Q(s)| = |u_{k₀}| · Π_{k≠k₀} |u_k| ≤ |u_{k₀}| · 4 / v_{k₀},

so |u_{k₀}| = v_{k₀}. Now a factor is h(w) = 1 + Σ_{n≥1} c_n wⁿ with every c_n > 0 and w ≠ 0 inside the disc of
convergence, and v = h(|w|). From |h(w)| ≤ |1 + c₁w| + Σ_{n≥2} c_n|w|ⁿ and |h(w)| = h(|w|) = 1 + c₁|w| + Σ_{n≥2}
c_n|w|ⁿ (a finite number), |1 + c₁w| ≥ 1 + c₁|w|, hence w is a positive real number. For k₀ = 2, w = 2^{−s}: so
2^{−it} = 1. For k₀ = 3, w = −3^{−s}: so 3^{−it} = −1. Only these two indices are needed. Then t log 2 = 2πa and
t log 3 = (2b+1)π with integers a, b; t = 0 is excluded by the second; and (2b+1) log 2 = 2a log 3, that is
2^{2b+1} = 3^{2a} as positive rational numbers, which is impossible because the exponent of 2 on the left, 2b+1, is
not 0 (this covers negative a and b).

**Step 4, the form of Kronecker's theorem and the order of the choices.** The form used is the continuous one: if
real numbers λ₁, …, λ_k are linearly independent over Q, the points (Tλ₁, …, Tλ_k) mod 2π, T real, are dense in the
torus. It is applied to log 2 and the log p, p ≡ 3 (mod 4), p ≤ P, and to the target (0, π, …, π). The disc D has a
radius r < min(ε, σ* − 3) such that Q* − 4 has no zero on its boundary (the zeros of Q* − 4 are isolated, Q* being
holomorphic and not constant). Let σ₀ = σ* − r > 3 and, for each index k, ε_k = v_k(σ₀) − 1; Σ_k ε_k < ∞. For s in D
and every real T, each factor of Q(s + iT) and of Q*(s) is within ε_k of 1 (positive coefficients, |w| ≤ its value
at σ₀). Split both products at P: Q(s + iT) = H·R and Q*(s) = H*·R*, where H, H* hold the indices ≤ P. Then
|H|, |H*| ≤ M(σ₀), and |R − 1|, |R* − 1| ≤ exp(Σ_{k>P} ε_k) − 1, uniformly in s ∈ D and in T. Since

    Q(s + iT) − Q*(s) = H (R − 1) + (H − H*) − H* (R* − 1),

choose first P such that M(σ₀)(exp(Σ_{k>P} ε_k) − 1) < η/3; then, P being fixed, H − H* is a difference of two
finite products of functions that are uniformly continuous in the phases 2^{−iT}, p^{−iT} on D, so there is δ > 0
such that |H − H*| < η/3 on D as soon as |2^{−iT} − 1| < δ and |p^{−iT} + 1| < δ for the p ≤ P. Kronecker gives T.
Then |Q(s + iT) − Q*(s)| < η ≤ |Q*(s) − 4| on the boundary of D, and Rouché applies as written above.
