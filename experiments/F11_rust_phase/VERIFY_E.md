# F11 Stage E: independent verification (verifier != producer), written incrementally 2026-12-15

Scope: PREREG.md Stage E, LOG_E.md, RESULT_E.md, rust/frustopt/src/phase.rs, src/bin/phase_e.rs, lib.rs.
Independent tools: my own Python (numpy 2.3.5, system python3) and mpmath 1.4.1 / python-flint 0.9.0 (venv-arb),
written from scratch without importing the producer's scripts. Scratch: /home/xavkal/.claude/jobs/f03577c1/tmp/f11_ve/.
CPU: taskset -c 2,3 nice -n 10.

## V1. cargo test
- `cargo test` (debug): 15 passed, 0 failed. `cargo test --release`: 15 passed, 0 failed. Matches LOG_E E1-1.
- git: tracked diff under rust/ is one line in lib.rs (`pub mod phase`); phase.rs and src/bin/ are untracked new files.

## V2. Energies of the reported lattices, recomputed independently (mpmath, 40 digits)
Script f11_ve/mp_energies.py (own Gram matrices FCC = 2^{-1/3}<(1,1,0),(1,0,1),(0,1,1)>, BCC = 4^{-1/3}<(1,1,-1),...>,
mcc = BCT(sqrt2, 2); V = sum_{n != 0} e^{-pi a nGn} + sum_{n != 0} e^{-pi a nG^{-1}n}, box |n_i| <= 6, checked against
|n_i| <= 8 at a < 3: identical to 25 digits), at 13 values a in {1, 2, 3, 6, 9, 10, 10.7, 10.8, 12, 16, 24, 30, 40}.
- Producer runs/ref.jsonl vs verifier, 39 (a, lattice) pairs: max relative difference 3.42e-14 on V (worst FCC at a = 30),
  2.9e-16 on E. Matches the producer's claim (3.42e-14 on V). Kill E (1e-10) NOT triggered: CONFIRMED.
- The phase-table V_best values of RESULT_E section 3 at a = 1, 2, 3, 6, 9, 10, 12, 16, 24, 30, 40 agree with these to the
  printed 11 digits (spot-read).
- Poisson/constant handling checked by a route the producer did not use: direct-space float sum of f_a over L \ {0}
  (no Poisson, |n_i| <= 22) at a = 1, 2, 3, 6 for FCC, BCC, mcc agrees with the verifier's E = C + V to <= 4.8e-16 relative
  (f11_ve/direct_E.py). So C = 1 - a^{-3/2} and the dual evaluation are right.

## V3. Metric E (a_c), recomputed independently
mpmath findroot of D(a) = V_a(FCC) - V_a(mcc) at 45 digits (f11_ve/ac_and_direct.py):
a_c(verifier) = 10.744520942759142301415210015779626, |a_c(verifier) - certified F9-H2 value| = 3.7e-41.
|a_c(Rust) - a_c(verifier)| = 1.783e-13. D'(a_c) = 8.01e-19 (producer: 8e-19). Metric E = 1.78e-13, target 1e-9: CONFIRMED.

## V4. Controls E, re-run
- `phase_e controls` with the producer's seed (200, 20261215): output byte-identical to runs/controls.jsonl (deterministic).
- Second seed (300 starts, seed 4242, f11_ve/ctl_seed2.jsonl): single Gaussian best = BCC at alpha = 0.25, 0.5, 0.8 and FCC at
  alpha = 1.25, 2, 4, 8; second cubic local minimum at 0.8 (42/300) and 1.25 (43/300); a = 1: only FCC (155) and BCC (145),
  equal V; mirror at a = 2, 12, 16, 30: same best lattice. All as reported.
- Single-Gaussian V values of the control (alpha = 0.25, 0.5, 0.8, 1.25, 8; BCC and FCC) recomputed in mpmath (alpha < 1 via
  Poisson on L*): agree to all 11 printed digits.
- Weakness of the mirror control as written in RESULT_E: "E_{1/a} = a^{3/2} E_a to all printed digits" is nearly vacuous for
  a >= 12 because E is dominated by the constant (e.g. a = 16: both sides print 63.0). The informative check is on V; I did it:
  V_{1/a}(best) = a^{3/2} V_a(best) holds at a = 12 (1.147109e-17), 16 (4.561832e-24), 30 (1.026511e-46) to the 7 printed digits.
  Not an error, but the RESULT sentence should cite V, not E. [minor]
