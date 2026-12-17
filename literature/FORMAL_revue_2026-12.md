# Literature review: formalisation context for the Leech Dirichlet series work (Lean 4)

**Cleaned copy, 17 Dec 2026.** Source: review by a literature subagent, checked by an independent verifier
(verdict **accept_with_notes**). This copy applies the verifier's corrections (marked *[verifier]*). Claims the
verifier refuted are rewritten; claims it could not check and asked to drop are removed. Session scratchpad
paths are not kept. Nothing here is a priority claim: "not found" means "not found in the searches listed".

Date: 17 December 2026. Written for the repository `SocrateAI-Scientific-FrustratedOptimality`
(read-only; nothing in the repo was changed).

What each source mark means:
- **[read]**: I opened the page, abstract or source and checked the claim there.
- **[grep]**: I checked source code directly with git/grep. This covers two Mathlib trees: the project's
  pinned Mathlib `85e3a25` (commit of 21 Aug 2026), and Mathlib `master` at `e445949` (17 Dec 2026),
  cloned sparse into the scratchpad.
- **[snippet]**: the claim comes only from a search-engine summary. The page was **not read**.
- **[not read]**: cited from memory or by title only.

---

## 0. Headline findings

1. **I found no formalisation of an Epstein zeta function of a 24-dimensional lattice, nor any formal proof
   of zeros of a lattice zeta function.** The only Epstein-zeta formalisation found is Colbrook's
   `epstein-transition-lean` (3D lattices, FCC–BCC transition, Lean 4.35). It does not deal with zeros [read, README only].
2. *[verifier: softened]* **I did not find a kernel-checked localisation of zeros of a Dirichlet series beyond
   its abscissa of absolute convergence.** This stays open until close neighbours are read (see §6 below:
   Dekel, Zenodo 25041548, certified zeros of Weng zeta functions with Lean; Murphy, Zenodo 23352050, winding-number
   zero counts whose Arb enclosures are stated as not kernel-checked). Certified zero *counting* in a proof
   assistant was found for polynomials (Isabelle, Wenda Li 2017).
   Rouché exists in Isabelle (Li–Paulson). Mathlib has neither Rouché nor the argument principle, even on master.
   Zero-*free* regions for ζ exist in Isabelle (AFP `PNT_with_Remainder`, 2024) and apparently in Lean
   (`math-inc/strongpnt`, PNT+). Neither of those Lean projects was read in detail.
3. **Bohr almost periodicity of Dirichlet series has not been formalised anywhere I could find.** That covers
   Mathlib master, the AFP, and the searches I ran for Coq and HOL. Simultaneous Dirichlet and the full
   simultaneous Kronecker theorem exist in Isabelle (HOL-Analysis `Kronecker_Approximation_Theorem`,
   `Kronecker_thm_1`, `Kronecker_thm_2`, Apostol Th. 7.9/7.10; first commit by Paulson, 3 Nov 2023).
   *[verifier]* Mathlib master (Dec 2026) has simultaneous Dirichlet approximation
   (`Real.exists_pi_nat_abs_mul_sub_lt`); the pinned Aug 2026 Mathlib of this project does not. Simultaneous
   Kronecker is absent from Mathlib.
4. **There is an important neighbour.** Math Inc's *Gauss* autoformalised the dimension-24 sphere-packing
   proof (announced around 2 March 2026; repo `math-inc/Sphere-Packing-Lean`, `main` branch, `SpherePacking/Dim24`).
   It defines `LeechLattice` from an explicit generator matrix and proves `leech_covolume = 1`. It also proves that
   the minimal shell has 196560 vectors and that the kissing configuration is unique (Bannai–Sloane) [grep;
   *[verifier]* confirmed on `main` at `1e98fb4`].
   *[verifier: corrected]* Dim24 also defines the shell counts (`thetaShell`, `thetaCoeff`), proves that the theta
   series of any even unimodular lattice of rank 24, Leech included, is a level-1 weight-12 modular form
   (`thetaSeries_is_modularForm_weight12`, `ThetaMF.lean:152`), and, inside the proof of
   `qExpansion_coeff_two_thetaSeries_of_even_unimodular_rootless`, that it equals E₄³ − 720Δ = E₁₂ − (65520/691)Δ.
   No public lemma states the all-shell count, and there is no Leech Dirichlet series. So the all-shell identity is a
   short corollary of Dim24 plus Mathlib, and M5's content is **not new**, neither as mathematics nor as a formal
   first. What remains distinct is the Dirichlet-series bridge to the Leech zeros. A paper **must** cite Dim24 (at
   `main` `1e98fb4`) and its independent audit (Hariharan–Birkbeck–Lee, Zenodo 23289868, 180,649 lines at `1e98fb4`).
   Deriving M5 from Dim24 would remove the "AI-written TauCeti definition" trust item.
