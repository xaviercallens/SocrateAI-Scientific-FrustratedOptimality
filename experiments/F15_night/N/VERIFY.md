# F15-N verification (independent adversarial verifier, 2026-12-15)

Verdict: ACCEPT WITH NOTES. The kill result stands: nothing below mcc was found, and every certified gap
reproduces. But the N3 metric is mislabelled, and so is the descriptive part of the headline. The "lowest non-lattice
local minima" are not local minima. They are configurations that stopped partway down a slope that ends at a
lattice (FCC, and then on towards mcc). The certified numbers are correct as energies of those exact
configurations. They are not energies of non-lattice minima.

All verifier code and outputs are in `verify/`. I did not edit any producer file. Side effect: `v_newton.py`
wrote three pickled Hessians (`*.hess.pkl`) into the N/ root, not into verify/. They are small and are inputs for
`v_descend*.py`.

## 1. What I re-ran or checked independently

| # | Check | Code | Result | Tier of my check |
|---|---|---|---|---|
| V1 | All 21 N3 gaps, from the exact refined JSON files | `verify/v_energy.py` (new mpmath code, own enumeration, own mcc theta; no producer import) | All 21 gap_rel values agree with `it11_cert_output.jsonl` to all printed digits (at least 17 significant). Headline: 0.38741191314855526419, gap 2.7614190303433771021e-26. Output: `v_energy_all.jsonl` | [X] high precision (dps 60/75/100), agrees with [B] |
| V2 | The [C] energy formula (Poisson on the wide Gaussian, 1/k normalisation, the self term) | `verify/v_direct.py`: direct real-space sum of f_a, no Poisson | Non-lattice k = 2 configuration at a = 4: Poisson m = direct m, relative difference 5.4e-35 | [X] |
| V3 | cert_config tail bound under stress (planted fault: truncation radius cut) | `cert_config.py ... R2` | R2 = 1.3: the ball widens to 0.39 +- 0.60 and still contains the true value (correct behaviour). R2 = 0.8 and 1.0: crash (`NoneType`, no points enumerated), so it fails loudly, not silently | - |
| V4 | Sensitivity (planted fault: mcc supercell k = 4 with one point moved by about 1e-6) | cert_config and V1 code | gap_rel 3.2e10 (a = 16) and 8.8e45 (a = 40); both codes agree. This confirms the producer's point that the landscape near mcc is extremely stiff | [B] / [X] |
| V5 | Search table `it06_search_table.md` | `analyze.py` re-run | Identical output. 200 distinct start indices (0..199) for every k, no error records. Smallest raw gap over all 4200 (start, a) records: -3.8e-14 (float noise at mcc). Nothing below mcc | [X] |
| V6 | N1 phonons, producer code re-run | `phonon.py 16 16`, `phonon.py 40 16`, `PHONON_PREC=1100 it09_phonon_gamma.py 40` | Identical to the producer outputs (4095/4095 positive; Schur minimum 810.94609 at a = 16, 1.488e4 at a = 40; 240/240 positive near Gamma at a = 40). `phonon_rerun.jsonl`, `it09_rerun_a40.txt` | [B] at the sampled q |
| V7 | N1 phonons, independent method | `verify/v_phonon_real.py`: D(q) fully in real space (both Gaussians, 76 836 lattice points, no Poisson), eigenvalues by mpmath | a = 16: at the producer's worst grid point m3/m2 / e^{-pi a N} = 810.946092 (producer 810.94609). Eight wave vectors (4 grid, 3 off grid, 1 near Gamma): all three eigenvalues positive. Off-grid q = (1/32, 0, 0) gives 151.45, below the grid minimum, as the q^2 law predicts | [X] |
| V8 | Enumeration boxes of phonon.py | float scan | No dual vector with abs(xi - q)^2 < 6 is outside the box at any grid q; no real-space vector with abs(l)^2 < 9 is outside BOX = 5 | [X] |
| V9 | Planted faults in N1 | `verify/plant_phonon_sc.py` (simple cubic instead of mcc), `plant_phonon_sign.py` and `plant_it09_sign.py` (sign of the narrow part flipped) | Simple cubic: 36 of 63 grid points certified negative, so the test can detect instability. Sign flip: the 4^3 grid away from Gamma still shows 63/63 positive. Near Gamma, 60/60 are negative at eps <= 1e-3. So the grid part of N1 barely depends on the narrow Gaussian: there the wide-Gaussian terms e^{-pi a abs(xi - q)^2} dominate. All the delicate content of N1 is in the near-Gamma samples | - |

## 2. Main finding: the "best non-lattice local minima" are not minima

