# Cross-Model Independent Verification Report — VR-23 Fourth Pass (`pb_check.py` only)

- **Verifier:** Gemini (independent model family; producer: Claude; adversarial role per `AGENTS.md` Rule 2)
- **Date:** 2026-12-28
- **Commit under review:** `ea3a074` (diff from third-pass commit `dc1c038`; checker rewrite in `7c9fe99`)
- **Scope:** Checker-only fourth pass on `experiments/PINCE/PB/pb_check.py`, `experiments/PINCE/PB/pb_stageB.py` (`amax_list`), `experiments/PINCE/PB/pb_mutants.py`, `experiments/PINCE/RESULT_PB_B.md` §7, `experiments/PINCE/PB/B/check_output.txt`, red-team wrong certificates, and regression checks on `experiments/PINCE/PB/B/*.json`, `PB/B/mutants/*.json`, `V2_agy_B2/*_mutants/*.json`, and `V2_agy_B3/wrong_certs/*.json`.
- **Epistemic tier:** None promoted (per `AGENTS.md` Rule 3).

## Verdict

reject

*(Scope note on verdict: the three unchanged Stage-B certificates `B0_cscl_11.json`, `B2_cscl_7_11_19.json`, and `B1_nacl_bracket.json` / `B1_nacl_3_5_11_17_29.json` remain mathematically valid and accepted as verified in `V2_agy_B2/REPORT.md`. This `reject` applies specifically to the `7c9fe99` / `ea3a074` rewrite of `pb_check.py` and `RESULT_PB_B.md` §7: `pb_check.py` accepts **nine** new wrong certificates `wc1..wc9` — led by a **major** internal `NaN`-poisoning chain that wipes `QERR` to `"0"` on `GLn = 1, N = 1` when true segment-1 `QERR` exceeds $8.8 \times 10^{89}$, plus a **medium** interval-soundness underestimation of `QERR` and `value_re` radius introduced directly by the new `(u1 * 2).union(U)` closure — and **falsely refuses two valid certificates** generated directly by `pb_stageB.py`.)*

---

## Step-by-Step Summary

### 1. Audit of `git diff dc1c038 ea3a074` (`B3-F1..F8`, `B3-FR1..FR2`)

Script & raw output: `experiments/PINCE/PB/V2_agy_B4/step1_diff_audit.py`, `step1_diff_audit_output.txt`.

