# F44 LOG
- 2026-12-21 ~20:00 PREREG frozen (tag prereg/F44).
- Rust checker: Claude's attempts were interrupted twice by an automated safety filter in the session; per Xav, the checker is handed
  to agy (`CONSIGNE_AGY_controleur_rust.md`). Nothing of it is in the repo.
- W5: run 1 FAIL on E8 (degenerate basis, producer error, output kept); run 2 timed out (E8 lattice-count check in a Python loop, then
  EpsteinLib 8D > 100 s); run 3 E8 dropped, PASS on the rest.
- W4: scans 11/11 done (run_output.txt ALLDONE). Analysis runs 1–2 killed by a 110 s timeout (series rebuilt per zero), zetascan mode
  `evalmany` added; run 3 complete. Verdict FAIL (H− refuted). Descriptive split by sign of a(1)a(2) written after seeing the output.
