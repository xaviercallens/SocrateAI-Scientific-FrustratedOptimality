# F49 LOG

- 2026-12-27 PREREG frozen (tag `prereg/F49`, commit faff9fb). Dry runs listed in the PREREG.
- P1 (`E1/majorant.py`), P2 (`E2/zeros.py known`), P3 (`E2/zeros.py search 1 2000 12`): one run each, exit 0.
- Torus run 1 (`E3/run_torus.sh`): three producer faults (locale in `printf`, estimate made without the registered
  flags, budget). Stopped by the producer after about 40 min. Output kept: `E3/torus_output_run1.txt`.
- Addendum 1 frozen (tag `prereg/F49-a1`, commit f0bcf08) after one item was run end to end through the corrected
  script in a scratch folder.
- Torus run 2 (`E3/run_torus2.sh 4,5`), started about 14:55 local time: C4, six rungs with the checker, C3, P5(a),
  P5(b), the four M = 13 floor probes. The rung 3.65 took the longest (1 444 947 nodes, then 722 474 leaves checked).
- About 16:22: the first M = 19 probe had 2 min 16 s of processor after 16 min 29 s (other jobs on the machine,
  `nice 19`). Script stopped by the producer. `certs2_sha256.txt` written afterwards with the script's command.
- Checker unit tests: 13 passed, 0 failed (before the runs).
- Errors of the producer before freezing, kept in the PREREG: wrong Jacobi formula in the first patch (caught by
  n = 3), alignment score with the wrong sign, Newton stopping rule.
- Git identity: the machine's global identity is not the owner's; the commits of this branch are made with the
  owner's name and the GitHub noreply address read from the log of `origin/main`.
