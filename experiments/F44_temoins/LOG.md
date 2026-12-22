# F44 LOG
- 2026-12-21 ~20:00 PREREG frozen (tag prereg/F44).
- Rust checker: Claude's attempts were interrupted twice by an automated safety filter in the session; per Xav, the checker is handed
  to agy (`CONSIGNE_AGY_controleur_rust.md`). Nothing of it is in the repo.
- W5: run 1 FAIL on E8 (degenerate basis, producer error, output kept); run 2 timed out (E8 lattice-count check in a Python loop, then
  EpsteinLib 8D > 100 s); run 3 E8 dropped, PASS on the rest.
- W4: scans 11/11 done (run_output.txt ALLDONE). Analysis runs 1–2 killed by a 110 s timeout (series rebuilt per zero), zetascan mode
  `evalmany` added; run 3 complete. Verdict FAIL (H− refuted). Descriptive split by sign of a(1)a(2) written after seeing the output.
- 2026-12-22: W1-W3 first launch aborted by the producer. The searches used pad 0.01, too small for the strip term E that
  `cert_check_g` adds to the slack (measured E: cb2d up to 0.033, cb2dshift 0.011, e8 up to 0.154 at width 0.005), so
  every strip was rejected (`check rc=1`) although the f64 search said CERT_NO_ZERO. Pads raised to 0.05 / 0.03 / 0.25
  and relaunched. Nothing was claimed from the aborted run.
- 2026-12-22 (2): script bug found and fixed. When a search ended UNDECIDED no new certificate was written, but the file
  from the earlier pad-0.01 run was still on disk and the checker ran on **that** one. The cb2d rung 1.45 was rejected
  for this reason (6 247 752 leaves = the old pad-0.01 tree), not because a fresh certificate failed; the fresh search
  at pad 0.05 simply did not finish (UNDECIDED at the 2e7 node cap). The checker is now run only when the search just
  printed CERT_NO_ZERO; no file is deleted. W1 result: cb2d certified on [1.4975, 1.5025] (fresh, 37 560 leaves), and
  the ladder stops there at this pad and budget.
