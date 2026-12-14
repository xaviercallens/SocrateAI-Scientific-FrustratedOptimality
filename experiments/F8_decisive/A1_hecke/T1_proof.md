# A1: Theorem T1 (Hecke-type criterion for even unimodular lattices). Statement and proof

Status, 14 December 2026: proof written by the producer. **No independent verifier has
checked it yet** (PREREG requires one). No level (A, B or C) is promoted until that check and
the owner's review are done.

Tiers: **[C]** proved here; **[L]** cited (reference and the statement used are given);
**[B]** certified computation (Arb, python-flint 0.9.0); **[X]** floating point.

## 0. Setting and normalisation (H1c)

Let L ⊂ ℝ^d be an even unimodular lattice, d = 2k. Write N_m = #{x ∈ L : |x|² = m}, so that
θ_L(τ) = Σ_{x∈L} q^{|x|²/2} = 1 + Σ_{n≥1} N_{2n} qⁿ (q = e^{2πiτ}).

* [L] d ≡ 0 (mod 8), so k ≡ 0 (mod 4). (Serre, *A Course in Arithmetic*, Ch. V; the exact
  numbering of the corollary is not verified here.)
* [L] θ_L ∈ M_k(SL₂(ℤ)) (Serre, op. cit., Ch. VII §6; numbering not verified).
* [L] E_k = 1 + A_k Σ_{n≥1} σ_{k−1}(n) qⁿ with A_k = −2k/B_k, and M_k = ℂE_k ⊕ S_k
  (Serre, op. cit., Ch. VII §§2–4).

Define Z_L(s) = Σ_{x≠0} |x|^{−2s}. For Re s > k,

  Z_L(s) = Σ_{n≥1} N_{2n} (2n)^{−s} = 2^{−s} D_L(s),  D_L(s) := Σ_{n≥1} N_{2n} n^{−s}.  **[C]**

Since 2^{−s} ≠ 0, Z_L and D_L have the same zeros. Write θ_L = E_k + g with g ∈ S_k (the
constant terms agree). Then N_{2n} = A_k σ_{k−1}(n) + b(n), where g = Σ b(n)qⁿ, and

  D_L(s) = A_k ζ(s) ζ(s−k+1) + L(g, s),  Re s > k.  **[C]**

This uses Σ σ_{k−1}(n) n^{−s} = ζ(s)ζ(s−k+1) for Re s > k, which follows from multiplying two
absolutely convergent Dirichlet series. The series for D_L converges absolutely exactly for
Re s > k = d/2, because N_{2n} ≥ A_k n^{k−1} − O(n^{k/2}). The abscissa is therefore d/2, as
the axis requires, and the 2^{−s} factor does not move it. We use φ(L) = sup{Re ρ : Z_L(ρ) = 0} − k,
where Z_L is meromorphically continued; we only need the zeros in Re s > k and the zero-free
statement below. **H1c: verified.**

Also b(1) = c_L := N_2 − A_k. This is the q-coefficient of g, and N_2 is the number of
**norm-2** vectors, not the kissing number. For Leech, N_2 = 0 and c = −65520/691. The task
text's value 196560 − 65520/691 mixes up N_2 with N_4; see `controls_rank24_e8_output.txt`.

## 1. H1a: θ_L is a Hecke eigenform ⇔ θ_L = E_k ⇔ d ∈ {8, 16}

**Lemma 1 [C].** Let k ≥ 4 be even. Let f = a₀ + Σ a(n)qⁿ ∈ M_k(SL₂(ℤ)) with a₀ ≠ 0 be an
eigenform of every T_n (n ≥ 1). Then f = a₀E_k.

*Proof.* [L] For f ∈ M_k, the m-th coefficient of T_n f is Σ_{d | (m,n)} d^{k−1} a(mn/d²)
(Serre, op. cit., Ch. VII §5.3; numbering not verified). For m = 0 this gives σ_{k−1}(n)a₀. So
T_n f = λ_n f forces λ_n = σ_{k−1}(n). For m = 1 it gives a(n). So a(n) = λ_n a(1) =
σ_{k−1}(n)a(1). Hence f − (a(1)/A_k)E_k = a₀ − a(1)/A_k is a constant lying in M_k. A non-zero
constant is not modular of weight k > 0: f(−1/τ) = τ^k f(τ) fails. So a₀ = a(1)/A_k and
f = a₀E_k. Conversely, E_k is an eigenform [L, same reference]. ∎

