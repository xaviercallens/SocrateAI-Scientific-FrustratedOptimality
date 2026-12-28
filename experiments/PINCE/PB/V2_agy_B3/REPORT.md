# Cross-Model Independent Verification Report — VR-23 Third Pass (`pb_check.py` only)

- **Verifier:** Gemini (independent model family; producer: Claude; adversarial role per `AGENTS.md` Rule 2)
- **Date:** 2026-12-28
- **Commit under review:** `dc1c038` (diff from second-pass commit `924e51c`)
- **Scope:** Checker-only third pass on `experiments/PINCE/PB/pb_check.py`, `experiments/PINCE/PB/pb_mutants.py`, `experiments/PINCE/RESULT_PB_B.md` §6, `experiments/PINCE/PB/B/check_output.txt`, and regression checks on `experiments/PINCE/PB/B/*.json`, `experiments/PINCE/PB/B/mutants/*.json`, and `experiments/PINCE/PB/V2_agy_B2/*_mutants/*.json`.
- **Epistemic tier:** None promoted (per `AGENTS.md` Rule 3).

## Verdict

reject

*(Scope note on verdict: the three unchanged Stage-B certificates `B0_cscl_11.json`, `B2_cscl_7_11_19.json`, and `B1_nacl_bracket.json` / `B1_nacl_3_5_11_17_29.json` remain mathematically valid and accepted as verified in the second pass `V2_agy_B2/REPORT.md`. This `reject` applies specifically to the `dc1c038` checker hardening and its claims in `RESULT_PB_B.md` §6: `B2-F2` is not actually closed, `pb_check.py` accepts **eight** new wrong certificates `wc1..wc8` — including an unsound interval `max()` underestimation of `TAIL_D`, explicit `+/- 0` zero radii at both 256-bit and clamped 128-bit precision, infinite `[±inf +/- 1]` values, complex strings `"s": "20+9.416457i"`, and untwisted `T = []` with boolean `q = true` — and **falsely refuses two valid certificates** generated directly by `pb_stageB.py`.)*

---

## Step-by-Step Summary

### 1. Audit of `git diff 924e51c dc1c038` on `pb_check.py` (`B2-F1..F4`)

Script & raw output: `experiments/PINCE/PB/V2_agy_B3/step1_diff_audit.py`, `step1_diff_audit_output.txt`.

