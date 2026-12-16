# F15 / D: independent verification (adversarial verifier), 2026-12-15

Scope: RESULT.md and LOG.md of track D (producer). Prereg: ../PREREG.md section D.
I did not edit any producer file. My scripts and outputs are in `verify/` (v1-v5).
Tiers as in the prereg. No novelty claim.

## Verdict: ACCEPT WITH NOTES

The metric is honest: U5 = sqrt2 is not lowered, and the RESULT says so. The four certified pieces
(Theorem 1, Lemma B, Lemma L, Reduction R) hold. I re-checked each one with my own code, or by hand.
The kill is not triggered. An independent free search (different code, different method) agrees.
The notes are about wording, not about the mathematics.

## What I re-ran (producer code)

| item | command | result |
|---|---|---|
| it05 (Theorem 1 certificates) | `it05_cone_cert.py 3,4,5` | output byte-identical to it05_output.txt |
| it07 (Lemma L, Arb 200 bits) | `it07_local.py c` | same constants: sigma_min >= 0.21335463, c >= 0.0079402, r = 1.008298e-3 |
| it09 (Lemma B input) | `it09_perfect_balance.py` | output byte-identical to it09_output.txt |
| it08 A5^3 log | scratch/it08_A53.log | SUMMARY: 300 starts, max 1.400000000000, 0 above 7/5 + 1e-9, 101 at 7/5 |
| it11 | it11_output.txt | both D5-cone end-points go to m = 7/5 with the shells of Lambda_5 |

## Independent checks (my code)

**V1, Theorem 1 [B exact].** `verify/v1_cone_cert.py`, output `verify/v1_output.txt`.
I built the three forms from lattice vectors, not from Cartan matrices (D5 in R^5; A5 and A5^3 in R^6).
I found all minimal vectors with an exact rational Fincke-Pohst (LDL^T in Fractions), not with float.
- D5: min 2, 20 pairs, rank of {v v^T} = 15. A5: min 2, 15 pairs, rank 15. A5^3: min 4/3, 15 pairs, rank 15.
  So all three are perfect. Their Hermite invariants (1.515717, 1.397654, 1.445962) differ, so they are
  pairwise not similar. Given the cited count "exactly three perfect classes in dimension 5" [L], the list is complete.
- I solved the LP with a different solver (HiGHS interior point) and checked the rational certificates exactly:
  c(D5) = 2/5, c(A5) = 1/3, c(A5^3) = 2/5. Same values as it05.
- The constants are tight: lam uniform on S(Pi) gives N(P(lam)) = 2/5, 1/3, 2/5 exactly (`verify/v1b_output.txt`).
  So the method cannot give less than sqrt2 by a better certificate. The loss is in the dyadic step, as the producer says.
- Hand check of the proof: tr(QP) = 5 with det Q = 1; P = sum lam v v^T with v in Z^5 \ 0 gives
  N(Q) sum lam <= 5. The certificate gives N(P) <= c sum lam. So N(L) N(L*) <= 5c. The Voronoi step needs only
  that the domains cone{v v^T : v in S(Pi)} cover all positive forms up to GL_5(Z) [L]; all quantities are invariant.
  D5 reaches N N* = 8^(1/5) 4^(1/5) = 2. So the argument gives gamma'_5 = sqrt2, [B exact + C + L]. Correct.

**V1b, planted faults on the certificate check.** `verify/v1b_planted.py`.
- Weights shifted by +-1/100: max a_i = 103/300 > 1/3. Caught.
- One w replaced by (1,1,0,0,0): max a_i = 5/6. Caught.
- w = 0: rejected.
- A non-perfect form (A4 + A1): 11 pairs, rank 11 < 15. Caught.
- The it05 A5 certificate, checked on my own minimal vectors: 1/3. Agrees.

**V2, Lemma L [X cross-check of a B+C claim].** `verify/v2_local.py`, output `verify/v2_output.txt`.
- Bavard's eq. (53) form and Lambda^c_5 have the same shells for L and for L*, up to norm 3:
  (7/5, 10), (8/5, 5), (2, 10), (13/5, 5) pairs. This is consistent with both being Lambda_5. It is not a proof of isometry.
- Float SVD of the 21 x 15 map in Frobenius-orthonormal coordinates: sigma_min = 0.2133546. This matches the Arb
  lower bound 0.21335463. Planted fault: coordinates without the 1/sqrt2 factor give 0.3007. So the producer's
  coordinate convention is the right one, and it matters.
- ||P0|| = 2.6180340, lambda_min(Q0) = 0.3819660, rho = max |P0 w|^2 = 3, radius c lambda/(rho + c) = 1.008298e-3. All match.
- Random tangent directions (60 each), true m by exact enumeration: max m = 1.3995904 at |H| = 0.999 r;
  1.39885 at 3r; 1.39592 at 10r; 1.38806 at 30r. All below 7/5. (Sampling only.)
- Hand check of the proof. sum l_k = 0 (identity E1) and x_k >= -eps give |x|_2 <= sqrt(722) eps. This is correct:
  at most 19 negative entries, so |x|_1 <= 38 eps and |x|_inf <= 19 eps. The log det bound needs |x_i| <= 1/2, and
  that is enforced by the 1/(2||P0||) candidate. The dual remainder (Q+H)^{-1} = P - PHP + PH(Q+H)^{-1}HP gives
  rho h^2 / (lambda_min - h). The two cases (v or w active) both give m < 7/5 inside r. Correct.