| Third-pass item | Status in `ea3a074` | Assessment (`pb_check.py` / `pb_stageB.py` lines & side effects) |
|---|---|---|
| **B3-F1** (wide `s[0]` ball + Python `max()` on overlapping `arb` balls) | **Closed (introduces B4-FR1)** | `upmax` (`pb_check.py:76-83,128`) and `amax_list` (`pb_stageB.py:93,136-140`) take maxima on `.upper()`, and `pinpoint()` on `r["s"][0]` (`pb_check.py:135`) rejects `V2_agy_B3/wrong_certs/wc1` (`rc = 1` in both 2-arg and 4-arg modes). **Side effect:** `pinpoint()` demands relative radius $< 2^{-100} \approx 7.89 \times 10^{-31}$, whereas `pb_stageB.py:215` writes `s.real.str(30)` (30 significant decimal digits $\approx 99.66$ bits, truncation radius up to $0.5 \times 10^{-29}/d_1 > 2^{-100}$ for $d_1 < 6.33$), falsely refusing valid `pb_stageB.py` certificates on $>30$-digit real inputs (**B4-FR1**). |
| **B3-F2** (`ball()` accepted explicit `+/- 0` at `prec = 256`) | **Closed on `value_re` (B4-F3 open)** | `value_ball()` (`pb_check.py:61-68`) parses the explicit written radius token `vr` and checks `vr > 0` and `vr >= need` (`line 199`); `V2_agy_B3/wrong_certs/wc2` is refused (`rc = 1`). **Remaining gap:** `vr` has no floor from `prec` or `sig.rad()`, allowing impossible sub-ulp written radii (`1e-85` at `prec = 128` when `s[0]` has radius `1.4e-30`, **B4-F3**), and `value_im` (`line 196`) uses `num()` rather than `value_ball()`. |
| **B3-F3** (unvalidated `"prec"` clamped to `128`) | **Closed (B4-F4 open)** | `pb_check.py:109` enforces `type(prec) is int` and `128 <= prec <= 4096`; `V2_agy_B3/wrong_certs/wc3` is refused (`rc = 1`). However, `C-fourier` is not recomputed, so setting `"max_abs_diff": "0"` promotes a 128-bit certificate to `"prec": 4096` (**B4-F4**). |
| **B3-F4** (`[±inf +/- 1]` and `"inf"` accepted) | **Closed on input parsing, BUT internal NaN bypass open (B4-F1, B4-F9)** | `DEC` (`line 24`) and `a.is_finite()` (`line 49`) reject non-finite input strings on checked rows (`V2_agy_B3/wrong_certs/wc4` refused, `rc = 1`). **Critical internal gap:** at large finite `t0` (`3 * c * rez < 2^-prec`), `1 - (-3 * c * rez).exp()` contains `0` on `pb_check.py:188`, producing an internal `NaN` ball `a2 = [nan +/- inf]` that `E = a1 if a1 < a2 else a2`, `st.upper() < rec.upper()` (`line 193`), and `up()` (`lines 76-78, 198`) silently discard, **wiping `QERR` to `"0"`** (**B4-F1**). Unselected rows in 4-arg mode also still accept `"inf"` (**B4-F9**). |
| **B3-F5** (`"s"` as string `"20+9.416457i"` indexed as `'2','0'`) | **Closed (introduces B4-FR2)** | `pb_check.py:134-136` enforces `type(r["s"]) is list and len(r["s"]) == 2` and `num(r["s"][1]) == 0`; `V2_agy_B3/wrong_certs/wc5` is refused (`rc = 1`). **Side effect:** checking `Im s == 0` on *all* rows at `line 136` before 4-arg filtering (`lines 137-144`) falsely refuses valid multi-point `pb_stageB.py` files that include an unselected complex control point (**B4-FR2**). |
| **B3-F6** (empty `T = []` + boolean `q = true` + float `p**.5`) | **Closed** | `is_int`, `math.isqrt(p)`, non-empty `T`, and `is_int(q) and q == qq` (`lines 39-40, 86-87, 104-108`) close `B3-F6` (`V2_agy_B3/wrong_certs/wc6` refused, `rc = 1`). |
| **B3-F7** (`value_im`, `C-fourier` diff, stored `TAIL_D >> vr`, negative `Wmax`/`U`) | **Partially closed (B4-F5 open)** | `V2_agy_B3/wrong_certs/wc7` is refused (`rc = 1`), **but** `Wmax`, `sum_abs_What`, and `U` (`lines 165-169`) only test `num(...).overlaps(...)` without bounding radius or sign (accepting `"[-999 +/- 2000]"`), and `TAIL_D`/`TAIL_U`/`QERR` (`lines 191-193`) accept wide balls `[0.501*rec +/- 0.500*rec]` with halved midpoints and `0.001*rec` lower bounds (**B4-F5**). |
| **B3-F8** (JSON booleans, floats, Unicode digits) | **Partially closed (B4-F6..F9 open)** | `V2_agy_B3/wrong_certs/wc8` is refused (`rc = 1`), **but** negative written ball radii (`DEC` in `RE_BALL`/`RE_ZERO`) and trailing `\n` (`$` instead of `\Z`, **B4-F6**), `row["seconds"]`, `d["note"]`, and extra keys in `d["controls"]` (**B4-F7**), duplicate JSON keys (`json.load` on `line 97`, **B4-F8**), and unselected rows in 4-arg mode (**B4-F9**) remain open. |
| **B3-FR1** (false refusal of non-dyadic `--t0=0.3 --prec=128`) | **Closed** | `pinpoint()` accepts balls with relative radius $< 2^{-100}$; `valid1_t0_0p3_prec128.json` is accepted (`ACCEPT`, `rc = 0`). |
| **B3-FR2** (false refusal when `2 * u1` overlaps `U`) | **Closed for valid runs, BUT introduces B4-F2** | `valid2_t0_10_U_1638p4.json` is now rightly refused for `0 ∈ value_re`, and non-zero `valid_B3_FR2_t0_10_U_26214p4_accepted.json` is accepted (`rc = 0`). **New soundness bug (`pb_check.py:182,186`):** `(u1 * 2).union(U)` allows $u_2 > 2 u_1$ within `pinpoint()`'s $2^{-100}$ ball slack, invalidating the $u_2 \le 2 u_1$ Bernstein-ellipse constants `0.4375` and `1.28125` and strictly underestimating `QERR` and `need` (**B4-F2**). |

