# F11 Stage E result (in progress, written incrementally)

Tiers: [X] floating point (this Rust code), [B] certified with Arb (F9-H2 values or arbtheta.py of F9-H2), [C] proved by hand, [L] cited.

## 1. Code (E1) [X]
rust/frustopt/src/phase.rs (library module, no new dependency) and rust/frustopt/src/bin/phase_e.rs (driver).
- Potential f(r^2) = sum_k w_k exp(-pi alpha_k r^2); energy E(L) = sum_{x != 0} f(|x|^2) = C + V(L). Terms with
  alpha < 1 are evaluated on the dual lattice (Poisson), which puts a lattice-independent constant
  C = sum w (alpha^{-3/2} - 1) aside; V is a sum over non-zero vectors only, relative truncation e^{-50}.
  For the PREREG object f_a: C = 1 - a^{-3/2}, V = T_a(L) - 2 (F9-H2 notation).
- Analytic gradient and Hessian of S -> V(exp(S) L), S symmetric traceless, in the Frobenius-orthonormal basis
  E1 (Bain) ... E5 of F9-H2; dual vectors move as exp(-S).
- Local minimiser: saddle-free Newton on ln V (eigen-decomposition of the 5x5 Hessian, |lambda| floor), backtracking
  line search, LLL after each step, escape along the most negative eigenvector when the gradient vanishes at a saddle;
  convergence |grad ln V| < 1e-11.
- Global multistart: uniform rejection sampling of the Minkowski-reduced root box of F8 DOMAIN.md (a, b, g12, g13, g23,
  c = N/D, side conditions) plus the three seeds FCC, BCC, mcc; local minima merged by their first 40 squared norms
  (relative tolerance 1e-6); names by comparison of the first 40 norms with FCC, BCC, mcc (1e-6) and the order of the
  automorphism group (point group incl. -1; tolerance 1e-7).
- Tests: cargo test --release, 15/15 (10 pre-existing + 5 new).

## 2. Controls E and metric E
Kill E: NOT triggered. Energies of FCC, BCC, mcc for f_a at a in {1, 1.327, 2, 3, 6, 9, 10, 10.7, 10.8, 12, 16, 24, 30, 40}
and single-Gaussian energies at alpha in {0.25, 0.5, 0.8, 1, 1.25, 2, 4} agree with Arb (F9-H2 arbtheta.py, 300 bits)
to 1.39e-15 relative on E and 3.42e-14 relative on the lattice part V (the harder test: V is as small as 2e-65 at a = 40)
[X against B]. Hessian spectra agree with the certified F9-H2 it05 Hessians to 1.46e-13 relative (table in
runs/compare_arb.txt).