Method (`verify/v_hessian.py`, `v_newton.py`, `v_descend.py`, `v_descend_sf.py`, all mpmath, [X]). Parameters: the 9
entries of B (rescaled to density one inside the energy) plus the fractional positions of points 1..k-1. Point 0
is fixed. We expect 4 zero modes (3 rotations, 1 scale). The gradient and Hessian come from central differences at
60-100 digits. Then: a Newton step on the non-zero modes, and a descent with a fixed Hessian preconditioner and a
backtracking line search. For k = 2 the configuration is a lattice exactly when 2c is in Z^3, where c is the second point.

| Configuration | Producer label | What I find |
|---|---|---|
| refined/k2_a16.0.json, gap_rel 0.4953 | non-lattice local minimum | Not stationary. Largest gradient component 6.8 m. Hessian: 4 zero modes and 8 positive. Newton decrement 0.61 m. A tenth of the Newton step already lowers m by 11.4 %. The descent drives c to (1, 1/2, 1/2): 2c goes to Z^3, so the configuration becomes a lattice. gap_rel falls to 0.2023 after 23 steps, near FCC = 0.20190 (Arb, cert_config). `v_hessian_a16.jsonl`, `v_newton.jsonl` (line 1), `v_descend_k2_a16.jsonl` |
| refined/k4_a16.0.json, gap_rel 0.3874 (the headline N3 value) | lowest non-lattice local minimum | First, it is a k = 2 structure. Points 0, t, c, c + t with t = (1/2, 0, 1/2) exactly, up to 9.2e-11 and 5.6e-20. The k = 2 rebuild (`verify/k4_a16_as_k2.json`, `v_reduce_k4.py`) has gap_rel 0.38741191293 [B, cert_config], equal to the k = 4 value to 2e-10. Second, it is not stationary. Gradient 10.2 m, Newton decrement 0.34 m. The descent drives c to (3/2, 1/2, 0), so 2c goes to Z^3 (a lattice). gap_rel falls 0.387 -> 0.210 (1 step) -> 0.20075 (23 steps), with 2c within 7e-5 of Z^3. That is below FCC and still falling, along the lattice path towards mcc. `v_newton_k4red.jsonl`, `v_descend_k4red_a16.jsonl` |
| refined/k2_a40.0.json, gap_rel 13.94 | lowest non-lattice at a = 40 | A saddle, not a minimum. The Hessian has the eigenvalue -64.6 m. Gradient 21 m. Its internal coordinate (0.9604745005590701) is bit-identical to the a = 16 one, so the a = 40 polish did not move it. The saddle-free descent drives 2c to Z^3 and gap_rel falls 13.94 -> 5.0 (1 step) -> 2.81 (25 steps). That is already below FCC at a = 40 (3.0052, Arb). `v_newton.jsonl` (line 2), `v_descend_k2_a40.jsonl` |
| refined/k3_a16.0.json, gap_rel 6.408 | best non-lattice k = 3 | A saddle. The Hessian has the eigenvalue -14.9 m. Gradient 5.3 m. A tenth of the Newton step lowers m by 30.7 %, and a step of 0.1 along the negative mode lowers it by 11.4 %. `v_newton_more.jsonl` (line 1) |

Consequences:
- The N3 metric "certified lowest gap E(best non-mcc) - E(mcc) among non-lattice local minima found" is a correct
  [B] value at an exact configuration. That configuration is not a local minimum, and it is not genuinely 4-point.
  The labels "local minimum" and "k = 4" should go. The producer's own section 6 says the certificates "do not
  certify that these are local minima". The headline and section 4 still call them "the best real non-lattice local
  minima".
- These claims are not supported: "the best real non-lattice local minima are close-packed (12 neighbours) layered
  structures with one free internal coordinate"; "dmin2 up to 1.2113 beats mcc"; and "the penalty grows with a" (as a
  property of minima). They describe points on the path from FCC-like stackings to FCC. Section 4's explanation of
  the a-dependence (e^{pi a (1.2071 - qmin2)}) is about configurations that were not re-optimised at each a. At
  a = 40 the internal coordinate was not optimised at all.
- The search is weaker than stated, also for k <= 4. The stage-B polish stalls at non-stationary points. So the
  "non-lattice ends" column of the search table counts stalls, not minima. At k = 2 the search's own best (0.495) is
  worse than a k = 2 structure (0.387) that turned up only as a doubled cell at k = 4. Neither of them is a minimum.
- The kill conclusion is NOT affected. Every descent I ran goes down to a lattice (FCC, then towards mcc), never
  below mcc. No configuration was found below mcc.
- I checked 4 of the 21 refined configurations this way: k2_a16, k4_a16, k2_a40 and k3_a16. None is a local
  minimum, and two of them are saddles. I started a fifth check (k4_a24), then stopped it unfinished to free the
  shared cores. I expect the other 17 to behave the same way, but I did not show it.

## 3. Other findings (smaller)