5. **Context that changes how a paper is framed.** A Lean proof of RH and of GRH for Dirichlet L-functions was
   released on 20 November 2026 (Alpöge with Claude). *[verifier]* Wikipedia (a secondary source, the only one read)
   says it was "jointly endorsed" by the Lean FRO and the Mathlib Initiative a day after its release. Use
   "endorsed", not "certified", and cite primary sources (or the exposition Banks, arXiv 2612.09198) rather than
   Wikipedia.
   - That proof does not touch Epstein-type series without an Euler product. Those have zeros off any line, which
     is the whole point of our M3, M3′ and M4.
   - It does mean that "zeta formalisation in Lean" alone no longer surprises a referee. *[verifier]* Kernel-only
     checking by itself is not distinctive (LeanCert has a kernel-only mode). The narrower point is kernel-only
     complex ball arithmetic certifying zeros of a Dirichlet series, still subject to the neighbours of §6.

---

## 1. Prior formalisations, system by system

### Lean 4 / Mathlib

| Topic | What exists | Source |
|---|---|---|
| ζ, Hurwitz ζ, Dirichlet L, functional equations, non-vanishing on Re s ≥ 1, Dirichlet's theorem | Loeffler–Stoll, "Formalizing zeta and L-functions in Lean", arXiv 2503.00959. Published in *Annals of Formalized Mathematics* vol. 1 (15 July 2025) | [read, abstract] |
| `riemannZeta_ne_zero_of_one_le_re` | Mathlib `NumberTheory/LSeries/Nonvanishing.lean` | [grep] |
| Zeros of ζ are discrete; finitely many in a compact set | `NumberTheory/LSeries/ZetaZeros.lean` (H. Zheng, 2026) | [grep] |
| Hardy Z function; sign changes locate zeros on the critical line | `NumberTheory/LSeries/HardyZ.lean`, master only. No zero is actually certified there | [grep] |
| Weak PNT and PNT in APs via Wiener–Ikehara | `LSeries/WeakPNT.lean`, `WienerIkehara.lean`, master only | [grep] |
| Abel summation; sum–integral comparisons (monotone functions only) | `NumberTheory/AbelSummation.lean`, `Analysis/SumIntegralComparisons.lean`. **No Euler–Maclaurin** formula and no explicit remainder | [grep] |
| Δ (`CuspForm.discriminant`, defined as η²⁴), product formula, q-expansion coefficient 1 = 1 | `ModularForms/Discriminant.lean`. **No named Ramanujan τ** and no 691 congruence | [grep] |
| Hecke bound, `CuspFormClass.qExpansion_isBigO` | `ModularForms/Bounds.lean`. Coefficient = O(n^{k/2}), **non-explicit** | [grep] |
| L-function of a modular form (Mellin transform, functional-equation pair) | `ModularForms/LFunction.lean` | [grep] |
| E₂, Serre derivative, Ramanujan's identities | `ModularForms/Derivative.lean`, `RamanujanFormula.lean` (partly upstreamed from the sphere-packing project) | [grep] |
| Rouché, argument principle, residue theorem, Hurwitz theorem (complex analysis) | **Absent on master** (17 Dec 2026). Related files present: `CauchyIntegral`, `LocallyUniformLimit` (limits are holomorphic), `JensenFormula`, `ValueDistribution`, `Polynomial/CauchyIndex` (Routh–Hurwitz, winding numbers for polynomials) | [grep] |
| "Hurwitz" in Mathlib | Only Hurwitz ζ and Hurwitz's *Diophantine approximation* theorem (`DiophantineApproximation/Hurwitz.lean`) | [grep] |
| Dirichlet approximation | *[verifier]* Master (Dec 2026) has simultaneous Dirichlet `Real.exists_pi_nat_abs_mul_sub_lt` (`DiophantineApproximation/Basic.lean:166`); the pinned Aug 2026 Mathlib (`85e3a25`) does not. Simultaneous Kronecker is absent | [grep] |
| Almost periodic functions | Absent from Mathlib | [grep] |
| Rouché in Lean outside Mathlib | (a) Lean Eval problem `rouche_zero_count_eq`. Its page shows a `sorry` statement with no listed solver. (b) *[verifier]* arXiv 2611.04165 (Ising torus), Appendix A.4: two proofs of LeanEval `rouche_zero_count_eq` "pass the official comparator", in a private repository; the code cannot be checked | [read (a)] / [read, App. A.4 (b)] |
| PNT+ (Kontorovich–Tao) | Goal: PNT with classical error term. Material is being ported to `teorth/IEANTN`, a graph of explicit analytic number theory claims checked with Comparator. IEANTN is at an early stage | [read, READMEs] |
| `math-inc/strongpnt` | Files include `PNT1_ComplexAnalysis`, `PNT4_ZeroFreeRegion` and `ZetaZeroFree` (adapted from PNT+). Content not inspected; it **may** contain Borel–Carathéodory, Hadamard-type lemmas or a zero-free region | [read, README only] |
| Certified numerics in Lean | `LeanCert` (GitHub `alerad`, tag v1.0.0, first commit 1 Jan 2026): intervals, exp/log/trig, root finding. *[verifier]* Three trust modes since Jul 2026: `native` (default, `native_decide`), `kernel` (`decide +kernel`, kernel only), `auto`. `girving/interval`: software floats, intervals, complex boxes. Wang–Mischaikow–Gameiro, arXiv 2610.02335: radii-polynomial (Newton–Kantorovich) method in Lean 4 | [read] |
| Zeta-zero results "verified in Lean" | Alpöge–Furman, arXiv 2608.13637 (more than 2/3 of zeros simple and on the critical line). A search snippet says its interval enclosures are **not** kernel-checked | [read abstract; kernel claim from snippet] |
| Sphere packing in dimension 8 | Hariharan, Birkbeck, Lee, Ma, Mehta, Poiroux, Viazovska, arXiv 2604.23468 (v1 25 April 2026, v3 29 May 2026); repo `thefundamentaltheor3m/Sphere-Packing-Lean`. Gauss finished the formal proof in 5 days (about 20k → 80k lines, refactored to 60k) | [read] |
| Sphere packing in dimension 24 (Leech) | *[verifier]* EPFL news of 11 March 2026: "dimension-24 case — over 200,000 lines of code — in two weeks". Independent count: 180,649 lines at `1e98fb4` (Hariharan–Birkbeck–Lee, Zenodo 23289868). Lean community blog post dated 2 March 2026 (gives no timings). Code in `math-inc/Sphere-Packing-Lean` (`main` = `1e98fb4`, `SpherePacking/Dim24`). Contents: Leech generator matrix, covolume 1, minimal shell 196560, kissing-configuration uniqueness, theta series as a weight-12 modular form, θ = E₄³ − 720Δ inside a proof, rootless Niemeier case | [read + grep] |
| Leech lattice / Conway groups, other | Höhn, "A constructive ATLAS of finite simple groups in Lean", arXiv 2609.35847 (abstract does not name Leech) | [read abstract] |
| Epstein ζ | Colbrook, `epstein-transition-lean`: 3D lattices, meromorphic Epstein ζ, Laurent finite part, FCC–BCC transition. Uses LeanCert modules and AI-assisted certificates; Lean 4.35. Linked paper on Zenodo record 24718708 | [read, README only] |