**Lemma 2 [C + B].** For k ≡ 0 (mod 4), A_k = −2k/B_k is an integer iff k ∈ {4, 8}.

*Proof.* B_4 = B_8 = −1/30, which gives A_4 = 240 and A_8 = 480 [L, standard table; recomputed
exactly in `h1a_bernoulli.py`].

For k = 12, B_12 = −691/2730 and A_12 = 65520/691. The number 691 is prime and 65520 ≡ 566
(mod 691), so A_12 is not an integer.

For k = 16, B_16 = −3617/510 and A_16 = 16320/3617. The number 3617 is prime and
16320 ≡ 1852 (mod 3617), so A_16 is not an integer.

For k ≥ 20 we use Euler's formula |B_k| = 2·k!·ζ(k)/(2π)^k [L, Euler; e.g. Ireland–Rosen
Ch. 15, numbering not verified]. Since ζ(k) > 1,

  0 < A_k = 2k/|B_k| = k(2π)^k/(k!ζ(k)) < (2π)^k/(k−1)!.

The right-hand side decreases for k ≥ 7, because its ratio from k to k+1 is 2π/k < 1. At k = 20
it equals 0.0755966840… [B] (and also by hand: 19! ≈ 1.216·10^{17}, (2π)^{20} ≈ 9.19·10^{15}).
So 0 < A_k < 1, and A_k is not an integer. (For k ≡ 0 mod 4, B_k < 0, so A_k > 0.) ∎

No argument about numerators or denominators is needed for k ≥ 20; the size bound is enough.
The script checks every k ≡ 0 mod 4 up to 400 exactly, plus the Arb inequality. Positive
control: k = 4, 8 give 240 and 480. Negative control: k = 12, 16 are flagged as non-integers.
All pass.

**Proposition 3 [C].** θ_L is a Hecke eigenform ⇔ θ_L = E_k ⇔ d ∈ {8, 16}.

*Proof.* The constant term of θ_L is 1, so Lemma 1 gives: eigenform ⇔ θ_L = E_k. If θ_L = E_k,
then N_2 = A_k is an integer, and Lemma 2 gives k ∈ {4, 8}. Conversely, dim M_4 = dim M_8 = 1
[L, Serre Ch. VII §3], so θ_L = E_k when d ∈ {8, 16}. ∎

**Proposition 4 ("if" direction) [C].** If d ∈ {8, 16}, then φ(L) ≤ 0.

*Proof.* Here Z_L(s) = 2^{−s}A_k ζ(s)ζ(s−k+1) on ℂ. Its zeros are the zeros of ζ(s), whose real
parts are below 1, and the zeros of ζ(s−k+1), whose real parts are below k. No zero of ζ lies on
Re w = 1 [L, Hadamard–de la Vallée Poussin], and none lies in Re w > 1. So every zero has
Re s < k, and sup Re ρ ≤ k. ∎

Unconditionally we cannot claim φ < 0. That would need sup Re ρ_ζ < 1, which is not known.

## 2. H1b: the key analytic lemma

**Lemma B [C].** Let H(w) = Σ_{n≥1} h(n) n^{−w} with Σ |h(n)|/n < ∞, and suppose h(n) ≠ 0 for
some n. Then there is η₀ > 0 such that, for every σ ∈ (1, 1+η₀), the function ζ(w) − H(w) has
infinitely many zeros in every strip σ − ε < Re w < σ + ε (ε > 0). In particular it has
infinitely many zeros in 1 < Re w < 1 + η for every η > 0.

Only absolute convergence of H on Re w ≥ 1 is used. No Euler product is assumed for H.

*Notation.* 𝕋^∞ = Π_p S¹ with the product topology and Haar measure. For z ∈ 𝕋^∞ let
χ_z(n) = Π_p z_p^{v_p(n)} (completely multiplicative, |χ_z| = 1). For σ ≥ 1 set
H_σ(z) = Σ h(n)χ_z(n)n^{−σ}. This converges absolutely and uniformly in z, so it is continuous.
For σ > 1 set Z_σ(z) = Σ χ_z(n)n^{−σ} = Π_p (1 − z_p p^{−σ})^{−1}.

*Step 1 (small primes; orthogonality) [C].* Fix m₀ with h(m₀) ≠ 0, and put
2β := |h(m₀)| m₀^{−2}. Let B := Σ|h(n)|/n. Choose P ≥ max(m₀, 2) with
T(P) := Σ_{n>P} |h(n)|/n ≤ β/2.

