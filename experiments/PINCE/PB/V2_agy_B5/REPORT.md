# Cross-Model Independent Verification Report — VR-23 Fifth Pass (`pb_check.py` only)

- **Verifier:** Gemini (independent model family; producer: Claude; adversarial role per `AGENTS.md` Rule 2)
- **Date:** 2026-12-28
- **Commit under review:** `e861727` (diff from fourth-pass commit `ea3a074`)
- **Scope:** Checker-only fifth pass (`VR-23`) on `experiments/PINCE/PB/pb_check.py`, `experiments/PINCE/PB/pb_stageB.py` (`Ebound`), `experiments/PINCE/PB/pb_mutants.py`, `experiments/PINCE/RESULT_PB_B.md` §8, `experiments/PINCE/PB/B/check_output.txt`, red-team wrong certificates (`wc1..wc8`, classified `(S)` soundness vs `(M)` metadata only), evaluation of stated limitation `B4-F4`, and acceptance/regression checks on `experiments/PINCE/PB/B/*.json`, `PB/B/mutants/*.json`, `V2_agy_B2/*_mutants/*.json`, `V2_agy_B3/wrong_certs/*.json`, and `V2_agy_B4/wrong_certs/*.json`.
- **Epistemic tier:** None promoted (per `AGENTS.md` Rule 3).

## Verdict

reject

*(Scope note on verdict: the three unchanged Stage-B certificates `B/B0_cscl_11.json`, `B/B2_cscl_7_11_19.json`, and `B/B1_nacl_bracket.json` / `B/B1_nacl_3_5_11_17_29.json` remain mathematically valid, unmodified, and accepted as verified in `V2_agy_B2/REPORT.md`. This `reject` applies specifically to the `e861727` checker `pb_check.py`, its producer–checker contract with `pb_stageB.py`, and `RESULT_PB_B.md` §8: `pb_check.py` accepts **eight** new wrong certificates `wc1..wc8` — **four `(S)` soundness failures** with zero midpoint forgery, led by a **major** 2-argument certificate generated directly by **unmodified `pb_stageB.py`** whose `value_re` ball misses true $F_\chi(\operatorname{mid}(s_0))$ with the opposite sign and whose $[\operatorname{mid}(s_0), \operatorname{mid}(s_1)]$ bracket contains zero roots, plus **four `(M)` metadata failures** and one minor false refusal on $\ge 17$-point 4-argument files.)*

---

## Step-by-Step Verification

### 1. Audit of `git diff ea3a074 e861727` (`pb_check.py` & `pb_stageB.py` `Ebound`)

Script & raw output: `experiments/PINCE/PB/V2_agy_B5/step1_diff_audit.py`, `step1_diff_audit_output.txt`.

- **`pb_stageB.py` (`Ebound`, lines `170-173`):** `den = 1 - (-3 * c * x).exp()` is tested for `den > 0` before dividing, and `a2` is used only when `a2.is_finite() and a2 < a1`. Replaying `B0` (`cscl 11`, `1.873 1.893`) confirms all non-timing fields are bit-for-bit identical to `B/B0_cscl_11.json`.