| Second-pass finding | Status in `dc1c038` | Assessment (`pb_check.py` lines & side effects) |
|---|---|---|
| **B2-F1** (wide `t0` / `U_exact` balls skip dyadic `QERR` loop) | **Closed on `t0` & `U_exact`; sibling hole open on `s[0]`; introduces 2 false refusals** | `plain()` (`lines 41-50, 105, 107`) and decided segment checks + `nseg == row.get("segments")` (`lines 121-133`) block wide balls on `t0` and `U_exact` (`new1`, `new2` refused). **However:** (a) `plain()` was omitted on `row["s"][0]` (`lines 97, 101`), exposing an unsound Python `max()` over overlapping `arb` balls in `lhat_abs_sum` (`line 76`, **B3-F1**); (b) `plain()` rejects valid `pb_stageB.py --t0=0.3 --prec=128` certificates because `pb_stageB.py:192` serializes `str(arb(0.3))` with `[... +/- ...]` (**B3-FR1**); (c) `elif u1 * 2 >= U: ... else: refuse(...)` (`lines 125-126`) rejects valid `pb_stageB.py --t0=10 --U=1638.4` ($U = 2^{14}/t_0$) certificates where `2*u1` and `U` are overlapping positive-radius balls around `1638.4` (**B3-FR2**). |
| **B2-F2** (`ctx.prec = 128` inflates explicit zero-radius `+/- 0` `value_re` into `ACCEPT`) | **NOT CLOSED** | `ball()` (`lines 52-58`) checks `"+/-" in x` and `a.rad() > 0` *after* `arb(x)` folds the decimal-to-binary midpoint rounding error into `a.rad()`. It never parses the explicit radius token after `"+/-"` and never checks `a.is_finite()`. Even on `B0_value_zero_radius.json` (`B/check_output.txt:21`), `ball()` did not fire `"has zero radius"` — it returned `a.rad() = 2.385e-80`. Thus explicit `+/- 0` is still accepted at `"prec": 256` (`GLn = 75`, **B3-F2**), via unvalidated `"prec": -99999` / `128` clamping (`line 20`, **B3-F3**), and with infinite `[±inf +/- 1]` balls (**B3-F4**). Contradicts `pb_check.py:13-14` and `RESULT_PB_B.md:94`. |
| **B2-F3** (malformed, absent, or reversed CLI bracket arguments accepted) | **Mostly closed (wide-`s[0]` sub-bracket & unpicked-row hole remains)** | `len(sys.argv) in (2, 4)` (`line 19`), `plain()` on `s_a, s_b`, `pick[0] < pick[1]`, and `len(hit) == 1` (`lines 85-92`) refuse all 5 malformed CLI calls from `V2_agy_B2`. However, because `row["s"][0]` in JSON is not required to be `plain()`, wide-ball `s[0]` rows allow narrowing to arbitrary sub-brackets via `.overlaps(z)` (`wc1` with `2.54 2.61`, **B3-F1**), and unpicked rows in 4-arg mode are unchecked. |
| **B2-F4** (negative error balls, contradictory `sign_re`, failed `C-fourier` accepted) | **PARTIALLY OPEN** | `new4` is refused, **but**: `C-fourier` (`line 38`) ignores `"max_abs_diff": "1e100"` when `"ok": true`; stored `TAIL_D`/`TAIL_U`/`QERR` (`lines 135-139`) accept `"inf"` (**B3-F4**), booleans (`true`, **B3-F8**), and finite values `"1000.0"` contradicting `v.rad()` (**B3-F7**); `"value_im"` is never read even when certifying non-real `"[1000.0 +/- 0.1]"` (**B3-F7**); and `sign_re`/`segments`/`q` use non-type-strict `!=` (**B3-F6**, **B3-F8**). |

### 2. Red-Team Wrong Certificates (`step2_redteam_wrong_certs.py`)

Eight distinct wrong certificates were constructed in `experiments/PINCE/PB/V2_agy_B3/wrong_certs/`; **all 8 are accepted (`ACCEPT`, `rc = 0`) by `dc1c038` `pb_check.py`** (`step2_redteam_wrong_certs_output.txt`), reported below as **B3-F1** through **B3-F8**. An auxiliary test (`aux_certs/aux_unsorted_T_B2.json`) also confirmed that unsorted `"T": [19, 11, 7]` matching `"q": 1463` is accepted (`rc = 0`), which is mathematically benign because $W(n) = \prod_{p \in T} \ell_p(n \bmod p)$ is commutative.

### 3. Regression Check on Valid Certificates & Mutant Suites (`step3_regression_suite.py`)

Script & raw output: `experiments/PINCE/PB/V2_agy_B3/step3_regression_suite.py`, `step3_regression_suite_output.txt`.
- **Valid Stage-B certificates (unchanged in `924e51c..dc1c038`, `0` diff lines, `sha256sum -c --quiet SHA256SUMS` `rc = 0`):**
  - `B/B0_cscl_11.json` -> `ACCEPT` (`rc = 0`)
  - `B/B2_cscl_7_11_19.json` -> `ACCEPT` (`rc = 0`)
  - `B/B1_nacl_bracket.json` -> `ACCEPT` (`rc = 0`)
  - `B/B1_nacl_3_5_11_17_29.json 1.79 1.815` -> `ACCEPT` (`rc = 0`)
- **Producer mutant suite (`PB/B/mutants/*.json`):** **55/55 refused (`rc = 1`)** (54 `pb_mutants.py` mutants + `Cmut2_cscl_11.json`).
- **Earlier V2 second-pass suites:** **8/8** in `V2_agy_B2/custom_mutants/` and **7/7** in `V2_agy_B2/adapted_first_pass_mutants/` **refused (`rc = 1`)**.

---

## Findings (Severity, `file:line`, Evidence)