Split z = (z′, z″) with z′ = (z_p)_{p≤P} and z″ = (z_p)_{p>P}. Let H′_σ(z′) be the sum over the
P-smooth n. Every other n exceeds P, so for all σ ≥ 1 and all z,

  |H_σ(z) − H′_σ(z′)| ≤ T(P) ≤ β/2.

Distinct P-smooth n have distinct exponent vectors, so they give distinct characters of the
finite torus 𝕋^{π(P)}. By uniform convergence,
∫ H′_σ(z′) · conj(χ_{z′}(m₀)) dz′ = h(m₀)m₀^{−σ}. So for each σ ∈ (1, 2] some z′_σ satisfies
|H′_σ(z′_σ)| ≥ |h(m₀)|m₀^{−σ} ≥ 2β. Fix such a z′_σ.

*Step 2 (target set) [C].* Let Z′_σ(z′) = Π_{p≤P}(1 − z_p p^{−σ})^{−1}. Then |Z′_σ| lies in
[m_P, M_P], where m_P = Π_{p≤P}(1+1/p)^{−1} and M_P = Π_{p≤P}(1−1/p)^{−1}, for every σ ≥ 1.

The equation Z_σ(z) = H_σ(z) is equivalent to

  Π_{p>P}(1 − z_p p^{−σ})^{−1} = Ψ(z″) := H_σ(z′_σ, z″)/Z′_σ(z′_σ).

Put w₁ = H′_σ(z′_σ)/Z′_σ(z′_σ). By Step 1, |Ψ − w₁| ≤ |w₁|/4. So Ψ takes values in
K = D̄(w₁, |w₁|/4), and 0 ∉ K. Moreover |w₁| ∈ [2β/M_P, B/m_P].

On K define 𝓛(w) = log w₁ + Log(w/w₁), with principal Log and any fixed log w₁ having imaginary
part in (−π, π]. Then exp 𝓛(w) = w, and |𝓛(w)| ≤ Λ + π + log(4/3) ≤ ρ₀ := Λ + π + 1, where
Λ = max(|log(2β/M_P)|, |log(B/m_P)|). Here |Log(1+u)| ≤ −log(1−|u|) for |u| ≤ 1/4. Note that
ρ₀ depends on h and P only, not on σ.

*Step 3 (linearisation) [C].* For p > P, let ℓ_p(z) = −Log(1 − z p^{−σ}) = z p^{−σ} + e_p(z),
with |e_p| ≤ p^{−2σ}/(2(1−p^{−σ})) ≤ p^{−2}.

Put r = ρ₀ + 1. Take consecutive blocks of primes immediately after P, B₁ < B₂ < B₃, chosen
greedily so that Σ_{p∈B_j} 1/p ∈ [2r+1/2, 2r+1/2+1/P]. This is possible because Σ 1/p diverges.
Let Q = max B₃. Each block is finite, so there is η₀ ∈ (0, 1] such that, for σ ∈ (1, 1+η₀),
s_j(σ) := Σ_{p∈B_j} p^{−σ} ∈ [2r+1/4, 2r+1].

Now fix the remaining coordinates:

* z_p = e^{iθ₁} on B₁ and z_p = e^{iθ₂} on B₂;
* z_p = −1 on B₃;
* z_p = (−1)^j on the j-th prime q_j > Q.

Then

  Σ_{p>P} ℓ_p(z_p) = s₁e^{iθ₁} + s₂e^{iθ₂} − s₃ + E(z″),
  |E| ≤ |Σ_j (−1)^j q_j^{−σ}| + Σ_{n>P} n^{−2} ≤ 1/Q + 1/P ≤ 1.

The first term in |E| is an alternating series with decreasing terms.

*Continuous right inverse [C].* Let Y = D̄(s₃, r). Since s₃ − r ≥ r + 1/4 > 3/4 ≥ |s₁ − s₂| and
s₃ + r ≤ 3r + 1 < 4r + 1/2 ≤ s₁ + s₂, the disk Y lies in the open annulus
|s₁−s₂| < |y| < s₁+s₂ and in Re y > 0.

