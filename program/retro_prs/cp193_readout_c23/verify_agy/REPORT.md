# Cross-Family V2 Verification Report: CP-193 Conductor-23 Compact Order Readout

Verifier: Antigravity (`agy`, cross-family relative to the Claude Code producer).
Target commit: `cc1b9923` (`main`, directory `program/retro_prs/cp193_readout_c23/`).
Verdict: **Accept with corrections** (core mathematics, certified guard, prime-power arithmetic, and unique `n = 1` decision are independently confirmed; three concrete corrections below should be applied before any upstream submission).
Proposed tiers (not set by AI): `[B]` (certified ball arithmetic, conditional on the formatting and `arb.max` fixes below) for `s3_23_guard.py` and `readout_c23.py`; `[X]` for the independent `mpmath` floating-point spectral cross-check in `verify_v2.py`. No tier promoted.

## SHA-256 of Audited Input Files

| File | SHA-256 |
|---|---|
| `README.md` | `a3ae06296c531cd59c9056464d88a7a91d94f7e3d63c62abfd18116016799cb7` |
| `readout_c23.py` | `87e9c2a29e24e88ffff153f3b0335ca85c80cca6401de772eb378a7e689cda45` |
| `brackets_T18.json` | `0821f9d7dbbb7f91dcab678803f7a41fe5e2dc917f93dce022a021e04918bd72` |
| `guard_T18.txt` | `b7f259950237462551aaffb0878d9ff329d0881f114e90b2fc46bcc6193a2bea` |
| `s3_23_guard.py` | `9d6ab1b1205ce5683252ebcb98d6937ef382bf16d5f5a105b2f807df846343e1` |
| `run_main.txt` | `1404cf5e1bc7091e0b27a551829b9a6f567ca2b6bb6ea50a6248ff82ac9dbb51` |
| `run_chi4_reproduce.txt` | `9200bdb3552958da6d3ca7fbcc74b1ec97f387001684e3b8b40615c0412cef06` |
| `run_variant_no_nulls.txt` | `c55543b519100608a30b75d1c1a57098ce2c19f38c741b65a71c4e6c72510ae9` |
| `run_mut_wrong_trace.txt` | `74155d171ee95948efcb3f33ee81bf97869ef0d1ca6969b41ba47c2f42f919b8` |
| `run_mut_no_powers.txt` | `8ede691270e98fd677b74e560a946ad53558934661e7db88f212845ee582578f` |
| `run_mut_tune_off.txt` | `b839bf48f978ccbadbe3e9f9bed86f6764825dc7ab34244c58793481ad24dcb9` |

## Task-by-Task Summary

### Task 1: Exact Re-run of `readout_c23.py` (6 modes) — CONFIRMED (with formatting finding)
All 6 modes (`main`, `chi4_reproduce`, `no_nulls`, `wrong_trace`, `no_powers`, `tune_off`) were re-run cleanly on 1 core (`nice -n 19`, `python-flint 0.9.0`; raw logs in `verify_agy/rerun_*.txt`). Every mode exited `rc=0` and matched the producer's `run_*.txt` JSON fields identically (0 non-timing differences across all 6 modes). However, see Finding 1 below regarding downward rounding of upper bounds in printed strings and `README.md`.