### Isabelle/HOL and the AFP

- HOL-Complex_Analysis `Residue_Theorem`: residue theorem, argument principle, Rouché (W. Li and L. C. Paulson; ITP 2016 paper) [snippet + theory title].
  The library also has a section "Some simple but useful cases of Hurwitz's theorem" [snippet, manual ToC].
- HOL-Analysis `Kronecker_Approximation_Theorem` (first commit by Paulson, 3 Nov 2023; after Apostol, *Modular Functions and
  Dirichlet Series*, chapter 7). *[verifier]* Contents: one-dimensional Kronecker, simultaneous Dirichlet `Dirichlet_approx_simult`,
  and the full simultaneous Kronecker theorem (`Kronecker_thm_1`, Apostol Th. 7.9; `Kronecker_thm_2`, Th. 7.10). Eberl's
  co-authorship was not confirmed.
- AFP: *Dirichlet Series* (Eberl 2017); *The Hurwitz and Riemann ζ Functions* (Eberl 2017); *The Euler–MacLaurin Formula*
  (Eberl 2017; general formula with remainder, asymptotics of the harmonic numbers; the page does not mention an explicit ζ remainder bound);
  *Dirichlet L-Functions and Dirichlet's Theorem* (Eberl 2017); *The Prime Number Theorem* (Eberl and Paulson 2018);
  *PNT with Remainder Term* (Song and Yao 2024; includes `Zeta_Zerofree`, a ζ zero-free region);
  *Perron's Formula* (Eberl 2026); *Modular Forms* (Eberl, Bordg, Paulson, Li, 4 July 2026: E_k, Δ, **Ramanujan τ**, Δ = η²⁴,
  valence formula, dimension formula, Klein J); *Complex Lattices, Elliptic Functions and the Modular Group* (2025);
  *Theta Functions* (2024); *Count the Number of Complex Roots* and *Evaluate Winding Numbers through Cauchy Indices* (W. Li 2017);
  *(Extended) Interval Analysis* (2024); *Affine Arithmetic* (Immler 2014) [read: topic lists and entry abstracts].
