# F32 verification (independent first filter; verifier is not the producer)
Verdict: **accept_with_notes** for nacl and pent2 (checked in detail); proposed tier B is a decision for Xav, not set here. The other five materials were not independently re-derived (see "Not checked").
Scratch: `/home/xavkal/.claude/jobs/ced75009/tmp/{v.py,s.py}` (own code, system python3 + numpy; all runs under flock/taskset/nice).

## (1) Coefficients, n <= 2000 (nacl, pent2)
Own enumeration on the cube [-45,45]^3 (nacl (-1)^(x+y+z); pent2 cos(2 pi (x+y+2z)/5)) against `E1/coef_*.json`: nacl max |diff| after removing the 1e-8 margin = 0; pent2 max diff 4.3e-13. No missing nonzero shell, no spurious shell (nacl 1668 terms, pent2 1591).

## (2) Tail bound
Proof (unit-cube comparison). Let h = sqrt3/2, R = sqrt N. For integer v with |v| > R, the unit cube Q_v centred at v lies in {|w| > R-h}; the cubes are disjoint. For w in Q_v, |w| <= |v|+h so |w|/|v| <= 1+h/R <= R/(R-h), hence |v|^(-2s) <= (R/(R-h))^(2s) |w|^(-2s). Integrate over Q_v and sum: sum <= (R/(R-h))^(2s) * integral_{|w|>R-h} |w|^(-2s) dw = (R/(R-h))^(2s) 4 pi (R-h)^(3-2s)/(2s-3) (s > 3/2). Correct. It majorises every material because |c| <= 1 and each material's support is a subset of Z^3 in its own (scaled) integer coordinates, the ratio test being scale invariant.
Numerics at N = 2000 against the lattice sum (direct to |v|^2 <= 3e5, continuous integral beyond, error far below the margin): s = 1.7: exact 6.870, bound 7.400 (ratio 1.077); s = 2.2: exact 0.04389, bound 0.04916 (ratio 1.120). Bound exceeds exact in both. Monotonicity in sigma of the bound/(first shell) ratio also holds (ratio ~ (N/(R-h)^4)^s/(2s-3)), so certification at sigma_dom implies the half-plane.

## (3) sigma_dom for nacl (own float code, tail included)
Own coefficients N = 2000 with tail(2000): 2.2898. Their json N = 20000 with tail(20000): 2.2895. Arb value 2.2900 = the next point of the 0.0005 grid above 2.2895. Consistent (also with the handoff 2.2895). pent2: float 2.9173 vs Arb 2.9175, consistent.

## (4) Addendum 1
Legitimate and disclosed: tag prereg/F32-a1 (08:51) follows run 1 (NO VERDICT, archived) and precedes the re-run; the addendum states the post hoc nature, the run-1 numbers and the reason. Diff of dom_arb.py between the tags: prec 120 -> 200 (genuinely a precision need of pi_check), C2 made one-sided with slack +0.02, new control C5. The sigma_dom values do not depend on any control, and zns is 2.2065 in both runs, so the certificate was not tuned. But the fix does loosen a control after seeing data (see defects).

## (5) Mutants (float replica of the Arb margin)
- Wrong first shell (second shell as dominant): nacl 2.547, zns 2.701, pent2 2.698. For nacl this breaks C2 (2.547 > 2.2895+0.02): verdict changes, detected.
- Tail x 1e-3: nacl 2.2895 -> 2.2892, pent2 unchanged, zns 2.2061 -> 2.1939. The verdict (grid value) moves by one step for nacl and 0.012 for zns, but the script's controls would NOT flag it (C3 tolerance 0.01 and only nacl/pent2; C2 slack 0.02; C5 is satisfied by the float value). So the tail mutation is detected only by my replica, not by the controls.

## Defects
- Minor 1: the margin is added in the wrong direction for the first shell: `dom_coef.py` writes |a1|+1e-8, while soundness needs |a1|-1e-8 (effect on sigma about 1e-9, far below the grid, no effect on any reported value).
- Minor 2: coefficients with |a| <= 1e-9 are dropped without margin (true zeros for these algebraic sums; unproven for pent/tri3 but irrelevant at 1e-9 level).
- Minor 3: the controls are weak against a tail error: C3 only asserts the tail is not decisive (nacl, pent2), and C2 slack 0.02 (widened post hoc) exceeds the zns tail effect (0.012). A control that fails when the tail is scaled by 1e-3 for zns does not exist.
- Note: sigma_dom is the grid ceiling (2.2895 true -> 2.2900); fine and conservative.
- No major defect found.

## Not checked
Arb run itself was not re-executed (Arb margins reproduced only by float replica); coefficients for col, tri3, pent, cscl, zns (including the doubled/x4 coordinate conventions) and n in (2000, 20000]; the |a|<=1e-9 dropping for pent/tri3; the Guard/PI control; RESULT.md claim about rebel zeros (max Re about 1.77) and the zns tail looseness beyond the float replica.