For y = |y|e^{iβ_y} ∈ Y (principal argument, continuous on Y), set θ₁ = β_y + α₁ and
θ₂ = β_y − α₂, where α₁, α₂ ∈ (0, π) are given by
cos α₁ = (|y|²+s₁²−s₂²)/(2s₁|y|) and cos α₂ = (|y|²+s₂²−s₁²)/(2s₂|y|). These arccos arguments
lie in (−1, 1) on the annulus, so θ₁ and θ₂ are continuous in y. Moreover
s₁e^{iθ₁} + s₂e^{iθ₂} = y. Indeed, the real part is s₁cos α₁ + s₂cos α₂ = |y|, and
s₁²sin²α₁ − s₂²sin²α₂ = d − d = 0 with d = s₁² − s₂², so the imaginary parts cancel. This gives a
continuous map x ↦ z″(x) from D̄(0, r) to 𝕋^{primes > P} (y = x + s₃), with
Σ_{p>P} ℓ_p = x + E(z″(x)).

*Step 4 (Brouwer) [C, with L].* Let F(x) = 𝓛(Ψ(z″(x))) − E(z″(x)). Then F is continuous: Ψ is
continuous, and E is a uniformly convergent sum of continuous functions for σ > 1. Also
|F(x)| ≤ ρ₀ + 1 = r, so F maps D̄(0, r) into itself. By Brouwer's fixed-point theorem [L]
there is x* with x* = F(x*). Then Σ_{p>P} ℓ_p(z_p) = 𝓛(Ψ), and taking exp gives
Π_{p>P}(1 − z_p p^{−σ})^{−1} = Ψ(z″). That is, Z_σ(z*) = H_σ(z*) for z* = (z′_σ, z″(x*)).

The constants were chosen in this order: m₀, β, P, ρ₀, r, the blocks, η₀, then σ. None depends
on a later one.

*Step 5 (from the torus to actual zeros; Davenport–Heilbronn / Bohr) [C, with L].* Let
G(w) = ζ(w) − H(w) = Σ (1−h(n))n^{−w}, and G^χ(w) = Σ (1−h(n))χ(n)n^{−w} with χ = χ_{z*}.
Then G^χ(σ) = 0. G^χ is absolutely convergent for Re w > 1. Not all of its coefficients vanish:
Σ 1/n diverges while Σ|h(n)|/n converges. So G^χ is not identically zero near σ, by the
uniqueness theorem for Dirichlet series [L: Apostol, *Introduction to Analytic Number Theory*,
Thm 11.3; numbering not verified].

Take a circle C = {|w−σ| = ε} with ε < (σ−1)/2 on which G^χ has no zero, and let
μ = min_C |G^χ| > 0. Choose N with Σ_{n>N} (1+|h(n)|) n^{−(σ−ε)} < μ/3. By Kronecker's theorem
[L: Hardy–Wright, *An Introduction to the Theory of Numbers*, Ch. XXIII, Thm 442 or 443;
numbering not verified], {log p : p ≤ N} is ℚ-linearly independent, so for every T₀ there is
t > T₀ with |p^{−it} − z*_p| small enough for p ≤ N that
|Σ_{n≤N}(1−h(n))(n^{−it} − χ(n))n^{−w}| < μ/3 on C. Then |G(w+it) − G^χ(w)| < μ on C. By Rouché
[L], G has a zero in |w − σ − it| < ε. Letting T₀ → ∞ gives infinitely many zeros. ∎

**Theorem B′ (level 1) [C].** Let k ≥ 4 be even and f = a₀E_k + g ∈ M_k(SL₂(ℤ)) with a₀ ≠ 0 and
g ∈ S_k. Then L(f, s) = Σ_{n≥1} a_f(n)n^{−s} has a zero in Re s > k iff g ≠ 0, i.e. iff f is not
a Hecke eigenform (Lemma 1). When g ≠ 0 there are infinitely many such zeros, with real parts
in (k, k+η) for every η > 0.

*Proof.* If g = 0, then L(f, s) = a₀A_kζ(s)ζ(s−k+1), which has no zero in Re s > k.

If g ≠ 0: in Re s > k we have ζ(s) ≠ 0, so L(f, s) = 0 ⇔ ζ(w) = H(w), where w = s−k+1 and
H(w) := −L(g, w+k−1)/(a₀A_k ζ(w+k−1)). Its coefficients are
h(n) = −(b∗μ)(n)n^{−(k−1)}/(a₀A_k). Hecke's bound b(n) = O(n^{k/2}) [L: Serre, Ch. VII §4.3,
"Hecke's theorem"; numbering not verified] gives
Σ|h(n)|/n ≤ |a₀A_k|^{−1} Σ|b(n)|n^{−k} · Σ n^{−k} < ∞, since k/2 − k = −k/2 < −1. Also h ≢ 0,
because b ≢ 0 and Möbius inversion is injective. Lemma B then applies. ∎