### Task 2: Independent Computation of Frobenius Data, Kernel Identity, and Spectral `C` — CONFIRMED
Executed via independent script `verify_agy/verify_v2.py` (results in `verify_agy/verify_v2_results.json`):
- **Frobenius law far beyond 3 000**: exhaustive root counting of `x^3 - x - 1 mod p` across all 303 primes `p <= 2000` gave **0 mismatches**; comparison against the direct Euler-pentagonal `q`-expansion of `eta(z) eta(23z)` up to **`N = 100 000`** (33x beyond the producer's `3 000`) gave **0 mismatches across 9 700 prime powers** and **0 mismatches across 59 088 coprime pairs**.
- **Rational kernel identity**: direct piecewise `mpmath` integration of the explicit kernel built from `BI` and `moment()` confirmed `int_{-log 96}^0 phi(x) e^{-s x} dx = J(s)` across 5 complex test points with max error **`6.49e-41`**, and boundary vanishing `|phi(0)| <= 4.8e-41`, `|phi(-log 96)| <= 1.4e-40`.
- **Independent zeros and explicit formula (`mpmath`, 40 dps)**: independent incomplete-gamma evaluation of `Lambda(s)` found 25 positive zeros up to `t = 35`, of which 9 lie in `(0, 18]` and **all 9/9 fall strictly inside `brackets_T18.json`**. Independent evaluation gives `Lambda(0) = Lambda(1) = 0.28119957432296184651 != 0`, confirming simplicity of the trivial zero at `s = 0`.
- **Spectral vs arithmetic `C`**: summing the 25 symmetric zero pairs plus the trivial zero at `s = 0` yields `C_spectral_no_contour = -0.370946355319875 - 0.000804715936788 i` (diff `2.04e-8`); adding the numerical left-contour integral on `Re w = -3/4` (`1.311e-8 + 3.123e-9 i`) yields `C_spectral_with_contour = -0.3709463422111349 - 0.00080471281348 i`, agreeing with the arithmetic `C = -0.370946334980 - 0.000804714277 i` to **`7.38e-9`** (over 6 orders of magnitude below `E`).

### Task 3: Analytic Error Budget (`E1`, `E2`, `E3`, `E4`) — SOUND ANALYTICALLY, 2 CODE/REPORTING FINDINGS
Re-derived from first principles:
- **Contour singularities**: `L(s, rho)` is entire (irreducible 2D Artin / weight-1 cusp form, no pole at `s = 1`), `J(s)` is entire (all denominator poles cancelled by numerator zeros), and between `Re w = 3/2` and `Re w = -3/4` the only non-strip singularity is the simple trivial zero at `s = 0` (`Lambda(0) != 0`; next trivial zero is at `s = -1 < -3/4`). No boundary term or pole is missing.
- **`E1` (guarded zeros)**: all 17 non-target guarded zeros (8 positive, 9 negative including the target conjugate) are included over their full certified bracket balls.
- **`E2` (remote zeros)**: `JC` bound for `b <= 0`, `Gb(y)` identity `|(1 + r^{x+iy})/2| = r^{x/2} sqrt(cos^2(hy/2) + sinh^2(hx/2))`, monotone tail beyond `YCUT = 60`, Hadamard inequality `Re(1/(2 + it - rho)) >= 1/(4 + (gamma - t)^2)` for `beta in [0, 1]`, and `LM2` tail bound are all mathematically valid. (See Finding 2 on `max(arb, arb)`.)
- **`E3` (left contour `Re w = -3/4`)**: functional equation, Binet bound `|t^2 + w^2| >= 33/16 > 2` on `Re w = 7/4`, exact `|cot(pi(-3/4 + iY))| = 1` (checked to `3e-31`), `LM74` tail, `|x| > 200` tail (`t + 2 <= 200`), and translate factor `T0^(-5/4)` are all mathematically valid.
- **`E4` (trivial zero at `s = 0`)**: exponent `J(-1 - it) G(-1/2 - it)` is exact.

### Task 4: Decision Logic & 4 New Independent Mutants — CONFIRMED
The decision logic (`consistent == [1] and big and ReB.lower() > 0`) rigorously excludes all integers `n >= 0` other than `1` using outward ball endpoints (fail-closed on overlap). Four new mutants were implemented and tested in `verify_agy/verify_v2.py`; **all 4/4 were caught**:
1. `mut1_flip_chi23_recursion` (`s_j = a(p) s_{j-1} + chi(p) s_{j-2}`, keeping primes `j=1` intact and corrupting only `j >= 2`): `Re C = +0.48208`, `consistent = []`, caught.
2. `mut2_wrong_target_bracket` (substitute bracket 1 `~7.159` for bracket 0 `~5.116`): `Re B = -0.000148`, `consistent = []`, caught.
3. `mut3_negated_C` (`-C`): `Re C = +0.37095`, `consistent = []`, caught.
4. `mut4_simulated_order2` (`2 * C`): `Re C = -0.74189`, `consistent = [2]`, `n = 1` rejected (caught).

### Task 5: Independent Re-run of Guard `s3_23_guard.py` at `T = 18`, `K = 450` — CONFIRMED
Executed `python3 -I s3_23_guard.py 18 1/16 "" 450` on 1 core (`nice -n 19`; log in `verify_agy/rerun_guard_T18.txt`, runtime 210 s, `rc=0`). Every non-timing JSON field matches `guard_T18.txt` identically (0 diffs), and all 9 rational brackets match `brackets_T18.json` exactly.

### Task 6: Findings, Corrections Required, and README Audit

1. **[Medium — Correct before upstream PR] Downward-rounded upper bounds (`E < 0.0133` and `E < 0.18566` are strictly false):**
   - In `run_main.txt`, `E_total = 0.013302771592646137 > 0.0133`. Yet `readout_c23.py` line 283 prints `E < {hi(E):.4f}` -> `E < 0.0133`, and `README.md` line 25 repeats `E < 0.0133`.
   - In `run_variant_no_nulls.txt`, `E_total = 0.18566139257185643 > 0.18566`, yet `README.md` line 32 claims `E < 0.18566` (and line 26 quotes `1.200e-3` / `7.583e-3` vs `1.200303e-3` / `7.583101e-3`).
   - *Impact*: The Arb decision itself uses `E.upper()` directly and is unaffected (`Re B / 2 = 0.18524 >> 0.01331`), but certified upper-bound statements must use ceiling/outward rounding (`E < 0.01331` or `E < 0.0134`, and `E < 0.18567` for `no_nulls`).
2. **[Low/Medium — Code hardening before upstream PR] Unsound `max(a.upper(), b.upper())` idiom on `python-flint` `arb` balls (`readout_c23.py` lines 226 & 230):**
   - `x.upper()` in `python-flint 0.9.0` returns an `arb` ball, not an exact `arf`. On overlapping balls (`a = [1.0 +/- 0.05]`, `b = [1.02 +/- 0.05]`), Python's built-in `max(a, b)` returns `a` and drops `b`'s higher upper endpoint because `b > a` is `False` (demonstrated in `verify_v2_results.json`).
   - *Impact on this run*: Checked directly across all 8 401 steps of the `E2` loop (`e2_loop_overlap_events = 0`, `worst` matches strict outward float `1.0053321703150092e-4`), so **no error occurred on this run**, but `arb.max(worst, v)` or strict outward endpoint comparison should be used.
3. **[Low — README wording accuracy] Remote-zero actual magnitude (`README.md` line 45):**
   - `README.md` states *"the remote-zero bound is about 1e-13 in reality against 7.6e-3 allowed"*. Our independent `mpmath` sum over the remote zeros in `18 < |gamma| <= 35` (dominated by the zero near `18.0807`) gives **`8.09e-12`** (~80x larger than `1e-13`, still ~9 orders of magnitude below `7.6e-3`). Update `1e-13` to `~1e-11` (or `8.1e-12`).
4. **[Low — Code hygiene] `dlog_left(Y)` float round-trip (`readout_c23.py` line 252):**
   - Adding `+ 1e-9` to `float(...)` is conservative on `|Y| <= 206` (float64 ulp `~3e-14`), though pure Arb `abs(Y).upper()` avoids float conversion altogether.
5. **README scope/overstatement check**: Aside from Findings 1 and 3, the README is commendably restrained — it explicitly frames the result as a finite consistency check under the guard, not a new zero or new order determination, and claims no tier.

*(Note: `review_first_filter/REPORT.md` was read only after completing all independent computations above. Findings 1, 2, and 3 above were not caught by the same-family filter, while our audit independently confirms the same-family filter's conclusions on the core mathematics and explicit formula.)*

## What Was Not Checked

- Upstream third-party repository files (`beta-radius12-guard-and-compact-readout.md`, `general-artin-twisted-compact-certificates.md`) were not fetched or contacted; the `chi4_reproduce` reference interval was checked against the numbers stated in `readout_c23.py` / `README.md`.
- The Frobenius law `a(p)` vs `eta(z) eta(23z)` was checked directly up to `100 000` (beyond `100 000` up to `1 161 818`, it rests on the Deligne-Serre / modular-Artin correspondence, corroborated by the `7.38e-9` spectral agreement).
- Mutants of `s3_23_guard.py` (`drop_a2`, `wrong_sign_C1`, `skip_top`) were not re-run in this session (only the full `T = 18, K = 450` guard run was re-executed).
