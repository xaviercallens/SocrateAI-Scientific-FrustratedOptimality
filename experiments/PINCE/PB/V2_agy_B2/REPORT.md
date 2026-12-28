# Cross-Model Independent Verification Report — VR-23 Second Pass (PINCE / PB, Stage B)

- **Verifier:** Gemini (independent model family; producer: Claude; adversarial role per `AGENTS.md` Rule 2)
- **Date:** 2026-12-28
- **Commit under review:** `924e51c` (`924e51c8418c96141020a6cda8fee7e9655e709c`; first pass on `745038b` gave `reject` in `experiments/PINCE/PB/V2_agy_B/REPORT.md`)
- **Audited files:** `experiments/PINCE/RESULT_PB_B.md`, `experiments/PINCE/ADDENDUM_PB_B_2026-12-28.md`, `experiments/PINCE/PB/pb_stageB.py`, `experiments/PINCE/PB/pb_check.py`, `experiments/PINCE/PB/pb_mutants.py`, `experiments/PINCE/PB/B/*`, `RESULTS_LOG.md`, `VERIFICATION_REQUESTS.md`, `LL.md`, `SHA256SUMS`
- **Epistemic tier:** None promoted (per `AGENTS.md` Rule 3).

## Verdict

accept_with_notes

---

## Executive Summary

All five findings (**F1–F5**) from the first-pass rejection (`745038b`) have been substantively resolved on the evaluator `pb_stageB.py`, the three regenerated Stage-B certificates (`B0_cscl_11.json`, `B2_cscl_7_11_19.json`, `B1_nacl_bracket.json` / `B1_nacl_3_5_11_17_29.json`), and `RESULT_PB_B.md`:

1. **F1 & F3 (Quadrature and ball-endpoint bounds — RESOLVED):** Both `pb_stageB.py:176` and `pb_check.py:92` now use $\rho^{-2(\text{GLn}-1)}$ ($\rho = 4$), which is the exact exponent of Trefethen (*ATAP*, Theorem 19.3) for a `GLn`-node Gauss–Legendre rule ($I_n$ has $n + 1 = \text{GLn}$ nodes, so $n = \text{GLn} - 1 \ge 0$). Re-derived from first principles for all $\text{GLn} \ge 1$ (including $\text{GLn} = 1$, where $|I(T_2) - I_0(T_2)| = 4/3 < 32/15$) and tested against extremal Chebyshev polynomials $T_{2\,\text{GLn}}$ and dense Bernstein-ellipse sampling (`V2_agy_B2/step1_bounds_check.py`). Outward ball-endpoint evaluation (`amax` in `pb_stageB.py:130-133,150,169` and `up` in `pb_check.py:54-56,83,92`, plus `PI * N * t0 > 2 * (sigU - 1)` in `pb_stageB.py:148` and `pb_check.py:81`) properly handles bases $< 1$ (`rez = 0.4375` on segment 1) as well as bases $> 1$. **No false mathematical inequality remains in `pb_stageB.py`.**
2. **Certificates & Independent Recomputation (RESOLVED):** `pb_check.py` accepts all four required certificate invocations (`B0_cscl_11.json`, `B2_cscl_7_11_19.json`, `B1_nacl_bracket.json`, and `B1_nacl_3_5_11_17_29.json 1.79 1.815`, all `rc = 0`). Every stored Arb ball radius exceeds the corrected $16\times$ scaled error bound: for **B1**, scaled bounds are `2.8275e-13` ($\sigma = 1.79$), `2.9012e-13` ($\sigma = 1.815$), and `9.9886e-13` ($\sigma = 3$); pre-serialization binary Arb radii (`~3.16e-13` and `~3.22e-13`) plus FLINT's `.str(25, radius=True)` outward decimal-midpoint truncation yield stored JSON radii **`5.16e-13`**, **`6.59e-13`**, and **`1.66e-12`**. Re-running B0 with `pb_stageB.py` reproduces all 15 non-timing fields bitwise (`V2_agy_B2/replay_B0_cscl_11.json`), and an independent 333-bit Double-Exponential Tanh-Sinh evaluator (`V2_agy_B2/step3_certificates_and_recompute.py`, split invariance `|t0=0.72 - t0=1.37| = 1.1e-51`) confirms B0, `C-direct CsCl {11}`, and `C-vac NaCl` strictly inside every certified ball.
3. **F4 & F5 (`RESULT_PB_B.md` — RESOLVED):** `RESULT_PB_B.md` now names both conditions (Hecke relation and Righetti Th. B) directly in §1 (lines 20–21), rounds every radius upward (`3·10⁻²⁸`, `4·10⁻²⁸`, `6·10⁻¹³`, `7·10⁻¹³`, and `2·10⁻¹²` at $\sigma = 3$), provides working reproduce commands in §4 (lines 59–61, verified end-to-end), and explicitly states all three deviations from the frozen addendum in §5 (lines 78–82). Every number in `RESULT_PB_B.md` matches the committed JSON and `.txt` outputs (`V2_agy_B2/step4_audit_result_doc.py`).
4. **F2 & Step 5 (Adversarial testing of rewritten `pb_check.py` — `accept_with_notes`):** All 33 producer mutants (`PB/B/mutants/`, plus `Cmut2_cscl_11.json`) and all 7 adapted first-pass custom mutants (`V2_agy_B2/adapted_first_pass_mutants/`) are refused (`rc = 1`). However, red-team testing with 8 new adversarial certificates (`V2_agy_B2/custom_mutants/`) and CLI invocations (`V2_agy_B2/step2_adversarial_checker.py`) uncovered **four remaining false-accept bypasses in the standalone checker `pb_check.py`** (**B2-F1** through **B2-F4**, including one regression **B2-F3** in the newly added 3-point CLI selector), plus two minor process/notation notes (**B2-F5**). None of **B2-F1..B2-F5** affect the mathematical validity of `pb_stageB.py` or any committed Stage-B certificate (`B0`, `B1`, `B2`), which use exact float `t0`/`U_exact`, consistent metadata, and ball radii far above 128-bit/256-bit ulps.