### 2. Red-Team Wrong Certificates (`step2_redteam_wrong_certs.py`)

Nine distinct wrong certificates were constructed in `experiments/PINCE/PB/V2_agy_B4/wrong_certs/`; **all 9 are accepted (`ACCEPT`, `rc = 0`) by `ea3a074` `pb_check.py`** (`step2_redteam_wrong_certs_output.txt`) — **8/8 in default 2-argument mode** and **1/1 in 4-argument mode** — reported below as **B4-F1** through **B4-F9**, alongside the two new false refusals **B4-FR1** and **B4-FR2**.
*(Auxiliary note: `aux_certs/aux_unsorted_T_B1_nacl.json` confirmed that reversed `"T": [29, 17, 11, 5, 3]` matching `"q": 81345` is accepted `rc = 0`, which is mathematically benign because $T$ is a set of primes; shifted midpoints with large radii excluding `0` are out of scope by design and not claimed.)*

### 3. Regression Check on Valid Certificates & Mutant Suites (`step3_regression_suite.py`)

Script & raw output: `experiments/PINCE/PB/V2_agy_B4/step3_regression_suite.py`, `step3_regression_suite_output.txt`.
- **Valid Stage-B certificates (unchanged in `dc1c038..ea3a074`, `0` diff lines, `sha256sum -c --quiet SHA256SUMS` `rc = 0`):**
  - `B/B0_cscl_11.json` -> `ACCEPT` (`rc = 0`)
  - `B/B2_cscl_7_11_19.json` -> `ACCEPT` (`rc = 0`)
  - `B/B1_nacl_bracket.json` -> `ACCEPT` (`rc = 0`)
  - `B/B1_nacl_3_5_11_17_29.json 1.79 1.815` -> `ACCEPT` (`rc = 0`)
- **Producer mutant suite (`PB/B/mutants/*.json`):** **103/103 refused (`rc = 1`)** (102 `pb_mutants.py` mutants + `Cmut2_cscl_11.json`).
- **Earlier V2 suites:** **8/8** in `V2_agy_B2/custom_mutants/`, **7/7** in `V2_agy_B2/adapted_first_pass_mutants/`, **8/8** in `V2_agy_B3/wrong_certs/`, and **7/7** malformed CLI invocations **refused (`rc = 1`)**.

---

## Findings (Severity, `file:line`, Evidence)

### B4-F1 — `[MAJOR]` Internal `NaN`-poisoning in `E`, `st.upper() < rec.upper()`, and `up()` wipes `QERR` to `"0"` (`GLn = 1`, `N = 1`, `vr = 1e-60` accepted when true `QERR` $\ge 8.8 \times 10^{89}$)
- **Location:** `experiments/PINCE/PB/pb_check.py:76-78,188,193,198` (same `Ebound` pattern in `experiments/PINCE/PB/pb_stageB.py:161-164`)
- **Evidence:** (`wrong_certs/wc1_large_t0_Ebound_nan_wipes_QERR_to_zero.json`, `step2_redteam_wrong_certs_output.txt`)
  - At `"prec": 128`, `"t0": "1e45"`, `"N": 1`, `"GLn": 1`, `"U_exact": "24649.917586072752"`, `"segments": 165`, every domain check on lines `172, 179, 185` passes (`t0 > 0`, `PI * N * t0 > 2 * (su - 1)`, `ratio < 1`, `c * U >= 1`, `1/t0 < U`, `nseg <= 10000`).
  - On the early dyadic segments (`u1 = 1e-45`), `3 * c * rez ≈ 8.5e-48 < 2^-128`, so `(-3 * c * rez).exp()` rounds to a ball containing `1`, `1 - (-3 * c * rez).exp()` contains `0`, and `a2 = (-c * rez).exp() / (1 - (-3 * c * rez).exp())` divides by zero, yielding `[nan +/- inf]`.
  - Because `a1 < a2` evaluates to `False` when `a2` is NaN, `E = a1 if a1 < a2 else a2` (`line 188`) selects **`a2` (`[nan +/- inf]`)** instead of the valid finite bound `a1`, poisoning `qerr` to `[nan +/- inf]`.
  - Next, `if st.upper() < rec.upper():` (`line 193`) evaluates `0 < nan` as **`False`**, allowing `"QERR": "0"` to pass without error.
  - Finally, `up(tail_d + tail_u + qerr, stored)` (`lines 76-78, 198`) evaluates `a > b` (`nan > 1e-65`) as **`False`** and returns `b = stored` (`1e-65`), discarding `qerr` altogether! **`pb_check.py` prints `ACCEPT` (`rc = 0`)** on `GLn = 1, N = 1, QERR = "0", vr = 1e-60` despite true segment-1 `QERR` exceeding $8.808 \times 10^{89}$ ($> 10^{149}\times$ underestimation).
  - *Fix:* In `E` (`pb_check.py:188` and `pb_stageB.py:163`), only consider `a2` when `(1 - (-3 * c * rez).exp()) > 0` (or pick `a1` whenever `not a2.is_finite()`, e.g. `E = a2 if (a2.is_finite() and a2 < a1) else a1`); assert `rec.is_finite()` on all recomputed bounds (`tail_d`, `tail_u`, `qerr`, `scale`, `need`); in `up(a, b)` refuse if `not (a.is_finite() and b.is_finite())`; and invert line `193` to `if not (st.upper() >= rec.upper()):`.

