# F18 preregistration: which periodic crystals have an Euler-type pair zeta? (Q1 of the beyond-lattices review)

Written 2026-12-17, before any F18 experiment. Producer: Claude (track prereg-beyond, round 1). Repo HEAD when
written: `6570d49`. Status: **draft, not frozen.** It becomes frozen when the lead commits it and tags `prereg/F18`
(AGENTS.md rule 5). No experiment E1–E5 below may run before that tag.

The only computations done so far are the pilot re-runs in `pilot/` (see `pilot/PILOT.md`). They are **not part of
the preregistered test.** They only reproduce the numbers of the review and of its verification.

Rules (unchanged): tiers A/B/L/C as in AGENTS.md; producer ≠ verifier; no tier promotion by an AI; no novelty claim;
every error goes to `LL.md`. Nothing here is a result.

## 0. Question

Q1 of the beyond-lattices review, scoped. A periodic configuration is a lattice plus a finite basis. For which such
configurations does the pair-distance zeta function factor as (Dirichlet polynomial) × (Euler product of the
lattice)? And do all the other ones have zeros in the half-plane of absolute convergence?

Scope of round 1:

- 1D: lattice qℤ, basis R ⊂ ℤ/q (two points, then k points). Rational offsets only.
- 2D: O = ℤ[i] or ℤ[ω], sublattice μO (μ ∈ O, μ ≠ 0), basis R ⊂ O/μ.
- Out of scope: irrational offsets, 3D (diamond, hcp …), quasicrystals, Lean formalisation, sup Re ρ. Each needs its
  own preregistration.

## 1. Definitions (fixed now)

**Configuration.** P = ⋃_{j=1}^{k} (Λ + v_j), with the v_j distinct mod Λ.

**Pair zeta.** This is the *average pair sum* of Cohn–Kumar–Schürmann (PRE 80 (2009) 061116; read at the source by
the verified review: (1/N) Σ_j Σ_k Σ_{x∈Λ} f(x + v_j − v_k)), with f = |·|^{-s} and the zero vector left out:

- 1D: Z_P(s) = (1/k) Σ_{i,j} Σ_{x∈Λ, x+v_j−v_i ≠ 0} |x + v_j − v_i|^{-s}.
  Both signs are summed, so Z_ℤ = 2ζ(s).
- 2D: Z_P(s) = (1/k) Σ_{i,j} Σ_{x∈Λ, x+v_j−v_i ≠ 0} N(x + v_j − v_i)^{-s}, with N(z) = |z|² (so N(·)^{-s} = |·|^{-2s}).
  Then Z_{ℤ[i]} = 4ζ_{ℚ(i)}(s) and Z_{ℤ[ω]} = 6ζ_{ℚ(√−3)}(s).

These are the conventions of the pilot scripts. They fix the review's notation problem (its §0.2 wrote |·|^{-2s}
while its 1D lines used |·|^{-s}; verifier's correction 2).

Scaling P by α > 0 multiplies Z_P by α^{-s} (1D) or α^{-2s} (2D). Zeros do not move. So in 1D we take Λ = qℤ and
R = {r_1, …, r_k} ⊂ {0, …, q−1}.

**Difference function.** δ_R(x) = #{(i,j) : r_j − r_i ≡ x mod Λ}, for x in ℤ/q (1D) or O/μ (2D).

1D: Z_P(s) = Σ_{n≥1} a(n) n^{-s} with a(n) = (2/k) δ_R(n mod q). So a is q-periodic, even and ≥ 0.

2D: Z_P(s) = (1/k) Σ_{y∈O, y≠0} δ_R(y mod μ) N(y)^{-s}. Let w = |O^×| ∈ {4, 6} and
g(y) = (1/w) Σ_{u∈O^×} δ_R(uy mod μ). Then Z_P(s) = (w/k) Σ_{𝔞≠0} g(𝔞) N𝔞^{-s}, a sum over nonzero ideals
(class number 1, and g is unit-invariant).

**Euler type, 1D.** We use the decomposition of Saias–Weingartner (Acta Arith. 140 (2009) 335–344, arXiv:0807.0783;
Theorems 1–4 and the Remark read by me in the arXiv v1 text). For a q-periodic a, F_a(s) = Σ a(n) n^{-s} decomposes
uniquely as F_a = Σ_{ψ} P_ψ(s) L_ψ(s) over primitive characters ψ that induce characters mod q (their Th. 1(ii)).
E_{q,ψ} is the span of L_ψ(s)/d^s, d | q/cond(ψ). **Definition:** P is *Euler type* if F_a lies in a single E_{q,ψ}.
SW Theorem 4 then gives: if P is not Euler type, there is η > 0 such that for all 1/2 < σ1 < σ2 ≤ 1 + η the number
of zeros of F_a in σ1 < Re s < σ2, |Im s| ≤ T is ≍ T. Taking σ1 > 1, there are infinitely many zeros in
1 < Re s < 1 + η. So in 1D the analytic half is a theorem from the literature [L]. What is left is arithmetic.

