# Addendum (21 Dec 2026) — provenance of the out-of-sample window

Written by Claude (Opus 5.5) during the article V1 corrections (task T5). PREREG.md is unchanged.

Finding (negative, logged as such): the floating-point position of the only zero of the out-of-sample window,
(σ, t) = (1.6498411415, 126.8904437554), band k = 14, was already in the repository before this preregistration:

- `experiments/F22c_crystals_why/scan_nacl.txt`, line 5, added in commit b3ccd76 (2026-12-18);
- `experiments/F29_harmonic_holdout/pilot_nacl.json` also contains t ≈ 126.89;
- PREREG.md of F40 was committed in 60b503e (2026-12-20).

PREREG.md states that no floating scan of this window was read to write it. That statement concerns what the producer
read; it cannot be checked, and the information was available. The out-of-sample test is therefore blind by declaration
only, not by construction. With a single zero it gives no statistical evidence in any case (p = 0.2 under a uniform null).
The article (§ Results, "How much evidence is this?") says so. No tier is changed by this addendum; the decision is Xav's.