### B4-F2 — `[MEDIUM]` New `(u1 * 2).union(U)` segment closure uses $u_2 \le 2 u_1$ Bernstein-ellipse constants when `U_exact` pinpoint ball exceeds $2 u_1$, strictly underestimating `QERR` and `value_re` radius (`rc = 0`)
- **Location:** `experiments/PINCE/PB/pb_check.py:57,182,186,198-199`
- **Evidence:** (`wrong_certs/wc2_union_segment_underestimated_QERR_and_radius.json`, `step2_redteam_wrong_certs_output.txt`)
  - `pinpoint()` (`line 57`) allows `U_exact` to have relative radius $< 2^{-100} \approx 7.89 \times 10^{-31}$ ($10^{47}\times$ wider than 256-bit working precision). When `2 * u1` overlaps `U` (`line 182`: `else: u2, last = (u1 * 2).union(U), True`), `pb_check.py:186` still computes `rez = u1 * arb("0.4375"); absz = u2 * arb("1.28125")`.
  - Those constants ($7/16$ and $41/32$) bound the $\rho = 4$ Bernstein ellipse $E_4([u_1, u_2])$ **only when $u_2 \le 2 u_1$**. On `cscl` `T = [11]`, `prec = 256`, `t0 = "0.00006103515625"` ($2^{-14}$), `N = 2000000`, `GLn = 1`, `segments = 1`, and `U_exact = "[32768.00000000000000000000000001 +/- 2e-26]"`, the valid point $\tilde{U} = 32768 + 2.9 \times 10^{-26} \in U_{\text{exact}}$ satisfies $\tilde{U} > 2/t_0 = 32768$, so $\min_{E_4} \operatorname{Re} z = (25 u_1 - 9 \tilde{U})/16 < 0.4375 u_1$ and $\max_{E_4} |z| = (25 \tilde{U} - 9 u_1)/16 > 1.28125 \tilde{U}$.
  - At $\sigma = 1.873$, `pb_check.py` computes `qerr_chk = 4.14145842517877433896810797605559e-21`, strictly below the true 1-segment Bernstein bound `4.14145842517877433896810797652194e-21` (with `TAIL_U ~ 1.3e-88`, `TAIL_D ~ 1.5e-162`). `wc2` stores both `"QERR"` and `"value_re"`'s written radius `vr` strictly below the true 1-segment Bernstein bound (keeping `B0`'s true midpoints), and **`pb_check.py` prints `ACCEPT` (`rc = 0`)**.
  - *Fix:* Require `U_exact` to be a plain decimal (`RE_PLAIN`, as `pb_stageB.py:153` writes `repr(float(U))`), AND on line `186` bound `rez` below by `min(u1.lower() * arb("0.4375"), ((25 * u1 - 9 * u2) / 16).lower())` (requiring `rez > 0`) and `absz` above by `up(u2 * arb("1.28125"), (25 * u2 - 9 * u1) / 16)`.