- "Ten classic non-Bravais structures": three of the ten are Bravais or end as Bravais at every a. Simple hexagonal
  AA is a lattice. "sc with 2x1x1 shift" and "ABC stacking of square layers" have lattice = True at all a
  (it07_output.txt). Seven are genuinely non-Bravais. Also, wurtzite at a = 24 and 40 ends at dmin2 = 0.73 with
  gaps of 1e16 and 1e27, which is a failed polish, not a relaxed structure. The classic-structure test is weak at
  a = 24 and 40.
- Headline sentence: "None comes near: where they stay non-lattice, their relative gaps are 17 or more at a = 16."
  The 17 applies only to the classic structures. The decorated sets the same sentence lists reach 2.795 (k = 2) and
  6.393 (k = 3) at a = 16.
- "Largest tropical value min(dmin2, qmin2) in any non-lattice configuration: 1.1733." Over all search records
  classified non-lattice (tolerance 1e-4), the maximum at a = 16 is 1.1999 (k = 4, start 0, an unconverged approach
  to mcc). The 1.1733 holds only after excluding such records. Given section 2, these tau values belong to
  non-stationary configurations.
- N1: the 16^3 grid points are [B]. V9 shows that, away from Gamma, the grid is insensitive even to a sign error in
  the narrow part. So the grid adds little evidence on its own. The near-Gamma samples carry the real content. The
  continuum of q and the strain-phonon coupling stay uncertified, as the producer says.
- The prereg memory guard is ulimit -v 8000000; the task used 4000000. No effect on results.

## 4. Tier audit

| Claim | Producer tier | Verdict |
|---|---|---|
| N1 positivity at 4095 + 240 sampled q, three a | [B] at samples | Confirmed (re-run, plus an independent real-space check at a = 16). Correctly limited to the samples |
| Poisson energy formula | [C, sketch] | Confirmed numerically (V2, 5e-35). The written sketch is correct |
| Strain/phonon reduction | [C, sketch] | Not checked. It stays a sketch |
| 21 certified gaps, all positive | [B] | Confirmed numerically by independent code. Correct as values at exact configurations |
| "lowest non-lattice local minimum", "best real non-lattice local minima are layered 12-coordinated..." | headline / section 4 | Overclaim. These are not minima (section 2). Should be "lowest energy among the stalled non-lattice end points of the search; these slide to a lattice under further descent" |
| No configuration below mcc in the search | [X] | Confirmed (V5 and section 2) |
| Kill not fired | - | Confirmed |

## 5. Headline I can endorse

At density one and a = 16, 24, 40, the search for periodic configurations with k = 2..8 points per cell found
nothing below mcc [X]. It used 200 starts per k; at a = 24 and 40 these continue the a = 16 runs. The search is
reasonable for k <= 4 and weak for k >= 5. Its local polish also stalls before convergence, so its non-lattice end
points are not minima. The lowest stalled non-lattice end point has a certified gap of 2.7614190303433771021e-26
(relative 0.38741191314855526419) at a = 16 [B, value at one exact configuration]. It is really a 2-point structure,
and further descent takes it to a lattice (through FCC towards mcc) [X]. Independent mpmath code reproduces all 21
certified gaps. The phonon positivity of mcc holds at all 4095 + 240 sampled wave vectors for each a [B, re-run], and
an independent real-space computation agrees [X]. None of this proves that mcc is the periodic ground state.

## 6. Reproduction (from N/; prefix taskset -c 2,3 nice -n 10, ulimit -v 4000000; ARB = venv-arb python)

- `$ARB verify/v_energy.py A refined/kK_aA.0.json DPS` (DPS 60/75/100 for a = 16/24/40) -> `verify/v_energy_all.jsonl`
- `$ARB verify/v_direct.py 4 refined/k2_a16.0.json 40`
- `$ARB verify/v_reduce_k4.py refined/k4_a16.0.json verify/k4_a16_as_k2.json` and `$ARB cert_config.py 16 verify/k4_a16_as_k2.json`
- `$ARB verify/v_hessian.py 16 refined/k2_a16.0.json 60`, `$ARB verify/v_newton.py 16|40 FILE 60|100` (writes FILE.aA.hess.pkl in cwd)
- `$ARB verify/v_descend.py 16 FILE 60 PKL 40 OUT.json`, `$ARB verify/v_descend_sf.py 40 refined/k2_a40.0.json 100 k2_a40.0.json.a40.hess.pkl 25 OUT.json`
- `$ARB verify/v_phonon_real.py 16 50`; `$ARB phonon.py 16 16`; `$ARB phonon.py 40 16`; `PHONON_PREC=1100 $ARB it09_phonon_gamma.py 40`
- Planted: `$ARB verify/plant_phonon_sc.py 16 4`, `$ARB verify/plant_phonon_sign.py 16 4`, `cd verify; $ARB plant_it09_sign.py 16`;
  `$ARB cert_config.py 16 refined/k4_a16.0.json 1.3`; `$ARB cert_config.py 16|40 verify/plant_mcc4_perturbed.json`
