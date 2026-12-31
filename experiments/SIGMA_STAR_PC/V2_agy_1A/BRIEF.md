# VR-31 — independent verification of P-C stage 1A (certified upper bound of sigma*(NaCl) by smooth-torus boxes)

You are the verifier (Producer != Verifier). Clone: D:\xdev\optfrust-pb2b, branch agora/claude/sigma-star-pc-1a.
Read: experiments/SIGMA_STAR_PC/PREREG_PC1A.md (tag prereg/SIGMA-PC-1A), E1A/check_cert_1a.py, E1A/mutants_1a.py, E1A/pad_for.py,
E1A/run_1a.ps1, E1A/verdicts/*.txt, E1A/dry_run_output.txt, and the F42 reference: experiments/F42_smooth_torus/PREREG.md,
experiments/F42_smooth_torus/E1/check_cert42.py, experiments/F42_smooth_torus/V2_gemini/REPORT.md, V2b_gemini/.
Certificates (not in git): D:\xdev\optfrust-pb2b-run\pc1a\certs\cert_nacl_<mid>.json. Rust proposer (untrusted):
D:\xdev\optfrust-pb2b-run\rust-target\release\torus.exe (source rust/frustopt/src/bin/torus.rs).
Python with python-flint/numpy: D:\xdev\optfrust-pb2b-run\venv\Scripts\python.exe (set OPENBLAS_NUM_THREADS=1).
Work only in D:\xdev\optfrust-pb2b\experiments\SIGMA_STAR_PC\V2_agy_1A\ . Do not edit other files, do not commit or push.
Run heavy jobs at BelowNormal priority, at most 4 processes at once.

Tasks:
1. Diff check_cert_1a.py against check_cert42.py; confirm the only change is the nacl material and that the NaCl coefficients
   a(n) = sum_{x^2+y^2+z^2=n} (-1)^(x+y+z) are right (compare with your own enumeration for n <= 20000).
2. Soundness of the claim for NaCl: is anything in the F42 argument (smooth main sum, non-smooth remainder, Z^3 tail with
   |a(n)| <= r3(n), strip term E, first/second-order bounds) specific to CsCl/ZnS and wrong for NaCl? Check the tail uses |a| <= r3.
3. Write your OWN leaf checker (do not import the producer's) and re-check the complete certificate of the LOWEST certified strip
   and of one other strip of your choice. Report certified yes/no and the worst lower bound.
4. Check that the half-plane claimed in RESULT_PC1A.md (if present; otherwise in the verdicts) has no gap: every strip from 2.24
   down to the claimed value has a verdict with certified=True and rc=0, consistent with the archived certificate SHA-256.
5. False arm: confirm the strip [1.850, 1.860] did not certify, and say whether that test is meaningful.
6. Audit the honesty of RESULT_PC1A.md if present (scoring of U1-U3, tiers, deviations). List findings D1, D2, ... with severity.
Write V2_agy_1A/REPORT.md: verdict (accept / accept_with_notes / reject), findings, numbers, commands.