### B3-F1 — `[MEDIUM]` Unguarded wide-ball `s[0]` triggers unsound Python `max()` over overlapping `arb` balls in `lhat_abs_sum`, strictly underestimating `Wmax` and `TAIL_D` (`rc = 0`)
- **Location:** `experiments/PINCE/PB/pb_check.py:76,89,97,101`
- **Evidence:** (`wrong_certs/wc1_wide_s_ball_underestimated_Wmax_TAIL_D.json`, `step2_redteam_wrong_certs_output.txt`)
  - `plain()` was applied to `t0`, `U_exact`, and CLI `s_a, s_b`, but **not** to `row["s"][0]` (`lines 97, 101`).
  - When `sig = arb(row["s"][0])` is a wide ball such as `"[2.05 +/- 0.50]"` ($= [1.55, 2.55] \subset (1.5, \infty)$), `lhat_abs_sum(p, sig)` (`line 76`) computes `max(abs(v) for v in vals)` using Python's built-in `max()` on `flint.arb` objects. Because `arb.__gt__` returns `True` only when `A.lower() > B.upper()`, overlapping balls never replace `vals[0]` (`|al + be| ≈ 1`): on NaCl `T = [3, 5, 11, 17, 29]`, `pb_check.py` computes `Wm.upper() = 1.40832999`, which is **8.8% strictly below** the true value $W_{\max}(1.55) = 1.54454511$ at $\sigma = 1.55 \in s_a$.
  - At `N = 1`, `t0 = "1.0"` ($\pi N t_0 = \pi > 2(2.55 - 1) = 3.10$), `pb_check.py` computes `tail_d.upper() = 3.1514031`, strictly below the true mathematical bound `TAIL_D(1.55) = 3.4562100`. `wc1_wide_s_ball_underestimated_Wmax_TAIL_D.json` stores `"TAIL_D": "3.303806579282041276971316"` (strictly below `3.4562100`) and **`pb_check.py` prints `ACCEPT` (`rc = 0`)**.
  - In addition, in 4-argument CLI mode (`line 89`), `pb_check.py wc1_wide_s_ball_underestimated_Wmax_TAIL_D.json 2.54 2.61` **also prints `ACCEPT` (`rc = 0`)**, certifying a narrowed `[2.54, 2.61]` sub-bracket via `.overlaps(z)`.
  - *Fix:* Parse `row["s"][0]` with `plain(row["s"][0], "Re s")` (or check relative radius $< 2^{-100}$), and replace `max(abs(v) for v in vals)` on line 76 (and `pb_stageB.py:89`) with `max((abs(v).upper() for v in vals), default=arb(0))` (using `up()` pairwise).

### B3-F2 — `[MEDIUM]` `B2-F2` not closed: `ball()` accepts explicit zero radius `"[mid +/- 0]"` even at `"prec": 256` (`rc = 0`)
- **Location:** `experiments/PINCE/PB/pb_check.py:52-58,140-141`, `experiments/PINCE/RESULT_PB_B.md:94`
- **Evidence:** (`wrong_certs/wc2_explicit_zero_radius_at_prec256.json`, `step2_redteam_wrong_certs_output.txt`)
  - `pb_check.py:13-14` and `RESULT_PB_B.md:94` state that explicit positive radii are now required (`"rayon explicite et positif exigé"`). However, `ball(x, name)` (`lines 52-58`) only checks `"+/-" in x` and `arb(x).rad() > 0`. Whenever the decimal midpoint in `"[mid +/- 0]"` is not an exact binary dyadic rational, `arb(x)` assigns a ~0.5-ulp decimal-to-binary midpoint rounding radius (`2.385e-80` at 256 bits), so `a.rad() > 0` passes without any positive explicit radius.
  - `wc2_explicit_zero_radius_at_prec256.json` keeps `"prec": 256` on B0 (`cscl`, `T = [11]`), sets `GLn = 75`, `N = 105`, `U_exact = "50000.0"` (`segments = 16`, scaled error `< 10^-82 < 2.385e-80`), and sets `"value_re"` to `"[0.007659131428756325957018466 +/- 0]"` and `"[-0.007586158173433573748234063 +/- 0]"`. **`pb_check.py` prints `ACCEPT` (`rc = 0`)**.
  - *Fix:* Require `x.startswith("[") and x.endswith("]") and x.count("+/-") == 1`, parse the explicit radius substring `rad_str = x[1:-1].split("+/-")[1].strip()` separately, verify `float(rad_str) > 0 and math.isfinite(float(rad_str))` and `arb(rad_str).lower() > 0`, and check `arb(rad_str).lower()` (or `a.rad()` only when `rad_str` itself exceeds the bound).