---

## Findings (Severity, `file:line`, Evidence)

### B2-F1 — `[MEDIUM]` Unsound Arb `<` termination in `pb_check.py` allows wide `t0` or `U_exact` ball strings to skip `QERR` completely (`qerr = 0`, `rc = 0`)
- **Location:** `experiments/PINCE/PB/pb_check.py:76,78,87-88`
- **Evidence:** (`V2_agy_B2/step2_adversarial_checker.py`, `V2_agy_B2/step2_adversarial_checker_output.txt` §3)
  - `pb_check.py:76,78` parses `t0 = arb(row["t0"])` and `U = arb(row["U_exact"])` without requiring pinpoint float strings (even though `"U_exact"` was added in `924e51c` specifically to represent exact IEEE float `U`), and lines 87–88 run `u1 = 1 / t0; while u1 < U: u2 = u1 * 2 if u1 * 2 < U else U`.
  - In `python-flint`, `A < B` evaluates to `True` iff `A.upper() < B.lower()`. Thus, whenever `u1` and `U` overlap (`u1.lower() < U.upper()` while `u1.upper() >= U.lower()`), `while u1 < U:` terminates immediately on iteration 0 with **`qerr = 0`**, completely omitting the quadrature error on `[u1.lower(), U.upper()]` (and when `U` is a wide ball with `u1.upper() < U.lower() <= 2 * u1.upper() < U.upper()`, `u2 = U` violates the dyadic segment invariant $u_2 \le 2 u_1$ required for `rez = 0.4375 * u1 > 0`).
  - **Accepted wrong certificate 1:** `V2_agy_B2/custom_mutants/new1_wide_t0_ball_GLn1_zero_QERR.json` (`t0 = "[0.500005 +/- 0.499995]"` $= [10^{-5}, 1.0]$, which contains $t_0 = 1.0$; `N = 10000000`; **`GLn = 1`**; `"QERR": "0"`; `"value_re"` radius `1e-60`) satisfies all checks on line 81 and returns **`ACCEPT` (`rc = 0`)**, even though at $t_0 = 1.0 \in t_0$, 1-point Gauss–Legendre on $[1, 24650]$ has true quadrature error $> 1 \gg |F_\chi(\sigma)| \approx 0.0076$.
  - **Accepted wrong certificate 2:** `V2_agy_B2/custom_mutants/new2_wide_U_exact_ball_GLn1_zero_QERR.json` (`t0 = "0.000041666666666666666667"` so $u_1 = 24000$; `U_exact = "[24650 +/- 1000]"` $= [23650, 25650]$; `N = 10000000`; **`GLn = 1`**; `"QERR": "0"`; `"value_re"` radius `1e-58`) returns **`ACCEPT` (`rc = 0`)**.
  - *Fix:* Enforce pinpoint decimal float strings for `t0` and `U_exact` (e.g., reject `"["` / `"+/-"` and parse via `repr(float(row["t0"]))` / `repr(float(row["U_exact"]))`, matching `pb_stageB.py:153,192`).

