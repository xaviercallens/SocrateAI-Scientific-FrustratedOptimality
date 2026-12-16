# Track M VERIFY (F15 night): independent adversarial check of B2 and B3

Verifier: an independent agent, 2026-12-15. I did not edit the producer's files. My scripts and outputs are in
verify/; large files would go in scratch/verify/ (only the stderr logs are there, and they are empty).
Verdict: ACCEPT WITH NOTES.

## 1. What I re-ran
| check | how | result |
|---|---|---|
| B3 producer script | re-run b3_defect.py, diff with b3_defect_output.txt | identical |
| B2 producer fit | re-run b2_fit.py on data/*.json | identical table. More digits: Leech 12.927885, error 0.001543; A3^8 error 0.007196; D24 error 0.026899 |

## 2. Independent code (verify/)
- vlib.py: own coefficients. tau(n) from Euler's pentagonal series to the 24th power (the producer used Jacobi's
  eta^3 to the 8th power). sigma_k from the multiplicative formula (the producer used a divisor sieve). a(n) from the
  integer identity 691 a(n) = 65520 sigma_11(n) + (691*24h - 65520) tau(n).
- v1_coeffs.py: tau(1..12) known values; Hecke relations at 5 points; Leech a(1..5) = 0, 196560, 16773120,
  398034000, 4629381120 (known). tau, sigma_11, Niemeier (h = 2, 3, 4, 46) and E8 coefficients equal the producer's
  up to n = 2e5. Output: verify/v1_coeffs_output.txt.
- v2_roots.py: lattices with roots, X = 1e6. The inverse is computed in float64 (the producer used exact scaled
  integers). I use my own checkpoint grid (200 points a decade, the producer used 40) and my own least squares. It also
  computes an exact Fraction inverse for n <= 3000.
- v3_leech.py: Leech, X = 1e4 and 1e5. Elements are stored as exact floats (r/2^j with r < 2^53), not as integer keys.
  The free-basis claim is not used: the recurrence runs over all generators n/2. m is float64.
- v4_semigroup.py: the closure of {n/2 : n >= 2} by brute force, compared with the set given by the claimed free basis.
- v5_b3.py: B3 with my coefficients, the identity checked on every pair, and planted faults.

## 3. Results
### B2, Tier X (metric of F14 PREREG)
| lattice | X | target | producer last decade | verifier last decade (200/decade) | verifier halves | verifier secant | S vs producer (max rel. diff.) |
|---|---|---|---|---|---|---|---|
| E8 | 1e6 | 4 | 4.0000 | 3.99997 | 3.99989 / 3.99999 | 3.99995 | 0 |
| Leech | 1e5 | 12.926342 | 12.9279 | 12.92632 | 12.92623 / 12.92616 | 12.92892 | 5.1e-16 |
| A1^24 | 1e6 | 12.569075 | 12.5699 | 12.56798 | 12.56653 / 12.56784 | 12.57106 | 4.1e-16 |
| A2^12 | 1e6 | 12.194127 | 12.1940 | 12.19416 | 12.19423 / 12.19420 | 12.19332 | 5.3e-16 |
| A3^8 | 1e6 | 12.002888 | 11.9957 | 11.99570 | 11.99566 / 11.99577 | 11.99569 | 6.2e-16 |
| D24 | 1e6 | 12.017606 | 11.9907 | 11.99079 | 11.98903 / 11.99224 | 11.99088 | 4.4e-16 |
Leech at X = 1e4: S matches to 5.1e-16; 97325 elements on both sides.
Leech at X = 1e5: 1 166 879 elements on both sides.

Reading. The partial sums S(x) agree with the producer to float rounding everywhere. Two different arithmetics,
representations and coefficient routes give the same values. For Leech my denser grid gives an error of 2.6e-5, against
the producer's 1.5e-3. So the fit is grid-sensitive at the 1e-3 level, because S is a step function. This is far below the
0.05 threshold either way. The B2 kill does NOT fire. I confirm the producer's reading for A3^8 and D24: the fits sit
below 12 (11.9957, 11.9908), so the Tier X test cannot resolve phi < 0.02 at x <= 1e6.

### Planted faults
- Leech with b(4) := 0 (the generator 2 = 4/2 removed), X = 1e4: last-decade fit 12.8668, error 0.0595 > 0.05.
  The metric does detect a wrong series (verify/v3_leech_1e4_plant_output.txt).
- B3: E8 with a(35) += 1 gives D = 4.8e-8 > 1e-12 (detected). A3^8 replaced by the multiplicative 96 sigma_11 gives
  D = 0 (detected). So the B3 kill logic responds both ways.

### Float64 caveat (my side, informative)
For A3^8, my float64 inverse has relative errors up to 2.6 on individual m(n) with n <= 3000, compared with the exact
Fractions (cancellation: c(4) = 0.012 is tiny). The other lattices: <= 7e-13. S is unaffected (6e-16), because it is
dominated by large terms. So the producer's choice of exact integers for m is the right one. The claim "the
coefficients are exact" is correct for the producer's code, not for my cross-check.

### B3
All 18 distinct h: D_1000 equal to the producer's to 17 digits; argmax (2, 7) every time; E8 D = 0 exactly. I checked
the identity 691^2 (a(m)a(n) - a(1)a(mn)) = -65520 (691*24h - 65520) u(m) u(n), with u = sigma_11 - tau, on all 2494
coprime pairs with mn <= 1000, for all 18 h: 0 failures (the producer checked 12 triples). sigma_11(n) > |tau(n)| for
2 <= n <= 1000. Hand check of the algebra: correct. Since |x - y| <= |x| + |y|, a nonzero numerator forces a nonzero
denominator, so D_N > 0 for N >= 6 (pair (2, 3)) needs only c != 0 and u(n) != 0 for n >= 2. Both hold (Deligne [L]
for the second). B3 kill does NOT fire. I endorse B3 as [C] plus an exact computation.

### Semigroup (Leech)
The brute-force closure of {n/2} equals the free-basis set {2^A prod (p/2)^e, A >= 0}, and the exponent vectors are
distinct, at X = 60, 300 and 2000 (311, 2006 and 16708 elements). Hand check: n/2 = 2^(k-1+sum e) prod (p/2)^e, with
an exponent >= 0 since n >= 2. Uniqueness: the p-adic valuations fix the e_p, then v_2 fixes A. Correct.

## 4. The hand proof (PROOF_B2.md): line-by-line reading
I checked each step and found no gap that changes the statement.
- (a) Characters of the weighted l^1 algebra on a free monoid are the polydisc points: correct. Characters are
  automatically continuous, and finitely supported elements are dense.
- (b) Gelfand plus uniqueness of the formal inverse: correct.
- (c), (d) sigma_P >= sigma_Z, sigma_P is finite, and a zero exists in P(sigma_P) by compactness and continuity in the
  product topology: correct. This needs sigma_1 > sigma_0, which holds because sigma_P >= sigma_Z > sigma_0.
- (e) The Hurwitz push to the torus. The key point is that |t0| < g_j^-sigma_P is strict, so a nearby Hurwitz zero
  stays inside the radius g_j^-(sigma_P + eta) for small eta. The other coordinates are scaled into P(sigma_P + eta).
  Case 2 never occurs, so every non-boundary coordinate is one on which F does not depend at that point. Moving
  it keeps a zero, and the limit is a zero by continuity. Correct.
- (f) Kronecker and Rouche: correct. log 2 and log(p/2) are Q-independent. F_chi is not identically 0. The tail is
  uniformly small on a disc inside Re s > 12.
- (g) Both directions, including the case sigma < 12, where absolute convergence at sigma would imply it in
  (12, sigma_P) and contradict a zero in P(sigma'). Correct.
- (iii) The Hardy-Riesz limsup formula for absolute convergence with frequencies log lambda: it applies because S
  meets every [1, x] in a finite set. Correct.
- Rank 8 and 16: correct (m(p) = -(1 + p^3) gives divergence at sigma = 4).
- Input sigma_Z > 12 for all 24 Niemeier lattices: cited from F9-H1 final_table.md. Those values are [B], and the F9-H1
  VERIFY.md gives ACCEPT WITH NOTES. Lower ends: A3^8 12.0028812456, D24 12.0175955825, Leech 12.92634170047.
  F9-H1 notes that "sigma* is attained" is not shown. The proof only needs sup >= sigma_low > 12, which holds.
Status after this reading: [C], checked by one verifier by reading, not formalised, sources [L] not re-read. This is
not [A] and not [B]. The abstract theorem is very likely classical (Wiener / Hewitt-Williamson 1957 / Bohr). I did no
literature search. No novelty claim.

## 5. Findings (overclaims and nits)
1. (nit) Leech error "0.0015" depends on the checkpoint grid. A 200-point grid gives 2.6e-5, the producer's
   40-point grid gives 1.5e-3, and the last-decade secant gives 2.6e-3. The reported number is honest but not a
   property of the series. The conclusion (far below 0.05) is robust.
2. (nit) RESULT says "the predictions ... hold exactly, not only numerically". This is true conditional on the [C]
   proof and the [B] brackets. It should say "[C], given F9-H1 [B]" and not just "exactly". For A3^8 the value is only
   known inside [12.0028812456, 12.0028942457]. "+/- 1.3e-5" is the full bracket width, not a half-width.
3. (nit) The fitted exponents for A3^8 and D24 (11.9957, 11.9908) are below the d/2 = 12 floor. They "pass" the 0.05
   metric only because 0.05 is loose. The metric does not test 12 + phi against 12 for these lattices. The producer says
   so already.
4. (nit) "Elements of S up to 1e5" in the Leech run counts created keys. Children of zero coefficients are not
   created. This is harmless for S (I get the same count, and the closure test at X <= 2000 shows no gap), but the
   label is loose.
5. (info) The "independent brute force" b2_leech_check.py reuses the producer's mlib coefficients. My v1 and v3 now
   give a truly independent coefficient route.
6. (info) The B2 kill cannot fire if the theorem is true, so after the proof the Tier X test is only a consistency check
   of the rate. The producer says this in LOG iteration 3.
No finding changes a verdict, a kill status or a tier beyond finding 2.

## 6. Headline I endorse
Neither kill fires. B2 (Tier X): the partial sums of |m_L| were reproduced independently to 6e-16 for E8, Leech,
A1^24, A2^12, A3^8 and D24. The Leech last-decade exponent at X = 1e5 lies within 0.003 of 12.926342 on any grid I
tried. A3^8 and D24 do not resolve phi at x <= 1e6. B2 for every even unimodular lattice of rank 8, 16 and 24
(abscissa of 1/Z_L = max(d/2, d/2 + phi)): hand proof [C], read step by step by one verifier and found correct, using
phi > 0 from F8/F9 [B] and cited theorems [L]. It is not formalised and likely classical in substance. B3: D_N(E8) = 0
for all N, and D_N > 0 for all 23 Niemeier lattices with roots when N >= 6. Hand proof [C] via the identity, which I
checked exactly on all 2494 coprime pairs; D_1000 was reproduced to 17 digits. Not shown: rank >= 32, rates, Lean, and
a literature check.

## 7. Verifier log
| it | what | outcome |
|---|---|---|
| 1 | Read the PREREG (F15 M, F14 B2/B3), RESULT, LOG, PROOF_B2, code; F9-H1 RESULT and VERIFY | inputs and tiers traced |
| 2 | Re-run b3_defect.py and b2_fit.py | identical |
| 3 | vlib + v1_coeffs (2e5) | coefficients equal; known values OK (1 min 42 s) |
| 4 | v2_roots E8 1e5 test; 1e6 for 5 lattices | first try failed: no numpy in venv-arb; rewrote in pure Python. All agree |
| 5 | v3_leech 1e4 | first comparison used the wrong checkpoint convention (< instead of <=; rel. diff. 1.0 at x = 1); fixed, 5e-16 |
| 6 | v3_leech 1e5; plant b(4) = 0 at 1e4 | agree; plant detected (error 0.0595) |
| 7 | v4_semigroup, v5_b3 with plants | free basis confirmed to 2000; identity on all pairs; plants detected |
| 8 | Proof reading; this file | accept with notes |

## 8. Reproduction (from experiments/F15_night/M/verify)
    PY="taskset -c 2,3 nice -n 10 /mnt/data/xdev-cache/venv-arb/bin/python"; ulimit -v 4000000
    $PY v1_coeffs.py                                   # about 2 min
    for L in E8 A1^24 A2^12 A3^8 D24; do $PY v2_roots.py $L 1e6; done    # about 5-10 min each
    $PY v3_leech.py 1e4; $PY v3_leech.py 1e5; $PY v3_leech.py 1e4 plant   # 1e5: about 15 min
    for X in 60 300 2000; do $PY v4_semigroup.py $X; done
    $PY v5_b3.py
Outputs: v1_coeffs_output.txt, v2_roots_output.txt, v3_leech_1e4_output.txt, v3_leech_1e5_output.txt,
v3_leech_1e4_plant_output.txt, v4_semigroup_output.txt, v5_b3_output.txt.