### B4-F3 — `[MEDIUM]` Missing working-precision and `s`-ball-propagation floor on `value_re` written radius `vr` allows `1e-85` radius on a 128-bit certificate with `1.4e-30`-radius `s[0]` (`rc = 0`)
- **Location:** `experiments/PINCE/PB/pb_check.py:57,61-68,110,198-200`
- **Evidence:** (`wrong_certs/wc3_prec128_impossible_sub_ulp_radius_vs_s_ball.json`, `step2_redteam_wrong_certs_output.txt`)
  - At `"prec": 128` (`~38.5` decimal digits; $1\text{ ulp}$ near `0.00766` is $2.25 \times 10^{-41}$) with `s[0] = "[1.87300000000000000000000000000 +/- 1.4e-30]"` (valid under `pinpoint()`), the true image $\{F_\chi(\sigma) : \sigma \in s[0]\}$ has width $|F'_\chi(1.873)| \cdot 2.8 \times 10^{-30} \approx 2.1 \times 10^{-30}$.
  - Because `line 199` compares `vr >= need` against only analytic tail + quadrature error (`~6e-88` at `GLn = 80, N = 105, U = 50000`), `wc3` claims `"value_re": "[0.007659... +/- 1e-85]"` ($10^{44}\times$ smaller than 128-bit `v.rad()` and $10^{55}\times$ narrower than $F_\chi(s[0])$) and **`pb_check.py` prints `ACCEPT` (`rc = 0`)**.
  - *Fix:* Require `vr >= abs(v.mid()) * arb(2) ** (-prec)` (since `pb_stageB.py` computes `v` at `ctx.prec` and formats `v.real.str(25, radius=True)`, its written radius is always $\ge 0.5\text{ ulp}$ at `prec`).

### B4-F4 — `[MINOR]` Unrecomputed `C-fourier` allows promoting a 128-bit certificate to `"prec": 4096` by forging `"max_abs_diff": "0"` (`rc = 0`)
- **Location:** `experiments/PINCE/PB/pb_check.py:109-117`
- **Evidence:** (`wrong_certs/wc4_forged_prec4096_unverified_cfourier_zero.json`, `step2_redteam_wrong_certs_output.txt`)
  - Taking 128-bit `B1_nacl_bracket.json` (whose true 128-bit `C-fourier` error is `1.2932e-30`), setting `"prec": 4096` and `"max_abs_diff": "0"` passes `0 < 2^(30 - 4096) = 2^-4066` and **`pb_check.py` prints `ACCEPT` (`rc = 0`)**.

### B4-F5 — `[MINOR]` Wide negative-midpoint balls bypass `.overlaps()` on `Wmax`, `sum_abs_What`, and `U`, wide balls halve `TAIL_D`/`TAIL_U`/`QERR` midpoints, and plain `"0"` bypasses `value_im` ball format (`rc = 0`)
- **Location:** `experiments/PINCE/PB/pb_check.py:165-169,191-196`
- **Evidence:** (`wrong_certs/wc5_wide_negative_Wmax_SAW_U_and_halved_error_midpoints.json`, `step2_redteam_wrong_certs_output.txt`)
  - `"Wmax": "[-999 +/- 2000]"`, `"sum_abs_What": "[-999 +/- 2000]"`, and `"U": "[-999999 +/- 2000000]"` pass `num(...).overlaps(...)` despite `RESULT_PB_B.md` §7 claiming equality with recomputed values; `[0.501*rec +/- 0.500*rec]` gives error-bound balls with halved midpoints and `0.001*rec` lower bounds while passing `nonneg` and `st.upper() >= rec.upper()`; and `"value_im": "0"` passes `num()` without being an Arb ball (`pb_check.py:11`). **`pb_check.py` prints `ACCEPT` (`rc = 0`)**.
  - *Fix:* Enforce positive relative radius caps on `Wmax`, `sum_abs_What` ($< 10^{-6}$, matching `.str(8)`), `U` ($< 10^{-3}$, matching `.str(5)`), and `TAIL_D`/`TAIL_U`/`QERR` ($< 10^{-18}$, matching `.str(20)`), and parse `value_im` with `value_ball()`.