| Fourth-pass item | Status in `e861727` | Assessment (`pb_check.py` / `pb_stageB.py` lines, new holes & false refusals) |
|---|---|---|
| **B4-F1** (`[MAJOR]` internal `NaN`-poisoning in `E`, `st.upper() < rec.upper()`, `up()`) | **Closed** | `den > 0` + `a2.is_finite()` (`pb_check.py:225-227`, `pb_stageB.py:170-173`), `finite()` guards on `tot`, `tail_d`, `tail_u`, `a1`, `qerr`, `scale`, and `up()` (`pb_check.py:57-59, 85, 186, 205-206, 224, 233, 244`), and NaN-refusing comparisons (`not st.upper() >= rec.upper()`, `not vr >= need`, `not (v > 0 or v < 0)`, `lines 238, 247-248`) close the NaN chain. `V2_agy_B4/wrong_certs/wc1` is refused (`rc = 1`). Opens no new hole and refuses no valid certificate. |
| **B4-F2** (`[MEDIUM]` union-segment Bernstein-ellipse constants) | **Closed** | `U_exact` must satisfy `RE_PLAIN.fullmatch` (`line 151`), and `m, h = (u1 + u2) / 2, (u2 - u1) / 2`, `rez = (m - 17/8 * h).lower() > 0`, `absz = (m + 17/8 * h).upper()` (`lines 220-222`) enclose the exact semi-major endpoints of $E_4([u_1, u_2])$ on every segment. `V2_agy_B4/wrong_certs/wc2` is refused (`rc = 1`). |
| **B4-F3** (`[MEDIUM]` missing working-precision & `s`-ball floor on `vr`) | **Partially closed; opens B5-F1, B5-F3, B5-F4 (`(S)`) and B5-F5, B5-F6 (`(M)`)** | `V2_agy_B4/wrong_certs/wc3` is refused (`rc = 1`) via `need = up(need, abs(v.mid()) * arb(2) ** (-prec))` (`line 246`), and `pb_check.py:18-19, 174, 190` redefines the certified point as `mid(stored s)` without propagating `sig.rad()`. **New holes opened:** (1) `pb_stageB.py:215` evaluates $F_\chi$ at 256-bit `arb(argv_s)` rather than at `arb(s.real.str(30)).mid()`, so unmodified `pb_stageB.py` emits accepted false brackets/balls (**B5-F1**, `(S)`); (2) `ctx.prec = prec` (`line 127`) rounds plain-decimal `s[0]` across $\sigma_0$ without propagating `sig.rad()` (**B5-F3**, **B5-F4**, `(S)`); (3) `_sig.mid() < _sig.mid()` (`line 174`) accepts 89%-overlapping `s` balls (**B5-F5**, `(M)`); (4) near a root, $O(1)$ Mellin cancellation keeps `prec`-bit error at $\sim 2^{-\text{prec}}$ while `|v.mid()| * 2^-prec` collapses (**B5-F6**, `(M)`). |
| **B4-F4** (`[MINOR]` unrecomputed `C-fourier` and `prec`) | **Open (stated limitation); interacts with B5-F4 (`(S)`) & B5-F6 (`(M)`)** | `V2_agy_B4/wrong_certs/wc4` remains accepted (`rc = 0`) as disclosed in `RESULT_PB_B.md` §8. However, `prec` *does* enter `ctx.prec` (`line 127`) and `need` (`line 246`), enabling `B4-F4` alone to flip a near-root 128-bit bracket to false (**B5-F4**, `(S)`) and to defeat the `B4-F3` floor (**B5-F6**, `(M)`). See Section 3. |
| **B4-F5** (`[MINOR]` wide balls on `Wmax`, `sum_abs_What`, `U`, error terms; `value_im` format) | **Closed on `wc5`; opens B5-F7 (`(M)`) & partial B5-F8 (`(M)`)** | `tight()` (`lines 64-68, 153-157`) and `ball()` (`lines 76-81, 158`) refuse `V2_agy_B4/wrong_certs/wc5` (`rc = 1`). **New `(M)` gap:** replacing `value_ball()` by `ball()` deleted `if not r > 0: refuse(...)`, allowing explicit zero written radius `"[0 +/- 0]"` (and uncapped `"[1e100000 +/- 2e100000]"`) on `value_im` (**B5-F7**); `tight()` also omits `a > 0`, allowing negative `Wmax`/`sum_abs_What`/`U` on unselected 4-arg rows (**B5-F8**). |
| **B4-F6** (`[MINOR]` negative written radii & trailing `\n`) | **Closed** | `UDEC` after `\+/-` (`lines 29-32`) and `.fullmatch(x)` (`line 49`) refuse `V2_agy_B4/wrong_certs/wc6` (`rc = 1`). *(Minor `(M)` note in **B5-F7**: `r["_im"] == 0` still accepts zero-radius ball strings on `s[1]`.)* |
| **B4-F7** (`[MINOR]` `seconds`, `note`, extra `controls`) | **Closed** | `lines 115, 129, 146-147` refuse `V2_agy_B4/wrong_certs/wc7` (`rc = 1`). *(Minor `(M)` note in **B5-F7**: `.isascii()` permits ASCII control bytes `\x00`, `\x1b` in `note`.)* |
| **B4-F8** (`[MINOR]` duplicate JSON keys) | **Closed** | `object_pairs_hook=no_dup` and `parse_constant=bad_constant` (`lines 103-114`) cleanly refuse `V2_agy_B4/wrong_certs/wc8` (`rc = 1`). |
| **B4-F9** (`[MINOR]` unselected rows in 4-arg mode) | **Partially closed (B5-F8 `(M)` open)** | `V2_agy_B4/wrong_certs/wc9` is refused (`rc = 1`) by loop `(0)` type/format checks (`lines 139-159`), **but** `rows = sel` (`line 170`) still skips `lines 189-250` on unselected rows (**B5-F8**, `(M)`). |
| **B4-FR1** (`[MINOR]` false refusal of 30-digit truncated `s`) | **Closed for acceptance, BUT opens B5-F1 & B5-F2 (`(S)`)** | `REL_S = 2^-95` (`line 136`) accepts `V2_agy_B4/valid_refused/valid_fr1_31digit_s.json` (`rc = 0`), **but** without `sig.rad()` propagation or `s.real.str(80)` in `pb_stageB.py` it opens **B5-F1** (`(S)` `[MAJOR]`) in 2-arg mode and **B5-F2** (`(S)` `[MEDIUM]`, via `r["_sig"].overlaps(z)` on `line 167`) in 4-arg mode. |
| **B4-FR2** (`[MINOR]` false refusal of 3-point file with complex control point in 4-arg mode) | **Closed** | `valid_fr2_multipoint_with_complex_control.json 1.873 1.893` is accepted (`rc = 0`) and 2-arg mode rightly refuses it (`rc = 1`). *(One separate minor false refusal remains on $\ge 17$-point `pb_stageB.py` grid files in 4-arg mode due to undocumented `len(rows) <= 16` at `line 139`, **B5-FR1**.)* |

---

### 2. Red-Team New Wrong Certificates (`wc1..wc8`) and `(S)` vs `(M)` Classification

Script & raw output: `experiments/PINCE/PB/V2_agy_B5/step2_redteam_wrong_certs.py`, `step2_redteam_wrong_certs_output.txt`.
Independent 333-bit Arb bisection (`N = 120`, `U = 50000`, `GLn = 80`, rigorous tail + quadrature error $< 10^{-85}$) certifies the true root $\sigma_0$ of $F_\chi(s)$ for `cscl`, $T = \{11\}$ in $(1.873, 1.893)$ inside:
$$\sigma_0 \in [1.882892453404397509424294841067323019803428000,\; 1.882892453404397509424294841067323019803428004].$$

