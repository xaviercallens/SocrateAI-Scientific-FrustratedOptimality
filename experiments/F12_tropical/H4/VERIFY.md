# F12-H4 VERIFY (independent adversarial verifier, 2026-12-15)

Written incrementally (final status below). No producer file was modified; scratch is
/home/xavkal/.claude/jobs/f03577c1/tmp/f12_H4/.

## 0. What was read
HYPOTHESES.md (H4), LOG.md, RESULT.md (all lemmas, line by line), common.py, arbcommon.py, near_bb.py, cert_near.py,
export_leaves.py, rust/far.rs (all 251 lines), audit_far.py, bin2txt.py, check_lemmas.py, the it*_output.txt files,
F8_decisive/A2_phi3/DOMAIN.md (M1, M2), F9_frontier/H2/RESULT.md (Lemma 1).

Status: FINISHED (replaces "IN PROGRESS" above). **Verdict: accept with notes.** No error found in the proofs or in the
code; no counterexample found. The tiers stated by the producer are the right ones: the theorem is proved for
a >= 24 only as far as the far-zone run in float64 intervals ([B*]) and two cited statements ([L]) are trusted.

## 1. Proofs, line by line (all re-derived by hand)

| item | checked | result |
|---|---|---|
| mcc data | det B0 = 1, 8 + 8 minimal vectors of norm N0, next shells sqrt2 and 2, shells of mcc and mcc* equal | correct (also float, own code) |
| Lemma 1 | A = C B, A A^T = C G C^T, polar decomposition, rows as vectors | correct |
| Lemma 2 | all 8 forms expanded again; signs (e1,e2,e3) = (-s1 s2, -s1, -s2); sum zero; (b) | correct; rank 5 confirmed in float |
| Lemma 3 (i) | e^s <= 1 + s + phi(sigma) s^2 on [-sigma, sigma], both signs of S | correct |
| Lemma 3 (ii) | first shell exact; e^{-x} >= 1 - x; Y = diag(alpha, alpha, beta), Z = M Y M^T = Y; h(-s) <= h(s) | correct; factor of T~ consistent |
| Lemma 4 | convexity, Lam(0) = log(m/8) <= 0, direction of the inequality | correct |
| Lemma 5 | LHS of (N) <= Gam(t0); h(sigma) <= phi_b ||S||_F^2; t e^{-tg} decreasing for t > 1/g = 4.83 < t0 | correct |
| Lemma 6 | cubic Taylor bound valid for all real f; every term of the expansion redone; Q1, Q2, ||S||_F^2 recomputed; rho_max, kappa_F are the largest generalised eigenvalues | correct (float: 31.55635, 8.74264) |
| Lemma 7 | V_a(L) >= 2 sum_J e^{-t q_j}; V_a(mcc) = 16 e^{-t N0}(1 + eps); eps decreasing | correct |
| Lemma 8 | S = traceless part of log(I + K); |log(1+x) - x| <= x^2/(2(1-|x|)); projection is a contraction | correct |
| domain | M1, M2 of F8 DOMAIN.md read: they say what is used (diagonal = squared successive minima in dimension 3, 2|g_ij| <= g_ii, the four sign conditions, lambda1 lambda2 lambda3 <= 6/pi, sign normalisation). The scaled form g22 g33 <= (6/pi)^2 det G follows by homogeneity | correct as cited; not re-proved |
| near-zone symmetries | diag(-1,1,1), diag(1,-1,1), exchange of x and y: enough to treat d, beta, gamma >= 0 | correct |
| corollary H1(a) | far: some q_j < N0; near: some E_k > 0; outside the root box N < N0 - gamma0 | correct, same tiers |
| a <= 1/24 | f_{1/a} = a^{3/2} f_a, V = E + a^{-3/2} - 1 | correct |

Uniformity in a: the only places where a > a0 enters are Lemma 4 (convexity), eps(a) decreasing and t T~(a) decreasing;
all three hold for every t >= t0. No limit is taken. No missing case found (det G > Dmax, root box, three leaf types).

## 2. Code read against the lemmas

- arbcommon.py, cert_near.py: forms and M match Lemma 2; sigma <= |T| + ||S_perp||_F; RHS of (N) taken at its maximum on
  the leaf; tangent bound exact for a concave quadratic f_k; zeroth-order bound; coverage by replaying the tree; the
  tail of eps and T~ is bounded on the full superlattice (a superset of mcc). All comparisons are Arb comparisons.
- rust/far.rs (251 lines): determinant, adjugate and the 5 partial derivatives of w^T adj(G) w re-derived, all correct;
  every division is of an upper bound by a positive lower bound; cube root checked by cubing; the 13 + 13 + 36 vectors
  are distinct +- pairs; C = B0^{-1} U^{-1} with an exact integer inverse; chart test is Lemma 8 with coordinates
  T = -S33 (error rem), D (error 2 rem); a run passes only with 0 open boxes. No unsound step found.