- `phase_e ac` re-run: identical bracket [10.7445209427589603, 10.7445209427589656], sign scan 386 positive, one change at 10.75.

## V5. The 28 BCT ground states of E3, recomputed (mpmath, 30 digits; f11_ve/bct_mp.py, bct_mp.jsonl)
For each of the 28 "other" ground states in runs/family_v2.jsonl:
- V of the producer's Gram matrix recomputed in mpmath: max relative difference 5.3e-14.
- Own 1D optimisation along the Bain path BCT(A, 4/A^2) (findroot of dV/d(c/a), mpmath): the stationary c/a agrees with the
  producer's c/a to all 12 printed digits in all 28 cases, and V at that point equals the producer's V.
- Margins over FCC, BCC, mcc recomputed in mpmath: identical to RESULT_E to the printed 4-5 digits; all positive. Smallest
  margins: over FCC 3.07e-4 (a = 12, u = 0.9), over BCC 2.90e-3 (a = 12, u = 1.1), over mcc 3.97e-4 (a = 40, u = 1.05).
  These small margins are far above the float error (~1e-14), so the ordering "BCT below FCC, BCC, mcc" at these 28 grid
  points is robust at Tier X.
- Code review note: the minimiser (phase.rs `minimize`) sets `converged = true` at a critical point whose Hessian still has a
  negative eigenvalue when the 4 escapes are used up or no escape step lowers V; such saddles enter the phase list. The
  analysis scripts (analyze_e.py `lmin`, bct_id.py) filter on Hessian positivity, so no table is affected; one saddle (FCC at
  a = 13.76, seeded start, 0 random hits) appears as "saddles kept" in runs/table_fine.md, as expected just above a_s. [minor]

## V6. Independent global search (own code, own starts, own optimiser)
Code f11_ve/mysearch.py (numpy, from scratch): objective ln V(G) with V = sum_{n != 0} e^{-pi a nGn} + u sum_{n != 0} e^{-pi a nG^{-1}n}
(log-sum-exp, enumeration box sized from the smallest Gram eigenvalue, relative cut e^{-60}); parameters = Cholesky factor
of G with det 1 (5 coordinates, not the producer's Sym_0 exponential chart); analytic gradient; BFGS with Armijo backtracking,
basis re-reduction between BFGS runs, Newton polish with a finite-difference Hessian; classification by the first norm
shells (FCC 12/6, BCC 8/6, mcc 8 at 1+1/sqrt2 then 4 at sqrt2, BCT(A, 4/A^2) solved from the shells), strict local
minimum = smallest Hessian eigenvalue > 0. Start distributions differ from both of the producer's: half are bases with
i.i.d. N(0,1) entries (arbitrarily skewed lattices, no box restriction), half are exp(S) with S symmetric traceless, entries
N(0, 0.8^2). Seeds 101-120, 501-537. Results f11_ve/searchA.jsonl, searchB.jsonl (+ searchB_oldcode.jsonl for a = 12,
u = 0.1 and 0.5, run before a stall fix of the optimiser; same code otherwise). Summary by f11_ve/summ.py.

f_a (u = 1), 600 starts each, a in {1.5, 2, 4, 6, 8, 9.5, 10, 10.3, 10.74, 10.76, 11, 12, 13, 13.7, 14, 16, 20, 24, 30, 40}:
- Strict local minima found: only FCC and BCC (tied V) for a <= 9.5; FCC, BCC, mcc at 10, 10.3, 10.74, 10.76, 11, 12, 13;
  only mcc at 13.7 (FCC/BCC basins too small to hit; the producer saw them there only from the seeds, 0 random hits),
  14, 16, 20, 24, 30, 40. Ground state FCC/BCC at a <= 10.74, mcc at a >= 10.76: consistent with a_c = 10.7445.
- Every best V equals the producer's table value to the 11 printed digits (e.g. a = 10.74: FCC/BCC 3.2813355643e-17 vs mcc
  3.2817038273e-17; a = 10.76: mcc 3.0419903684e-17 below FCC/BCC 3.0431618096e-17).
- No lattice other than FCC, BCC, mcc, and no saddle-free point the producer missed. Non-converged starts of my optimiser:
  5/600 at a = 1.5, 1/600 at a = 2 and 6, 0 elsewhere (my optimiser's limitation, not a missed minimum: those starts were
  dropped, not classified).