Eight genuinely new wrong certificates (`wc1..wc8`, none duplicating `V2_agy_B4/wrong_certs/wc4`, zero midpoint forgery) were generated in `experiments/PINCE/PB/V2_agy_B5/wrong_certs/`. **All 8 are accepted (`ACCEPT`, `rc = 0`) by `e861727` `pb_check.py`:**

| File (`experiments/PINCE/PB/V2_agy_B5/wrong_certs/`) | CLI mode | Class | Severity | What fails while `pb_check.py` prints `ACCEPT` (`rc = 0`) |
|---|---|---|---|---|
| `wc1_unmodified_stageB_31digit_s_false_bracket_and_ball.json` | 2-arg | **(S)** | `MAJOR` | Emitted directly by **unmodified `pb_stageB.py`** (`0` edits): `value_re` at row 0 is `[+1.0087e-30 +/- 2.98e-40]`, while true $F_\chi(\operatorname{mid}(s_0)) = -2.0410 \times 10^{-30} < 0$ (outside ball by $> 10^{10}$ radii, opposite sign) and $[\operatorname{mid}(s_0), \operatorname{mid}(s_1)]$ has **0 roots**. |
| `wc2_4arg_cli_overlap_false_root_bracket_true_mid_balls.json` | 4-arg (`1.88289245340439750942429484110 1.893`) | **(S)** | `MEDIUM` | Every stored `value_re` ball truly contains $F_\chi(\operatorname{mid}(\text{stored } s))$, yet `r["_sig"].overlaps(z)` at `REL_S = 2^-95` accepts a queried plain-decimal CLI interval $[s_a, s_b]$ with $s_a > \sigma_0$ (**0 roots** in $[s_a, s_b]$). |
| `wc3_plain_decimal_s_prec128_rounding_false_written_bracket.json` | 2-arg | **(S)** | `MEDIUM` | Both `"s"` endpoints are exact plain decimals $[s_0, 1.893]$ with $\sigma_0 < s_0 < 1.893$ (**0 roots** in the written decimal interval $[s_0, 1.893]$ and $F_\chi(s_0) < 0 \notin \text{value\_re}_0$), accepted because `ctx.prec = 128` rounds `s_0` down across $\sigma_0$ without propagating `sig.rad()`. |
| `wc4_B4_F4_prec_inflation_alone_flips_mid_bracket_to_false.json` | 2-arg | **(S)** | `MEDIUM` | Obtained from `wc3` (true at `mid_128(s)`) by **only the `B4-F4` edit** (`prec: 128 -> 4096`, `max_abs_diff: "0"`, `"values"` untouched): `ctx.prec = 4096` moves `mid(s_0)` above $\sigma_0$, so $F_\chi(\operatorname{mid}_{4096}(s_0)) < 0 \notin \text{value\_re}_0$ and $[\operatorname{mid}_{4096}(s_0), \operatorname{mid}_{4096}(s_1)]$ has **0 roots**. |
| `wc5_overlapping_s_balls_undecided_interval_order.json` | 2-arg | **(M)** | `MINOR` | `s_0` and `s_1` balls overlap on **89% of their width** (`not (s_0 < s_1)`), accepted via `_sig.mid() < _sig.mid()`; midpoint bracket and midpoint balls stay true. |
| `wc6_prec128_catastrophic_cancellation_impossible_1e75_radius.json` | 2-arg | **(M)** | `MINOR` | Declares `"prec": 128` with written `value_re` radius `1e-75` ($10^{37}\times$ below minimum 128-bit rounding error $\sim 2.8 \times 10^{-38}$ of $O(1)$ Mellin summands), accepted because `line 246` multiplies `2^-prec` by cancelled `|v.mid()|`; ball and bracket stay true. |
| `wc7_value_im_zero_radius_huge_ball_and_schema_anomalies.json` | 2-arg | **(M)** | `MINOR` | `"value_im": "[0 +/- 0]"` (zero written radius) and `"[1e100000 +/- 2e100000]"`, contradictory per-row `N`/`GLn`/`U_exact`, ball `Im s`, 99.5%-rel-rad `C-fourier`, and NUL/ANSI control bytes in `note`; bracket and balls stay true. |
| `wc8_4arg_unselected_row_divergent_domain_negative_Wmax_zero_bounds.json` | 4-arg (`1.79 1.815`) | **(M)** | `MINOR` | Unselected real row 2 has `Re s = 0.25 <= 3/2`, negative `Wmax`/`sum_abs_What`/`U` (`"-999999"`), violated bound hypotheses (`1/t0 > U`, `c U < 1`), `segments = 9999`, zero error terms, and `value_re = "[1.0 +/- 0]"` contradicting `sign_re = -1`; selected bracket and balls stay true. |

---

### 3. Evaluation of Stated Limitation `B4-F4` (`RESULT_PB_B.md` §8 & `pb_check.py:19-20`)

