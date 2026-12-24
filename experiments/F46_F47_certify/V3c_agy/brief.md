You are an independent verifier from a different model family (not the producer). Try to refute, not to confirm.

Repository: current directory, detached at the branch agora/claude/v3-followup. The producer claims, in
experiments/F46_F47_certify/RESULT.md (Addendum 2) and cuprite_210_width005_output.txt, that the cuprite strip
[2.0975, 2.1025] (width 0.005) is certified: search pad 0.00741, 7 147 883 nodes, certificate SHA-256 9d338316...914b,
checker 3 573 942 leaves, slack 0.1682787, worst lower bound 3.92e-8, rc 0.

Tasks:
1. Build rust/frustopt (torus_g, cert_check_g). Note: cert_check_g.rs differs from main by a comment only; check that
   with git diff origin/main -- rust/ and say so.
2. Replay: torus_g cuprite 13 20000 2.10 2.10 0.1 20000000 0.00741 <outdir> smooth o2, hash the certificate, then
   cert_check_g cuprite <cert> 2.0975 2.1025. Compare every number with the producer's output file. About 35 minutes
   of search and 30 of check on two cores: run each with nohup in the background and poll; no 10-minute limit.
3. Recompute independently (your own Arb/Python code, not the Rust) the three terms of the slack on this strip and
   check the pad 0.00741 against them, as you did in V3.
4. Two negative controls on the certificate (a strip it must not certify, and a deleted leaf).
5. Also run experiments/F45_alignement_cscl_zns/B/test_tail_assembly.py and "... mutants" with
   PYTHON_ARB -I ; say whether its reasoning (the tail bound exceeds the true tail by a
   factor >= 47.7, so dividing by 10 is still valid) is correct, and whether the test would miss a real fault.
6. Say what is NOT verified.

Rules: ONE heavy job at a time, on cores 4,5 only ("taskset -c 4,5 nice -n 19"). Do not modify tracked files.
Write REPORT.md (verdict table), commands and raw logs into OUT = OUT/ .
Do not keep certificate files larger than 200 MB after hashing and checking. NO commit, NO push, NO pull request,
NO comment, no contact with any third party. Promote no tier.
