# F13 / T2 result: C6, the max-min lattice in dimensions 4 and 5

Prereg: ../PREREG.md section T2 (fixed before code). Log: LOG.md (12 iterations: it01-it11 plus it07, all keep).
Notation: for a covolume-one lattice L, N(L) = squared minimum, L* = dual, mm(L) = min(N(L), N(L*)),
M_d = argmax of mm. Tiers: [C] hand proof, [B] exact or Arb certificate, [L] cited, [X] floating point.
No novelty claim. Producer = this track; not yet independently verified.

## Metric (one, prereg)
d = 5: (max mm found by search) - (best known candidate value) = 1.399999999999999 - 7/5 = **-1e-15, i.e. 0 to float
precision** (it04, 1000 starts). All candidate values (it01 float, it02 exact where marked):

| lattice | N | N* | mm |
|---|---|---|---|
| Bavard Lambda_5 (arXiv:1411.2142 eq. 53), isodual | 7/5 [B] | 7/5 [B] | **7/5** [B] |
| D5 / D5* | 8^{1/5} = 1.51572 / 4^{1/5} | 4^{1/5} / 8^{1/5} | 4^{1/5} = 1.31951 [B] |
| Bavard Lambda_5^0 (eq. 52), isodual | 1.30656 | 1.30656 | 1.30656 [X] |
| A5 / A5* | 1.39765 / 1.19247 | 1.19247 / 1.39765 | 1.19247 [X] |
| Z5 | 1 | 1 | 1 |
| other local maxima of mm found by search (not isodual, kissing 10/20) | | | 1.389362065439, 1.366923024933 [X] |

d = 4: D4 = sqrt2, A4/A4* = 1.19628, Z4 = 1.

## Statements obtained

S1 (d = 4) [C + L]. M_4 = D4, uniquely up to isometry, with mm(D4) = sqrt2.
Proof. For covolume one, mm(L) <= N(L) <= gamma_4 = sqrt2, and N(L) = gamma_4 holds only for L similar to D4
(Korkine-Zolotarev, [L], classical; not re-derived here). D4 is similar to its dual (explicit unimodular U with
D4 = 2 U D4* U^T, it02 [B]), so for normalised D4, N = N* = sqrt2 [B]. Hence max mm = sqrt2, attained only at D4.
Search agrees: 299/300 starts end at sqrt2 with shells (24, 24, 96, 24) for L and L* (it03 [X]).
d = 4 kill (a lattice better than D4 by > 1e-9): NOT triggered, and cannot be by S1.

S2 (d = 5, qualitative part of C6) [B + C]. max mm >= 7/5 > 4^{1/5} = mm(D5) = mm(D5*); so no maximiser is D5 or
D5* (the densest lattice, unique by [L] Korkine-Zolotarev, and its dual). Exact rational arithmetic: Lambda_5 has
det 1, N = N* = 7/5, kissing 20/20, is isodual (explicit U), |Aut| = 240 (it02). (7/5)^5 = 16807/3125 > 4.
A maximiser exists [C]: mm is continuous and {mm >= c > 0} is compact by Mahler's criterion.

S3 (d = 5, identification) [X search, B per point]. In 1000 random multistarts of a sequential-LP ascent of mm
(it04), the largest value is 7/5, reached by 456 starts; every one of these 456 end-points is EXACTLY isometric
to Bavard's Lambda_5 (it08, exact isometry search after rounding 5Q to integers). No value above 7/5 was found.
Conjecture supported, not proved: M_5 = Lambda_5 (unique up to isometry), max mm = 7/5. Corollary if true:
gamma_5^isod = 7/5 (Bavard 2014, Cor. 4.29 gives only gamma_5^isod >= 7/5; isodual lattices have mm = N, so
gamma_5^isod <= max mm). Literature cited as read: Bavard arXiv:1411.2142 pp. 3, 46-51 (lit/); Bavard 2007
(mu_{4,1} = 7/5 uniquely by Lambda_5 on the type V_{4,1}) is cited through Bavard 2014 only, NOT read.

