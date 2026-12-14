# A3 LOG - autoresearch iterations (metric: certified bracket width sigma_up - sigma_low; start 0.7256 = 13.412 - 12.6864)

Run 1 crashed mid-way (session loss). Iterations marked "recovered, re-verified" were re-run in this session
(scripts and outputs regenerated, numbers compared to the ones left on disk). All numerics: Arb 256 bits (python -I, taskset -c 2,3). N = A3_NTAU = number of terms of L(Delta,s) summed before the explicit tail bound 2 N^{7-s}/(s-7).

| id | single change | metric before | metric after | keep/discard | note |
|----|---------------|---------------|--------------|--------------|------|
| I0 | baseline (F1 zeros to 12.6864, dominance 13.412) | - | 0.7256 | - | start |
| I1 | upper: exclusion "tri": min_theta abs(ell_2) >= 2 c_1 y - m_2(y), no angle information (upper_tri_output.txt) | 0.7256 | sigma_up 12.97604 -> width 0.2896 | keep (recovered, re-verified from files; script unchanged) | controls: ok at 13.412, fails at 12.7 |
| I2 | upper: replace "tri" by adaptive covering of theta in [0,pi] by Arb balls (upper_cover_output.txt) | 0.2896 | sigma_up 12.9263418732 -> width 0.2399 | keep (recovered) | 27 sigma-boxes |
| I3 | upper: Lemma P2 (min_theta abs(ell_2)=ell_2(pi)=A(sigma), sigma>=12.8; lemma_min_pi.py re-run: B>0 at 12.8, 12.9; B<0 at 12.6 so the lemma proof does not reach below 12.8, harmless) and root bracket of h = A - M | 0.2399 | sigma_up 12.9263417004733714433277852857 (N=6000), width 0.2399 (gain 1.7e-7) | keep | the exclusion boundary is now the root of h, not an artefact of the method |
| I4 | lower: Krawczyk on (theta_2,theta_3), z_p = 1 for p>=5 (rule R1), tail M_5 enclosed through the L-quotient, Newton start from a float grid, push sigma0 = sneg - 10^-e | 0.2399 | low = sneg - 1e-17 (N=6000, sneg = 12.926341700473371443327593664) -> width 1.03e-17 | keep (recovered, re-run; same numbers) | controls: succeeds at 12.6864, fails at 13.5 |
| I5 | lower: rule R2 (z_5 = -1, others 1) instead of R1 | 1.03e-17 | control FAILED at 12.6864 (Krawczyk found no start) | discard | R2 is worse by construction: R1 is the extremal choice (Lemma E), any z_p != 1 for p>=5 lowers Re of the sum |
| I6 | NTAU 6000 -> 60000 (tail bound of L(Delta,s) shrinks like N^{-5.9}); Krawczyk unchanged (stops at 1e-17 without warm start: width 1.0e-17 plus 2.5e-25 upper gap) | 1.03e-17 | upper gap h-sign bracket 2.6e-19 -> 2.47e-25; total width still 1.0e-17 (low-limited) | keep (prerequisite for I7) | root of h moves by 1.2e-22 vs N=6000 (the N=6000 value was only an enclosure endpoint, not a defect: it lay inside the N=6000 undecided window) |
| I7 | lower: warm start of Newton from fold asymptotics theta_2 - pi ~ 1.556 sqrt(eps), theta_3 ~ 2.405 sqrt(eps) (Tier X, only a starting point), radii list to 1e-60 | 1.0e-17 | N=60000: low = sneg - 1e-27, width 2.5e-25 | keep | fails at 1e-28 (tail enclosure radius ~1e-28 now exceeds eps) |
| I8 | NTAU 60000 -> 300000 | 2.5e-25 | gap of h-sign 9.7e-28, low = sneg - 1e-27, width 1.001e-27 | keep | cover 147 boxes, 815 s |
| I9 | (not run) NTAU 3e6: would shrink the h-bracket to ~1e-31 and the Krawczyk limit to ~1e-31 | 1.0e-27 | - | stopped | gains < 4 orders for ~10x cost; the result sup Re rho = root of h is already identified to 27 digits; also tail_infinity.py replaced the cited dominance bound |
| I10 | tail_infinity.py: exclusion for ALL sigma >= 13.412 proved here (monotone argument), removing the dependence on the cited F1 dominance theorem | cited | self-contained (Tier B+C) | keep | controls ok: holds at 13.412, fails at 12.7 |
| I11 | lower: radii list every power of ten 1e-1..1e-60 (was skipping 1e-16/1e-17), defaults A3_NTAU=300000, A3_SNEG=s_neg, EMAX 40 (CORRECTION of I7/I8 explanation) | 1.001e-27 | Krawczyk certified for sneg - 1e-e, e <= 39 (lower_krawczyk_R1_output_v2.txt, 93 s); sigma_low = sneg - 1e-39, width 9.66e-31 | keep | theta3 stuck at 1.886e-15 means root offset ~6.2e-31 above sneg |
| I12 | lower: push_above.py, sigma = sneg + j e-32 | 9.66e-31 | j = 54 certified, j = 55 fails; sigma_low = sneg + 5.4e-31, width 4.26e-31 | keep | fold: Tier X root estimate sneg + 6.2e-31; limit is the tail enclosure and shrinking margin |
| I13 | controls: controls.py (A(12.7) < M(12.7) computed; Krawczyk fails for lT + 1e-18/1e-12/1e-6 and for sigma = s_pos + 1e-20/1e-12/1e-6; succeeds unperturbed and for lT - 1e-12) | hard-coded control | all as expected | keep | replaces the vacuous control |
| I14 | CERTIFICATE: Kronecker corrected to the continuous k-dimensional theorem (HW Thm 444, number not re-checked) + one-sequence passage to T^infinity | cited Thm 442 | corrected | keep | |

Stop rule: metric from 2.5e-25 to 1.0e-27 at I8 (still improving), but next step is 10x compute for the same order of gain; stopped by budget, goal (a bracket of the exact value sup Re rho = root of h) reached.
Note on I3/I5 reading: I5 explanation "R1 extremal" is the content of Lemma E (CERTIFICATE.md), not a separate computation.

## Corrections after independent verification (2026-12-14)
- The h-sign gaps quoted in I6 (2.47e-25) and I8 (9.7e-28) are 1000 times too large: the outputs give 2.47e-28 and 9.66e-31. The reported width 1.001e-27 is unchanged (it is dominated by the 1e-27 offset of sigma_low).
- The explanation "limited by the tail bound" for sigma_low is wrong: the Krawczyk box-radius list skipped 1e-16 and 1e-17; the verifier certified down to s_neg - 1e-34 with those radii. The bracket is sound but not optimal (about 9.7e-31 is reachable). Not re-run here.
- The 'exclusion fails at 12.7' control in upper_bound.py (lemma) is hard-coded; the real control is tail_infinity.py (2 c1 y - m2 = 0.2514 < M = 0.3518).
- To reproduce the N=300000 result set A3_NTAU=300000 and A3_SNEG=12.926341700473371443327716103127603.

- (2026-12-14, second pass) Corrections applied and re-run: width 1.001e-27 -> 4.26e-31 (I11-I13). The earlier "stop rule" statement that gains were limited by the tail bound is superseded: the limit was the radius list. The remaining limit is now the h-sign gap on the exclusion side (9.66e-31) and the Krawczyk failure at sneg + 5.5e-31. Old outputs kept (lower_krawczyk_R1_output.txt, runs/, runs/lower_krawczyk_R1_before_fix.json).