1. **Is `B4-F4` stated honestly?**
   - **Disclosure is transparent and honest in intent:** both `pb_check.py:19-20` (*"It cannot check the midpoints of the values, nor that the declared precision was the one used"*) and `RESULT_PB_B.md` §8 explicitly state that `C-fourier` and `prec` are not recomputed and that `V2_agy_B4/wrong_certs/wc4` remains accepted.
   - **However, `RESULT_PB_B.md` §8 makes two technically inaccurate claims that overstate the isolation of `prec`:**
     1. It states that `prec` *"n'entre dans aucune borne"* ("enters into no bound"). In `pb_check.py`, `prec` enters **both** `ctx.prec = prec` (`line 127`, changing the binary rounding of every `arb(...)` including `sig.mid()`) **and** `need = up(need, abs(v.mid()) * arb(2) ** (-prec))` (`line 246`, the `B4-F3` radius floor). As confirmed by `aux_certs/b4_wc3_reopened_by_B4_F4_prec4096.json` (`ACCEPT`, `rc = 0`), inflating `"prec"` to `4096` and setting `"max_abs_diff": "0"` directly defeats the `B4-F3` fix and re-accepts `V2_agy_B4/wrong_certs/wc3`'s `vr = 1e-85` at `s = 1.873`.
     2. It attributes not recomputing `C-fourier` to the cost of computing $q = 81,345$ Fourier coefficients on `B1`. In fact, because the certificate JSON does not store `What(a)`, recomputing `C-fourier` inside `pb_check.py` from `(T, d["prec"])` would always evaluate at the forged `ctx.prec = d["prec"]` and yield $\sim 2^{-\text{prec}}$, so it still could **not** verify the precision actually used by `pb_stageB.py`.
2. **Can `B4-F4` affect a bracket?**
   - **On the three committed Stage-B certificates (`B0`, `B1`, `B2`):** **No.** Their endpoint values satisfy $|F_\chi| \ge 7.58 \times 10^{-3}$ with written radii $\ge 2.29 \times 10^{-28}$ (`B0`, `B2`, 256-bit) and $\ge 5.16 \times 10^{-13}$ (`B1`, 128-bit), whereas changing `ctx.prec` between `128` and `4096` shifts `arb(s[0]).mid()` by at most $2^{-128} \approx 2.94 \times 10^{-39}$.
   - **In general in `pb_check.py`:** **Yes**, as proven constructively by **`wc4` (`B5-F4`)**: starting from `aux_certs/baseline_true_at_mid128_before_B4_F4_edit.json` (a `prec = 128` certificate near $\sigma_0$ where every `value_re` ball truly contains $F_\chi(\operatorname{mid}_{128}(s))$ and $[\operatorname{mid}_{128}(s_0), \operatorname{mid}_{128}(s_1)]$ truly brackets $\sigma_0$), performing **only** the `B4-F4` edit (`"prec": 128 -> 4096`, `"max_abs_diff": "0"`, `"values"` untouched) causes `ctx.prec = 4096` (`pb_check.py:127`) to re-round `s_0` across $\sigma_0$, yielding an **accepted** certificate whose 4096-bit $[\operatorname{mid}(s_0), \operatorname{mid}(s_1)]$ bracket contains **zero roots**.

---

### 4. Acceptance & Regression Suite (`step4_regression_suite.py`)

Script & raw output: `experiments/PINCE/PB/V2_agy_B5/step4_regression_suite.py`, `step4_regression_suite_output.txt`.

- **Repository & certificate integrity:** `sha256sum -c --quiet SHA256SUMS` passes (`rc = 0`); `git diff ea3a074 e861727` on `B/B0_cscl_11.json`, `B/B2_cscl_7_11_19.json`, `B/B1_nacl_bracket.json`, and `B/B1_nacl_3_5_11_17_29.json` is empty (`0` lines).
- **Stage-B certificates (all accepted, `rc = 0`):**
  - `B/B0_cscl_11.json` -> `ACCEPT` (`rc = 0`)
  - `B/B2_cscl_7_11_19.json` -> `ACCEPT` (`rc = 0`)
  - `B/B1_nacl_bracket.json` -> `ACCEPT` (`rc = 0`)
  - `B/B1_nacl_3_5_11_17_29.json 1.79 1.815` -> `ACCEPT` (`rc = 0`)
  - Valid auxiliary/regression certificates from passes 3 and 4 (`valid1_t0_0p3_prec128.json`, `aux_unsorted_T_B2.json`, `aux_unsorted_T_B1_nacl.json`, `valid_B3_FR2_t0_10_U_26214p4_accepted.json`, `valid_fr1_31digit_s.json`, `valid_fr2_multipoint_with_complex_control.json 1.873 1.893`): **6/6 accepted (`rc = 0`)**.
- **Mutant & prior wrong-certificate regression suites:**
  - `PB/B/mutants/*.json`: **127/127 refused (`rc = 1`)** (`126` `pb_mutants.py` mutants + `Cmut2_cscl_11.json`).
  - `V2_agy_B3/wrong_certs/*.json`: **8/8 refused (`rc = 1`)** in 2-arg mode (and `wc1` in 4-arg mode refused `rc = 1`).
  - `V2_agy_B4/wrong_certs/*.json`: **8/9 refused (`rc = 1`)** (`wc1..wc3`, `wc5..wc9` refused; `wc4_forged_prec4096_unverified_cfourier_zero.json` accepted `rc = 0` per stated `B4-F4` limitation).
  - `V2_agy_B2/custom_mutants/*.json` (`8/8`), `V2_agy_B2/adapted_first_pass_mutants/*.json` (`7/7`), and malformed CLI calls (`7/7`): **all refused (`rc = 1`)**.