**Metric E: |a_c(Rust) - a_c(Arb)| = 1.78e-13 (target 1e-9: met).** a_c(Rust) = 10.744520942758964 [X];
certified a_c = 10.74452094275914230141521001577962643713392... [B, F9-H2 Theorem B]. The residual is the float noise
floor of D (|D| ~ 1e-31 at the final bracket, slope D' ~ 8e-19).
FCC/BCC tie: V_a(FCC) = V_a(BCC) to <= 2.3e-16 relative at every tested a (self-duality of f_a and FCC* ~ BCC).

Controls by the global search (200 random reduced starts + 3 seeds each, runs/controls.jsonl) [X]:
- single Gaussian e^{-pi alpha r^2}: best lattice BCC at alpha = 0.25, 0.5, 0.8 and FCC at alpha = 1.25, 2, 4, 8
  (Luo-Wei regime). At alpha = 0.8 and 1.25 the other cubic lattice is a second local minimum (29/200, 22/200 starts).
- f_1 (a = 1): only two minima, FCC (100/200) and BCC (100/200), equal V (relative difference 1.1e-15) and identical Hessian
  spectra {0.6584 (x2), 5.0722 (x3)} x V: the exact FCC/BCC tie structure of the self-dual point.
- mirror a < 1: f_{1/a} through the generic code (its 1/a term is evaluated on L* by Poisson) gives the same best lattice
  as f_a at a = 2 (FCC/BCC), 12, 16, 30 (mcc), and E_{1/a} = a^{3/2} E_a to all printed digits. The phase diagram on
  [1/40, 1] is therefore the mirror image of the one on [1, 40] (exact, since f_{1/a} = a^{3/2} f_a [C]).

## 3. E2: phase diagram of f_a on [1, 40] (mirror [1/40, 1]) [X]
Runs: runs/scan_main.jsonl (a = 1..40 step 0.1, 391 values, 400 random reduced starts + seeds FCC, BCC, mcc each),
runs/scan_fine.jsonl (a = 9.5..14.5 step 0.02, 251 values, 300 starts each), runs/probe_gauss.jsonl (second start
distribution, 2000 starts at 10 values of a). 0 non-converged starts in all three runs; convergence |grad ln V| < 1e-11
(best points 1e-16..7e-13). Full tables: runs/table_main.md, runs/table_fine.md.

Transitions (bracketed by the grids; certified values from F9-H2 in the last column):

| event | Rust bracket (float) | F9-H2 certified value [B] |
|---|---|---|
| mcc becomes a strict local minimum (Bain eigenvalue changes sign) | (9.86, 9.88] | a_h = 9.861032025804360777... |
| ground state switches FCC/BCC -> mcc (bisection of D, metric E) | 10.744520942758964 | a_c = 10.744520942759142301... |
| FCC and BCC stop being local minima | (13.74, 13.76] | a_s = 13.747897304912488637... |

Phase table (condensed: integer a and the grid points around the transitions; V = E - (1 - a^{-3/2}) = T_a - 2 is the
lattice-dependent part, "margin" = (V_next local min - V_best)/V_best; "nan" = no other local minimum found; hits are
counts of the 400 random starts; Hessian eigenvalues in the Sym_0 coordinates divided by V):

| a | best (ground state found) | aut | V_best = E - C | E_best | margin to next local min (rel. to V_best) | next | Hessian eig / V of best | local minima found (hits of the random starts) | non-converged |
|---|---|---|---|---|---|---|---|---|---|
| 1 | BCC/FCC | 48 | 4.6307253237e-01 | 0.463072532368296 | nan | - | 0.6584, 0.6584, 5.072, 5.072, 5.072 | BCC/FCC 4.630725e-01 (400) | 0 |
| 2 | BCC/FCC | 48 | 9.1693580128e-03 | 0.655615967419507 | nan | - | 3.692, 3.692, 34.07, 34.07, 34.07 | BCC/FCC 9.169358e-03 (400) | 0 |
| 3 | BCC/FCC | 48 | 1.9265520270e-04 | 0.807742565472822 | nan | - | 7.962, 7.962, 87.64, 87.64, 87.64 | BCC/FCC 1.926552e-04 (400) | 0 |
| 4 | BCC/FCC | 48 | 4.1542725773e-06 | 0.875004154272577 | nan | - | 13.36, 13.36, 165.7, 165.7, 165.7 | BCC/FCC 4.154273e-06 (400) | 0 |
| 5 | BCC/FCC | 48 | 9.1013992567e-08 | 0.910557371914001 | nan | - | 19.12, 19.12, 268.5, 268.5, 268.5 | BCC/FCC 9.101399e-08 (400) | 0 |
| 6 | BCC/FCC | 48 | 2.0181721579e-09 | 0.931958620274195 | nan | - | 24.18, 24.18, 396.4, 396.4, 396.4 | BCC/FCC 2.018172e-09 (400) | 0 |
| 7 | BCC/FCC | 48 | 4.5210824330e-11 | 0.946005075329607 | nan | - | 27.68, 27.68, 549.9, 549.9, 549.9 | BCC/FCC 4.521082e-11 (400) | 0 |
| 8 | BCC/FCC | 48 | 1.0219129569e-12 | 0.955805826176863 | nan | - | 29.14, 29.14, 729, 729, 729 | BCC/FCC 1.021913e-12 (400) | 0 |
| 9 | BCC/FCC | 48 | 2.3280962609e-14 | 0.962962962962986 | nan | - | 28.38, 28.38, 933.8, 933.8, 933.8 | BCC/FCC 2.328096e-14 (400) | 0 |
| 9.8 | BCC/FCC | 48 | 1.1356196722e-15 | 0.967404256887759 | nan | - | 26.22, 26.22, 1116, 1116, 1116 | BCC/FCC 1.135620e-15 (400) | 0 |
| 9.9 | BCC/FCC | 48 | 7.7872659794e-16 | 0.967896882516984 | 1.9287e-02 | mcc | 25.86, 25.86, 1140, 1140, 1140 | BCC/FCC 7.787266e-16 (389); mcc 7.937456e-16 (11) | 0 |
| 10 | BCC/FCC | 48 | 5.3402686633e-16 | 0.968377223398317 | 1.7189e-02 | mcc | 25.47, 25.47, 1164, 1164, 1164 | BCC/FCC 5.340269e-16 (360); mcc 5.432062e-16 (40) | 0 |
| 10.7 | BCC/FCC | 48 | 3.8150881717e-17 | 0.971429072873096 | 1.1013e-03 | mcc | 22.27, 22.27, 1341, 1341, 1341 | BCC/FCC 3.815088e-17 (204); mcc 3.819290e-17 (196) | 0 |
| 10.8 | mcc | 16 | 2.6138149451e-17 | 0.971824971321751 | 1.3865e-03 | BCC/FCC | 5.269, 528.4, 528.4, 1569, 1569 | mcc 2.613815e-17 (189); BCC/FCC 2.617439e-17 (211) | 0 |
| 11 | mcc | 16 | 1.2242263942e-17 | 0.972589877765658 | 6.5283e-03 | BCC/FCC | 6.537, 548.9, 548.9, 1629, 1629 | mcc 1.224226e-17 (258); BCC/FCC 1.232219e-17 (142) | 0 |
| 12 | mcc | 16 | 2.7595157338e-19 | 0.975943738783766 | 3.5529e-02 | BCC/FCC | 13.62, 657.7, 657.7, 1945, 1945 | mcc 2.759516e-19 (351); BCC/FCC 2.857560e-19 (49) | 0 |
| 13 | mcc | 16 | 6.2207493894e-21 | 0.978665377068260 | 6.9797e-02 | BCC/FCC | 21.92, 776.5, 776.5, 2289, 2289 | mcc 6.220749e-21 (392); BCC/FCC 6.654942e-21 (8) | 0 |
| 13.7 | mcc | 16 | 4.3748411896e-22 | 0.980279444271595 | 9.6779e-02 | BCC/FCC | 28.43, 865.5, 865.5, 2546, 2546 | mcc 4.374841e-22 (400); BCC/FCC 4.798233e-22 (0) | 0 |
| 13.8 | mcc | 16 | 2.9940955628e-22 | 0.980493409345719 | nan | - | 29.41, 878.6, 878.6, 2584, 2584 | mcc 2.994096e-22 (400) | 0 |
| 14 | mcc | 16 | 1.4024026654e-22 | 0.980909911291970 | nan | - | 31.39, 905.2, 905.2, 2660, 2660 | mcc 1.402403e-22 (400) | 0 |
| 15 | mcc | 16 | 3.1616463292e-24 | 0.982786740683523 | nan | - | 42.04, 1044, 1044, 3060, 3060 | mcc 3.161646e-24 (400) | 0 |
| 16 | mcc | 16 | 7.1278629712e-26 | 0.984375000000000 | nan | - | 53.83, 1192, 1192, 3487, 3487 | mcc 7.127863e-26 (400) | 0 |
| 17 | mcc | 16 | 1.6069718349e-27 | 0.985733198527274 | nan | - | 66.77, 1351, 1351, 3943, 3943 | mcc 1.606972e-27 (400) | 0 |
| 18 | mcc | 16 | 3.6229194994e-29 | 0.986905429978027 | nan | - | 80.84, 1519, 1519, 4426, 4426 | mcc 3.622919e-29 (400) | 0 |
| 19 | mcc | 16 | 8.1678900683e-31 | 0.987925487691023 | nan | - | 96.05, 1697, 1697, 4937, 4937 | mcc 8.167890e-31 (400) | 0 |
| 20 | mcc | 16 | 1.8414566136e-32 | 0.988819660112501 | nan | - | 112.4, 1885, 1885, 5476, 5476 | mcc 1.841457e-32 (400) | 0 |
| 21 | mcc | 16 | 4.1515790371e-34 | 0.989608671893524 | nan | - | 129.9, 2083, 2083, 6043, 6043 | mcc 4.151579e-34 (400) | 0 |
| 22 | mcc | 16 | 9.3597713752e-36 | 0.990309058347472 | nan | - | 148.5, 2291, 2291, 6638, 6638 | mcc 9.359771e-36 (400) | 0 |
| 23 | mcc | 16 | 2.1101689520e-37 | 0.990934155910562 | nan | - | 168.2, 2508, 2508, 7260, 7260 | mcc 2.110169e-37 (400) | 0 |
| 24 | mcc | 16 | 4.7573953861e-39 | 0.991494827282003 | nan | - | 189.1, 2736, 2736, 7911, 7911 | mcc 4.757395e-39 (400) | 0 |
| 25 | mcc | 16 | 1.0725592213e-40 | 0.992000000000000 | nan | - | 211, 2973, 2973, 8590, 8590 | mcc 1.072559e-40 (400) | 0 |
| 26 | mcc | 16 | 2.4180948009e-42 | 0.992457071725454 | nan | - | 234.2, 3220, 3220, 9296, 9296 | mcc 2.418095e-42 (400) | 0 |
| 27 | mcc | 16 | 5.4516174099e-44 | 0.992872218898894 | nan | - | 258.4, 3478, 3478, 1.003e+04, 1.003e+04 | mcc 5.451617e-44 (400) | 0 |
| 28 | mcc | 16 | 1.2290722649e-45 | 0.993250634410550 | nan | - | 283.8, 3744, 3744, 1.079e+04, 1.079e+04 | mcc 1.229072e-45 (400) | 0 |
| 29 | mcc | 16 | 2.7709549714e-47 | 0.993596712476653 | nan | - | 310.3, 4021, 4021, 1.158e+04, 1.158e+04 | mcc 2.770955e-47 (400) | 0 |
| 30 | mcc | 16 | 6.2471440317e-49 | 0.993914193805498 | nan | - | 337.9, 4308, 4308, 1.24e+04, 1.24e+04 | mcc 6.247144e-49 (400) | 0 |
| 31 | mcc | 16 | 1.4084244957e-50 | 0.994206280579782 | nan | - | 366.7, 4605, 4605, 1.325e+04, 1.325e+04 | mcc 1.408424e-50 (400) | 0 |
| 32 | mcc | 16 | 3.1753062691e-52 | 0.994475728271980 | nan | - | 396.6, 4911, 4911, 1.412e+04, 1.412e+04 | mcc 3.175306e-52 (400) | 0 |
| 33 | mcc | 16 | 7.1587578430e-54 | 0.994724919516494 | nan | - | 427.6, 5227, 5227, 1.502e+04, 1.502e+04 | mcc 7.158758e-54 (400) | 0 |
| 34 | mcc | 16 | 1.6139486877e-55 | 0.994955923966397 | nan | - | 459.7, 5554, 5554, 1.595e+04, 1.595e+04 | mcc 1.613949e-55 (400) | 0 |
| 35 | mcc | 16 | 3.6386624938e-57 | 0.995170547115837 | nan | - | 493, 5890, 5890, 1.691e+04, 1.691e+04 | mcc 3.638662e-57 (400) | 0 |
| 36 | mcc | 16 | 8.2033988103e-59 | 0.995370370370370 | nan | - | 527.4, 6236, 6236, 1.79e+04, 1.79e+04 | mcc 8.203399e-59 (400) | 0 |
| 37 | mcc | 16 | 1.8494639763e-60 | 0.995556784126882 | nan | - | 563, 6591, 6591, 1.891e+04, 1.891e+04 | mcc 1.849464e-60 (400) | 0 |
| 38 | mcc | 16 | 4.1696339270e-62 | 0.995731015233401 | nan | - | 599.6, 6957, 6957, 1.995e+04, 1.995e+04 | mcc 4.169634e-62 (400) | 0 |
| 39 | mcc | 16 | 9.4004788999e-64 | 0.995894149902434 | nan | - | 637.4, 7333, 7333, 2.102e+04, 2.102e+04 | mcc 9.400479e-64 (400) | 0 |
| 40 | mcc | 16 | 2.1193468082e-65 | 0.996047152924789 | nan | - | 676.3, 7718, 7718, 2.212e+04, 2.212e+04 | mcc 2.119347e-65 (400) | 0 |

Plain-text description of the phases of f_a found [X]:
- 1 <= a < a_c (and 1/a_c < a <= 1): the ground state is FCC and, with exactly the same energy, BCC (FCC* is
  isometric to BCC and f_a is self-dual, so this tie is exact [C]). Both are strict local minima (Hessian spectrum:
  a doubly degenerate small eigenvalue and a triple one). For a <= 9.8 no other local minimum exists in the samples
  (400 starts per a split roughly evenly between FCC and BCC).
- a_h < a < a_s (about 9.86 to 13.75): three coexisting strict local minima, FCC, BCC (tied) and mcc. mcc is
  metastable below a_c and the ground state above; FCC/BCC are metastable on (a_c, a_s). The relative energy gaps are
  small near a_c (1.1e-4 at a = 10.74, 3.9e-4 at 10.76) and the basins are comparable (about half of the starts each).
  A first-order transition with coexistence, as in F9-H2's Bain-path picture.
- a > a_s up to 40: mcc (= BCT(sqrt2, 2), c/a = 2^(1/4), automorphism group of order 16, isodual) is the only local
  minimum found (400/400 starts at every a from 13.8 to 40, and 2000/2000 with the second start distribution at
  16, 24, 30, 40). Its Hessian spectrum has the structure 1 + 2 + 2 predicted by F9-H2 Lemma H.
- No phase other than FCC, BCC and mcc appears for the self-dual family f_a anywhere on [1, 40] (hence on [1/40, 40]).
- The single-hit local minima reported by F9-H2 Observation E (a = 6, 10, 12, 24, 30) are not reproduced with 2000
  starts from the same start distribution: they were probably not true minima (LOG_E E2-3).
- Size: at a >= 16 the lattice-dependent part V is below 1e-25 of E (E is dominated by the constant 1 - a^{-3/2}); the
  statement is about V, as in F9-H2.

## 4. E3: second family f_{a,w}(r^2) = e^{-pi a r^2} + w e^{-pi r^2/a} (exploration only) [X]
Grid: a in {2, 6, 12, 16, 24, 40}, w = u a^{-3/2} with u in {0, 0.1, 0.5, 0.8, 0.9, 0.95, 1.05, 1.1, 1.25, 2, 10}
(u = 1 is the self-dual f_a, excluded; u = 0 is the single Gaussian). 400 random starts + 3 seeds per point, 0
non-converged (runs/family_v2.jsonl). By Poisson, E = C + V with V(L) = (theta_L(a) - 1) + u (theta_{L*}(a) - 1), so
V_{a,1/u}(L*) = V_{a,u}(L)/u [C]: the phase at 1/u is the dual of the phase at u (seen below: FCC <-> BCC, and
c/a <-> sqrt2/(c/a) for BCT, checked to 10 digits on the 6 reciprocal pairs of the grid).

Ground state found at each grid point ("BCT x" = body-centred tetragonal with c/a = x, BCC c/a = 1, mcc 2^(1/4) =
1.18921, FCC sqrt2 = 1.41421; "(+...)" = other strict local minima found, higher):

| a \ u | 0 | 0.1 | 0.5 | 0.8 | 0.9 | 0.95 | 1.05 | 1.1 | 1.25 | 2 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 | FCC | FCC | FCC (+BCC) | FCC (+BCC) | FCC (+BCC) | FCC (+BCC) | BCC (+FCC) | BCC (+FCC) | BCC (+FCC) | BCC (+FCC) | BCC |
| 6 | FCC | FCC | FCC (+BCC) | FCC (+BCC) | FCC (+BCC) | FCC (+BCC) | BCC (+FCC) | BCC (+FCC) | BCC (+FCC) | BCC (+FCC) | BCC |
| 12 | FCC | FCC | FCC | FCC (+BCC) | BCT 1.2463 (+FCC,BCC) | BCT 1.2146 (+FCC,BCC) | BCT 1.1656 (+BCC,FCC) | BCT 1.1409 (+BCC,FCC) | BCC (+FCC) | BCC | BCC |
| 16 | FCC | FCC | FCC | BCT 1.2266 | BCT 1.2065 | BCT 1.1976 | BCT 1.1813 | BCT 1.1738 | BCT 1.1530 | BCC | BCC |
| 24 | FCC | FCC | BCT 1.2389 | BCT 1.2048 | BCT 1.1965 | BCT 1.1928 | BCT 1.1858 | BCT 1.1826 | BCT 1.1738 | BCT 1.1415 | BCC |
| 40 | FCC | BCT 1.2670 | BCT 1.2119 | BCT 1.1965 | BCT 1.1926 | BCT 1.1909 | BCT 1.1876 | BCT 1.1861 | BCT 1.1820 | BCT 1.1670 | BCT 1.1162 |

Answer to E3 [X]: yes. Breaking the self-duality (u != 1) at a >= 12 produces ground states that are neither FCC, BCC
nor mcc: body-centred tetragonal lattices BCT(A, C) with c/a strictly between 1 and sqrt2 and different from 2^(1/4),
varying continuously with u (c/a decreases from the FCC side to the BCC side as u grows) and converging to mcc as
u -> 1. In words: mcc is the u = 1 member of a one-parameter family of tetragonal ground states sitting on the Bain
path between FCC and BCC; the window of u where this family is the ground state widens with a (none found at a = 2, 6;
u in [0.9, 1.1] at a = 12; [0.8, 1.25] at a = 16; [0.5, 2] at a = 24; [0.1, 10] at a = 40). At a = 12 these BCT minima
coexist with FCC and BCC local minima (margin over FCC only 3.07e-4 at u = 0.9); at a >= 16 no other local minimum was
found. No phase other than FCC, BCC, BCT (incl. mcc) appeared anywhere on the grid; no lower-symmetry lattice was found
as a local minimum.
Whether the FCC -> BCT boundary is continuous or first order, and its exact location, are NOT determined by this coarse
grid (the a = 12 coexistence suggests first order there).

### New phases: Gram matrix, energy margins, Hessian spectrum (all 28 "other" ground states) [X]
Identification (bct_id.py): equal diagonal d, off-diagonal moduli {b, b, c} with c = |d - 2b| and A^2 C/4 = 1, all to
1e-8: then the Gram matrix is that of BCT(A, C) = {(sqrtA i, sqrtA j, sqrtC k): (i,j,k) in Z^3 u (Z+1/2)^3} with
A = 2(d - b), C = 4b. All 28 passed; all have an automorphism group of order 16 (D4h). Margins are relative to V of
the found minimum: (V_X - V)/V for X = FCC, BCC, mcc evaluated at this potential (FCC, BCC are saddles or local minima,
mcc is not critical when u != 1), and to the next local minimum found by the search ("-" = none found).

| a | u = w a^{3/2} | w | phase found | BCT? A, C | c/a | V | (V_FCC - V)/V | (V_BCC - V)/V | (V_mcc - V)/V | margin to next local min found | hits | Hessian eig / V | Gram matrix (row-major) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 12 | 0.9 | 0.0216506 | ground state | A = 1.3707004862, C = 2.1289960598 | 1.2462814916 | 2.5992619652e-19 | 3.0668e-04 | 8.8503e-02 | 8.5709e-03 | 3.0668e-04 (FCC) | 278 | 9.10158, 423.347, 920.539, 1927.85, 1927.85 | 1.217599258050, 0.532249014941, 0.532249014941, 0.532249014941, 1.217599258050, -0.153101228167, 0.532249014941, -0.153101228167, 1.217599258050 |
| 12 | 0.95 | 0.0228534 | ground state | A = 1.3944150800, C = 2.0571968453 | 1.2146240873 | 2.6852293898e-19 | 1.6230e-02 | 5.8916e-02 | 1.9732e-03 | 1.6230e-02 (FCC) | 329 | 12.6759, 548.168, 773.051, 1941.63, 1941.63 | 1.211506751322, -0.514299211326, 0.514299211326, -0.514299211326, 1.211506751322, 0.182908328670, 0.514299211326, 0.182908328670, 1.211506751322 |
| 12 | 1.05 | 0.0252591 | ground state | A = 1.4332719831, C = 1.9471650609 | 1.1655665579 | 2.8234666870e-19 | 5.7675e-02 | 1.7079e-02 | 1.7840e-03 | 1.7079e-02 (BCC) | 339 | 12.7683, 553.557, 767.093, 1941.98, 1941.98 | 1.203427256787, -0.486791265233, -0.486791265233, -0.486791265233, 1.203427256787, -0.229844726321, -0.486791265233, -0.229844726321, 1.203427256787 |
| 12 | 1.1 | 0.0264619 | ground state | A = 1.4538877074, C = 1.8923360461 | 1.1408635339 | 2.8774644538e-19 | 8.2571e-02 | 2.9021e-03 | 6.9600e-03 | 2.9021e-03 (BCC) | 301 | 10.0522, 448.618, 889.107, 1931.59, 1931.59 | 1.200027865237, -0.473084011523, 0.473084011523, -0.473084011523, 1.200027865237, 0.253859842190, 0.473084011523, 0.253859842190, 1.200027865237 |
| 16 | 0.8 | 0.0125 | ground state | A = 1.3853247809, C = 2.0842834750 | 1.2265989572 | 6.3084973317e-26 | 9.8321e-02 | 3.4609e-01 | 1.6895e-02 | - | 400 | 49.7156, 910.277, 1495.84, 3474.18, 3474.18 | 1.213733259206, -0.521070868747, -0.521070868747, -0.521070868747, 1.213733259206, -0.171591521712, -0.521070868747, -0.171591521712, 1.213733259206 |
| 16 | 0.9 | 0.0140625 | ground state | A = 1.4006545973, C = 2.0389092173 | 1.2065169264 | 6.7462839460e-26 | 1.4846e-01 | 2.6431e-01 | 3.7333e-03 | - | 400 | 52.9337, 1057.85, 1331.41, 3484.45, 3484.45 | 1.210054602969, -0.509727304330, -0.509727304330, -0.509727304330, 1.210054602969, -0.190599994309, -0.509727304330, -0.190599994309, 1.210054602969 |
| 16 | 0.95 | 0.0148437 | ground state | A = 1.4076119610, C = 2.0188037104 | 1.1975828632 | 6.9435342756e-26 | 1.7482e-01 | 2.3110e-01 | 8.8314e-04 | - | 400 | 53.6207, 1126.39, 1259.28, 3486.64, 3486.64 | 1.208506908087, 0.504700927590, -0.504700927590, 0.504700927590, 1.208506908087, 0.199105052906, -0.504700927590, 0.199105052906, 1.208506908087 |
| 16 | 1.05 | 0.0164063 | ground state | A = 1.4205212914, C = 1.9822777047 | 1.1812950236 | 7.3002266331e-26 | 2.2962e-01 | 1.7610e-01 | 7.9900e-04 | - | 400 | 53.6409, 1129.58, 1255.98, 3486.7, 3486.7 | 1.205830071845, 0.495569426163, -0.495569426163, 0.495569426163, 1.205830071845, 0.214691219518, -0.495569426163, 0.214691219518, 1.205830071845 |
| 16 | 1.1 | 0.0171875 | ground state | A = 1.4265850775, C = 1.9654619365 | 1.1737712839 | 7.4614714764e-26 | 2.5794e-01 | 1.5320e-01 | 3.0536e-03 | - | 400 | 53.0978, 1070.53, 1317.87, 3484.97, 3484.97 | 1.204658022872, -0.491365484123, 0.221927054626, -0.491365484123, 1.204658022872, 0.491365484123, 0.221927054626, 0.491365484123, 1.204658022872 |
| 16 | 1.25 | 0.0195312 | ground state | A = 1.4437047742, C = 1.9191247486 | 1.1529551318 | 7.8856216646e-26 | 3.4609e-01 | 9.8321e-02 | 1.6895e-02 | - | 400 | 49.7156, 910.277, 1495.84, 3474.18, 3474.18 | 1.201633574246, 0.479781187157, -0.479781187157, 0.479781187157, 1.201633574246, 0.242071199933, -0.479781187157, 0.242071199933, 1.201633574246 |
| 24 | 0.5 | 0.00425259 | ground state | A = 1.3761588585, C = 2.1121407286 | 1.2388740056 | 3.2212093904e-39 | 3.0717e-01 | 1.5834e+00 | 1.0767e-01 | - | 400 | 172.075, 1908.12, 3648.38, 7859.37, 7859.37 | 1.216114611387, 0.528035182153, 0.528035182153, 0.528035182153, 1.216114611387, -0.160044247081, 0.528035182153, -0.160044247081, 1.216114611387 |
| 24 | 0.8 | 0.00680414 | ground state | A = 1.4019665244, C = 2.0350950767 | 1.2048237776 | 4.2361175152e-39 | 5.8097e-01 | 9.6915e-01 | 1.0750e-02 | - | 400 | 187.326, 2462.25, 3018.04, 7905.68, 7905.68 | 1.209757031368, -0.192209493043, -0.508773769163, -0.192209493043, 1.209757031368, -0.508773769163, -0.508773769163, -0.508773769163, 1.209757031368 |
| 24 | 0.9 | 0.00765466 | ground state | A = 1.4084223205, C = 2.0164812732 | 1.1965494377 | 4.5087558285e-39 | 6.6920e-01 | 8.5155e-01 | 2.3886e-03 | - | 400 | 188.667, 2605.65, 2867.91, 7909.77, 7909.77 | 1.208331478556, 0.504120318299, -0.200090841957, 0.504120318299, 1.208331478556, 0.504120318299, -0.200090841957, 0.504120318299, 1.208331478556 |
| 24 | 0.95 | 0.00807991 | ground state | A = 1.4113917022, C = 2.0080053783 | 1.1927753516 | 4.6358379268e-39 | 7.1283e-01 | 8.0151e-01 | 5.6572e-04 | - | 400 | 188.96, 2672.22, 2799.87, 7910.66, 7910.66 | 1.207697195670, 0.502001344584, 0.203694506502, 0.502001344584, 1.207697195670, -0.502001344584, 0.203694506502, -0.502001344584, 1.207697195670 |
| 24 | 1.05 | 0.00893043 | ground state | A = 1.4169029364, C = 1.9924149450 | 1.1858229334 | 4.8738356501e-39 | 7.9925e-01 | 7.1490e-01 | 5.1184e-04 | - | 400 | 188.969, 2675.31, 2796.74, 7910.69, 7910.69 | 1.206555204426, -0.498103736250, -0.498103736250, -0.498103736250, 1.206555204426, -0.210347731925, -0.498103736250, -0.210347731925, 1.206555204426 |
| 24 | 1.1 | 0.00935569 | ground state | A = 1.4194726693, C = 1.9852075644 | 1.1826042712 | 4.9855217997e-39 | 8.4207e-01 | 6.7715e-01 | 1.9543e-03 | - | 400 | 188.737, 2617.99, 2855.22, 7909.98, 7909.98 | 1.206038225755, 0.496301891103, -0.496301891103, 0.496301891103, 1.206038225755, 0.213434443549, -0.496301891103, 0.213434443549, 1.206038225755 |
| 24 | 1.25 | 0.0106315 | ground state | A = 1.4265675857, C = 1.9655101356 | 1.1737928722 | 5.2951468940e-39 | 9.6915e-01 | 5.8097e-01 | 1.0750e-02 | - | 400 | 187.326, 2462.25, 3018.04, 7905.68, 7905.68 | 1.204661326756, 0.491377533892, 0.491377533892, 0.491377533892, 1.204661326756, -0.221906258972, 0.491377533892, -0.221906258972, 1.204661326756 |
| 24 | 2 | 0.0170103 | ground state | A = 1.4533205870, C = 1.8938132037 | 1.1415313873 | 6.4424187808e-39 | 1.5834e+00 | 3.0717e-01 | 1.0767e-01 | - | 400 | 172.075, 1908.12, 3648.38, 7859.37, 7859.37 | 1.200113594437, 0.473453300935, -0.473453300935, 0.473453300935, 1.200113594437, 0.253206992567, -0.473453300935, 0.253206992567, 1.200113594437 |
| 40 | 0.1 | 0.000395285 | ground state | A = 1.3557439786, C = 2.1762291479 | 1.2669616500 | 5.3656830094e-66 | 5.8546e-01 | 1.4816e+01 | 1.1724e+00 | - | 400 | 560.592, 4269.16, 11733.3, 21775.1, 21775.1 | 1.221929276286, -0.544057286975, 0.544057286975, -0.544057286975, 1.221929276286, 0.133814702336, 0.544057286975, 0.133814702336, 1.221929276286 |
| 40 | 0.5 | 0.00197642 | ground state | A = 1.3965279890, C = 2.0509765881 | 1.2118685902 | 1.4687262211e-65 | 1.8904e+00 | 4.7787e+00 | 8.2237e-02 | - | 400 | 666.068, 6626.62, 8859.97, 22087.1, 22087.1 | 1.211008141548, 0.512744147025, -0.512744147025, 0.512744147025, 1.211008141548, 0.185519847497, -0.512744147025, 0.185519847497, 1.211008141548 |
| 40 | 0.8 | 0.00316228 | ground state | A = 1.4085001476, C = 2.0162584368 | 1.1964502655 | 1.8916492327e-65 | 2.5900e+00 | 3.4871e+00 | 8.3329e-03 | - | 400 | 675.271, 7361.25, 8079.93, 22114.7, 22114.7 | 1.208314683005, -0.504064609197, -0.504064609197, -0.504064609197, 1.208314683005, -0.200185464612, -0.504064609197, -0.200185464612, 1.208314683005 |
| 40 | 0.9 | 0.00355756 | ground state | A = 1.4115131909, C = 2.0076597357 | 1.1926213619 | 2.0096536187e-65 | 2.8015e+00 | 3.2237e+00 | 1.8540e-03 | - | 400 | 676.097, 7548.89, 7888.21, 22117.1, 22117.1 | 1.207671529390, -0.501914933936, -0.203841661519, -0.501914933936, 1.207671529390, -0.501914933936, -0.203841661519, -0.501914933936, 1.207671529390 |
| 40 | 0.95 | 0.0037552 | ground state | A = 1.4128982991, C = 2.0037253224 | 1.1908680460 | 2.0654559587e-65 | 2.9042e+00 | 3.1096e+00 | 4.3922e-04 | - | 400 | 676.277, 7635.51, 7800.7, 22117.7, 22117.7 | 1.207380480169, 0.500931330597, -0.205517818976, 0.500931330597, 1.207380480169, 0.500931330597, -0.205517818976, 0.500931330597, 1.207380480169 |
| 40 | 1.05 | 0.00415049 | ground state | A = 1.4154657759, C = 1.9964629037 | 1.1876293885 | 2.1714675630e-65 | 3.1044e+00 | 2.9091e+00 | 3.9739e-04 | - | 400 | 676.283, 7639.53, 7796.66, 22117.7, 22117.7 | 1.206848613906, -0.499115725932, -0.499115725932, -0.499115725932, 1.206848613906, -0.208617162042, -0.499115725932, -0.208617162042, 1.206848613906 |
| 40 | 1.1 | 0.00434813 | ground state | A = 1.4166607869, C = 1.9930961290 | 1.1861269849 | 2.2219434953e-65 | 3.2022e+00 | 2.8203e+00 | 1.5170e-03 | - | 400 | 676.14, 7564.97, 7871.92, 22117.3, 22117.3 | 1.206604425722, 0.498274032249, 0.498274032249, 0.498274032249, 1.206604425722, -0.210056361225, 0.498274032249, -0.210056361225, 1.206604425722 |
| 40 | 1.25 | 0.00494106 | ground state | A = 1.4199501529, C = 1.9838726658 | 1.1820078136 | 2.3645615409e-65 | 3.4871e+00 | 2.5900e+00 | 8.3329e-03 | - | 400 | 675.271, 7361.25, 8079.93, 22114.7, 22114.7 | 1.205943242920, 0.495968166459, -0.495968166459, 0.495968166459, 1.205943242920, 0.214006910003, -0.495968166459, 0.214006910003, 1.205943242920 |
| 40 | 2 | 0.00790569 | ground state | A = 1.4321231051, C = 1.9502904242 | 1.1669694007 | 2.9374524422e-65 | 4.7787e+00 | 1.8904e+00 | 8.2237e-02 | - | 400 | 666.068, 6626.62, 8859.97, 22087.1, 22087.1 | 1.203634158586, 0.487572606046, -0.487572606046, 0.487572606046, 1.203634158586, 0.228488946494, -0.487572606046, 0.228488946494, 1.203634158586 |
| 40 | 10 | 0.0395285 | ground state | A = 1.4752047817, C = 1.8380417356 | 1.1162244433 | 5.3656830094e-65 | 1.4816e+01 | 5.8546e-01 | 1.1724e+00 | - | 400 | 560.592, 4269.16, 11733.3, 21775.1, 21775.1 | 1.197112824734, 0.459510433892, -0.459510433892, 0.459510433892, 1.197112824734, 0.278091956949, -0.459510433892, 0.278091956949, 1.197112824734 |

'other' strict local minima: 28; identified as BCT: 28
duality check (c/a at u times c/a at 1/u, expected sqrt2 = 1.41421356 for dual BCT lattices):
  a = 16, u = 0.8: 1.2265989572 x 1.1529551318 = 1.4142135624
  a = 24, u = 0.5: 1.2388740056 x 1.1415313873 = 1.4142135624
  a = 24, u = 0.8: 1.2048237776 x 1.1737928722 = 1.4142135624
  a = 40, u = 0.1: 1.2669616500 x 1.1162244433 = 1.4142135624
  a = 40, u = 0.5: 1.2118685902 x 1.1669694007 = 1.4142135624
  a = 40, u = 0.8: 1.1964502655 x 1.1820078136 = 1.4142135624

## 5. Stage E outcome
- Metric E: |a_c(Rust) - a_c(Arb)| = 1.78e-13, target 1e-9 met.
- Kill E: not triggered (max relative energy difference to Arb 1.4e-15 on E, 3.4e-14 on V; threshold 1e-10).
- Controls E: all pass (single Gaussian -> BCC/FCC on either side of alpha = 1; a = 1 FCC/BCC exact tie; Arb energies
  and certified Hessians reproduced; mirror a -> 1/a).
- E2: for the self-dual f_a only FCC/BCC (a < a_c) and mcc (a > a_c) are ground states on [1/40, 40]; the
  coexistence window (a_h, a_s) of F9-H2 is reproduced by a global search. No new phase for f_a.
- E3: for f_{a,w} with w != a^{-3/2}, a continuous family of BCT ground states (c/a between 1 and sqrt2, not mcc)
  appears for a >= 12 in a u-window around 1 that widens with a. Tier X only.

## 6. What is NOT shown
- Nothing here is certified: every number of this file produced by the Rust code is Tier X. Global minimality is
  "best of 400 (or 2000) local searches", not a proof; Stage C addresses one value (a = 16, f_a) only.
- E3 phase boundaries, the order of the FCC -> BCT transition, and whether BCT is the exact ground state between the
  grid points: not determined (coarse grid by design of PREREG E3).
- Non-lattice periodic configurations (several points per cell) are outside the search space.
- The BCT identification uses a float tolerance of 1e-8 on the Gram entries; the automorphism count uses 1e-7.
- Naming tolerance 1e-6 on the first 40 norms: a lattice within 1e-6 of FCC/BCC/mcc would be named as such.
- Novelty: not assessed here (PREREG: the literature review experiments/LIT_REVIEW_2026-12 decides the wording).
  Tetragonal phases between FCC and BCC are known for other potentials (e.g. the titles cited in F9-H2 section 3);
  nothing here claims that the BCT family of E3 is new.

## 7. Files and reproduction (cores 2,3)
Code: rust/frustopt/src/phase.rs, rust/frustopt/src/bin/phase_e.rs, lib.rs (one line: pub mod phase).
Scripts: compare_arb.py (Arb, venv-arb), analyze_e.py, bct_id.py (stdlib python3).
  cd rust/frustopt && taskset -c 2,3 nice -n 10 cargo test && taskset -c 2,3 nice -n 10 cargo build --release
  B=rust/frustopt/target/release/phase_e; cd experiments/F11_rust_phase
  taskset -c 2,3 nice -n 10 $B ref runs/ref.jsonl; taskset -c 2,3 nice -n 10 $B ac runs/ac.jsonl
  taskset -c 2,3 nice -n 10 /mnt/data/xdev-cache/venv-arb/bin/python -I compare_arb.py runs/ref.jsonl runs/ac.jsonl
  taskset -c 2,3 nice -n 10 $B controls runs/controls.jsonl 200 20261215
  taskset -c 2,3 nice -n 10 $B scan runs/scan_main.jsonl 1 40 0.1 400 1000
  taskset -c 2,3 nice -n 10 $B scan runs/scan_fine.jsonl 9.5 14.5 0.02 300 5000
  taskset -c 2,3 nice -n 10 $B probe runs/probe_gauss.jsonl gauss 2000 777 2,6,10,10.7,10.8,12,16,24,30,40
  taskset -c 2,3 nice -n 10 $B family runs/family_v2.jsonl 400 9000
  python3 -I analyze_e.py runs/scan_main.jsonl; python3 -I bct_id.py runs/family_v2.jsonl
(output files are appended to; scan resumes after the last a present). Total CPU of all Stage E runs: about 4 min.
Pilot and superseded outputs kept: runs/pilot_v1..v4.jsonl, runs/family.jsonl.
