# F45 LOG
- 2026-12-21: PREREG frozen (tag prereg/F45). Stage X scans (t from 0.5 so that C2 uses the same run), analysis run once, rc 0.
- Stage-B probe: evaluator wrong at large t (see RESULT.md); not fixed yet.
- Several of the producer's replies in this session were interrupted by an automated safety filter; no computation was affected.
- 2026-12-22, stage B dry run (`B/f45b.py dry`, one core). Attempt 1 (`B/dry_output_attempt1.txt`): C3 failed at the two points
  with σ = 1.6, t = 300 (balls of radius 1e112). Cause: the control built the centre 8/5 + 300i at 300 bits before setting the
  working precision (900 bits); the run path builds centres after setting the precision. Control code fixed, nothing else changed.
  Attempt 2 (`B/dry_output.txt`): C3 7/7 (largest difference 4.3e-4), C4 winding 1 and 0, C5 planted zero detected.
  Projection (estimate from six timed pieces): 27.6 core-hours, about 5.1 h of wall-clock on 6 cores; 72 h gate: pass.
- 2026-12-22, later: checkpoint files made robust to a pre-emption (a cut last line is ignored and its element recomputed; test on
  three short segments: resume recomputes only the cut element, with the same value). Numerics unchanged. Dry run replayed with the
  final script (`B/dry_output.txt`): same controls pass.
- 2026-12-22, stage B long run: 11:37 → 18:35 UTC on 6 cores (41.5 core-hours, 944 elements, 0 failed). Join: all controls pass;
  boundary windings 9.0000000075 ± 0.170 (CsCl) and 11.000000000 ± 0.170 (ZnS), all 20 boxes 1 ± 1e-12; coded tolerance 0.1 not
  met, so the script returns "NOT certified". Element count is 944 (an earlier note said 946). Disagreement with the instructions,
  stated: the 0.1 tolerance (copied from F40) is stricter than integrality needs; changing it is for Xav and the verifier.
