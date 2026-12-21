# F35 result (2026-12-20): **inconclusive**, because F40 gave NO VERDICT
Frozen prediction (`prereg/F35-pred`): c = 0.051410 ± 0.000685 per unit t. F40 total winding predicted at 2.33, success iff W ∈ {1, 2, 3, 4}.
F40 computed W = 1.0000 ± 2.9e-5 but failed its planted control C2 (`../F40_beat_outofsample/RESULT.md`). The PREREG says "F40 inconclusive: F35 inconclusive", so **no verdict**.
**Reported only:**
- If F40's census is later validated by a corrected control, W = 1 lies inside the frozen success set, at its lower edge (n̂ = 2.33).
- The in-sample F37 window gives 6 certified against 5.22 predicted.
- Together, the two windows have 7 zeros against 7.55 predicted over a height of 146.8.
The Jessen density estimate itself, and its controls C1–C4 (truncation, convexity, φ(6) = log 6, planted 1 + b·2^(−s)), stand as a computation (tier X, Monte Carlo), not as a test.

## Update (2026-12-21): **success within the frozen tolerance**, because F40 passed C2b
F40's census now counts (`../F40_beat_outofsample/RESULT.md`, addendum 1): W = 1.0000 ± 2.9e-5 ∈ {1, 2, 3, 4} ⇒ **success by the frozen rule**. The value lies at the lower edge: predicted 2.33, observed 1. The Poisson probability of exactly 1 at mean 2.33 is about 0.23, so the result is compatible with the prediction but tests it weakly. Together with the in-sample F37 window: 7 zeros against 7.55 predicted. The density estimate is Monte Carlo (tier X); this is a test of a prediction, not a certified density.
