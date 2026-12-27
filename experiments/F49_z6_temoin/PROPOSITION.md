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
