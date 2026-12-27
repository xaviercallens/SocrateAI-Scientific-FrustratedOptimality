# WENG6 round — log (25 December 2026)

Written with AI assistance (Claude Code, producer). Protocol: `../PREREG_WENG6.md` and its three addenda, applied as they are.
Nothing here is a proof; nothing is presented as new (`../LITTERATURE_LS.md`). No tier is set.

## Order of events
1. Evaluator written (`weng6_arb.py`): one-dimensional theta series, rotated Mellin contour, Arb balls, matrix products for the
   scan of a vertical line. Hot loops are inside Arb (compiled), driven from Python.
2. `controls.py`, first run: **two lines FAILED** (`out/controls_v1_FAILED_reference_truncated.txt`): the reference sum of
   incomplete gamma functions was cut at norm 30, which is not enough at Re s = -0.4 (gap 5e-22 against a threshold 1e-25).
   The threshold was not changed; the reference sum was extended to norm 70. Second run: all as stated (`out/controls.txt`),
   gaps 5e-76 to 6e-69 (corrected after verification; first written 5e-69 to 9e-76), and the mutant with the wrong dual lattice is detected (gap 0.56).
3. Mandatory control of the preregistration, T = 80 (`cfg_trial80.json`, counts in `out/trial80_analysis.txt`): 53 zeros and
   none off the line for a = 2^(-1/2), 0.74, 0.77; 54 zeros with 4 off the line for a = 0.69; 53 with 8 off the line for
   a = 0.65. Identical to `../RESULT_WENG5_check.json`. Winding totals are integers to 4 decimals.
4. Lagarias–Suzuki witness (`ls_witness.py`): first run ended with exit code 1 (`out/ls_witness_v1_EXIT1_extra_condition.txt`)
   because the script also required "no avoided-crossing candidate", a condition of mine that is not in the addendum and
   that is wrong (a function with all its zeros on the line showed one candidate). With the criterion of the addendum
   (0 off the line, integer total): passed for T = 1 (150 zeros) and T = 2 (185 zeros), window Im s <= 160. T = 1/2,
   run as an observation: 185 zeros, 68 off the line.
5. Only then: the sweeps at T = 160 and 320.

## Deviations from the protocol, stated
- "Functional equation at 1e-12": in this formulation the functional equation holds by construction (the average over a
  symmetric window is its own dual), so that test would pass whatever the code does. It is replaced by controls K2 (theta
  inversion) and K3 (comparison with incomplete gamma sums), which can fail.
- "Sweep a in [0.68 ; 0.80]": the grid computed is wider, [0.68 ; 0.86] at every height, plus a = 2^(-1/2). The verdicts
  use the preregistered ranges only.
- Third addendum (the margin m_a): not done.
- The result files contain a field `first_avoided_crossing`; it is not used (false positives on unnormalised values).
- Zero counts are sampled (step 0.02 on the line, 0.05 on the side), not certified.
6. Setting A (`cfg_main_A.json`): a first launch was stopped by the end of a session during the horizontal segments; it was
   restarted from the beginning, detached. 3676 s. Then the fine sweep C (step 0.0005, 927 s) and setting B (2970 s).
7. Results and verdicts: `RESULT.md`. The frozen criteria were applied by `analyse.py`, written before the outputs existed
   except for one edit made after the T = 80 trial (removal of an observation that had false positives).