**Euler type, 2D, trivial character only.** P is *Euler type (ξ = 1)* if Z_P(s) = D(s) ζ_K(s) for a Dirichlet
polynomial D. Round 1 does not handle nontrivial Hecke characters ξ (see §7).

**Predicates (cheap, combinatorial).**

- Π1(R, q): δ_R(n) depends only on gcd(n, q). Equivalently, δ_R is constant on each orbit of (ℤ/q)^× acting by
  multiplication.
- Π2(R, μ): g(y) depends only on the ideal (y) + (μ).
- Π2'(μ) for the two-point basis {0, 1}: the map O^× → (O/μ)^× is onto.

## 2. Lemmas the producer will write out (proof sketches now; each to be checked by a verifier)

- **L1 (1D, ψ = 1).** span{[d | n] : d | q} is exactly the set of functions of gcd(n, q). So F_a ∈ E_{q,1} ⇔ Π1.
  Then F_a = D(s) ζ(s) with D(s) = Σ_{d|q} α_d d^{-s}.
- **L2 (1D, ψ ≠ 1 impossible).** If a ≥ 0 and F_a ∈ E_{q,ψ}, then ψ = 1. Sketch: write a = Σ_{d | q/f} α_d ψ(n/d)[d|n].
  Take d0 minimal for divisibility with α_{d0} ≠ 0. For m coprime to q, a(d0 m) = α_{d0} ψ(m). These m reach every
  class mod f prime to f, and Σ ψ = 0 over them if ψ ≠ 1. So some value is not ≥ 0, unless α_{d0} = 0.
- **L3 (1D two-point).** For R = {0, r}, gcd(r, q) = 1: Π1 ⇔ (ℤ/q)^× = {±r} ⇔ φ(q) ≤ 2 ⇔ q ∈ {2, 3, 4, 6} (q = 1 excluded: no two-point basis).
  Sketch: δ = 2 at 0, 1 at ±r, 0 elsewhere. Only the unit level is non-trivial.
  With L1, L2 and SW Th. 4, this proves the review's statement Q1(a). **So Q1(a) is an exercise given SW.** It is
  not a research result.
- **L4 (2D, easy direction).** Π2 ⇒ Z_P = D(s) ζ_K(s) with
  D(s) = (w/k) Σ_{𝔡 | (μ)} γ(𝔡) N𝔡^{-s} Π_{𝔭 | (μ)𝔡^{-1}} (1 − N𝔭^{-s}), where γ(𝔡) is the value of g on
  {y : (y) + (μ) = 𝔡}. The support of D divides N(μ).
- **L5 (2D, converse) — not proved.** Euler type (ξ = 1) ⇒ Π2. This needs a 2D analogue of SW Theorem 1
  (uniqueness of the decomposition over ray-class characters). Tested only by computation in E3.

Remark (rule 7, anti-numerology). q ∈ {1, 2, 3, 4, 6} is the list of the crystallographic restriction (φ(n) ≤ 2).
This is a coincidence of the condition φ(q) ≤ 2. It is not evidence of a link with crystallography. H3 below
predicts that the list is **not** the right criterion for k ≥ 3 points.

## 3. Hypotheses and falsification tests

Each hypothesis is tier C until a verifier accepts the run and Xav decides.