### B4-F6 — `[MINOR]` Regex `DEC` and `$` defects accept explicit negative ball radii `"[mid +/- -rad]"` and trailing newlines `"\n"` across numeric fields (`rc = 0`)
- **Location:** `experiments/PINCE/PB/pb_check.py:24-27,45-49,136`
- **Evidence:** (`wrong_certs/wc6_negative_written_radii_and_trailing_newlines.json`, `step2_redteam_wrong_certs_output.txt`)
  - `DEC` starts with `[-+]?`, so `RE_BALL` and `RE_ZERO` accept negative radius tokens after `+/-`, which `flint.arb()` silently converts via `abs()`; only `value_ball` (`value_re`) checks `r > 0`. Furthermore, `$` in Python `re` matches before a trailing `\n` (unlike `\Z`). `wc6` puts negative written radii `+/- -rad` on 11 ball fields, `"[-0.000e+999999 +/- -0.000e-999999]\n"` on `Im s`, and trailing `\n` on every numeric string; **`pb_check.py` prints `ACCEPT` (`rc = 0`)**.
  - *Fix:* Use an unsigned radius pattern `UDEC = r"[0-9]+(?:\.[0-9]+)?(?:e[-+]?[0-9]+)?"` after `\+/-`, anchor all regexes with `\Z`, and require `r["s"][1] == "0"` for real points.

### B4-F7 — `[MINOR]` Strict-schema omissions in 2-arg mode: arbitrary JSON types/Unicode in `row["seconds"]` & `d["note"]`, and extra failed controls in `d["controls"]` (`rc = 0`)
- **Location:** `experiments/PINCE/PB/pb_check.py:28-31,100,112-117,133`
- **Evidence:** (`wrong_certs/wc7_unvalidated_seconds_note_and_extra_failed_controls.json`, `step2_redteam_wrong_certs_output.txt`)
  - Despite `pb_check.py:3-4` (*"known keys only, JSON types exact ... every number finite"*), `row["seconds"]` and `d["note"]` are never validated (accepting `False`, `None`, Unicode digits `"٧٢"`, `"inf"`/`"NaN"`, and dicts), and `d["controls"]` never checks `set(d["controls"]) == {"C-fourier"}` (accepting `"C-direct": {"ok": False, "max_abs_diff": "999.9"}`). **`pb_check.py` prints `ACCEPT` (`rc = 0`)**.
  - *Fix:* Require `type(row["seconds"]) in (int, float) and math.isfinite(row["seconds"]) and row["seconds"] >= 0`, `type(d["note"]) is str and d["note"].isascii()` when `"note" in d`, and `set(d["controls"]) == {"C-fourier"}`.

### B4-F8 — `[MINOR]` `json.load()` without `object_pairs_hook` accepts duplicate JSON keys shadowing invalid certificate fields (`rc = 0`)
- **Location:** `experiments/PINCE/PB/pb_check.py:97`
- **Evidence:** (`wrong_certs/wc8_duplicate_json_keys_shadowing_invalid_cert.json`, `step2_redteam_wrong_certs_output.txt`)
  - `wc8` begins with `"crystal": "zns_invalid"`, `"T": []`, `"q": false`, `"prec": -99999`, failed `"controls"`, and zero-containing `"values"`, followed by duplicate top-level keys in the same JSON object; Python's default `json.load()` silently overwrites the first keys and **`pb_check.py` prints `ACCEPT` (`rc = 0`)**.
  - *Fix:* Pass `object_pairs_hook` to `json.load()` refusing any object where `len(pairs) != len(dict(pairs))`, plus `parse_constant=lambda c: refuse(...)`.

### B4-F9 — `[MINOR]` Unselected rows in 4-argument CLI mode skip lines `155-202`, accepting $\operatorname{Re} s \le 3/2$, booleans, floats, Unicode digits, `"inf"`, and duplicate points (`rc = 0`)
- **Location:** `experiments/PINCE/PB/pb_check.py:131-145`
- **Evidence:** (`wrong_certs/wc9_4arg_unpicked_rows_corrupted_types_and_domain.json`, `step2_redteam_wrong_certs_output.txt`)
  - In `pb_check.py wc9_...json 1.79 1.815`, points 2 and 3 have `s = ["0.25", "0"]` ($\le 3/2$), `"N": True`, `"GLn": 28.5`, `"segments": "٧٢"`, `"TAIL_D": "inf"`, and `"value_re": {"corrupted": True}`, yet line `144` discards them before lines `155-202` and **`pb_check.py` prints `ACCEPT` (`rc = 0`)**.
  - *Fix:* Validate the full row schema and finiteness/types on *every* row in `d["values"]` (allowing complex `s` on unselected control rows, see **B4-FR2**), then apply real-bracket sign-change checks to the two selected rows.

