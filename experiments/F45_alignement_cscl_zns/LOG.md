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
- 2026-12-22 evening: stage B rerun with finer pieces launched on the swarm VM (CPU only). Addendum 2 written before the run, prediction frozen
  (boundary radius < 1e-6, both crystals certified under the unchanged |w-n|<0.1 criterion). Script `B/f45b_fine.py` sha256 `8da63d39…`,
  repository commit `4934eb5` cloned on the VM. Dry run (75 s): controls C3 7/7, C4 (both ways) and C5 pass; projection 45.8 core-hours,
  8.4 h on 6 workers, gate 72 h PASS (the first run was 1.7x above its own projection, so expect about 78 core-hours, 13 h at the VM's present load).
  Launched 19:43:12 UTC, six workers `nice -n 19` (the VM already carried a Lean build, a Python job and a Java process: load 9 on 8 cores),
  944 elements in 6 shards, checkpoints on the data disk, resumable by rerunning `run_all.sh`. `python3 -I` could not be used on the VM (python-flint
  lives in the user site-packages), so the script was run as plain `python3` from a directory holding only repository files.
- 2026-12-23: fine-piece rerun finished 08:52:21 UTC, join rc 0, all controls passed, 944/944 elements, 0 failed. Outputs copied back (sha256 equal
  on both sides) and the join replayed locally (byte-identical results). Verdict CERTIFIED for both crystals; frozen prediction held.