- **H0 (controls).** The new exact code reproduces: q = 3: Z = (1+3^{-s})ζ; q = 4: (1−2^{-s}+2·4^{-s})ζ;
  q = 6: (1−2^{-s}−3^{-s}+3·6^{-s})ζ; q = 5: Z = ½(1+3·5^{-s})ζ(s) + ½L(s,(·/5)) (the verifier's corrected formula;
  the review's ½(1+5^{-s})ζ+… is wrong). 2D, with nearest-neighbour distance 1 and S_O(s) = Σ_{z∈O∖0} N(z)^{-s}:
  honeycomb Z = ((1+3^{-s})/2)·S_{ℤ[ω]}; kagome Z = ((2+4^{-s})/3)·S_{ℤ[ω]}; Lieb Z = ((2+4^{-s})/3)·S_{ℤ[i]}.
  **Fail:** any control fails → the code is wrong; stop and debug before any H test.
- **H1 (1D two-point).** For 2 ≤ q ≤ 200 and every r with gcd(r, q) = 1: Euler type ⇔ q ∈ {2, 3, 4, 6}; and then
  ψ = 1. **Fail:** one (q, r) where the exact SW membership test disagrees.
- **H2 (1D k-point criterion).** For every q ≤ 16 and every R ⊂ ℤ/q with 0 ∈ R, |R| ≥ 2: Euler type ⇔ Π1(R, q),
  and Euler type ⇒ ψ = 1. **Fail:** one R where the SW test and Π1 disagree, or an Euler-type R with ψ ≠ 1.
- **H3 (predictions for k ≥ 3, from L1).** If R is a (q, k, λ) difference set (every nonzero residue is a difference
  r_j − r_i exactly λ times), then δ_R = k at 0 and λ elsewhere, so
  Z_P(s) = (2/k)(λ + (k − λ) q^{-s}) ζ(s). Preregistered cases (difference property checked by hand here):
  - q = 7, R = {0, 1, 3}: differences ±1, ±2, ±3 mod 7, each once. Prediction Z = (2/3)(1 + 2·7^{-s})ζ(s).
  - q = 13, R = {0, 1, 3, 9}: prediction Z = ½(1 + 3·13^{-s})ζ(s).
  - q = 21, R = {0, 1, 4, 14, 16}: differences cover 1…20 once each (checked by hand). Prediction
    Z = (2/5)(1 + 4·21^{-s})ζ(s).
  - Consistency: q = 3, R = {0, 1} is a (3, 2, 1) difference set and gives (1 + 3^{-s})ζ, as in H0.
  These configurations are not lattices, and q ∉ {2, 3, 4, 6}. **Fail:** any of the three is not Euler type, or
  its D differs from the prediction.
- **H4 (2D, ξ = 1).** (a) For every μ with N(μ) ≤ 25 (up to units), and every R ⊂ O/μ with 0 ∈ R and |R| ∈ {2, 3}
  (and |R| = 4 for N(μ) ≤ 13): Euler type (ξ = 1) ⇔ Π2(R, μ). (b) Two-point bases {0, 1}: Euler type ⇔ Π2'(μ).
  Hand derivation gives, for N(μ) ≤ 25:
  (N(μ) = 1 is excluded: it admits no two-point basis, 0 ≡ 1. N(μ) = 2 in ℤ[i] gives P = ℤ[i], a lattice; E3 flags it.)
  - ℤ[i]: Π2' holds exactly for N(μ) ∈ {2, 4, 5, 8, 10} (μ = 1+i, 2, 2±i, 2+2i, 1±3i up to units).
  - ℤ[ω]: Π2' holds exactly for N(μ) ∈ {3, 4, 7, 9, 12}.
  How: for {0, 1}, δ lives on {0, ±1}, so only the unit level matters, and Π2 ⇔ Π2'. Differences of distinct
  units have norm 2 or 4 (ℤ[i]) and 1, 3 or 4 (ℤ[ω]), so the image of O^× has w elements once N(μ) ∤ 4 (resp.
  N(μ) ∤ 3, 4). Then Π2' ⇔ φ_K(μ) := |(O/μ)^×| ≤ w, checked norm by norm (e.g. φ = 4 for N(μ) = 5, 8, 10 in ℤ[i];
  φ = 6 for N(μ) = 7, 9, 12 in ℤ[ω]). Small cases N(μ) | 4 or 3 done by hand.
  The pilot saw rational μ only (N = 2, 3 for ℤ[ω]; N = 2 for ℤ[i]). The new predictions include non-lattice
  configurations, e.g. (2+i)ℤ[i] ∪ ((2+i)ℤ[i] + 1). **Fail:** any disagreement between the two methods of E3, or
  between E3 and the lists above. A disagreement with the lists may be an error in my hand derivation; the run
  reports it either way, and the lists are not edited after the run.
- **H5 (explicit zero, q = 5).** Z_{5ℤ∪(5ℤ+1)}(s) = ½(1+3·5^{-s})ζ(s) + ½L(s,(·/5)) has a zero that is certified
  with Arb in a square lying entirely in Re s > 1. Existence of such zeros is already a theorem (SW Th. 4, q = 5 is
  not Euler type by L3). The certificate is only an explicit illustration. **Negative outcome:** no certified zero
  in the search box within budget. That does not contradict SW (η may be small or the zeros high). It is reported
  as "not found", and the box is not enlarged without a dated addendum.