- Eberl, "Nine Chapters of Analytic Number Theory in Isabelle/HOL" [snippet; not read].
- No AFP entry on almost periodic functions, Bohr, Epstein ζ, Leech lattice or sphere packing (topic lists checked) [read].

### Coq/Rocq, HOL Light, Metamath

- HOL Light: Harrison, "Formalizing an analytic proof of the Prime Number Theorem", *JAR* 43 (2009) 243–261 (Newman's proof, Cauchy integral formula). Harrison, Dirichlet's theorem, *J. Formalized Reasoning* 2009 [snippet].
- Flyspeck: Hales et al., "A formal proof of the Kepler conjecture", *Forum Math. Pi* 5 (2017) e2 (HOL Light and Isabelle, with large certified computations) [snippet; the verifier could not confirm the DOI].
- Coq: Mahboubi, Melquiond, Sibut-Pinote, "Formally Verified Approximations of Definite Integrals" (ITP 2016; *JAR* 62(2), 2019; part of CoqInterval) [snippet].
  Bréhard, Mahboubi, Pous, "A Certificate-Based Approach to Formally Verified Approximations" (ITP 2019, LIPIcs 141 paper 8): a posteriori validation by Banach fixed point, the Newton–Kantorovich flavour [read, page 1].
  *[verifier]* Mahboubi, Sibut-Pinote, irrationality of ζ(3), arXiv 1912.06611, *LMCS* 17(1) 2021 [not read]. (The
  Chyzak–Mahboubi–Sibut-Pinote–Tassi paper, ITP 2014, is an earlier, different work.)
- Metamath (set.mm): Riemann ζ and PNT material exists (Carneiro) [not read].
- I found no certified localisation of a zero of ζ or of an L-function in any proof assistant (but see §6: neighbours not yet read). Big verifications such as
  Platt–Trudgian, RH to 3·10¹² by interval arithmetic, are outside any proof assistant [snippet].

### What seems not to exist yet (with the caveats above)

- Epstein ζ (or the theta series) of the Leech lattice as a Dirichlet series in any proof assistant.
- Formal identity Z_Leech = (65520/691)(ζ(s)ζ(s−11) − L(Δ,s)). The Isabelle *Modular Forms* entry has τ, but I saw no Leech or L-function statement in its abstract.
- An **explicit** Hecke-type bound on τ(n). Mathlib has big-O only; Isabelle's abstract mentions none.
- Bohr almost periodicity of Dirichlet series, and "a zero of an absolutely convergent Dirichlet series gives infinitely many" (M4).
- Kernel-checked (no `native_decide`) certified existence of zeros of a non-polynomial analytic function given by a series
  (*[verifier]* not found, but Dekel and Murphy, §6, must be read first).
- An explicit Euler–Maclaurin remainder for ζ in Lean.

---

## 2. Candidate Mathlib upstream PRs

All candidates were checked against Mathlib master `e445949` (17 Dec 2026) [grep].

| Our lemma (file) | In Mathlib? | Value as a PR |
|---|---|---|
| `exists_zero_of_norm_lt_on_sphere` (minimum-modulus criterion), `exists_unique_zero_of_deriv_approx`, `exists_zero_of_second_deriv_bound` (`LeechZeroExist.lean`) | No. Mathlib has neither Rouché nor the argument principle, and no lemma of this kind (grep for `minimum modulus`, `exists_zero_of` in `Analysis/Complex` found nothing) | **High.** Small and self-contained; fits `Analysis/Complex/AbsMax` or a new `Analysis/Complex/ZeroCriterion.lean`. Note that it is *not* Rouché; describe it as a minimum-modulus / quantitative inverse-function criterion |
| `LSeries_almost_period` (Bohr, homogeneous form) and `exists_pow_near_one` (pigeonhole simultaneous recurrence on the torus) (`LeechM4.lean`) | *[verifier]* `LSeries_almost_period`: no. `exists_pow_near_one`: a light corollary of `Real.exists_pi_nat_abs_mul_sub_lt`, already on master | `LSeries_almost_period`: **High** (`NumberTheory/LSeries`). `exists_pow_near_one`: **low/medium**; phrase it as a corollary on the unit torus built on that lemma |
| `LSeries_zeros_unbounded` (one zero in the half-plane of absolute convergence ⇒ zeros of arbitrarily large height near the same real part) | No | **High** (`NumberTheory/LSeries`). The proof is an isolated-zeros plus minimum-modulus argument, a light form of Hurwitz; it does not use Hurwitz's theorem |
| Explicit Euler–Maclaurin for ζ: `riemannZeta_eq_emMain_sub`, `norm_riemannZeta_sub_emMain_le` (`LeechEM.lean`) | No Euler–Maclaurin at all (Mathlib has `bernoulliFun` and sum–integral comparisons) | **Medium-high.** Reviewers will likely want the general Euler–Maclaurin formula first, then ζ as an application. Isabelle has the general formula (Eberl 2017) as a model |
| `norm_tau_le`: ‖τ(n)‖ ≤ (6/5)n⁶ (`LeechHecke.lean`) | Big-O only (`CuspFormClass.qExpansion_isBigO`) | **Medium.** First define `ModularForm.ramanujanTau` (absent). The explicit constant is a nice, small PR |
| 691·a(n) = 65520(σ₁₁(n) − τ(n)) (`LeechTau.lean`) | No τ, no 691 | **Medium.** The natural Mathlib-facing corollary is Ramanujan's congruence τ(n) ≡ σ₁₁(n) (mod 691). The Leech-specific part stays outside |
| Rational ball arithmetic with `decide +kernel` (`LeechEncl.lean`) | No interval arithmetic in Mathlib | Better as a separate library, or as a contribution to LeanCert or `girving/interval`. *[verifier]* LeanCert has a kernel-only mode too; the distinguishing point is narrower: complex ball arithmetic certifying zeros of a Dirichlet series, all by `decide +kernel` |
| Rouché, Hurwitz (complex analysis), argument principle | Not in Mathlib, and **we do not prove them either** | Do not claim them. If the papers say "Rouché/Newton–Kantorovich type", keep the word "type" and name the actual lemma |

Practical note: Mathlib PRs need the current Mathlib (the project is pinned at Aug 2026) and Mathlib style. Ask on Zulip (`#mathlib4`, `#PrimeNumberTheorem+`) before starting. The PNT+/IEANTN people (explicit analytic number theory) are the natural reviewers for the Euler–Maclaurin and zero-criterion lemmas.

---

## 3. Venues (dates checked on official pages where possible)

| Venue | Status / dates | Format | Fit |
|---|---|---|---|
| **ITP 2027** | *[verifier]* Official call: https://itp-conference-2027.github.io. University of Strathclyde, Glasgow, conference 3–6 Aug 2027. **Abstract 8 Feb 2027, paper 15 Feb 2027** (AOE), notification 26 Apr 2027, camera-ready 25 May 2027 | LIPIcs (gold open access, CC-BY). Regular papers ≤ 16 pages without references and with no appendix; short papers ≤ 6 pages. Lightweight double-blind. Anonymised supplementary material with the formal sources is required. At most four submissions per co-author. **AI policy**: all AI use must be reviewed and verified by humans; substantive use must be disclosed precisely in the main text (counted in the page limit); papers may not include substantial passages of AI-generated text; GenAI used to develop formalisations must be disclosed as part of the methodology; violations may be rejected without review | Good on topic ("formalizations of mathematics"). For this project the paper text would have to be written by the human author |
| **CPP 2027** | **Deadline passed**: abstract 3 Sep 2026, paper 10 Sep 2026, notification 10 Nov 2026; conference in Mexico City, 11–12 Jan 2027, with POPL [read, official SIGPLAN page] | ACM acmart sigplan. ≤ 12 pages without bibliography and marked appendices. Lightweight double-blind. Supplementary archive at submission; **no separate artifact-evaluation track** in the call | Good. "certified mathematical libraries and mathematical theorems" is in scope |
| **CPP 2028** | Not announced. By the pattern of the last years: deadline around **early September 2027**, conference in January 2028 with POPL | as above | Good backup if ITP 2027 is missed (dates are an extrapolation) |
| **Annals of Formalized Mathematics** | Rolling. Deposit on arXiv/HAL/Zenodo, then submit on Episciences. Single-blind review. No official style file; no page limit stated [read] | Must link the main results to code. A Software Heritage ID (SWHID) is invited. *[verifier]* "Only human-authored manuscripts are accepted"; every manuscript must disclose whether AI tools were used for the manuscript, the code or both; code artefacts must be open source | **Caution.** The aims and scope say: "Papers describing (manual or AI-assisted) formalizations of known results, without this insight, are not in scope". AI-gained insight without formal artifacts is also out of scope. A submission would have to argue **insight into proof-assistant use**: kernel-only certified complex numerics, and the methodology of producer/verifier agents with statement audit. Plain "we formalised known facts" will be rejected |
| Journal of Automated Reasoning | Rolling (Springer) | — | Plausible (Harrison's PNT and Mahboubi et al.'s integrals appeared there). **Aims page not read** (redirect to login) |
| LIPIcs | It is the ITP proceedings series, not a venue on its own | — | — |
| Mathematics of Computation; Experimental Mathematics | — | — | **Aims pages not read** (HTTP 403). They would suit the *mathematics*, but only if there is a new mathematical result, for example the zero distribution of Z_Leech beyond the abscissa, a sharper zero-free abscissa, or density results. The formal proof alone is not their focus |

Dates that still need checking: the CPP 2028 call (expected around June–July 2027). ITP 2027 was checked by the verifier (above).

---

## 4. Calibration: accepted papers of a similar kind

- **ITP 2026** (LIPIcs 382): "From Weierstraß to Dedekind via Jacobi: Formalising Foundations of Modular Forms" (Isabelle);
  "Faster Verified Real Root Isolation with Descartes' Rule of Signs"; "130k Lines of Formal Topology in Two Weeks: Simple and
  Cheap Autoformalization for Everyone?" (precedent for AI-produced formalisation being accepted at ITP);
  "Formalizing the Bruck–Ryser–Chowla Theorem" (Lean); "An End-To-End Verification of Keller's Conjecture" [read: volume ToC].
- **ITP 2025** (LIPIcs 352): "Verifying an Efficient Algorithm for Computing Bernoulli Numbers" (Eberl, Lammich);
  "A Formal Proof of Complexity Bounds on Diophantine Equations"; "Formalizing Concentration Inequalities in Rocq" (interval-based
  automation); invited talk "Taming Floating-Point Rounding Errors with Proofs" [read: volume ToC].
- **ITP 2019**: Bréhard, Mahboubi, Pous, certificate-based verified approximations (Coq) [read]. **ITP 2016**: Mahboubi, Melquiond,
  Sibut-Pinote, verified integrals (Coq; later *JAR* 2019) [snippet]. Li–Paulson, residue theorem, argument principle and Rouché (ITP 2016) [snippet].
- **CPP 2027** accepted papers: "FenceDD: A Verified Library of Double-Double Arithmetic"; "Formalizing unbounded operators in Lean";
  "Algebraic cycles and divisor theory in Mathlib" [read]. **CPP 2026**: "Higher order differential calculus in Mathlib"
  (Gouëzel) [verifier: exists; award status not checked].
- **AFM vol. 1**: Loeffler–Stoll, zeta and L-functions in Lean [read].
- Journals: Harrison PNT (*JAR* 2009); Flyspeck (*Forum Math. Pi* 2017) [snippet].

Lessons for the pitch:
1. ITP and CPP accept "formalisation of known mathematics" when the paper teaches something about formalisation:
   design, automation, certificates, scale.
2. The strongest story here: **kernel-only (`decide +kernel`) certified complex interval arithmetic** proving existence and
   separation of 51 zeros of a Dirichlet series (*[verifier]* to be compared with Dekel and Murphy, §6, before any priority claim). Add the generic lemmas (minimum-modulus criterion, Bohr almost periodicity,
   explicit Euler–Maclaurin) and the statement-audit, producer/verifier methodology for AI-written proofs.
3. Compare against LeanCert (which also has a kernel-only mode), CoqInterval, Bréhard–Mahboubi–Pous, Platt–Trudgian (outside a
   proof assistant) and Alpöge–Furman (arXiv 2608.13637; whether its enclosures are kernel-checked is unsupported, snippet only).
4. Cite Math Inc's `Dim24` Leech lattice (and its independent audit, Zenodo 23289868) and explain how it relates to TauCeti.

---

## 5. Not read, or worth reading next

- `math-inc/strongpnt` and the PNT+/IEANTN blueprints: are there explicit ζ bounds or Euler–Maclaurin-type lemmas that overlap `LeechEM`?
- `math-inc/Sphere-Packing-Lean` `Dim24`: *[verifier: answered]* θ = E₄³ − 720Δ is shown inside a proof; see headline 4.
- Isabelle `Dirichlet_Series` entry, full contents (abscissae, possibly Bohr-type material).
- Lean Eval Rouché problem status; Ising-torus paper (arXiv 2611.04165) Rouché claim.
- JAR, Mathematics of Computation and Experimental Mathematics aims pages (blocked).
- CPP 2028 call.

## 6. Neighbours found by the verifier (to read and cite before any priority claim)

Read at abstract level only unless marked. Searches: zbMATH without the word "Epstein" (`Lean & zeta`, `Lean & Dirichlet
series`, `proof assistant & zeta`, `Isabelle & zeta`, `Coq & zeta`, `Leech & formal*`, `formal* & Rouch*`,
`formal* & zeros & zeta`), OpenAlex forward citations of Loeffler–Stoll, OpenAlex keyword searches (2024 onwards).
**Not found:** a formal proof of zeros of the Leech (or any 24-dimensional) Epstein zeta function.

1. Dekel, "Disproving the Riemann Hypothesis for Weng's Zeta Functions: Certified Off-Line Zeros for E7 and E8 …",
   Zenodo 10.5281/zenodo.25041548 (10 Dec 2026): ball-arithmetic certificates and argument-principle counts for
   zeros of lattice/group zeta functions; "Lean 4 checks each deduction from certificate to theorem". Whether the
   enclosures are kernel-checked is not known. Closest neighbour.
2. Murphy, "Kernel-checked results on the Riemann Hypothesis …", Zenodo 10.5281/zenodo.23352050 (Oct 2026): winding-number
   zero counts in boxes, an inventory of off-line zeros of the Davenport–Heilbronn function below height 300, an
   "Epstein zeta control"; the Arb enclosures are explicitly not kernel-checked.
3. Kim, "Selected Pair Energy and Simple Critical-Line Zeros of Finite Linear Combinations of Dirichlet L-Functions",
   Zenodo 10.5281/zenodo.24772211 (Dec 2026): Rouché on rectangles, numerical witnesses "formalized and checked in Lean".
4. Nyam-Osor, "The kissing number in dimension 24 is 196560: a Lean 4 proof", Zenodo 10.5281/zenodo.24726085
   (1 Dec 2026): Leech minimal norm, Golay weight distribution by kernel decision, no `native_decide`; mentions a
   repository `octonionica` with a Lean bijection Fin 196560 ↔ Leech minimal vectors. Relevant to M5.
5. Hariharan, Birkbeck, Lee, "Sphere packing in dimensions 8, 24 and 3: an independent check of the formal proofs",
   Zenodo 10.5281/zenodo.23289868 (Oct 2026): 180,649 lines at `1e98fb4`, no `sorry`, axiom or `native_decide`.
6. Kapitonets, arXiv 2612.00547 [full text grepped by the verifier]: zero counts on Gram intervals in Lean, classical
   inputs taken as hypotheses, no numerical zero certificate. Knausgård, arXiv 2609.33043 and 2610.08965: zero
   proportions in Lean, a search-program result "not checked by Lean's kernel".
7. Qiu–Cheng–Hao–Liu, arXiv 2612.01679: BCC/FCC minimisers of the 3D Epstein zeta, computer-assisted, not formal.