### B4-FR1 — `[MINOR]` False refusal of valid `pb_stageB.py` certificates on $>30$-digit real inputs $s \in (1.5, 6.33)$ (`rc = 1` on valid certificate)
- **Location:** `experiments/PINCE/PB/pb_check.py:57,135` vs `experiments/PINCE/PB/pb_stageB.py:215`
- **Evidence:** (`valid_refused/valid_fr1_31digit_s.json`, `step1_diff_audit_output.txt` §3)
  - `pb_stageB.py cscl 11 valid_fr1_31digit_s.json 1.8731234567890123456789012345678 1.893` succeeds (`rc = 0`) and writes `"s": ["[1.87312345678901234567890123457 +/- 2.21e-30]", "0"]` via `s.real.str(30)` ($\approx 99.66$ bits). Because `2.21e-30 > 1.873123... * 2^-100 = 1.4776e-30`, `pb_check.py` **falsely refuses** this valid certificate (`point 0 Re s = ... is not pinpoint`).
  - *Fix:* Either write `s.real.str(40)` in `pb_stageB.py:215` or relax `pinpoint()` on `s[0]` in `pb_check.py:57` from `2 ** -100` to `2 ** -95` ($\approx 2.5 \times 10^{-29}$, matching 30 decimal digits).

### B4-FR2 — `[MINOR]` False refusal of valid multi-point `pb_stageB.py` certificates containing an unselected complex control point in 4-arg mode (`rc = 1` on valid certificate)
- **Location:** `experiments/PINCE/PB/pb_check.py:136-144` vs `experiments/PINCE/PB/pb_stageB.py:25,38-42`
- **Evidence:** (`valid_refused/valid_fr2_multipoint_with_complex_control.json`, `step1_diff_audit_output.txt` §3)
  - `pb_stageB.py cscl 11 valid_fr2_multipoint_with_complex_control.json 1.873 1.893 2.0+1.0i` succeeds (`rc = 0`), producing a valid 3-point file, but `pb_check.py valid_fr2_multipoint_with_complex_control.json 1.873 1.893` **falsely refuses** it (`point 2 is not real`) because line `136` checks `Im s == 0` on all rows before filtering to `[s_a, s_b]`.
  - *Fix:* Check `num(r["s"][1])` finiteness on all rows, and enforce `Im s == 0` only on the two bracket rows (and only match real rows `Im s == 0` in line `141`).

---

## Commands Run

```bash
PY=<python with python-flint>
timeout 240 taskset -c 2,3 nice -n 19 $PY -I experiments/PINCE/PB/V2_agy_B4/step1_diff_audit.py
timeout 240 taskset -c 2,3 nice -n 19 $PY -I experiments/PINCE/PB/V2_agy_B4/step2_redteam_wrong_certs.py
timeout 240 taskset -c 2,3 nice -n 19 $PY -I experiments/PINCE/PB/V2_agy_B4/step3_regression_suite.py
```

---

## Not verified

- Midpoint evaluations of the twisted crystal Dirichlet series $F_\chi(s)$ (`pb_stageB.py` evaluation and the four committed certificate JSONs in `experiments/PINCE/PB/B/` are unchanged between `dc1c038` and `ea3a074`; independent evaluation was verified in the second pass `V2_agy_B2/REPORT.md` and midpoint checking is out of scope for `pb_check.py` by design).
- Published mathematical hypotheses imported by Stage B (Righetti `arXiv:1601.05212` Theorem B; weight-$3/2$ Hecke relation $r_3(p^2 n) = (p + 1 - (-n/p))r_3(n) - p r_3(n/p^2)$ in Shimura 1973 / Koblitz GTM 97 beyond brute-force checks) and unproved Lean statement `lean/Harmonic/BohrBridge.lean`.
- Files and experiments outside `experiments/PINCE/PB/`.