## 4. Metric and success criterion (fixed now)

- M1 = number of disagreements in E1–E3 between the predicate and the exact factorisation test, plus between the
  exact test and the brute-force test. **Success: M1 = 0.** Any disagreement refutes the hypothesis concerned (or
  reveals a bug). It is reported as is, not fixed silently.
- M2 = number of preregistered predictions confirmed: H3 (3 cases) and H4(b) (the two lists). **Success: all.**
- M3 = number of certified zeros of the q = 5 function with Re s > 1 (lower edge of the square > 1).
  **Success: M3 ≥ 1.**
- Coverage reported with the result: largest q completed (E1), largest N(μ) completed (E3).

## 5. Experiments (exact computations, tools)

All runs: `flock /mnt/data/xdev-cache/leech-olean/lean.lock taskset -c 2,3 nice -n 19 <cmd>`, between 07:00 and
22:00, Python run with `-I`. python-flint: `/mnt/data/xdev-cache/venv-arb/bin/python3 -I` (python-flint 0.9.0;
`acb.zeta` and `acb.dirichlet_l` exist there, checked by listing, not run). Large outputs only under
`/mnt/data/xdev-cache/f18/`. Each experiment directory gets the script, its output, the command line and SHA-256
sums. **Budget: 30 min wall time per experiment.** If the budget runs out, stop at the last completed q or N(μ) and
report that coverage. Extending needs a dated addendum to this file first.

- **E1 (1D, exact SW membership).** For each (q, R) in the H1, H2 and H3 sets: compute δ_R and a. For every
  primitive ψ of conductor f | q, test whether a ∈ span{n ↦ ψ(n/d)[d | n] : d | q/f} by exact linear algebra over
  ℚ(ζ_e) (e = order of ψ), coded as ℚ-linear algebra on coordinates in the power basis of ℚ(ζ_e)
  (`fmpq_mat` rank). This is exactly SW's condition. Compare with Π1. Record D (the α_d) for every Euler-type R.
  Enumerate R up to translation and reflection. Flag R that generate a proper subgroup (scaled copies) and R that
  are lattices (R + R ⊂ R).
- **E2 (1D, independent brute force).** For every Euler-type R of E1 and for 200 R with Π1 false (Π1 is computable
  before any run; drawn with `random.Random(18).sample(sorted(H2 set with Π1 false), 200)`, or all of them if fewer), count the points of P directly (no use of δ_R), up to n = 2000, in exact
  rational arithmetic. Divide by ζ (Möbius) and check that the quotient vanishes for all n ≤ 2000 that do not
  divide q, and that it equals D. For non-Euler R, check that it does not vanish. A finite check: it supports E1, it
  does not prove anything alone.
- **E3 (2D).** For O = ℤ[i], ℤ[ω] and the (μ, R) of H4: (i) evaluate Π2 exactly; (ii) brute force: enumerate
  lattice points up to norm M = max(400, 20·N(μ)) in exact arithmetic, divide the coefficient series by that of
  Σ_{z∈O∖0} N(z)^{-s}, and check that the quotient is supported on divisors of N(μ) for all n ≤ M; (iii) for Π2
  true, compare with D from L4. Evaluate Π2' and compare with the H4(b) lists. Flag lattices.
  **Limit (stated before the run):** 2D has no exact Euler-type test (L5 unproved, no 2D analogue of SW). In 2D,
  "Euler type" in M1 and H4(a) means the finite criterion (ii): quotient supported on divisors of N(μ) for n ≤ M.
  That is narrower than the definition (any Dirichlet polynomial D), so H4(a) tests "Π2 ⇔ criterion (ii)".
- **E4 (q = 5 zero).** Search box 1 < σ ≤ 1.5, 0 ≤ t ≤ 5000. Candidates from a grid of |Z| with python-flint at
  53 bits, refined by Newton. Certification: Arb at 200 bits, argument principle on a square, as in
  `experiments/F1_leech_zeros/certify_Z.py` (each boundary segment enclosed in a ball whose image excludes 0;
  winding number in (0.5, 1.5)); the square's left edge must be > 1. ζ and L(s,(·/5)) from `acb.zeta` and
  `acb.dirichlet_l` (no truncated series, so no tail bound is needed). Tier after verification: B at most.
- **E5 (records).** `LOG.md` (every run, command, rc, time), `RESULT.md` (M1–M3, coverage, tables). Then an
  independent verifier writes `VERIFY.md` and re-runs E1–E4.

## 6. What counts as known (so it is not a result of ours)

Reading level: T = text read; A = abstract or review only; S = title only, not read.

