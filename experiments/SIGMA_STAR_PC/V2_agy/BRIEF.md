# VR-30 — independent verification of P-C stage 0 (sigma* of NaCl through the Hecke structure)

You are the verifier (Producer != Verifier). Repository clone: D:\xdev\optfrust-pb2b, branch agora/claude/sigma-star-pc.
Read: experiments/SIGMA_STAR_PC/PREREG_PC0.md, ADDENDUM_PC0_a1.md, RESULT_PC0.md, pc_coef.py, pc_identity.py, pc_search.py,
runs/*.json. Background: experiments/PINCE/PB/HECKE.md (relation (H)), experiments/PINCE/RESULT_PB2_B.md (certified zero).
Python with numpy/scipy/python-flint: D:\xdev\optfrust-pb2b-run\venv\Scripts\python.exe (set OPENBLAS_NUM_THREADS=1).
Work only inside D:\xdev\optfrust-pb2b\experiments\SIGMA_STAR_PC\V2_agy\ (create it). Do not edit any other file, do not commit,
do not push, no network beyond reading papers if you wish.

Tasks (write your OWN code, do not import the producer's modules):
1. Derivation: check by hand that Z_phi = (1 - chi(4)4^-s)^-1 prod_{p odd}[(1-chi(p)^2 p^-2s)(1-p chi(p)^2 p^-2s)]^-1 G_phi follows from
   (H) and r3(4n) = r3(n), and that identity S (PREREG section 3) is the right closed form, signs and the factor 2 included.
2. Identity S: recompute r3 exactly (integers, no FFT), b(n) = (-1)^n r3(n), g = b * c, and test S for all n <= 200000. Report mismatches.
3. Zeros: take best.phi and best.sigma from runs/g_P41_N200000.json and runs/g_P199_N200000.json; evaluate with your own code
   F(sigma, phi) = sum_{n<=N} x(n) (1-n/N)^2 n^-sigma exp(i sum_p phi_p v_p(n)) for x = g and for x = b (NaCl directly).
   Report |F| / sum|x w n^-sigma|.
4. sigma_max: with your own optimiser (any method), estimate the largest sigma with a zero on the torus of primes <= 41 and <= 199
   (N = 200000). Compare with 1.8701 and 1.9173. Try to beat them (a higher value would show the producer's search is local).
5. Read RESULT_PC0.md critically: are the scoring of predictions, the controls and the claims (tiers, "probably classical",
   the reading "true sigma* near 1.94") honest? List errors as D1, D2, ... with severity.
Write experiments/SIGMA_STAR_PC/V2_agy/REPORT.md with: verdict (accept / accept_with_notes / reject), findings, numbers, the commands
you ran. Keep your scripts and outputs in the same folder.