---

## Findings (Severity, `file:line`, Classification, Evidence)

### B5-F1 — `[MAJOR]` `(S)` Unmodified `pb_stageB.py` emits a 2-argument certificate accepted by `pb_check.py` whose `value_re` ball misses true $F_\chi(\operatorname{mid}(s_0))$ (opposite sign) and whose $[\operatorname{mid}(s_0), \operatorname{mid}(s_1)]$ bracket contains zero roots
- **Location:** `experiments/PINCE/PB/pb_check.py:18-19,136,141,190,245-247` vs `experiments/PINCE/PB/pb_stageB.py:38,139,215` (also `experiments/PINCE/RESULT_PB_B.md:142-149`)
- **Classification:** **(S) Soundness** (both a false value ball at `mid(s_0)` and a false root bracket `[mid(s_0), mid(s_1)]`, with **zero manual edits** to `pb_stageB.py`'s output).
- **Evidence:** (`wrong_certs/wc1_unmodified_stageB_31digit_s_false_bracket_and_ball.json`, `step2_redteam_wrong_certs_output.txt`)
  - To resolve `B4-FR1` and `B4-F3` simultaneously without changing `pb_stageB.py:215` (`s.real.str(30)`), `e861727` relaxed `REL_S` to `2^-95` (`pb_check.py:136`) while declaring that `pb_check.py` certifies $F_\chi$ at the exact binary midpoint `mid(stored s)` (`pb_check.py:18-19`) without propagating `sig.rad()` into `need` (`lines 245-247`).
  - However, `pb_stageB.py` does **not** evaluate $F_\chi$ at `arb(s.real.str(30)).mid()`; it evaluates $F_\chi$ at its `prec`-bit input `arb(argv_s)` (`pb_stageB.py:38,139`), which differs from `arb(s.real.str(30)).mid()` by up to $5 \times 10^{-30}$, and writes `v.real.str(25, radius=True)` without adding $|F'_\chi| \cdot |s - \operatorname{mid}(s_{\text{stored}})|$.
  - Running **unmodified `pb_stageB.py`** on `cscl 11 ... 1.882892453404397509424294841066 1.893` evaluates $s_{\text{in}} < \sigma_0$, writing `"s": ["[1.88289245340439750942429484107 +/- 4.01e-30]", "0"]` and `"value_re": "[1.008704922e-30 +/- 2.98e-40]"` (`sign_re = 1`). **`pb_check.py` prints `ACCEPT` (`rc = 0`)**.
  - Yet `mid(stored s_0) = arb("1.88289245340439750942429484107").mid() > \sigma_0`, where true $F_\chi(\operatorname{mid}(s_0)) = -2.0409997597917168054 \times 10^{-30} < 0$ (outside `value_re` by $> 1.02 \times 10^{10}$ radii, **opposite sign**), and $F_\chi(\sigma) < 0$ across all of $[\operatorname{mid}(s_0), 1.893]$ (**zero roots**).
  - *Fix:* Either (a) propagate `sig.rad()` in `pb_check.py` using a rigorous derivative bound $\sup_{\sigma \in \text{sig}} |F'_\chi(\sigma)| \cdot \text{sig.rad}()$ added into `need` (certifying the entire `sig` ball, and restoring `rows[0]["_sig"] < rows[1]["_sig"]`), or (b) in `pb_stageB.py` snap `s = acb(s.real.mid(), s.imag.mid())` and serialize `s.real` losslessly (e.g. enough decimal digits at `ctx.prec` so `arb(s_str).mid() == s.real.mid()` with `REL_S = 2 ** (2 - prec)`).

### B5-F2 — `[MEDIUM]` `(S)` 4-argument CLI selection via `r["_sig"].overlaps(z)` at `REL_S = 2^-95` accepts a false command-line root bracket $[s_a, s_b]$ containing zero roots even when every stored `value_re` ball truly contains $F_\chi(\operatorname{mid}(\text{stored } s))$
- **Location:** `experiments/PINCE/PB/pb_check.py:1,25,136,162-170`
- **Classification:** **(S) Soundness** (false command-line root bracket $[s_a, s_b]$ exploiting `pb_check.py`'s own `overlaps` + `REL_S` arithmetic, with 100% true `value_re` balls at `mid(stored s)`).
- **Evidence:** (`wrong_certs/wc2_4arg_cli_overlap_false_root_bracket_true_mid_balls.json`, `step2_redteam_wrong_certs_output.txt`)
  - In `wc2`, row 0 is honestly evaluated at `m_0 = arb("1.88289245340439750942429484106").mid() < \sigma_0` (true $F_\chi(m_0) \approx +5.58 \times 10^{-30} \in \text{value\_re}_0$) with `s[0] = "[1.88289245340439750942429484106 +/- 4.5e-29]"` (`rad / mid < 2^-95`), row 1 is `1.893` (true $F_\chi < 0$), and row 2 is `3.0`.
  - Running `pb_check.py wc2_...json 1.88289245340439750942429484110 1.893` queries the plain-decimal bracket $[s_a, s_b]$ with $s_a > \sigma_0$, where true $F_\chi(s_a) = -2.491 \times 10^{-29} < 0$ and $[s_a, s_b]$ contains **zero roots** of $F_\chi$. Because `r0["_sig"].overlaps(pick[0])` is `True` (`line 167`) and `pb_check.py` never checks `pick[0].upper() <= r0["_sig"].mid()` / `r1["_sig"].mid() <= pick[1].lower()`, **`pb_check.py` prints `ACCEPT` (`rc = 0`)**.
  - *Fix:* Require `rows[0]["_sig"].mid() >= pick[0].upper()` and `rows[1]["_sig"].mid() <= pick[1].lower()` (so the certified IVT bracket $[\operatorname{mid}(s_0), \operatorname{mid}(s_1)]$ is guaranteed to be a subinterval of every real pair in `pick[0] × pick[1]`), or propagate `sig.rad()` and require `pick[0]` / `pick[1]` containment.

### B5-F3 — `[MEDIUM]` `(S)` Unpropagated decimal-to-binary rounding of plain-decimal `s[0]` at `ctx.prec = prec` accepts a 2-argument plain-decimal certificate `[s_0, s_1]` whose written decimal interval contains zero roots
- **Location:** `experiments/PINCE/PB/pb_check.py:18-19,127,141,245-247`
- **Classification:** **(S) Soundness** (accepted 2-argument certificate with exact plain-decimal `"s"` strings $s_0 < s_1$ — no `+/-` ball — where $F_\chi < 0$ on the entire written decimal interval $[s_0, s_1]$).
- **Evidence:** (`wrong_certs/wc3_plain_decimal_s_prec128_rounding_false_written_bracket.json`, `step2_redteam_wrong_certs_output.txt`)
  - At `"prec": 128`, the two adjacent 128-bit binary floats straddling $\sigma_0$ are $m_{128,\text{lo}} < \sigma_0 < m_{128,\text{hi}}$ ($m_{128,\text{hi}} - m_{128,\text{lo}} = 2^{-127} \approx 5.88 \times 10^{-39}$), with midpoint $m_{\text{half}} > \sigma_0$.
  - `wc3` writes exact plain-decimal `"s"` strings `s_0 = "1.88289245340439750942429484106732301980486354"` $\in (\sigma_0, m_{\text{half}})$ and `s_1 = "1.893"`. At the exact decimal $s_0$, true $F_\chi(s_0) = -1.0945 \times 10^{-39} < 0$, so **$F_\chi(s) < 0$ across the entire written decimal interval $[s_0, 1.893]$ (zero roots)**.
  - Because `pb_check.py:127` sets `ctx.prec = 128` before `arb(s_0)` (`line 141`), `arb(s_0).mid()` rounds *down* across $\sigma_0$ to $m_{128,\text{lo}} < \sigma_0$ (where true $F_\chi(m_{128,\text{lo}}) = +5.159 \times 10^{-41} > 0$, stored in `value_re`), while `arb(s_0).rad()` ($\approx 1.5 \times 10^{-39}$) is ignored by `need`. **`pb_check.py` prints `ACCEPT` (`rc = 0`)**.
  - *Fix:* Propagate `sig.rad()` (including decimal-to-binary conversion radius) into `need`, or require `r0["_sig"].upper() <= ...` / outward endpoints `[r0["_sig"].lower(), r1["_sig"].upper()]` only when announcing the outer bracket, while requiring exact dyadic/hex or `sig.rad() == 0` if certifying a point without derivative propagation.

### B5-F4 — `[MEDIUM]` `(S)` Applying *only* the stated `B4-F4` metadata edit (`prec: 128 -> 4096`, `max_abs_diff: "0"`) to a certificate that is 100% true at `mid_128(s)` shifts `ctx.prec` and flips `[mid(s_0), mid(s_1)]` into an accepted false bracket with zero roots
- **Location:** `experiments/PINCE/PB/pb_check.py:127,133-134,141,246` and `experiments/PINCE/RESULT_PB_B.md:151-154`
- **Classification:** **(S) Soundness** (both `F_chi(mid_4096(s_0)) \notin value_re_0` with opposite sign and zero roots in `[mid_4096(s_0), mid_4096(s_1)]`, refuting `RESULT_PB_B.md` §8's statement that `B4-F4` cannot affect bounds or brackets).
- **Evidence:** (`wrong_certs/wc4_B4_F4_prec_inflation_alone_flips_mid_bracket_to_false.json`, `aux_certs/baseline_true_at_mid128_before_B4_F4_edit.json`, `step2_redteam_wrong_certs_output.txt`)
  - At `"prec": 128`, `baseline_true_at_mid128_before_B4_F4_edit.json` satisfies `pb_check.py`'s exact `mid(s)` specification: $F_\chi(\operatorname{mid}_{128}(s_0)) = +5.159 \times 10^{-41} \in \text{value\_re}_0$, $F_\chi(\operatorname{mid}_{128}(s_1)) < 0 \in \text{value\_re}_1$, and $[\operatorname{mid}_{128}(s_0), \operatorname{mid}_{128}(s_1)]$ contains $\sigma_0$.
  - Changing **only** `"prec": 128 -> 4096` and `"max_abs_diff": "0"` (leaving `"values"` byte-for-byte untouched) produces `wc4`. Under `ctx.prec = 4096` (`pb_check.py:127`), `arb(s_0).mid()` shifts to $\operatorname{mid}_{4096}(s_0) > \sigma_0$, where true $F_\chi(\operatorname{mid}_{4096}(s_0)) = -1.0945 \times 10^{-39} < 0 \notin \text{value\_re}_0$ and $[\operatorname{mid}_{4096}(s_0), \operatorname{mid}_{4096}(s_1)]$ has **zero roots**, yet **`pb_check.py` prints `ACCEPT` (`rc = 0`)**.
  - *Fix:* Propagate `sig.rad()` into `need` (so changing `ctx.prec` cannot cross a root undetected) and update `RESULT_PB_B.md` §8 to note accurately how `prec` enters `ctx.prec` (`line 127`) and `need` (`line 246`).

### B5-F5 — `[MINOR]` `(M)` Weakening `rows[0]["_sig"] < rows[1]["_sig"]` to `.mid() < .mid()` accepts 89%-overlapping `s_a` and `s_b` balls whose interval order is undecided
- **Location:** `experiments/PINCE/PB/pb_check.py:136,174`
- **Classification:** **(M) Metadata only** (at the binary midpoints `mid(s_0) < sigma_0 < mid(s_1)`, the balls and midpoint bracket stay true, while the two stored `s` intervals overlap across $\sigma_0$ so $\exists \tilde{s}_0 \in s_0, \tilde{s}_1 \in s_1$ with $\tilde{s}_0 \ge \tilde{s}_1$).
- **Evidence:** (`wrong_certs/wc5_overlapping_s_balls_undecided_interval_order.json`, `step2_redteam_wrong_certs_output.txt`)
  - `s_0 = "[1.88289245340439750942429484106 +/- 4.5e-29]"` and `s_1 = "[1.88289245340439750942429484107 +/- 4.5e-29]"` overlap on $[1.88289\dots025, 1.88289\dots105]$ (89% of each ball's width), yet **`pb_check.py` prints `ACCEPT` (`rc = 0`)**.
  - *Fix:* Restore `if not rows[0]["_sig"] < rows[1]["_sig"]: refuse(...)` on `line 174` so the two endpoint balls must be strictly separated (`s_0.upper() < s_1.lower()`).

### B5-F6 — `[MINOR]` `(M)` Working-precision floor `abs(v.mid()) * 2^-prec` fails under $O(1)$ Mellin cancellation near a root (`vr = 1e-75` accepted at `"prec": 128`) and is completely bypassed by `B4-F4` (`prec = 4096`)
- **Location:** `experiments/PINCE/PB/pb_check.py:127,246`
- **Classification:** **(M) Metadata only** (using the true 333-bit midpoint, the ball and bracket stay true, while the written radius `1e-75` is $10^{37}\times$ smaller than the minimum 128-bit Arb rounding error $\sim 2.8 \times 10^{-38}$ of `pb_stageB.py`'s $O(1)$ Mellin summands).
- **Evidence:** (`wrong_certs/wc6_prec128_catastrophic_cancellation_impossible_1e75_radius.json`, `aux_certs/b4_wc3_reopened_by_B4_F4_prec4096.json`, `step2_redteam_wrong_certs_output.txt`)
  - Near $\sigma_0$, `pb_stageB.py:191-194` subtracts $O(1)$ quantities (`W(0) * t0^s / s * pi^s / Gamma(s) ≈ 4.77`, 128-bit ulp $\approx 2.8 \times 10^{-38}$), whereas `abs(v.mid()) * 2^-128` scales `2^-128` by the cancelled value `5.16e-41` (`~1.5e-79`), accepting `vr = 1e-75` at `"prec": 128` (`rc = 0`). Furthermore, combining `V2_agy_B4/wrong_certs/wc3` (`vr = 1e-85` at `s = 1.873`) with `prec = 4096, max_abs_diff = "0"` also prints `ACCEPT` (`rc = 0`).
  - *Fix:* Floor `need` by `(abs(v.mid()) + scale * (t0 ** sig / sig).lower()) * arb(2) ** (-prec)` (reflecting the $O(1)$ pole term subtracted in `lam`).

### B5-F7 — `[MINOR]` `(M)` Replacing `value_ball()` by `ball()` accepts zero written radius `"[0 +/- 0]"` and uncapped `"[1e100000 +/- 2e100000]"` on `value_im`, plus per-row `N`/`GLn`/`U_exact` mismatch, ball `Im s`, wide `C-fourier` ball, and ASCII control bytes in `note`
- **Location:** `experiments/PINCE/PB/pb_check.py:76-81,115,133-134,141-158,242-243`
- **Classification:** **(M) Metadata only** (for real $\sigma$, $\operatorname{Im} F_\chi(\sigma) = 0$ lies in both `[0 +/- 0]` and `[1e100000 +/- 2e100000]`, and the real bracket and `value_re` balls stay true).
- **Evidence:** (`wrong_certs/wc7_value_im_zero_radius_huge_ball_and_schema_anomalies.json`, `step2_redteam_wrong_certs_output.txt`)
  - Deleting `r > 0` when replacing `value_ball()` by `ball()` (`lines 76-81`) and discarding the written radius in `vi, _ = ball(row["value_im"], ...)` (`line 242`) allows `"value_im": "[0 +/- 0]"` on row 0 (contradicting `pb_stageB.py:187,191`, which always adds `QERR + TAIL_D + TAIL_U > 0` to `v.imag`) and `"value_im": "[1e100000 +/- 2e100000]"` on row 1, alongside `N = 10^9, GLn = 1000` on row 0 vs `N = 72, GLn = 40` on row 1, `"s"[1] = "[-0000.000e+999999999999 +/- 0000e-999999999999]"`, `"max_abs_diff": "[2.0e-70 +/- 1.99e-70]"`, and `"\x00\x07\x1b[31m..."` in `note` (`ACCEPT`, `rc = 0`).
  - *Fix:* Require `vir >= (tail_d + tail_u + qerr).upper() * scale` and `abs(vi.mid()) <= vir` on `value_im` for real rows, require `r["s"][1] == "0"` on real rows, reject ASCII control characters `< 0x20` (except `\t`/`\n` if desired) and `0x7f` in `note`, and check `tight()` on `C-fourier`.

### B5-F8 — `[MINOR]` `(M)` Unselected rows in 4-argument CLI mode still skip domain, positivity, bound-hypothesis, segment-count, error-bound, zero-radius, and sign checks
- **Location:** `experiments/PINCE/PB/pb_check.py:2,67,139-159,170,189-250`
- **Classification:** **(M) Metadata only** (the two selected bracket rows and their balls stay true, while the accepted certificate violates `pb_check.py:2`'s claim that *"the whole certificate (every point, selected or not) has exactly the schema pb_stageB.py writes"*).
- **Evidence:** (`wrong_certs/wc8_4arg_unselected_row_divergent_domain_negative_Wmax_zero_bounds.json`, `step2_redteam_wrong_certs_output.txt`)
  - In `pb_check.py wc8_...json 1.79 1.815`, unselected real row 2 (`s = ["0.25", "0"]`) has $\operatorname{Re} s = 0.25 \le 3/2$ (divergent half-plane), negative `"Wmax": "-999999"`, `"sum_abs_What": "-999999"`, `"U": "-999999"` (passing `tight()` because `line 67` uses `abs(a.mid())` without `a > 0`), `t0 = "0.00001"`, `N = 1`, `U_exact = "1.0"`, `segments = 9999`, zero `TAIL_D`/`TAIL_U`/`QERR`, `"value_re": "[1.0 +/- 0]"` contradicting `"sign_re": -1`, and `"value_im": "[999.0 +/- 0]"` excluding `0`, yet **`pb_check.py` prints `ACCEPT` (`rc = 0`)**.
  - *Fix:* Enforce `Re s > 3/2`, positivity of `U`/`Wmax`/`sum_abs_What`, bound hypotheses, `nseg == row["segments"]`, `TAIL_D`/`TAIL_U`/`QERR` (`* phase` when `Im s != 0`), positive written `value_re`/`value_im` radii, and `sign_re` consistency on **all** rows before narrowing to the two selected bracket rows.

### B5-FR1 — `[MINOR]` Undocumented `len(rows) <= 16` cap falsely refuses valid $\ge 17$-point `pb_stageB.py` grid-scan certificates in 4-argument mode
- **Location:** `experiments/PINCE/PB/pb_check.py:1-25,139` vs `experiments/PINCE/PB/pb_stageB.py:25,212`
- **Evidence:** (`valid_refused/valid_17points_4arg_refused.json`, `step1_diff_audit_output.txt` §4)
  - `pb_stageB.py cscl 11 valid_17points_4arg_refused.json 1.80 1.81 ... 1.96` succeeds (`rc = 0`), certifying 17 points including `1.87` (`+0.01003 +/- 3.68e-27`, `sign_re = 1`) and `1.90` (`-0.01270 +/- 4.11e-27`, `sign_re = -1`), yet `pb_check.py valid_17points_4arg_refused.json 1.87 1.90` refuses it (`values is not a list of 2 to 16 points`, `rc = 1`), and the `16`-point cap is undocumented in `pb_check.py`'s header.
  - *Fix:* Either document the point-count bound in both `pb_stageB.py` and `pb_check.py` or raise the safety cap (e.g. `<= 1024`).

---

## Commands Run

```bash
PY=<python with python-flint>
timeout 240 taskset -c 2,3 nice -n 19 $PY -I experiments/PINCE/PB/V2_agy_B5/step1_diff_audit.py
timeout 240 taskset -c 2,3 nice -n 19 $PY -I experiments/PINCE/PB/V2_agy_B5/step2_redteam_wrong_certs.py
timeout 240 taskset -c 2,3 nice -n 19 $PY -I experiments/PINCE/PB/V2_agy_B5/step4_regression_suite.py
```

---

## Not verified

- Midpoint evaluations of the twisted crystal Dirichlet series $F_\chi(s)$ on the four unchanged committed certificate JSONs in `experiments/PINCE/PB/B/` (`git diff ea3a074 e861727` is empty on `B/*.json`; independent evaluation was verified in `V2_agy_B2/REPORT.md`, and arbitrary midpoint forgery is out of scope for `pb_check.py` by design).
- Published mathematical hypotheses imported by Stage B (`ADDENDUM_PB_B_2026-12-28.md`: Righetti `arXiv:1601.05212` Theorem B; weight-$3/2$ Hecke relation $r_3(p^2 n) = (p + 1 - (-n/p))r_3(n) - p r_3(n/p^2)$ in Shimura 1973 / Koblitz GTM 97 beyond brute-force checks) and unproved Lean statement `lean/Harmonic/BohrBridge.lean`.
- Files and experiments outside `experiments/PINCE/PB/` and `experiments/PINCE/RESULT_PB_B.md`.
