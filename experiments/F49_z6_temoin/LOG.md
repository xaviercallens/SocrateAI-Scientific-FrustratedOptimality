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
- 2026-12-27, evening: cross-family reading (V2) by `agy`, model Gemini Carbon (High), on commit a392f52, in an isolated
  worktree, read-only: one run on the proof and the texts, one on the Rust lines of `z6alt`; both `accept_with_notes`.
  Reports in `V2_agy/` (machine paths replaced by variables, nothing else changed). The producer confirmed each
  finding it acted on with a command of its own, and refuted one (r6(n) < 2 pi^2 n^2: false at n = 171275).
- After the reading (producer, not re-read): `PROPOSITION.md` and `RESULT.md` get a section at their end; the constant
  of the last check of `E1/majorant.py` is 5 pi^2/2 (output unchanged, compared line by line); Rust comments
  corrected, two named constants, one new test. `cargo test --offline --release --bin cert_check_g`: 14 passed, 0
  failed. Five mutants on copies of the corrected crate, each refused (exit 101, one failed test each): lower
  constant 8 -> 14 (by `z6alt_coefficients_and_tail`); N -> N + 1 in the upper tail, C2 emptied, `s_min` 3 -> 2, and
  a literal 14 typed at the use site (by `z6alt_guards_found_by_v2`). Before the last check was added the fifth
  mutant passed: no direct sum sees a lower constant below about 14.5. The corrected checker on the stored
  certificates at 3.90 and 3.70: exit 0 and the same verdict line as in `E3/torus_output_run2.txt`. Not re-run: the
  searches, the other certificates, `E2/zeros.py`.
