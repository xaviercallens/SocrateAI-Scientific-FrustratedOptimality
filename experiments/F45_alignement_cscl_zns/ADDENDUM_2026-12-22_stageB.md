# F45 addendum (22 Dec 2026) — stage B design, decided by Xav before any stage-B run

PREREG.md unchanged. Stage B was deferred by the 72 h gate (projected ≈ 100 h on one core). Xav's decisions: (i) certify each zero
by a small box plus the count on the window boundary ("Rouché + empty bands" variant); (ii) run on the GCP VM
socreateai-agora-hermes-node1, 6 cores of 8 (the GPU work there keeps the rest). The 72 h gate is read as wall-clock on those 6 cores.

Method (`B/f45b.py`): Taylor pieces of Z_X along a boundary (J = 24, Taylor radius R0 = 0.04, half-length ≤ 0.02), coefficients from
the theta–Mellin representation in Arb with explicit tail balls, Cauchy remainder with M = ζ_{Z³}(1.51) (valid since |a_X(n)| ≤ r₃(n)
in the integer coordinates used), argument change per piece as in F40.
- Count: winding of Z_X on the boundary of W_X must equal the number n of stage-X zeros (CsCl 9, ZnS 11).
- Localisation: winding 1 on the box |σ − σ₀| ≤ 0.01, |t − t₀| ≤ 0.01 around each stage-X zero.
- If both hold, every zero of W_X is in one box, so the stage-X band counts are certified (the box size is 10⁻³ T or less, far from
  the band edges ±0.1 T unless an offset lies within 0.002 of ±0.1; such a case is reported).
Controls before the run: C3 the Taylor value Z(c) at 4 points agrees with zetascan (N = 4·10⁵) to 10⁻³; C4 a box around the F22c
CsCl zero 1.8549 + 45.3097i has winding 1 and a box at 1.80 + 46.0i winding 0; C5 a planted zero (as F40 C2b) is detected.
Any failure: no stage-B verdict.