**Theorem T1 [C].** For every even unimodular lattice L (rank d = 2k, k ≡ 0 mod 4):

  φ(L) ≤ 0 ⇔ θ_L is a Hecke eigenform ⇔ d ∈ {8, 16}.

Moreover, if d ≥ 24, then Z_L has infinitely many zeros with real part in (d/2, d/2 + η) for
every η > 0, so φ(L) > 0.

*Proof.* The second equivalence is Proposition 3. "Eigenform ⇒ φ ≤ 0" is Proposition 4.

For d ≥ 24, Proposition 3 gives θ_L ≠ E_k, so g := θ_L − E_k ∈ S_k ∖ {0}. Theorem B′ with
a₀ = 1, together with §0 (zeros of Z_L = zeros of D_L = L(θ_L − 1, ·) in Re s > k), gives zeros
with Re s > k. So φ(L) > 0. ∎

Remark on the size claims in the axis text. The suggested route was to show that the cusp part
stays near c ≠ 0 using crude local-factor bounds. That works for d = 24 by Deligne:
Σ_{n≥2} d(n)n^{−6.5} = ζ(6.5)² − 1 = 0.02416 [B], so L_σ(Δ; z) never vanishes on the torus.
It is not available in general. With dim S_k ≥ 2, b(1) = c_L can be as small as 1/denominator
while other b(n) are large. Step 1 avoids the issue: it does not need H_σ ≠ 0 everywhere, only at
one point z′, which orthogonality supplies. Note also that Step 1 uses m₀ = any index with
h(m₀) ≠ 0. In the lattice case, h(1) = −c_L/A_k ≠ 0 (H1a), but that is not needed.

## 3. Literature: is T1 new?

* **Booker–Thorne** (Algebra & Number Theory 8 (2014) 2027–2042; arXiv:1306.6362).
  - Thm 1.1 (read in the arXiv v2 text): for f ∈ **S_k**(Γ₁(N)), if Λ_f does not vanish for
    Re s > (k+1)/2, then f is a T_p-eigenform for p ∤ N. This covers **cusp forms only**.
  - Thm 1.2: for P(L(s,π₁), …, L(s,π_n)) with π_j unitary cuspidal, pairwise non-isomorphic,
    satisfying Ramanujan, and with coefficients in the ring of **finite** Dirichlet series:
    either there is a zero with Re s > 1, or P is a monomial.
  - Our D_L, written in the unitary normalisation of ζ, is A_kζ(w+k−1)·ζ(w) + L(g, w+k−1). Its
    "coefficients" ζ(w+k−1) and L(g, w+k−1) are infinite Dirichlet series, and the L(s, π) for
    π = |·|^{(k−1)/2} are not unitary. So **neither theorem covers our case as stated**.
* **Righetti** (Monatsh. Math. 180 (2016) 337–356; arXiv:1412.6331). Non-monomial polynomials in
  Euler products (Selberg-orthonormal, absolutely convergent for σ > 1), with coefficients in the
  ring of **p-finite** Dirichlet series (supported on integers built from a finite set of
  primes), have infinitely many zeros in σ > 1. Our coefficients are not p-finite, so this is
  **not covered as stated** either.
* **Davenport–Heilbronn** (J. London Math. Soc. 11 (1936)): Hurwitz ζ with rational parameter,
  and binary Epstein zeta functions (class number > 1). These are degree-2 or binary cases only.
* **Saias–Weingartner** (Proc. AMS 2009; arXiv:0807.0783; not re-read here): periodic
  coefficients, degree 1.
* **Södergren–Strömbergsson** (arXiv:1305.1333; Prop. 1 read): almost every lattice has
  infinitely many zeros in Re s > n/2. Their Remark 3 says the linear-independence hypothesis
  fails for **rational** lattices, so even unimodular lattices are outside their result.
* Bombieri–Mueller (Forum Math. 2008), "On the zeros of certain Epstein zeta functions": not
  read; content not verified.

**Verdict.** No published theorem we read states T1 or Theorem B′. Lemma B is a short instance
of the Davenport–Heilbronn / Saias–Weingartner / Booker–Thorne method (Bohr torus + Brouwer +
Kronecker + Rouché). Our case is easier than theirs because the cusp and ζ(s) factors are
absolutely convergent on the boundary line Re s = k, so they are nearly constant on large
primes. A specialist would most likely call T1 an expected, folklore-level consequence of known
methods: a **resolution of the paper's Conjecture (conj:hecke) by known techniques, not a new
technique**. We cannot exclude that the statement appears somewhere in the older literature on
Epstein zeta functions of rational quadratic forms (not verified).