- audit_far.py: same three criteria in Arb; consistent with far.rs.

## 3. Re-runs (cores 2,3; about 25 min CPU in total)

| what | result |
|---|---|
| cert_near.py near_a24.txt | PASSED again: 8520 leaves, 0 failures, exact coverage, centre margin 0.2035019976 |
| far.rs compiled afresh in scratch (same sha256), a0 = 24, zone 3 x 4 | PASSED again, identical counts: 4 805 911 boxes, 412 683 + 1 854 765 + 135 508 leaves, 0 open, 6 min 18 s CPU |
| Arb audit of a different sample (1 leaf in 37, 64 944 stored, 25 000 drawn with another seed) | 0 failures (4389 infeasible, 19 159 far, 1452 near-chart) |
| constants in float, own code | eps(24) = 8.26516875e-8, T~(24) = 1.87019420e-6, gamma0 = 0.02757945, tau_FCC = 2.5512 at a0 = 24: all agree |

## 4. Independent counterexample search (own code, float64; scripts v1..v6 in scratch)

- Lemma 3 (i), (ii) and Lemma 8 on 4500 random S up to sigma about 1: no violation ((ii) down to -1.6e-12 relative, at
  small S where both sides agree to leading order: rounding).
- Pointwise audit of the leaves, 3 points per leaf, 113 003 leaves (the producer's sample and mine): infeasible leaves
  do violate a reduction inequality; far leaves satisfy the 8-vector criterion (smallest margin 0.64); near-chart
  leaves have a chart with z inside the zone; 0 failures. Direct evaluation at the same points:
  log V_24(L)/V_24(mcc) >= 0.316 on every far or near-chart leaf point.
- Near zone, 40 000 random z (uniform and centre-weighted): (N) holds with (LHS - RHS)/sum X_k^2 >= 0.0041 whenever
  sum X_k^2 > 1e-6. The 19 apparent violations all have sum X_k^2 < 1e-17 and size 1e-15: rounding in my test, and
  that region is covered by Lemma 6. Direct log V(L(S))/V(mcc) > 0 at a = 24, 30, 60, 200 on 2000 points each.
- Descent of log V_a over all lattices, basis reduced inside the objective: a = 24, 22 of 22 runs end at mcc (smallest
  log ratio -1.4e-14); a = 1000, 8 end at mcc, 14 stall with a positive ratio. A first version without reduction
  reported a ratio below zero: an artefact (truncated sum in a skewed basis), not a counterexample.
- max of min(N, N*): 50 descents, best 1.20292 < N0 = 1.20711 (weak search; no excess).
- 3000 random Minkowski-reduced lattices: none violates the inequalities used by far.rs; max g22 g33/det = 1.68 < 3.6476.
- Bain arc: min(N, N*) >= 1.19055 = N0 - 0.01656; V(FCC)/V(mcc) = 1.75618 at a = 24, 1.44211 at a = 20;
  first-shell threshold 31.556/pi = 10.0447. All as reported.

## 5. Notes (none changes the verdict)

1. [gap, disclosed by the producer] The far zone stays [B*]. Arb has now seen 45 000 of the 2 402 956 leaves (1.9 %),
   from two different samples. The leaf list is not stored, so a full Arb pass is still to do; it would take
   about 1 h (27 s per 20 000 leaves).
2. [gap] The interval type of far.rs has no unit test and one author. I found no error by reading, and the run is
   deterministic (two builds, same counts), which says nothing about soundness.
3. [gap, disclosed] M1 and M2 are cited, not re-proved; the theorem depends on "the diagonal of a Minkowski-reduced
   form in dimension 3 is the squared successive minima".
4. [minor] Lemma numbers drifted: LOG it02 says "Lemma 3" for the convexity lemma (it is Lemma 4); cert_near.py says
   "Lemma 4" for the centre lemma (it is Lemma 6); the docstring of cert_near.py says near.npz, the input is the .txt.
5. [minor] CPU and iteration accounting of the producer (39 of 45 min, 8 of 12) cannot be checked from the files.
6. [minor] The a0 = 20 near zone was not re-run by me; it is not part of the claim.
7. Novelty: not assessed here; the producer makes no novelty claim.

## 6. Headline as verified

For every a >= 24 (and a <= 1/24) mcc is the unique minimiser of V_a among covolume-one lattices of R^3, with H1(a)
as a corollary. Hand proofs (Lemmas 1-8) are correct; the near zone is certified in Arb (re-run); the far zone is
certified by float64 intervals only (re-run, same counts; 1.9 % of leaves re-checked in Arb, 0 failures); Minkowski
reduction and Minkowski's second theorem are cited. Nothing is shown for 10.7445 < a < 24, for non-lattice
configurations, or for u != 1.