### B2-F2 — `[MEDIUM]` Hardcoded `ctx.prec = 128` in `pb_check.py` inflates explicit zero-radius (`+/- 0`) 256-bit `value_re` strings into false `ACCEPT` (`rc = 0`)
- **Location:** `experiments/PINCE/PB/pb_check.py:16,98-100`
- **Evidence:** (`V2_agy_B2/step2_adversarial_checker.py`, `V2_agy_B2/step2_adversarial_checker_output.txt` §3)
  - `pb_check.py:16` hardcodes `ctx.prec = 128`, ignoring `d["prec"]` (`256` on B0 and B2). When `v = arb(row["value_re"])` (line 98) parses a 256-bit decimal midpoint with **explicit zero radius** (`+/- 0`), FLINT rounds the decimal midpoint to 128 bits and assigns a `~0.5 ulp_128` conversion radius to `v`, which line 99 mistakes for the certificate's claimed error radius `v.rad()`.
  - **Accepted wrong certificate 3:** `V2_agy_B2/custom_mutants/new3_zero_radius_value_re_masked_by_prec128.json` (`"prec": 256`, `GLn = 42` so scaled error bound is `2.65e-43`, and `"value_re"` set to `"[0.007659131428756325957018466 +/- 0]"` and `"[-0.007586158173433573748234063 +/- 0]"` — explicitly claiming **zero radius**): at the certificate's 256-bit precision `v.rad() = 6.77e-81 << 2.65e-43` (37 orders of magnitude too small), yet at `ctx.prec = 128` `v.rad()` inflates to `2.51e-42 > 2.65e-43` and **`pb_check.py` prints `ACCEPT` (`rc = 0`)**.
  - *Fix:* Set `ctx.prec = max(128, int(d.get("prec", 128)))` before computing `PI` and parsing `arb` strings (and/or reject `"value_re"` strings without a positive explicit `+/-` radius).

### B2-F3 — `[MINOR]` Newly added CLI point-selection block (`pb_check.py:59-63`, introduced in `924e51c` for F4) silently ignores invalid `argv` lengths and accepts non-existent or reversed CLI brackets
- **Location:** `experiments/PINCE/PB/pb_check.py:59-63`
- **Evidence:** (`V2_agy_B2/step2_adversarial_checker_output.txt` §4)
  1. Line 60 (`if len(sys.argv) == 4:`) silently ignores any invocation with `len(sys.argv) == 3` or `>= 5` instead of refusing malformed arguments: `pb_check.py B/B0_cscl_11.json 999` and `pb_check.py B/B0_cscl_11.json 998 999 extra` ignore the CLI arguments and print **`ACCEPT` (`rc = 0`)**.
  2. Line 62 (`rows = [r for r in rows if any(arb(r["s"][0]).overlaps(z) for z in pick)]`) neither requires each CLI argument to match its own distinct row nor enforces `arb(sys.argv[2]) < arb(sys.argv[3])`: `pb_check.py B/B1_nacl_3_5_11_17_29.json "[1.80 +/- 0.05]" 99` prints **`ACCEPT` (`rc = 0`)** even though `s = 99` is absent from the certificate (because `[1.80 +/- 0.05]` overlaps both `1.79` and `1.815`), and `pb_check.py B/B1_nacl_3_5_11_17_29.json 1.815 1.79` accepts reversed CLI bounds.