f_{a,w} family (u = w a^{3/2}), 300 starts each, the producer's grid points a in {12, 16, 24, 40} x u in {0.1, 0.5, 0.9, 1.1,
2, 10} plus OFF-GRID points (a, u) = (40, 0.03), (40, 30), (8, 0.5), (8, 0.9), (8, 2), (10, 0.9), (30, 0.3), (30, 3), (6, 0.5),
(60, 1), (60, 0.2), and single Gaussians (2, 0), (40, 0):
- At all 22 grid points I re-ran, the ground state is the same as in RESULT_E section 4: FCC at (12, 0.1), (12, 0.5),
  (16, 0.1), (16, 0.5), (24, 0.1); BCC at (12, 2), (12, 10), (16, 2), (16, 10), (24, 10); BCT at the other 12, with c/a
  equal to the producer's to <= 6e-10 (my c/a is read from norm shells rounded to 1e-9) and the same V to 11 digits.
- At (12, 0.9) and (12, 1.1) I also find the coexisting FCC and BCC local minima reported by the producer (e.g. (12, 0.9):
  BCT 2.5992619652e-19, FCC 2.6000591120e-19, BCC 2.8293040152e-19).
- Off-grid: (8, 0.5) FCC, (8, 0.9) FCC (+BCC), (8, 2) BCC, (10, 0.9) FCC (+BCC), (6, 0.5) FCC (+BCC): no BCT below a = 12,
  consistent with "none at a = 2, 6". BCT ground states at (30, 0.3) c/a 1.2498, (30, 3) 1.1366, (40, 0.03) 1.3123,
  (40, 30) 1.0811, (60, 0.2) 1.2209; (60, 1) mcc only (extends E2 to a = 60).
- Single Gaussian e^{-pi alpha r^2}: FCC at alpha = 2 and 40.
- No lattice other than FCC, BCC, BCT (incl. mcc) was found anywhere (no orthorhombic, monoclinic, hexagonal or other
  shell pattern). The search, like the producer's, is restricted to Bravais lattices.

Wording issue found by the off-grid points [overclaim, minor]: RESULT_E and the producer summary say the BCT window is
"u in [0.1, 10] at a = 40" (and [0.5, 2] at 24, [0.8, 1.25] at 16, [0.9, 1.1] at 12). These are only the grid points where BCT
was seen. At a = 40 BCT is already the ground state at u = 0.03 and u = 30 (and 0.1, 10 are the grid end points), so
[0.1, 10] is an inner bound, not the window. The text should say "at least [0.1, 10] (grid end points)" or "BCT at every
grid point with 0 < u, u != 1" for a = 40. Same caution for the other a: the true windows lie between grid points.

## V7. Other checks of the write-up
- Transition brackets (9.86, 9.88] and (13.74, 13.76] contain the certified a_h = 9.86103 and a_s = 13.74790: correct.
- Duality V_{a,1/u}(L*) = V_{a,u}(L)/u: rederived by hand (V = (theta_L(a) - 1) + u (theta_{L*}(a) - 1)); correct. The
  c/a(u) x c/a(1/u) = sqrt2 products follow, and my mpmath c/a values satisfy them (e.g. a = 40: 1.26696164998 x
  1.11622444326 = 1.41421356237).
- Hessian spectra at reciprocal u (e.g. a = 16, u = 0.8 and 1.25) are identical, as the duality requires.
- Kill E: not triggered (V2). Metric E: confirmed (V3).
- Tier labels: all numbers are correctly marked [X]; nothing in RESULT_E claims a certificate or novelty.
- Observation-E claim (F9-H2 single-hit minima not reproduced): my 600-start searches at a = 6, 10, 12, 24, 30 also find no
  minimum other than FCC/BCC/mcc, so I agree they were probably not true minima, at Tier X.

## Verdict
ACCEPT WITH NOTES. Metric E (1.78e-13), kill E (not triggered; 3.4e-14 relative on V), controls, the f_a phase diagram and
the 28 BCT ground states of E3 are all reproduced by independent code (mpmath energies, own Bain-path optimisation, own
multistart with different starts and optimiser). Notes to fix in RESULT_E before reuse: (1) the BCT u-windows are grid-limited
inner bounds (a = 40 already BCT at u = 0.03 and 30); (2) the mirror control should be stated on V, not on E (E is dominated
by the constant); (3) minimize() can label a saddle "converged" (filtered downstream, no table affected).
Nothing committed, nothing deleted.