### B3-F3 — `[MEDIUM]` Unvalidated `"prec"` silently clamps negative / bogus precision to `128` bits, directly re-opening `B2-F2` on `GLn = 42` `+/- 0` certificates (`rc = 0`)
- **Location:** `experiments/PINCE/PB/pb_check.py:20,52-58`
- **Evidence:** (`wrong_certs/wc3_negative_prec_clamped128_zero_radius.json`, `step2_redteam_wrong_certs_output.txt`)
  - Line 20 (`ctx.prec = max(128, int(d.get("prec", 128)))`) accepts missing, `< 128`, negative, float, string, or boolean `"prec"` and silently clamps it to `128`. Taking `V2_agy_B2/custom_mutants/new3_zero_radius_value_re_masked_by_prec128.json` (`GLn = 42`, explicit `+/- 0` on `"value_re"`) and changing `"prec"` to `-99999` (or `128`) inflates `v.rad()` back to `2.51e-42 > 2.65e-43`, and **`pb_check.py` prints `ACCEPT` (`rc = 0`)**.
  - *Fix:* Validate `isinstance(d.get("prec"), int) and not isinstance(d.get("prec"), bool) and 128 <= d["prec"] <= 4096`, and fix `ball()` as in **B3-F2**.

### B3-F4 — `[MEDIUM]` Missing `.is_finite()` checks allow infinite `value_re` balls (`"[inf +/- 1]"`, `"[-inf +/- 1]"`) and infinite error bounds (`"inf"`) (`rc = 0`)
- **Location:** `experiments/PINCE/PB/pb_check.py:52-58,134-144`
- **Evidence:** (`wrong_certs/wc4_infinite_value_re_and_error_bounds.json`, `step2_redteam_wrong_certs_output.txt`)
  - In `python-flint`, `arb("[inf +/- 1]")` has `rad() = 1 > 0`, `contains(0) == False`, and `> 0 == True` (`sign_re = 1`); `arb("[-inf +/- 1]")` has `rad() = 1 > 0`, `contains(0) == False`, and `> 0 == False` (`sign_re = -1`); and `arb("inf")` has `.lower() = +inf >= 0` and `.upper() = +inf >= rec.upper()`.
  - Because neither `ball()` nor lines `134-144` check `.is_finite()`, `wc4_infinite_value_re_and_error_bounds.json` (`value_re = "[inf +/- 1]"` and `"[-inf +/- 1]"`, `TAIL_D = TAIL_U = QERR = "inf"`) is **accepted (`ACCEPT`, `rc = 0`)**, even though $\pm\infty \notin \mathbb{R}$ are not finite real values and invalidate the Intermediate Value Theorem.
  - *Fix:* Require `a.is_finite()` in `ball()` and `st.is_finite()` on line 136.

### B3-F5 — `[MEDIUM]` Missing list/length check on `row["s"]` accepts complex strings `"s": "20+9.416457i"` and `"30+9.416457i"` as real points $\sigma = 2, 3$ (`rc = 0`)
- **Location:** `experiments/PINCE/PB/pb_check.py:95-101`
- **Evidence:** (`wrong_certs/wc5_complex_s_string_indexing_20_plus_9p416i.json`, `step2_redteam_wrong_certs_output.txt`)
  - Lines `95-101` index `r["s"][0]` and `r["s"][1]` without checking `isinstance(r.get("s"), list) and len(r["s"]) == 2`. When `"s"` is a complex string `"20+9.416457i"` and `"30+9.416457i"` (or purely imaginary `"20i"` and `"30i"`), `r["s"][0]` is `'2'` / `'3'`, `r["s"][1]` is `'0'` (passing `r["s"][1] in ("0", "[+/- 0]")`), and characters `2..end` (`"+9.416457i"`) are silently ignored. **`pb_check.py` prints `ACCEPT` (`rc = 0`)**.
  - *Fix:* Enforce `isinstance(r.get("s"), list) and len(r["s"]) == 2 and isinstance(r["s"][0], str) and isinstance(r["s"][1], str)`.

