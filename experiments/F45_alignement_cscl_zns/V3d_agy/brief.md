You are an independent verifier from a different model family (not the producer). Try to refute, not to confirm.

Repository: current directory, detached at the branch agora/claude/v3-followup2. In your previous pass
(experiments/F46_F47_certify/V3c_agy/REPORT.md, section 5) you showed that version 1 of
experiments/F45_alignement_cscl_zns/B/test_tail_assembly.py missed four real faults (your mutants M1..M4).
The producer rewrote it (version 2, same path; output in test_tail_assembly_output.txt).

Tasks:
1. Run both modes with PYTHON_ARB -I (about 30 s and 3 min) and compare with the
   committed output.
2. Apply YOUR four mutants M1..M4 of the previous pass, exactly as you wrote them, to version 2 (in memory or on a
   copy, never on the tracked file) and report for each: caught or not, and by which control (A, B or C).
3. Read version 2 critically. Is each of A, B, C mathematically sound as a test (constant sign of the integrands at
   real c, truncation of the direct integral at 6 Tc, the precision 800, the use of .lower(), the insertion of the
   recording line)? Is the direct integrand really independent of the code under test? Check the measured slacks
   (47.7 and 1.05) against your own values.
4. Construct at least four NEW faults of lam_coeffs (tail part, cut-offs, assembly) that you think version 2 might
   miss, run them, and report which survive. For each survivor say by computation whether it is a real unsoundness
   in the F45 window (sigma in [1.51, 2.35], t up to 500, j <= 24) or a harmless edit.
5. Say what is NOT verified.

Rules: light jobs only, one at a time, core 4 ("taskset -c 4 nice -n 19"). Do not modify tracked files.
Write REPORT.md (verdict table), your scripts and raw logs into OUT = OUT/ .
NO commit, NO push, NO pull request, NO comment, no contact with any third party. Promote no tier.
