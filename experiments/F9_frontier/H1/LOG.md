# H1 autoresearch log (F9 frontier, 2026-12-14)

Metric (fixed in HYPOTHESES.md): number of Niemeier lattices (of 24) whose sigma* is certified in Arb strictly below
sigma_low(Leech) = 12.926341700473371443327716103128143. Maximum possible: 23 (Leech itself cannot count).
Environment: Arb via python-flint, 256 bit, `taskset -c 2,3 /mnt/data/xdev-cache/venv-arb/bin/python -I`. CPU used: about 25 min
(estimate from the script timers; budget 45 min). 11 iterations (budget 12).

| id | single change | metric before | metric after | keep/discard | note |
|---|---|---|---|---|---|
| I1 | niemeier.py: tabulate the 23 root systems, h, 24h roots, c(h) exactly | 0 | 0 | keep | 19 distinct h (HYPOTHESES.md expected 20: wrong). Rank sum 24, equal Coxeter numbers and roots = 24h checked by computation. Rows cross-checked on the Wikipedia table (22 of 23 root rows seen; D8^3 fell on a truncation boundary) |
| I2 | it2_disk.py: recompute S(12.8) = sum_p m_p(12.8) in Arb (copy of F8 common.py) | 0 | 0 | keep | S(12.8) = 0.635795827247469162... (F8: 0.6357958272, agrees). Kill (a) test: 0.63580 < 0.70568 holds, not triggered |
| I3 | same script: disk exclusion S(12.8) < min_k abs(w_k(h)) for the 18 values h >= 2 | 0 | 23 | keep | min abs(w) = 0.705679596706753 (h = 2), margin 0.0699. Control h = 0: abs(w) = 0, not excluded (required). Also a certified disk bound per h (12.7188 for h = 2 down to 12.0046 for h = 4) |
| I4 | it4_closed.py: closed form F (torus point z_p = -1), Arb sign bracket of F = log(1/abs(c)) for h = 2, 3 | 23 | 23 | keep | h = 2: 12.5690747589740516390920631485868..88 (width 2e-30); h = 3: 12.19412678602763187294651883702..04 (width 2e-29). Hand estimates were 12.6 and 12.2. Control: F(20) equals the Euler partial sum to 1e-29; without the Liouville twist it does not |
| I5 | per-prime Lemma PM at s_pos (cover for small p, analytic bound for p >= p0) | 23 | 23 | keep | h = 2: analytic for all p >= 2. h = 3: analytic for p >= 3, p = 2 by Arb cover (7 boxes, max Q <= -0.0023). Kill (b) not triggered. My first negative control (lemma should fail for p = 2 at sigma = 12.02) was a wrong expectation: the lemma holds down to 11.2 at least; that control is DISCARDED and replaced by the mirrored-curve control (it5_lemma_controls.py) |
| I6 | it6_hullX.py: Tier X support-function root, exact maximisation for p < 200 | 23 | 23 | discard (cost) | 75 s per h; stopped by me after h = 2, 3 (12.569074759, 12.194126804: agree with I4 to 1e-9 and 2e-8). Partial output kept in it6_hullX_run1_partial.txt |
| I7 | same with p < 60 exact, second-order term beyond, narrower brackets | 23 | 23 | keep | 12 s per h. Order among h >= 4 (decreasing): 9, 10, 8, 12, 7, 13, 14, 16, 6, 18, 22, 25, 5, 30, 46, 4. Kill (c) test: min at h = 4 and max in {8, 9, 10}: holds, (c) not falsified. Control h = 0: hull criterion never excludes w = 0 |
| I8 | it7_hullB.py upper: certified hull exclusion (Arb branch and bound, p < 60) at Tier X root + margin | 23 | 23 | keep (superseded by I11) | margins 1e-5 to 3e-4. Positive control: the hull bounds for h = 2, 3 lie above the closed-form brackets of I4 |
| I9 | it7_hullB.py lower: Krawczyk existence of a torus point (free theta_2, theta_3) at Tier X root - delta | 23 | 23 | keep | certified for every h; delta = 1e-6 (h = 2, 3), 3e-6 (h = 4), 1e-5 (others). Positive control: h = 2, 3 points lie below the closed-form brackets |
| I10 | it7_hullB.py controls (h = 2, 3, 4, 9, 46) | 23 | 23 | keep | Krawczyk fails at sigma_up and with the target pushed outwards by 0.05; succeeds at sigma_low - 1e-3; hull exclusion fails at sigma_low. All as expected |
| I11 | tighter upper bound: exact maximisation for p < 400, margin ladder from 1e-5 | 23 | 23 | keep | margin 1e-5 for all h >= 4; brackets of width 2e-5 (1.3e-5 for h = 4); all 19 distinct values are now separated by certified brackets (assemble.py) |

Kill criteria as written: (a) not triggered; (b) not triggered; (c) not falsified.
Corrections to the hypothesis text: 19 distinct Coxeter numbers, not 20; sigma*(h = 2) = 12.5691 and sigma*(h = 3) = 12.1941
(hand: 12.6, 12.2); the per-prime lemma does not need sigma >= 12.15 for p = 2 (it is checked by cover at the bracket), the
analytic bound alone needs it for p >= 3 only.
Not done: independent re-run by a second agent; MathSciNet/zbMATH search; reading Bombieri-Mueller / Bombieri-Ghosh.