### B2-F4 — `[MINOR]` `pb_check.py` accepts negative-midpoint error balls and contradictory `sign_re` / failed `controls` metadata
- **Location:** `experiments/PINCE/PB/pb_check.py:94-97,102`
- **Evidence:** **Accepted wrong certificate 4:** `V2_agy_B2/custom_mutants/new4_contradictory_metadata_and_negative_bounds.json` sets `"controls": {"C-fourier": {"ok": false}}`, `"sign_re": -1` on *both* rows (claiming no sign change and contradicting positive `value_re` at $\sigma = 1.873$), `"Wmax": "0"`, `"sum_abs_What": "0"`, `"segments": 0`, `"U": "0"`, and `"TAIL_D": "[-1000 +/- 1001]"`, `"TAIL_U": "[-1000 +/- 1001]"`, `"QERR": "[-1000 +/- 1001]"`. Because line 95 checks only `arb(row[name]).upper() >= rec.upper()` (without `arb(row[name]).lower() >= 0`) and ignores `sign_re` and `controls`, **`pb_check.py` prints `ACCEPT` (`rc = 0`)**.

### B2-F5 — `[NOTE]` `LL.md` lesson entry omitted (`AGENTS.md` Rule 6) and abbreviated 16-decimal B0/B2 midpoints in `RESULT_PB_B.md` §1 table
- **Location:** `LL.md:1-end`, `experiments/PINCE/RESULT_PB_B.md:11-12`, `experiments/PINCE/PB/pb_stageB.py:152`
- **Evidence:**
  1. `AGENTS.md` Rule 6 (*"Toute erreur trouvée (bug, mauvaise citation, énoncé vacant) va dans `LL.md` avec la correction"*) requires recording discovered bugs in `LL.md`; commit `924e51c` documented the $16\times$ Trefethen index bug (F1) and checker domain holes (F2) in `RESULT_PB_B.md` §5, `RESULTS_LOG.md`, and `VERIFICATION_REQUESTS.md`, but left `LL.md` unchanged (`git diff 745038b 924e51c -- LL.md` is empty; latest entry is `LL-48` from 27 Dec).
  2. In `RESULT_PB_B.md:11-12`, B0 and B2 midpoints are abbreviated to 16 decimal places without `…` (`+0,0076591314287563 ± 3·10⁻²⁸`, etc.), whereas the `10⁻²⁸` radii refer to the full 27-decimal-place JSON midpoints (`0.007659131428756325957018466`). (B1 on line 13 prints all 12 decimal places matching `10⁻¹³`.)
  3. Dead tautological assertion `assert (c / t0) >= 1 or True` remains at `pb_stageB.py:152` (harmless because `Ebound` holds for all $c x > 0$ and `assert c * U >= 1` is enforced on line 153).

---

## Step-by-Step Verification Details