### B3-F6 — `[MEDIUM]` Vacuous prime check and non-type-strict `q != qq` accept empty `"T": []` (untwisted series) with JSON boolean `"q": true` (`rc = 0`)
- **Location:** `experiments/PINCE/PB/pb_check.py:34-37`
- **Evidence:** (`wrong_certs/wc6_empty_T_untwisted_boolean_q.json`, `step2_redteam_wrong_certs_output.txt`)
  - On `"T": []`, `all(is_odd_prime(p) for p in T)` is vacuously `True`, giving `qq = 1`. Because in Python `isinstance(True, int)` is `True` and `True != 1` is `False`, `"q": true` passes line 37 (`if q != qq:`). (Note also that `is_odd_prime` on line 30 uses `isinstance(p, int)` without `not isinstance(p, bool)` — benign only because `True > 2` is `False` — and uses float `int(p ** .5)` instead of exact `math.isqrt(p)`, which under-shoots $\sqrt{p}$ for $p = r^2$ with $r > 2^{53}$, e.g. `r = 9007199254740997`.)
  - Mathematically, $T = \emptyset$ is the untwisted crystal zeta function (negative everywhere on $(3/2, \infty)$, not a twisted Righetti Th. B configuration). **`pb_check.py` prints `ACCEPT` (`rc = 0`)**.
  - *Fix:* Require `len(T) >= 1`, `type(q) is int`, and `type(p) is int` with `math.isqrt(p)` in `is_odd_prime`.

### B3-F7 — `[MINOR]` Unchecked `"value_im"` (`1000i`), unchecked `C-fourier` `"max_abs_diff"` (`1e100`), stored `"TAIL_D"` $\gg$ `v.rad()`, and unbracketed `value_re` accepted (`rc = 0`)
- **Location:** `experiments/PINCE/PB/pb_check.py:38,54,134-142`
- **Evidence:** (`wrong_certs/wc7_nonreal_value_im_failed_cfourier_diff_unbracketed.json`, `step2_redteam_wrong_certs_output.txt`)
  - `wc7` sets `"value_im": "[1000.0 +/- 0.1]"` on both points (certifying $\operatorname{Im} F_\chi(\sigma) \in [999.9, 1000.1] \not\ni 0$, a non-real complex function for which the real Intermediate Value Theorem fails), `"controls": {"C-fourier": {"max_abs_diff": "1e100", "ok": true}}` (violating $2^{30 - \text{prec}}$ by 197 orders of magnitude), `"TAIL_D": "1000.0"` ($10^{31}\times$ larger than `value_re` radius `2.29e-28`, ignored because line 141 checks `v.rad()` only against *recomputed* `tail_d`, not stored `TAIL_D`), `"Wmax": "-999"`, `"sum_abs_What": "-999"`, `"U": "-999"`, and unbracketed `"value_re": "0.007659131428756325957018466 +/- 2.29e-28"`. **`pb_check.py` prints `ACCEPT` (`rc = 0`)**.
  - *Fix:* Check `arb(row["value_im"]).contains(0)` (and finite), verify `arb(cf["max_abs_diff"]).upper() < arb(2) ** (30 - ctx.prec)`, and require `v.rad() >= ((st_d + st_u + st_q) * scale).upper()` as well as the recomputed bound.

### B3-F8 — `[MINOR]` JSON type confusion (booleans, float truncation) and Unicode digits accepted across 9 certificate fields (`rc = 0`)
- **Location:** `experiments/PINCE/PB/pb_check.py:20,37,96,105,133,135,145`
- **Evidence:** (`wrong_certs/wc8_json_types_floats_booleans_unicode_digits.json`, `step2_redteam_wrong_certs_output.txt`)
  - Python's `int()` accepts Unicode digits (`"٢٥٦" -> 256`, `"٧٢" -> 72`, `"４０" -> 40`), booleans (`True -> 1`), and non-integer floats via silent truncation (`72.99 -> 72`, `40.99 -> 40`); `!=` equates `11.0 == 11`, `15.0 == 15`, `True == 1`, `-1.0 == -1`; and `arb()` accepts `False` (`0`), `True` (`1`), and floats (`1.873`, `1.0`). `wc8` combines all 9 type/Unicode anomalies and **`pb_check.py` prints `ACCEPT` (`rc = 0`)**.
  - *Fix:* Enforce `type(val) is int` on `"prec"`, `"q"`, `"N"`, `"GLn"`, `"segments"`, `"sign_re"`, and `type(val) is str` (ASCII) on all Arb/decimal string fields.