S4 (physics link, prereg Tier X) [X]. For f_a(r^2) = e^{-pi a r^2} + a^{-d/2} e^{-pi r^2/a}, lattice energy
V_a(L) = sum_{L\0} e^{-pi a|x|^2} + sum_{L*\0} e^{-pi a|y|^2}. Multistart minimisation of V_a over covolume-one
lattices (it05, it06; 30 random + 4 seeds in d = 4, 24 random + 8 seeds in d = 5, at a = 40 and 80):
- d = 4: lowest V_a found = V_a(D4) to 4e-16 in F_a units, reached by 29/30 (a=40) and 30/30 (a=80) random starts.
- d = 5: lowest V_a found = V_a(Lambda_5) to 4e-16, reached by 18/24 (a=40) and 15/24 (a=80) random starts;
  competitors are the two non-isodual local structures (F_a 1.36264/1.37598 and 1.34005/1.35357) and D5/D5*
  (1.30118/1.31035), all higher energy.
- Rule O3 (shells of L and L*, it11): the minimiser matches D4 resp. Lambda_5 at both scales (counts identical,
  norms within 5e-9 relative). Finite-difference Hessian (it07): D4 and Lambda_5 are nondegenerate local minima of
  V_a at a = 40, 80; D5, D5*, A4, A5, Lambda_5^0 are saddles.
Physics kill (ground state at a = 80 differs from M_d): NOT triggered in d = 4 or d = 5.

## Controls
- Positive control d = 3 (it09): 100/100 starts end at (1+sqrt2)/2 (mcc), the certified value of F12-H1.
- Planted faults (it10): (a) ascent without the dual constraint reaches gamma_5 = 8^{1/5} (D5) in 19/20 starts,
  so the ascent is not capped at 7/5 by construction; (b) Lambda_5 with one entry changed is rejected by the exact
  checker (det 136/125, no isometry).

## Kill status
d = 4 kill: not triggered (excluded by S1). Physics-link kill: not triggered for d = 4 and d = 5 (a = 40, 80).
C6 as prereg-stated for d = 4, 5 survives: d = 4 proved (S1, given [L]); d = 5 "neither D5 nor D5*" proved (S2);
"M_5 = Lambda_5" and the physics link are [X] only.

## Not shown
- No certified upper bound max mm <= 7/5 in d = 5 (only the Hermite bound 8^{1/5}); M_5 = Lambda_5 is [X].
- Global minimality of the ground state of V_a is [X] (finite multistart, lattices only, two values of a, u = 1);
  no statement for non-lattice configurations, for other a, or for the a-range where M_d is the ground state.
- Comparison with Conway-Sloane isodual lattices and Berge-Martinet dual-extreme lattices: NOT done from the
  sources (not read; LIT_REVIEW lists them as zbMATH records only). Literature after Bavard 2014 on gamma_5^isod
  not searched, so the S3 corollary may be known.
- Search is Python/numpy sequential LP, not the Rust crate (deviation O1). Hessians are finite differences, not
  certified. d = 6, 7 untouched.
- Operational incident: two physics runs were killed by memory exhaustion in a first session; resumed with a
  guard (physics.py M0_GUARD, ulimit -v 8 GB). Rows before/after the guard are identified in LOG.md it05.

## Reproduction (from this directory; NP = /mnt/data/xdev-cache/venv-jax-uv/bin/python -I, prefix
`taskset -c 2,3 nice -n 10`)
```
$NP it01_candidates.py > it01_output.txt
$NP it02_exact.py > it02_output.txt
$NP search.py 4 300 41 it03_d4 ; $NP analyze.py it03_d4 4 > it03_output.txt
$NP search.py 5 1000 51 it04_d5 ; $NP analyze.py it04_d5 5 5 Lambda5 > it04_output.txt      # ~20 min
$NP it08_cluster_exact.py > it08_output.txt
$NP search.py 3 100 31 it09_d3_control ; $NP analyze.py it09_d3_control 3 > it09_output.txt
$NP it10_controls.py > it10_output.txt
for a in 40 80; do (ulimit -v 8000000; $NP physics.py 4 $a 30 4$a it05_phys_d4_a$a scratch/seeds_d4.npy); done
for a in 40 80; do (ulimit -v 8000000; $NP physics.py 5 $a 24 5$a it06_phys_d5_a$a scratch/seeds_d5.npy); done
$NP it07_hessian.py > it07_output.txt
$NP it11_identify.py > it11_output.txt
```
(seeds_d4.npy = D4, A4, A4*, D4*; seeds_d5.npy = Lambda_5, the two other it04 local maxima, D5, D5*, A5, A5*,
Lambda_5^0; how they were written is not scripted - regenerate from common.py gram_* and it04 end-points.)