### Step 1 — F1 & F3 Mathematical Bounds (`PASS`)
- **Script & raw output:** `experiments/PINCE/PB/V2_agy_B2/step1_bounds_check.py`, `step1_bounds_check_output.txt`.
- **Trefethen ATAP Theorem 19.3 re-derivation:** Let $I_{\text{GL}, N}$ be the $N$-node (`N = GLn >= 1`) Gauss–Legendre rule on $[-1, 1]$, exact for polynomials of degree $\le 2N - 1$ (Trefethen's $(n+1)$-point rule $I_n$ has $n = N - 1 = \text{GLn} - 1 \ge 0$). If $g$ is analytic inside and on $E_\rho$ ($\rho > 1$) with $|g| \le M$ on $E_\rho$, its Chebyshev coefficients satisfy $|a_j| \le 2 M \rho^{-j}$ ($j \ge 1$). Errors vanish for $j < 2N$ and odd $j$. For $j = 2m \ge 2N$: if $m \ge 2$, $|I(T_{2m}) - I_{\text{GL}, N}(T_{2m})| \le \frac{2}{4m^2 - 1} + 2 \le \frac{32}{15}$; if $N = 1$ and $m = 1$, $I(T_2) = -2/3$ and $I_{\text{GL}, 1}(T_2) = 2 T_2(0) = -2$ have the same sign, so $|I(T_2) - I_{\text{GL}, 1}(T_2)| = \frac{4}{3} = \frac{20}{15} < \frac{32}{15}$. Scaling by half-length $h = (u_2 - u_1)/2$ yields:
  $$|I - I_{\text{GL}}| \le h \cdot \frac{32}{15} \sum_{m=\text{GLn}}^\infty 2 M \rho^{-2m} = \frac{64 M \rho^{-2(\text{GLn}-1)}}{15(\rho^2 - 1)} h.$$
  Verified against $g(w) = T_{2\,\text{GLn}}(w)$ at $\rho = 4$ for $\text{GLn} \in \{1, 2, 4, 10, 28, 40\}$ (`step1_bounds_check_output.txt` §1): `new_bound` holds for all six (`2.2756 > 1.5611`), whereas `old_bound` fails for all six (`0.1422 < 1.5611`).
- **Poisson & Bernstein-ellipse inequalities (`Ebound`, `Mbound`, `TAIL_D`, `TAIL_U`):**
  - On any segment $[u_1, u_2]$ with $0 < u_1 < u_2 \le 2 u_1$ (including the final truncated segment $[u_1, U]$), $E_4$ has semi-major axis $17/8$, so $\min_{w \in E_4} \operatorname{Re} z(w) = \frac{25 u_1 - 9 u_2}{16} \ge \frac{7}{16} u_1 = 0.4375 u_1 > 0$ and $\max_{w \in E_4} |z(w)| = \frac{25 u_2 - 9 u_1}{16} \le \frac{41}{32} u_2 = 1.28125 u_2$.
  - For $E(x) = \sum_{k \ge 1} e^{-c k^2 x}$ ($x > 0$), $(k-1)(k-2) \ge 0 \implies k^2 \ge 1 + 3(k-1)$ for all $k \in \mathbb{Z}_{\ge 1}$ proves $E(x) < \frac{e^{-cx}}{1 - e^{-3cx}} = a_2(x)$, and right-endpoint Riemann comparison proves $E(x) < \int_0^\infty e^{-c x t^2}\,dt = \frac{1}{2}\sqrt{\frac{\pi}{cx}} = a_1(x)$ for all $x > 0$ (verified at 2048-bit precision across $c x \in [10^{-6}, 50]$).
  - Empirical 128-point sampling on $E_4$ across four segments of B0 (including $[1, 2]$ where $\text{rez} = 0.4375 < 1$ and $[16384, U]$ where $U < 2 u_1$) confirms $\sup_{E_4} |f| \le \text{Mbound}$ and $|I_{\text{GL40}} - I_{\text{GL4}}| \le \text{QERR}_4$ with wide safety margin (`step1_bounds_check_output.txt` §4).
- **F3 re-check (`amax` / `up`):** Verified across pinpoint and ball bases $b \in \{0.4375, 0.875, 1.0, 1.75, [0.4375 \pm 0.01], [2.5 \pm 0.1]\}$ and wide exponent ball $s \in [1.70, 2.00]$ (`step1_bounds_check_output.txt` §3).

### Step 2 — Adversarial Audit of `pb_check.py` (F2)
- **Script, outputs & JSONs:** `V2_agy_B2/step2_adversarial_checker.py`, `step2_adversarial_checker_output.txt`, `V2_agy_B2/adapted_first_pass_mutants/*.json` (7 files), `V2_agy_B2/custom_mutants/*.json` (8 files).
- **Producer mutants:** Re-ran all 34 JSONs in `experiments/PINCE/PB/B/mutants/` (33 `pb_mutants.py` files across B0, B1, B2 + `Cmut2_cscl_11.json`): **34/34 refused (`rc = 1`)**.
- **Adapted first-pass custom mutants:** All 7 first-pass custom mutants adapted to `U_exact` and $16\times$ `QERR` (`loophole1_unchecked_q`, `loophole2a_reversed_bracket`, `loophole2b_identical_s_opposite_values`, `loophole3_negative_tail_d_zero_radius`, `wrong_B0_T11_13_same_q`, `wrong_B0_different_T`, `wrong_B1_radius_shrunk_10x`): **7/7 refused (`rc = 1`)**.
- **New wrong certificates:**
  - `new5_even_prime_2_in_T.json`, `new6_carmichael_561_in_T.json`, `new7_tiny_nonzero_imag_s.json`, `new8_B1_radius_between_1x_and_16x_QERR.json` (`2.50e-13 < 2.83e-13`): **4/4 refused (`rc = 1`)**.
  - `new1_wide_t0_ball_GLn1_zero_QERR.json`, `new2_wide_U_exact_ball_GLn1_zero_QERR.json`, `new3_zero_radius_value_re_masked_by_prec128.json`, `new4_contradictory_metadata_and_negative_bounds.json`, plus malformed CLI selections: **accepted (`rc = 0`)**, reported as **B2-F1..B2-F4**.

### Step 3 — Certificate Checks, Radii Verification & Independent Recomputation (`PASS`)
- **Script & raw output:** `V2_agy_B2/step3_certificates_and_recompute.py`, `step3_certificates_and_recompute_output.txt`, `V2_agy_B2/replay_B0_cscl_11.json`.
- **Checker runs:**
  - `pb_check.py B/B0_cscl_11.json` -> `ACCEPT` (`rc = 0`)
  - `pb_check.py B/B2_cscl_7_11_19.json` -> `ACCEPT` (`rc = 0`)
  - `pb_check.py B/B1_nacl_bracket.json` -> `ACCEPT` (`rc = 0`)
  - `pb_check.py B/B1_nacl_3_5_11_17_29.json 1.79 1.815` -> `ACCEPT` (`rc = 0`)
  - `pb_check.py B/B1_nacl_3_5_11_17_29.json` (no args) -> `REFUSE` (`rc = 1`), `... 1.815 3` -> `REFUSE` (`rc = 1`).
- **Corrected scaled bounds vs stored radii (at full certificate precision):**

  | Certificate | $\sigma$ | Recomputed scaled bound | `value_im` radius | Stored `value_re` radius | Margin $\|F_\chi\| / \text{rad}$ |
  |---|---:|---:|---:|---:|---:|
  | `B0_cscl_11.json` (`256b`) | `1.873` | `6.6150e-41` | `6.62e-41` | `2.29e-28` | `3.34e+25` |
  | `B0_cscl_11.json` (`256b`) | `1.893` | `6.7958e-41` | `6.80e-41` | `3.65e-28` | `2.08e+25` |
  | `B2_cscl_7_11_19.json` (`256b`) | `2.100` | `1.3309e-33` | `1.34e-33` | `3.28e-28` | `3.29e+25` |
  | `B2_cscl_7_11_19.json` (`256b`) | `2.130` | `1.3819e-33` | `1.39e-33` | `3.19e-28` | `3.35e+25` |
  | `B1_nacl_bracket.json` (`128b`) | `1.790` | `2.8275e-13` | `2.83e-13` | `5.16e-13` | `1.86e+11` |
  | `B1_nacl_bracket.json` (`128b`) | `1.815` | `2.9012e-13` | `2.91e-13` | `6.59e-13` | `1.30e+11` |
  | `B1_nacl_3_5_11_17_29.json` (`128b`) | `3.000` | `9.9886e-13` | `9.99e-13` | `1.66e-12` | `2.43e+12` |

  *(Note on B1 `5.16e-13` / `6.59e-13` vs `~3.2e-13`: internal binary Arb radii before decimal formatting are `~3.16e-13` and `~3.22e-13`; FLINT's `.str(25, radius=True)` rounds the printed decimal midpoints `0.095770295471` and `-0.085552474735` to $10^{-12}$ and adds the exact decimal-midpoint truncation `2.0e-13` and `3.4e-13` outward into `5.16e-13` and `6.59e-13`.)*
- **51-digit independent Tanh-Sinh cross-check (`prec = 333`, $t_0 = 0.72$ vs $t_0 = 1.37$, no Gauss–Legendre):**
  - B0 $\sigma = 1.873$: `+0.007659131428756325957018466228...` (`|diff_t0| = 1.12e-51`, distance to JSON midpoint `2.28e-28 <= 2.29e-28`).
  - B0 $\sigma = 1.893$: `-0.007586158173433573748234062635...` (`|diff_t0| = 1.15e-51`, distance to JSON midpoint `3.65e-28 <= 3.65e-28`).
  - `C-direct CsCl {11}` $\sigma = 3$: distance to JSON midpoint `2.93e-26 <= 2.93e-26`; `C-vac NaCl` $s_0$: `9.71e-34 <= 2.52e-33` (re), `1.05e-33 <= 2.61e-33` (im).

### Step 4 & 5 — `RESULT_PB_B.md` Line-by-Line Audit & Regression Check (`PASS WITH NOTES`)
- **Script & raw output:** `V2_agy_B2/step4_audit_result_doc.py`, `step4_audit_result_doc_output.txt`.
- Verified `SHA256SUMS` (`sha256sum -c --quiet SHA256SUMS` -> `0` errors) and `ADDENDUM_PB_B_2026-12-28.md.sha256` (`OK`).
- Verified all midpoints, upward-rounded radii, dual conditionality statement in §1 (`RESULT_PB_B.md:20-21`), controls (`C-direct`, `C-vac` $|Z(s_0)| = 3.1\cdot 10^{-14}$, $Z'(s_0) \approx -6.37 - 1.84i$, Newton step $4.7\cdot 10^{-15}$, `C-mut` 33/33, `C-mut2` `-0.173512` vs `-0.155745`, `C-fourier` `1.3e-30`), updated timings (`< 1 s/pt` for B0, `120 s` for B2, `1 h 26` wall / `3.42` core-hours $\approx$ `3,4 h-cœur` and `1,1 h-cœur/pt` for B1 in `B1_nacl_time.txt`), working reproduce commands from `experiments/PINCE/`, and all three addendum-deviation disclosures in §5 (`RESULT_PB_B.md:78-82`).

---

## Commands Run

```bash
sha256sum -c --quiet SHA256SUMS && sha256sum -c experiments/PINCE/ADDENDUM_PB_B_2026-12-28.md.sha256
timeout 240 taskset -c 2,3 nice -n 19 $PY -I experiments/PINCE/PB/V2_agy_B2/step1_bounds_check.py
timeout 240 taskset -c 2,3 nice -n 19 $PY -I experiments/PINCE/PB/V2_agy_B2/step2_adversarial_checker.py
timeout 240 taskset -c 2,3 nice -n 19 $PY -I experiments/PINCE/PB/V2_agy_B2/step3_certificates_and_recompute.py
timeout 240 taskset -c 2,3 nice -n 19 $PY -I experiments/PINCE/PB/V2_agy_B2/step4_audit_result_doc.py
```

---

## Not verified

- Full 1.5-hour (`3.4` core-hour) Arb theta-Mellin replay of `B1_nacl_3_5_11_17_29.json` ($q = 81\,345$), explicitly excluded by instruction (*"Do NOT rerun B1 (1.5 h)"*) and the 4-minute per-command timeout (`timeout 240`); B1 midpoints and signs were cross-checked against Hecke-free direct Aitken $\Delta^2$ sums in the first pass (`V2_agy_B/step3a_direct_richardson_output.txt`) and B1's updated error bounds and radii were verified independently at 128-bit and 256-bit precision here.
- Original published text/proofs of Righetti (`arXiv:1601.05212v3`, Theorem B), Bohr (*Math. Ann.* 79, 1918), and exact proposition numbers in Shimura (*Ann. of Math.* 97, 1973) and Koblitz (GTM 97, Ch. IV §3) for the weight-$3/2$ Hecke relation $r_3(p^2 n) = (p + 1 - (-n/p))r_3(n) - p r_3(n/p^2)$, as well as a Lean proof of `lean/Harmonic/BohrBridge.lean` (`Statement` P4 is unproved by design).
- ZnS twisted configurations ($2 \in T$), explicitly deferred in `ADDENDUM_PB_B_2026-12-28.md`.