- Saias–Weingartner 2009 (T, by me: arXiv v1 abstract, Th. 1–4, Remark): decomposition of periodic Dirichlet series
  and the zero dichotomy. Gives the whole analytic half in 1D. Their abstract says they extend results of
  Laurinčikas, Kaczorowski, Kulas and Steuding (not read).
- Davenport–Heilbronn 1936 (S, not read; cited by secondary sources per the F8 review): classical source for zeros
  beyond σ = 1 of Hurwitz and Epstein zeta functions. Read before citing any statement from it.
- Bétermin–Šamaj–Travěnec, arXiv:2307.06002 (T per the verified review): numerical study of the 1D alternating
  chain, E(s, Δ) a combination of ζ and Hurwitz zeta; off-critical zeros with Re ρ → −∞ as Δ → 1⁻; no citation of
  DH or SW; they cite *Lattice Sums Then and Now*. BST 2025 (Anal. Math. Phys. 15, art. 88): geometric phase
  transition, not zeros.
- Nakamura, *Rocky Mountain J. Math.* 53(1) (2023) 157–176 (A, via the verifier): zeros of ζ(s,a) + ζ(s,1−a). This
  is exactly the off-diagonal term of the 1D two-point crystal. **Unread. Must be read before any priority sentence.**
- Borwein–Glasser–McPhedran–Wan–Zucker, *Lattice Sums Then and Now* (CUP 2013) (S): the honeycomb and kagome
  factorisation is possibly there (the kagome one is not known to be). Not read.
- Chatterjee–Gun, JNT 145 (2014) 352–361; Zaghloul, JNT 196 (2019) 197–204; Saha–Sahu, JNT 2025 (S, titles):
  zeros of generalised Hurwitz and Lerch zeta functions, same toolbox.
- Booker–Thorne, ANT 8 (2014) 2027–2042, Th. 1.2 (T per the verified F8 review): zeros with Re s > 1 for polynomials
  in L-functions of pairwise non-isomorphic unitary cuspidal π_j with Ramanujan. Whether this covers combinations of
  Hecke L-functions of ℚ(i), ℚ(√−3) (where ζ_K is not cuspidal) is **unchecked**.
- Righetti, ANT 11 (2017) (T per the verified F8 review): real parts of zeros of combinations of orthogonal Euler
  products. Applicability to 2D unchecked.
- Proskurin, J. Math. Sci. 184 (2012) 753–754 (A, zbMATH review via the verifier): for x²+y²+z², up to height
  160000, 95 794 zeros on Re s = 3/4 and 202 634 with real part > 3/4. Proskurin's survey (Algebra i Analiz 27:2
  (2015); St. Petersburg Math. J. 27 (2016) 177–189) and J. Math. Sci. 200 (2014) (S): **not read; read before any
  3D extension.**
- Difference sets (Singer type): standard combinatorics. No source read here; the three cases in H3 were checked by
  hand. Cite a source only after reading it.

## 7. Not covered by this preregistration

- Nontrivial Hecke characters in 2D: whether a non-Euler (ξ = 1) 2D configuration is a combination of ≥ 2 Hecke
  L-functions, and whether it then has zeros in Re s > 1 (no theorem read; see Booker–Thorne, Righetti above).
