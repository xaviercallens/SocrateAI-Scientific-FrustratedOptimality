# H3 autoresearch log (2026-12-14)

Metric (fixed in HYPOTHESES.md): m = |u_16 - u_inf| / |u_12 - u_inf|, certified Arb enclosures (prediction m < 1).
It is defined only once the three numbers exist; before that the column shows "n/a". One change per iteration.
Machine: cores 2,3 (taskset), Arb = python-flint 0.9.0 at 256 bit (`python -I`), Tier X = numpy/scipy floats.
CPU used: about 10 min in total (zk.py runs about 2.4 min, theta 0.2 min, torus v1 2.7 min discarded, torus v2 4.5 min).

| id | single change | metric before | metric after | keep/discard | note |
|---|---|---|---|---|---|
| I1 | zk.py: exact tau_k(n) for Delta_k = Delta E_{k-12}; asserts tau_16(2,3) = 216, -3348, tau_20(2,3) = 456, 50652 and Hecke relations tau(6) = tau(2)tau(3), tau(4) = tau(2)^2 - 2^(k-1), tau(9), tau(10), tau(15) | n/a | n/a | keep | F8 code copied and generalised to weight k in the variable u = s - (k-1); F8 files not edited |
| I2 | model 'inf' (g_p = 1 - X, G = 1/zeta): P2 analogue, exclusion, Krawczyk | n/a | n/a | keep | u_inf in [1.94010168374362528601745938378, 1.94010168374362528601746939219]; equals the published value of Arias de Reyna - van de Lune (positive control with a known answer) |
| I3 | k = 20 (N = 2000) | n/a | n/a | keep | P2 analogue holds at u = 1.8 (B >= 0.01440); u_20 = 1.94102714496076883371947...; 6 controls as expected |
| I4 | k = 16 (N = 8000) | n/a | n/a | keep | P2 holds (B >= 0.01424); u_16 = 1.94741268217804388037978... which is ABOVE u_inf |
| I5 | k = 12 (N = 40000), control against F8 | n/a | 0.531323 (first value) | keep | bracket width 1.0e-23 contains the F8 bracket (agreement to 22 digits) |
| I6 | extra weights k = 18, 22, 26 (cusp space also one-dimensional; no lattice since k is not 0 mod 4) | 0.531323 | 0.531323 | keep | u_18 < u_inf, u_22 < u_inf, u_26 < u_inf: sign of u_k - u_inf = sign of tau_k(2) in all six weights |
| I7 | negative control: tau_16(2) replaced by 217 | 0.531323 | 0.531323 (control run not used) | keep (as control) | root moves to 1.9474463836... (differs at the 5th digit): the result depends on the coefficients |
| I8 | summary.py: metric and kill tests in Arb | 0.531323 | 0.53132320663669831994 +/- 1.6e-21 | keep | m < 1 certified. KILL (b) TRIGGERED by its second clause: u_16 > u_inf + 1e-3 certified (u_16 - u_inf = 0.00731). u_20 - u_inf = 0.000925 (inside the 1e-3 window) |
| I9 | theta_extremal.py: exact extremal theta series, ranks 24, 48, 72, n <= 50000 | same | same | keep | asserts a(3) = 52416000, a(4) = 39007332000 (rank 48), a(4) = 6218175600 (rank 72), all a(n) >= 0 |
| I10 | torus_x.py v1: Tier X torus optimisation, 8 angles, N = 50000, SLSQP without bounds or gradients | same | same | DISCARD | no output after 162 s CPU, overflow (u unbounded); stopped; kept as torus_x_v1_aborted.py |
| I11 | torus_x.py v2: 6 angles (p <= 13), N = 20000, bounds, analytic gradients | same | same | keep | rank 48: 2.55837 vs T_3: 2.56464 (difference 0.0063 < 0.1, (c) not killed); rank 72: 3.09396 vs T_4: 3.10101; controls: T_2 1.93997 (certified 1.94010), rank 24 1.92619 (certified 1.92634), E_8 no root |
| I12 | v3_root.py: Arb root of zeta(v)(3^v - 1) = (1 + 2^-v)(3^v + 1) | same | same | keep | 2.56463996698304006788982008745 (root is Tier B; its identification with v_3 is Tier X) |

Final metric: 0.53132320663669831994 +/- 1.6e-21 (< 1). Kill status: (a) not killed for k = 16, 20; (b) KILLED as written;
(c) not killed by its criterion, but its sub-claim "(sigma* - n/2)/n does not decrease" is not supported (0.0386, 0.0325, 0.0291).