**V3, slack in Lemma L [X].** `verify/v3_slope_dual.py`, output `verify/v3_output.txt`.
The best first-order slope, max over unit tangent H of min_k l_k(H), is about -0.0539 (SLSQP, 60 starts).
The certified c = 0.00794 is about 7 times smaller. This matches the producer's remark "a factor of order 10 is probably lost".
(My first run of V3 used |H| <= 1 instead of |H| = 1, and so returned the trivial 0 at H = 0. That was my error. It is
kept as verify/v3_output_run1_wrong_ineq.txt.)
V3 also recomputed the exact normalised N and N* of the three perfect forms: D5 1.515717 > 1.319508,
A5 1.397654 > 1.192474, A5^3 1.445962 > 1.383162. These are the it09 values. Lemma B's input holds.

**Lemma B (hand check).** If N(L) < N(L*), then m equals the Hermite invariant near L. A weak local maximum of the
Hermite invariant is perfect: a direction H with v^T H v = 0 on S(L) keeps N fixed and strictly lowers det (first order,
or second order by strict concavity of log det). Perfect means D5, A5 or A5^3 up to similarity, and there N > N* (V3).
Contradiction. The same holds for L*. Correct, [C + L + B exact].

**Reduction R (hand check).** m >= U gives N(L) <= 5/sum lam and N(P) >= U, hence N(P(lam)) >= U^2/5 after
normalising sum lam = 1. For U = 7/5 this is 0.392, and the A5 cone is excluded because 5/3 < 1.96. Correct.

**V4, independent free search for the kill [X].** `verify/v4_free_search.py 150 2026`, output `verify/v4_output.txt`.
Different method from it08/it11: no cones. Random Gaussian bases, LLL reduction at each step, my own Fincke-Pohst,
an LP step on the active set of L and L* in a tangent box, accepted only if the true m goes up.
150 starts, 0 failures. End values: 7/5 (67 starts, 20 + 20 active vectors, the Lambda_5 shells),
1.389362 (40), 1.366923 (43). **Nothing above 7/5 + 1e-9.** The values 1.389362 and 1.366923 are also free local
end-points of my ascent. This supports the producer's phrase "the 1.389362 local maximum" ([X] only).

**V5, the it11 artefact claim [X].** `verify/v5_artefact.py`, output `verify/v5_output.txt`.
My ascent, started from the producer's saved D5-cone points 1.390907 and 1.390388, reaches m = 1.400000000000 with
20 + 20 active vectors in both cases. This confirms it11 with different code.

## Findings and notes

1. (note, wording) The handed-over headline says "Poor-Yuen 2006 (abstract only) settles it". The abstract only says
   that gamma'_5 is settled. It does not give the value. RESULT.md says this correctly. The value gamma'_5 = sqrt2 is now
   supported by the producer's own Theorem 1 plus the D5 example, not by the abstract. The headline should say so.
2. (note, tier) it05 finds minimal vectors in float (common.short_vectors). The forms are integral, so this is safe.
   My exact rational enumeration (V1) gives the same vectors. With V1, the [B exact] tier of Theorem 1 holds as stated.
3. (note, scope) Lemma L is a neighbourhood in the Gram coordinates of one fixed basis of Lambda^c_5, up to scale.
   It is not an intrinsic radius in the moduli space. RESULT does say "local only". The sentence "every lattice near
   Lambda_5 is, up to scale, Q0 + H" also needs "up to a change of basis".
4. (note, provenance) "Lambda^c_5 is equivalent to Lambda_5" is cited (Bavard; F13-T2 VERIFY). It was not re-proved
   here. My V2 shows equal shells for L and L* up to norm 3. That is consistent, but it is not an isometry proof.
5. (note, search) it08 and V4 are finite multistarts [X]. Neither excludes a lattice with m > 7/5. RESULT says this.
   The D5-cone run of it08 is not reproducible as logged: it crashed at start 117, and RESULT discloses this.
6. (minor) In LOG.md the rows are out of order (09 before 08), and "10" appears twice. This is cosmetic.
7. No overclaim found in RESULT.md about M_5, uniqueness, B&B or Lean. All are stated as NOT shown.

## Headline I can endorse

The certified upper bound in dimension 5 stays at sqrt2. The gap 7/5 <= M_5 <= sqrt2 is still open.
The night gave an own exact proof of N(L)N(L*) <= 2 in dimension 5 ([B exact + C + L Voronoi and the list of three
perfect forms]). The cone constants are 2/5, 1/3, 2/5, and they are tight, so this method cannot go below sqrt2.
A balance lemma: every local maximiser has N = N* [C + L + B]. An explicit certified neighbourhood
(|H|_F < 1.008e-3, tangent slice, fixed basis) where Lambda_5 beats every other lattice [B + C].
And a reduction of any counterexample to a thin polytope in the D5 or A5^3 cone [C + L].
Two targeted searches and one independent free search found nothing above 7/5 [X]. The kill is not triggered.

## Reproduction (from this directory)
```
ulimit -v 4000000; NP="taskset -c 2,3 nice -n 10 /mnt/data/xdev-cache/venv-jax-uv/bin/python -I"
cd verify
$NP v1_cone_cert.py      > v1_output.txt     # exact cone constants, perfection, ~10 s
$NP v1b_planted.py       > v1b_output.txt    # planted faults, tightness
$NP v2_local.py          > v2_output.txt     # Lemma L cross-check, ~2 min
$NP v3_slope_dual.py     > v3_output.txt     # slope slack, dual minima, ~3 min
$NP v4_free_search.py 150 2026 > v4_output.txt   # free search, ~12 min
$NP v5_artefact.py ../scratch/it11_lam_1.390907.npy ../scratch/it11_lam_1.390388.npy > v5_output.txt
```