### B3-FR1 — `[MINOR]` False refusal of valid `pb_stageB.py` certificates when `--t0` is a non-dyadic float at `--prec=128` (`rc = 1` on valid certificate)
- **Location:** `experiments/PINCE/PB/pb_check.py:43` vs `experiments/PINCE/PB/pb_stageB.py:143,192`
- **Evidence:** (`valid_refused/valid1_t0_0p3_prec128.json`, `step1_diff_audit_output.txt` §2)
  - Running `pb_stageB.py cscl 11 valid1_t0_0p3_prec128.json 1.873 1.893 --t0=0.3 --prec=128` succeeds (`rc = 0`) and writes `"t0": "[0.29999999999999998889776975374843459576 +/- 3.69e-39]"` because `pb_stageB.py:143,192` serializes `str(arb(float(0.3)))`, and an exact 53-bit binary float requires 54 decimal digits (> ~38 digits at 128 bits). `pb_check.py:43` rejects `"[" in x` and **falsely refuses** this valid certificate (`REFUSE: t0 = ... is not a plain number`).

### B3-FR2 — `[MINOR]` False refusal of valid `pb_stageB.py` certificates when $U = 2^k / t_0$ with non-dyadic $1/t_0$ (`rc = 1` on valid certificate)
- **Location:** `experiments/PINCE/PB/pb_check.py:124-126`
- **Evidence:** (`valid_refused/valid2_t0_10_U_1638p4.json`, `step1_diff_audit_output.txt` §2)
  - Running `pb_stageB.py cscl 11 valid2_t0_10_U_1638p4.json 1.873 1.893 --t0=10 --U=1638.4` ($U = 2^{14}/10$, $c U \approx 10.63 \ge 1$) succeeds (`rc = 0`, 14 segments). In `pb_check.py`, `u1 = 1 / arb("10.0")` and `U = arb("1638.4")` are both positive-radius balls enclosing real numbers, so on segment 14 `u1 * 2` and `U` both enclose `1638.4` and overlap: `u1 * 2 < U` is `False` and `u1 * 2 >= U` is `False`, triggering `else: refuse("segment end 2u = U is not decided")` on a valid certificate.

---

## Commands Run

```bash
PY=/mnt/data/xdev-cache/venv-arb/bin/python
timeout 240 taskset -c 2,3 nice -n 19 $PY -I experiments/PINCE/PB/V2_agy_B3/step1_diff_audit.py
timeout 240 taskset -c 2,3 nice -n 19 $PY -I experiments/PINCE/PB/V2_agy_B3/step2_redteam_wrong_certs.py
timeout 240 taskset -c 2,3 nice -n 19 $PY -I experiments/PINCE/PB/V2_agy_B3/step3_regression_suite.py
```

---

## Not verified

- Midpoint evaluations of the twisted crystal Dirichlet series $F_\chi(s)$ (`pb_stageB.py` evaluation and the four committed certificate JSONs in `experiments/PINCE/PB/B/` are unchanged between `924e51c` and `dc1c038`; independent evaluation was performed in the second pass `V2_agy_B2/REPORT.md` and is out of scope for this checker-only third pass).
- Published mathematical hypotheses imported by Stage B (Righetti `arXiv:1601.05212` Theorem B; weight-$3/2$ Hecke relation $r_3(p^2 n) = (p + 1 - (-n/p))r_3(n) - p r_3(n/p^2)$ in Shimura 1973 / Koblitz GTM 97 beyond brute-force checks) and unproved Lean statement `lean/Harmonic/BohrBridge.lean`.
- Files and experiments outside `experiments/PINCE/PB/`.
