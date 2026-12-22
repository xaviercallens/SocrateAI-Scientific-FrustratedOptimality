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
