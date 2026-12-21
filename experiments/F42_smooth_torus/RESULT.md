# F42 result (2026-12-21): CsCl zero-free for Re s ≥ 2.310 (11/11 strips); zinc blende only from Re s ≥ 2.200 (2/8 strips, the lower six failed)
Producer: Claude. Tags `prereg/F42` and addenda a1–a3. Run: `E1/run.sh` under the shared lock, 2026-12-20T11:56 (queued behind F40) to 2026-12-21T04:58, rc 0. Output: `E1/run_output.txt`. One verdict file per strip in `E1/verdicts/` (certificate SHA-256, search line, checker output). Certificates (160 MB) stay on disk, are kept out of git, and can be regenerated deterministically.
**Gates and controls.**
- Partition self-test: 4 valid trees accepted, 7 invalid ones rejected.
- Mutant gate: **9/9** unsound checker mutants caught.
- On the top CsCl certificate: `--plant` passed (a planted zero is not certified), `drop_leaf` was caught by C1 (Kraft 262143/262144), and `--sound` passed.
- On every strip: C0, C1 (exact partition), C2 (tail formula ≥ a rigorous lower bound of the true tail), C5 and C6 passed.

**CsCl: all eleven strips [2.310, 2.365] certified.** Worst lower bounds of max(B1, B2) − slack, from 4.7e-7 to 8.2e-6, all positive; 55,956 to 326,808 leaves. Rule "without a gap": with F32 dominance (2.363), **Z_CsCl has no zero for Re s ≥ 2.310** (proposed tier B, after a verifier). This closes the strip [2.36, 2.363] that F34 had left open.

**Zinc blende: [2.200, 2.210] certified** (worst lower bounds 1.4e-6 and 3.5e-7). **The six strips [2.170, 2.200] failed** in the Arb checker, with worst lower bounds from −2.0e-5 to −9.9e-5. The f64 search had reported all six as certified. By the rule, the half-plane is the lowest s reached without a gap: **Re s ≥ 2.200**, with zinc blende dominance from F41, σ = 2.2065 (itself proposed, awaiting verification). The target 2.17 is **not** reached. The failed strips are reported as failed; no rerun with other parameters without a dated addendum.
**Observation, not a rescue.** On the failed strips, the f64 search slack (e.g. 0.0878 at 2.1725) is below the checker's slack (0.0882): the search omits part of the slack (term E, or the σ = s1 evaluation), and its margins of order 1e-4 do not survive it. A future search should use the checker's slack exactly (lesson to be recorded).
**What is not claimed.** Nothing for zinc blende in [2.17, 2.20). No tier is set; a cross-family verification of the strips (replay of the checker on the regenerated certificates) is owed.
