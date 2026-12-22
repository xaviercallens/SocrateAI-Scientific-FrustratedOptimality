# F48 — P1 step 3: ideal wurtzite ZnS (PREREG, 22 Dec 2026)

Producer: Claude (Opus 5.5). Frozen by tag `prereg/F48`. No tier set by the producer. Stage X (f64 search) only;
stage B waits for agy's `cert_check_g`. **Only the ideal structure** (c/a = √(8/3), u = 3/8) is in scope: there the
squared distances are rationals with denominator 72, so the Dirichlet series runs over integers and the Bohr torus
has one coordinate per prime ≤ M, exactly as in the cubic cases. The real c/a of ZnS is **out of scope**.

Integer norm n = 72|x|² = 8(D₁² − D₁D₂ + D₂²) + 3D₃², with D₁ = 3d₁, D₂ = 3d₂, D₃ = 8d₃ on fractional differences.
Charges Zn +1, S −1, origin at a Zn site. Cell neutral (2 Zn, 2 S).

## Facts already computed (`facts.py`, `facts_output.txt`, tier X)
First shells (27, −4), (72, 12), (75, −1), (99, −9), (144, 6), … The first two are the cubic zinc-blende shells
(3, −4), (8, 12) scaled by 9, so **the beat period is the same as cubic ZnS**: T = 2π/ln(8/3) = 6.4059929778, opposite
signs ⇒ zeros expected near kT. The structures separate at the third shell: wurtzite has a single axial S neighbour,
a(75) = −1, which cubic ZnS has not. Dominance threshold **2.1974** (cubic ZnS: 2.2065).

## Rough estimate already seen
`torus_g wurtzite 13 20000 σ … smooth o2`: at σ = 2.19, UNDECIDED after 2·10⁵ nodes, smallest centre value 0.0011
against a slack of 0.0007 — a margin of about 4·10⁻⁴, far tighter than any cubic case at the same distance below
dominance (CsCl at 2.3125: 0.1078 against 0.0899). σ = 2.15 and 2.10 did not finish in 50 s at a 10⁶ cap.

## Search and prediction (frozen)
Target σ_T = dominance − 0.05 = **2.15**, then an exploratory ladder upward in steps of 0.01 until the first
CERT_NO_ZERO. Budget M = 13, N = 20000, cap 2·10⁷ nodes, smooth o2.
**Prediction: the target 2.15 is NOT reached within the budget** (first case where we predict a failure), and the
lowest σ certified lies in [2.19, 2.197]. Rationale: the torus minimum is an order of magnitude smaller here than in
the cubic cases, so the branch-and-bound tree should be far larger.
If the prediction fails either way, it is reported as a miss, not re-fitted.

## Open question (not a prediction)
Why is the wurtzite torus minimum so small? The ideal wurtzite and zinc blende share their first two shells, so they
share the beat; the difference must come from the odd single-site shells such as (75, −1). Not investigated here.