- A general-q proof that is not a finite check: L1–L3 are sketches until a verifier accepts them.
- sup Re ρ for q = 5 (a Bohr-torus problem as in F8): separate preregistration.
- Lean formalisation of L1–L3 (the review's ITP idea): separate preregistration; statements frozen by Xav first.

## 8. Literature to read before any novelty or priority claim

Nakamura RMJ 2023 (full text) and its 8 forward citations; *Lattice Sums Then and Now* (honeycomb, kagome);
SW journal version and Steuding's book ch. 11 (cited by SW); Kaczorowski–Kulas and Laurinčikas (cited by SW);
Chatterjee–Gun, Zaghloul, Saha–Sahu; Davenport–Heilbronn 1936; Booker–Thorne and Righetti for 2D applicability;
Proskurin 2015/2016 survey and J. Math. Sci. 200 (2014) before 3D; the 31 forward citations of SW (OpenAlex, per the
verifier). LL-13 searches: zbMATH without the word "Epstein" (e.g. "difference set & Dirichlet series",
"periodic coefficients & zeros & Euler product", "union of lattice cosets & zeta"), plus forward and backward
citations of every hit. Until then the wording stays "novelty not established".

## 9. Human gates

1. Freeze: the lead commits this file and tags `prereg/F18`. No E-run before.
2. Tier: no AI promotes a tier. Reachable after verification: B for E1–E4 outputs (exact or Arb), C for L1–L5 until
   a verified proof and Xav's decision, L for literature actually read.
3. Novelty: any priority or novelty wording needs §8 done and Xav's decision.
4. Paper, README, Zenodo: not touched by this track. Lean statements: frozen by Xav only.
5. The tier A of the Leech Lean milestones (M1–M5, R1–R3, M3′, F1) was granted by Xav on 2026-12-17 (LL-14). F18
   does not depend on it and does not change it.

## Round F18b (2026-12-18, frozen at tag `prereg/F18-b` before the run): certified zero-free half-plane for q = 5
Origin: note N4 of `VERIFY.md` (the verifier's own result, floating point, Tier C: no zero with Re s ≥ 1.1733).
Producer of this round: Claude (Fable 5.2). It needs a verifier other than the producer and other than the author of N4.

### b.1 Statement
F(s) = ½(1 + 3·5^{−s})ζ(s) + ½L(s, χ), χ = (·/5). For Re s = σ > 1, with w = 5^{−s}:
L/ζ = (1 − w)·Π_{p ≡ ±2 (5)} (1 − p^{−s})/(1 + p^{−s}) (split primes cancel; ζ has the factor (1 − w)^{−1}, L has none),
so F(s) = 0 ⇔ [Π_inert (1 − p^{−s})/(1 + p^{−s})]·(1 − w)/(1 + 3w) = −1. Each factor has positive real part
(|p^{−s}| < 1, 3|w| < 1), so the logarithm of the left side is the absolutely convergent sum of principal logarithms,
with |Im Log((1 − z)/(1 + z))| ≤ 2 arctan|z|, |Im Log(1 − w)| ≤ arcsin|w|, |Im Log(1 + 3w)| ≤ arcsin(3|w|). A zero
needs imaginary part ≡ π (mod 2π). With
A(σ) := 2Σ_{p inert} arctan(p^{−σ}) + arcsin(5^{−σ}) + arcsin(3·5^{−σ}) (decreasing in σ):
**if A(σ0) < π, F has no zero with Re s ≥ σ0.**

### b.2 Computation (`E5/f18_e5.py`, Arb 160 bits)
Σ_inert 2arctan(p^{−a}) = 2P_in(a) + Σ_inert r(p^{−a}), r(x) = 2arctan x − 2x ∈ [−(2/3)x³, 0];
P_in(a) = Σ_inert p^{−a} = ½(P(a) − 5^{−a} − P_χ(a)); P(a) = Σ_{k≤200} μ(k)/k·log ζ(ka) + E;
P_χ(a) = Σ_{k odd ≤ 200} μ(k)/k·log L(ka, χ) + Σ_{k even ≤ 200} μ(k)/k·log(ζ(ka)(1 − 5^{−ka})) + E′ (χ^k = χ for odd k,
principal for even k); |E|, |E′| ≤ 6·2^{−201} (0 ≤ log of each term ≤ log ζ(x) ≤ 3·2^{−x} for x ≥ 2, in absolute value
for L). Remainder exact for inert p ≤ 10^5, the rest in [−(2/3)N^{1−3a}/(3a−1), 0].
Grid σ = 1.100, 1.101, …, 1.180, plus σ = 1.1733.

### b.3 Hypotheses and controls
- **HE1.** A(1.1733) < π is certified (confirms N4). Falsified if not.
- **HE2.** A(1.15) < π is certified (N4 called this "very probable", heuristically). Falsified if A(1.15) ≥ π or undecided.
- Reported whatever it is: U_arg = the smallest grid σ with A < π certified. Nothing is claimed about sharpness, nor
  about where the zeros of SW Th. 4 actually are.
- C1: L(1, χ) = 2 log((1+√5)/2)/√5 to 1e-30 (the character is the right one). C2: P_in(3) against the direct sum over
  inert p ≤ 10^5 (1e-9). C3 (non-vacuity): A(1.05) > π certified. C4: the factorisation of b.1 at s = 3 + 2i, product
  truncated at 10^5, agrees with the definition of F to 1e-8. Any control failure: no verdict.
- Dry run before the freeze (LL-18): `--dry` executed C1, C2, C4 and A(3); all passed; no value in the metric range was
  computed.
Budget 10 min, usual command line, output `/mnt/data/xdev-cache/f18b/e5_results.json`.

## Round F18c (2026-12-18, frozen at tag `prereg/F18-c` before the run): joint bound for the 5-part
Origin: note N6 of `VERIFY_b.md` (the verifier's own remark, float, Tier C) and its note N2 (controls did not test
the assembly of A). Producer: Claude (Fable 5.2). Verifier needed: not the producer, not the author of N6.

### c.1 Statement
Same setting and same proof as b.1, except that the two factors in w = 5^{−s} are bounded together. For |w| = r < 1/3
the Möbius map w ↦ (1 − w)/(1 + 3w) sends the circle |w| = r to the circle of centre (1 + 3r²)/(1 − 9r²) and radius
4r/(1 − 9r²) (its real points are (1 − r)/(1 + 3r) and (1 + r)/(1 − 3r)), which does not contain 0; hence
|arg((1 − w)/(1 + 3w))| ≤ arcsin(4r/(1 + 3r²)), with equality at the tangent points. With
A′(σ) := 2Σ_{p inert} arctan(p^{−σ}) + arcsin(4r/(1 + 3r²)), r = 5^{−σ} (decreasing in σ):
**if A′(σ0) < π, F has no zero with Re s ≥ σ0.** A′ ≤ A of round b.
Remark, not claimed here: A′(σ) is the exact supremum of |Im log| over the Bohr torus (each prime contributes its
own maximum), so this argument criterion cannot be improved by sharper argument bounds; a better bound must use the
modulus as well.

### c.2 Computation
`E6/f18_e6.py` = `E5/f18_e5.py` with A replaced by A′, two added controls, grid σ = 1.120, …, 1.140.

### c.3 Hypotheses and controls
- **HF1.** A′(1.133) < π is certified (N6 estimated a threshold of about 1.1325). Falsified if not.
- **HF2.** U_arg (smallest grid σ with A′ < π certified) is < 1.136. Reported whatever it is.
- C1-C4 as in round b. **C5 (assembly):** A′(3) from the formula agrees to 1e-9 with the direct sum
  Σ_{inert p ≤ 10^5} 2arctan(p^{−3}) + the 5-part. **C6 (joint bound):** over 20000 phases at r = 5^{−1.13}, the
  sampled maximum of |arg((1 − w)/(1 + 3w))| is ≤ the bound and within 1e-6 of it. Any control failure: no verdict.
- Dry run before the freeze, archived in `E6/dry_output.txt`: C1, C2, C4, C5, C6 and A′(3); all passed; no value in
  the metric range was computed.
Budget 10 min, usual command line, output `/mnt/data/xdev-cache/f18c/e6_results.json`.

## Round F18d (2026-12-18, frozen at tag `prereg/F18-d` before the run): support-function criterion
Origin: the remark of `VERIFY_c.md` (float, heuristic: threshold about 1.13224 when the modulus is used) and its
notes on controls. Producer: Claude (Fable 5.2). Verifier needed: not the producer.
**Not a blind test**: the float estimate 1.13224 was known before the freeze; the round asks whether an Arb
certificate reaches it on a grid of step 1e-4.

### d.1 Statement (hand proof, Tier C)
For Re s = σ > 1, with g(z) = Log(1 − z) − Log(1 + z), g5(w) = Log(1 − w) − Log(1 + 3w) (principal; analytic on
|z| < 1, |w| < 1/3) and Λ(s) := Σ_{p inert} g(p^{−s}) + g5(5^{−s}) (absolutely convergent):
F(s) = ½ζ(s)(1 + 3·5^{−s})(1 + e^{Λ(s)}), so F(s) = 0 ⇔ Λ(s) = iπ(2k + 1), k ∈ ℤ; by F(s̄) = conj F(s) take k ≥ 0.
For φ ∈ (0, π): Re(e^{−iφ}·iπ(2k + 1)) = (2k + 1)π sin φ ≥ π sin φ, while
Re(e^{−iφ}Λ(s)) ≤ R(σ, φ) := Σ_p h_p(σ, φ) + h_5(σ, φ), h = max over the circle of Re(e^{−iφ}g). Each h is the
maximum of a harmonic function over a circle centred at 0, hence nondecreasing in the radius (maximum principle),
so R(σ, φ) ≤ R(σ0, φ) for σ ≥ σ0. **If π sin φ − R(σ0, φ) > 0 for one φ, F has no zero with Re s ≥ σ0.**
φ = π/2 is round c. The criterion is the separation of the point iπ from the convex hull of the set of values of Λ.

### d.2 Computation (`E7/f18_e7.py`)
Upper bound of R: branch and bound on θ for the inert p ≤ 2000 and for 5, with
f(θ) ≤ f(m) + |f′(m)|d + Bd²/2, B ≥ sup|f″| from |zG′| + |z²G″| (formulas in the script); tail p > 2000 by
h_p ≤ 2artanh(p^{−σ}) and the prime zeta function of the inert primes. Grid σ = 1.1318, …, 1.1330 (step 1e-4),
φ = π/2 − j/100, j = 0..40; D := π sin φ − R_up, best φ kept; a point is certified if D > 0 as an Arb statement.

### d.3 Hypotheses
- **HG1.** σ = 1.1323 is certified. Falsified if not.
- **HG2.** U_support (smallest grid σ such that it and all larger grid points are certified) ≤ 1.1324.
- Reported whatever they are: U_support, the best φ, and D at φ = π/2 (must be negative below 1.1325, as in round c).

### d.4 Controls (new harness `repro/prereg_guard.py`: failed control ⇒ "NO VERDICT", exit code 2)
PI (constant checked against 4·atan 1 and a literal); C1, C2, C4 as before (C4 now tests F against
½ζ(1 + 3w)(1 + e^Λ) at s = 3 + 2i); **C5, second hand:** R over p ≤ 2000 at (σ, φ) = (1.5, π/2), (1.5, 1.2),
(2.0, 0.9) and the prime count against `E7/second_hand_values.json`, computed beforehand by another agent from the
definition only, without reading the script (`E7/second_hand_control.py`, mpmath); **C6:** φ = π/2, σ = 3 reproduces
A′(3) of round c; **C7, non-vacuity:** at σ = 1.10 the criterion fails for φ = π/2 − j/100, j = 0, 4, …, 40, using
lower bounds of R. Grid labels are derived from the grid integers. Dry run (all controls except C7, no value in the
metric range) archived in `E7/dry_output.txt`: all pass.
Budget 90 min, usual command line, output `/mnt/data/xdev-cache/f18d/e7_results.json`.

### d.5 Addendum (2026-12-18, written after run 1 and before run 2; tag `prereg/F18-d2`)
Run 1 (`E7/e7_output.txt`, `E7/e7_time.txt`, rc 2, 74 s) stopped at the controls with "NO VERDICT": control C7
failed. No value in the metric range was computed. Cause, in the control and not in the criterion: C7 bounded D from
above by dropping the tail over p > 2000, which is valid but far too weak at σ = 1.10 (the tail is 0.334, the
control found +0.037). C7 had been left out of the dry run although σ = 1.10 is outside the metric range: the fault
of LL-18 repeated by the producer.
Change, and nothing else (`E7/f18_e7b.py`, diff with `f18_e7.py` limited to the docstring, a function `tail_lower`
and the C7 block): C7 subtracts a rigorous lower bound of the tail,
Σ_{p>N} h_p ≥ Σ_{p>N} (2ρ − (2/3)ρ³/(1 − ρ²)), ρ = p^{−σ} (choose θ with −2z e^{−iφ} = 2ρ), and is executed in the
dry run. Dry run 2 archived in `E7/dry2_output.txt`: all controls pass, C7 with max upper bound of D = −0.297.
Hypotheses HG1, HG2, grid, tolerances and budget are unchanged. Output of run 2: `E7/e7b_output.txt`,
`E7/e7b_results.json`.

## Round F18e (2026-12-18, frozen at tag `prereg/F18-e` before the run): support function, directions φ > π/2
Origin: round F18d (grid on the wrong side, RESULT "Round F18d") and the float exploration `E7/delta.py`, done after
that run. **Not a blind test**: the prediction below comes from that exploration.
Statement d.1 unchanged. Script `E8/f18_e8.py` = `E7/f18_e7b.py` with only: φ = π/2 + j/1000, j = 0, 5, …, 80
(justification: the extreme point of the set of values of Λ has Re Λ ≈ +0.12 > 0 (`VERIFY_c.md`), so the separating
direction must tilt to Re < 0, i.e. φ > π/2); grid σ = 1.1320, …, 1.1326; C7 over φ = π/2 + j/100,
j = −40, −32, …, 40; second-hand values read from `E7/`.
- **HH1.** σ = 1.1323 is certified (predicted D ≈ +0.0005 near φ = π/2 + 0.035).
- **HH2.** σ = 1.1322 is not certified (predicted D ≈ −0.0003). Falsified if it is.
- Reported: for each σ, the best φ, D, and D(π/2); U (smallest grid σ with it and all larger certified).
- Controls as in d.4 and d.5. Dry run, including C7, archived in `E8/dry_output.txt`: all pass.
Budget 45 min, usual command line, output `/mnt/data/xdev-cache/f18d/e8_results.json`.