## 4. What is cited (complete list)

1. Even unimodular ⇒ d ≡ 0 mod 8; θ_L ∈ M_{d/2}(SL₂(ℤ)); M_k = ℂE_k ⊕ S_k; E_k q-expansion;
   dim M_4 = dim M_8 = 1; action of T_n on q-expansions; E_k is an eigenform. Source: Serre,
   *A Course in Arithmetic*, Ch. V and VII.
2. Hecke's bound for cusp-form coefficients, O(n^{k/2}) (Serre Ch. VII §4.3).
3. Euler's formula |B_{k}| = 2k!ζ(k)/(2π)^k (k even); values of B_4, B_8, B_12, B_16
   (recomputed exactly by FLINT).
4. ζ(w) ≠ 0 for Re w ≥ 1.
5. Brouwer's fixed-point theorem (closed disk); Rouché's theorem; uniqueness of absolutely
   convergent Dirichlet series (Apostol Thm 11.3); Kronecker's simultaneous approximation
   theorem (Hardy–Wright Ch. XXIII).
6. Used **only** in the Tier-B controls, not in the proof: Deligne's bound
   |a(n)| ≤ d(n)n^{(k−1)/2} for the normalized eigenforms Δ and ΔE_4.

## 5. Controls (all scripts in this directory, run with `taskset -c 2,3 …/venv-arb/bin/python -I`)

| control | script | result |
|---|---|---|
| H1a exact, k ≤ 400 (positive: 240, 480; negative: k = 12, 16) | `h1a_bernoulli.py` | PASS, integer only for k ∈ {4, 8} [B] |
| 24 Niemeier lattices: rank 24, N_2 = 24h, c_L ≠ 0; Leech q² coefficient = 196560 | `controls_rank24_e8.py` | PASS [exact] |
| E8 negative control: c = 0; certified \|240ζ(s)ζ(s−3)\| ≥ 240·ζ(2σ)ζ(2σ−6)/(ζ(σ)ζ(σ−3)) > 0 on σ ∈ [4.01, 8] | `controls_rank24_e8.py` | PASS [B] (no zero; there is no uniform gap as σ → 4⁺) |
| Leech: first 4 zeros of `F1_leech_zeros/zeros_1000.json` re-certified with independent code | `certify_zeros.py` | 4/4, winding exactly 1, Re s > 12.037 [B] |
| k = 16, θ = E_16 − A_16ΔE_4 (theta series of an extremal rank-32 lattice): zeros found [X], then certified | `certify_zeros.py` | 4 zeros certified, e.g. Re s > 16.410 near 16.4202 + 23.3269i [B] |
| certifier negative control: boxes with no zero (Leech at 13.5 + 30i; k = 16 at 17.5 + 10i) | `certify_zeros.py` | winding 0 [B] |

Caveats on the controls.
* The rank-32 case is the modular form forced by N_2 = 0. That rank-32 extremal lattices exist
  is in the literature but **not verified here**. T1 itself covers every rank-32 lattice by proof.
* For E8⁴, c ≈ 955.5. The ratio c/A_16 ≈ 212 forces |ζ(s−15)| ≈ 212, so its zeros in
  Re s > 16, which exist by T1, lie at very large heights. They are **not** computed.

## 6. Conclusion

* **T1 is proved [C] for all ranks** d ≡ 0 mod 8: d ∈ {8, 16} ⇒ eigenform and φ ≤ 0;
  d ≥ 24 ⇒ not an eigenform and φ > 0, with infinitely many zeros in every strip
  (d/2, d/2 + η). This is pending the independent verifier.
* More generally, Theorem B′ holds for every f ∈ M_k(SL₂(ℤ)) with non-zero constant term: zeros
  in Re s > k ⇔ f is not a Hecke eigenform.
* **Novelty:** not a direct citation, because no theorem we read covers Eisenstein-plus-cusp
  combinations in Re s > k. It is, however, a routine extension of the Davenport–Heilbronn /
  Saias–Weingartner / Booker–Thorne method. It answers the programme's Conjecture (conj:hecke)
  but does **not** need the "frustrated optimality" framework, so it does not by itself answer
  the critique "a theorem not provable without this framework".
