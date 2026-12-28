# Cross-Model Independent Verification Report — VR-23 Sixth Pass (`pb_check.py` only)

- **Verifier:** Gemini (independent model family; producer: Claude; adversarial role per `AGENTS.md` Rule 2)
- **Date:** 2026-12-28
- **Commit under review:** `ec7700f` (diff from fifth-pass commit `e861727`)
- **Scope:** Checker-only sixth pass (`VR-23`) on `experiments/PINCE/PB/pb_check.py`, its producer–checker contract with `experiments/PINCE/PB/pb_stageB.py`, `experiments/PINCE/RESULT_PB_B.md` (§1, §9), `experiments/PINCE/PB/B/check_output.txt`, re-test of fifth-pass wrong certificates (`V2_agy_B5/wrong_certs`), sixth-pass red-team wrong certificates (`V2_agy_B6/wrong_certs/wc1..wc10`), evaluation of stated limitation `B4-F4` on printed hulls, and full acceptance/regression checks on `B/*.json`, `B/mutants/*.json`, and Passes 2–5 auxiliary/wrong certificates.
- **Epistemic tier:** None promoted (per `AGENTS.md` Rule 3).

## Verdict

accept_with_notes

*(Summary of verdict: commit `ec7700f` closes all four fifth-pass `(S)` soundness holes (`B5-F1..F4`), the overlapping-ball hole `B5-F5`, and the 17-point false refusal `B5-FR1`. Across 10 new sixth-pass adversarial wrong certificates `wc1..wc10`, **zero `(S)` soundness failures** occur: all 4 dedicated `(S)`-exploit attempts are cleanly refused (`rc = 1`), and all 6 accepted wrong certificates have valid recomputed bounds on the selected bracket points and print outward hulls that rigorously contain the certified true root $\sigma_0$, making them strictly `(M)` (`MINOR`). Stated limitation `B4-F4` can no longer make a printed hull false. Notes `B6-F1..B6-F5` below are `MINOR` `(M)` metadata/boundary/documentation items only.)*

---

## Progress Log

- [x] Read `AGENTS.md` and `GEMINI.md`; confirmed isolated worktree at `ec7700f`.
- [x] Initialized `experiments/PINCE/PB/V2_agy_B6/REPORT.md` within 5 minutes (`verdict: pending`).
- [x] Step 1: Audited revised contract soundness, `pb_stageB.py` evaluation ball containment in stored `s` ball, and outward hull rounding `[inf s_a, sup s_b]` (`step1_2_audit.py`, `step1_2_audit_output.txt`).
- [x] Step 2: Re-ran fifth-pass wrong certificates (`V2_agy_B5/wrong_certs`) and verified in exact rational arithmetic (`fractions.Fraction`) that every accepted certificate's printed hull contains a true root (`step1_2_audit.py`, `step1_2_audit_output.txt`).
- [x] Step 3: Designed and ran 10 new adversarial wrong certificates (`V2_agy_B6/wrong_certs/wc1..wc10`) targeting false printed hulls and false recomputed bounds, and proved/verified that `B4-F4` cannot make a printed hull false (`step3_redteam.py`, `step3_redteam_output.txt`).
- [x] Step 4: Confirmed `SHA256SUMS`, acceptance of `B0`, `B2`, `B1_nacl_bracket`, `B1_nacl_3_5_11_17_29.json 1.79 1.815`, and `7/7` valid regression certificates, and refusal of `127/127` `PB/B/mutants`, `33/33` Passes 2–4 wrong certificates (excl. `B4-wc4`), and `7/7` malformed CLI calls (`step4_regression.py`, `step4_regression_output.txt`).

---

## Task 1 — Contract Soundness, `pb_stageB.py` Containment, and Outward Hull Rounding

Script & raw output: `experiments/PINCE/PB/V2_agy_B6/step1_2_audit.py`, `experiments/PINCE/PB/V2_agy_B6/step1_2_audit_output.txt`.

### 1.1 Is the revised contract sound?
**Yes.** Let $I_{\text{JSON}}(s_a), I_{\text{JSON}}(s_b) \subset \mathbb{R}$ denote the exact real intervals (singletons for plain decimals, $[m - r, m + r]$ for `"[m +/- r]"`) written in `row["s"][0]` of the two selected real rows (`pb_check.py:167,179` enforces `r["_im"] == 0`, which in FLINT `arb_eq` holds iff both midpoint and radius of `Im s` are identically `0`).

1. **Outward binary parsing of `s`:** At any working precision `ctx.prec = prec` (`128 <= prec <= 4096`, `pb_check.py:132-133`), FLINT's `arb_set_str` (`num()` at `pb_check.py:48-54`) guarantees $I_{\text{JSON}}(s_a) \subseteq \text{sig}_a$ and $I_{\text{JSON}}(s_b) \subseteq \text{sig}_b$, where $\text{sig}_a = \texttt{rows[0]["\_sig"]}$ and $\text{sig}_b = \texttt{rows[1]["\_sig"]}$.
2. **Strict interval separation and domain:** Line `180` (`if not rows[0]["_sig"] < rows[1]["_sig"]: refuse(...)`) calls FLINT `arb_lt`, which returns `True` iff $\sup(\text{sig}_a) < \inf(\text{sig}_b)$ (rejecting overlapping and even single-point boundary-touching balls; verified on `wc7`). Line `198` (`if not sl > arb(1.5): refuse(...)`) enforces $\inf(\text{sig}_a) > 3/2$. Thus for every $\sigma_a^* \in I_{\text{JSON}}(s_a) \subseteq \text{sig}_a$ and $\sigma_b^* \in I_{\text{JSON}}(s_b) \subseteq \text{sig}_b$,
   $$\frac{3}{2} < \inf(\text{sig}_a) \le \sigma_a^* \le \sup(\text{sig}_a) < \inf(\text{sig}_b) \le \sigma_b^* \le \sup(\text{sig}_b).$$
3. **Uniformity of recomputed error bounds over `sig`:** Every recomputed quantity in `pb_check.py:182-250` is a valid uniform upper bound over all $\sigma^* \in \text{sig} = [s_l, s_u]$:
   - `lhat_abs_sum(p, sig)` (`lines 182-192`) evaluates $l_p(r; \sigma)$ and its DFT in Arb/Acb ball arithmetic on `sig` and takes `.upper()` / `upmax()`, so `Wm` and `SAW` bound $W_{\max}(\sigma^*)$ and $\sum_a |\widehat{W}(a; \sigma^*)|$ across `sig`.
   - `tail_d` (`lines 207-210`) checks `PI * N * t0 > 2 * (su - 1)` and `ratio < 1`, and maximizes $t_0^{\sigma^* - 1}$ on $[s_l, s_u]$ by monotonicity via `up(t0 ** (sl - 1), t0 ** (su - 1))`.
   - `tail_u` (`line 211`) uses `c = PI / (4 * q * q)` with $q \ge 3$ ($T$ nonempty odd primes), so `c * U >= 1` implies $U \ge 4q^2/\pi \ge 36/\pi \approx 11.46 > 1$, making $u^{1/2 - \sigma^*} < 1$ for all $u \ge U$ and $\sigma^* > 3/2$.
   - `qerr` (`lines 216-233`) computes exact Bernstein-ellipse bounds `rez = (m - 17/8 * h).lower() > 0`, `absz = (m + 17/8 * h).upper()`, `hu = h.upper()` on every segment (including `(u1 * 2).union(U)` when `2 * u1` overlaps `U`), maximizes $\text{rez}^{-\sigma^* - 1}$ via `up(rez ** (-sl - 1), rez ** (-su - 1))` (valid since $\sigma^*$ is real and $|z| \ge \operatorname{Re} z \ge \text{rez} > 0$), and applies Trefethen ATAP Thm. 19.3 with exponent $-2(\text{GLn} - 1)$ (which also holds at $\text{GLn} = 1, n = 0$ because $|I(T_2) - I_0(T_2)| = |-\frac{2}{3} - (-2)| = \frac{4}{3} < \frac{32}{15}$).
   - `scale` (`line 248`) takes `(PI ** sig * acb(sig).rgamma().real).upper()` over `sig`.
4. **Intermediate Value Theorem:** Under the contract hypothesis that `value_re_a` encloses $F_\chi(\sigma_a^*)$ for some $\sigma_a^* \in I_{\text{JSON}}(s_a)$ and `value_re_b` encloses $F_\chi(\sigma_b^*)$ for some $\sigma_b^* \in I_{\text{JSON}}(s_b)$, `v_a` and `v_b` excluding `0` with opposite signs (`lines 251-255`) implies $F_\chi(\sigma_a^*) \cdot F_\chi(\sigma_b^*) < 0$. By continuity of $F_\chi$ on $[\sigma_a^*, \sigma_b^*] \subset (3/2, \infty)$, $F_\chi$ has a real root $\sigma_0 \in (\sigma_a^*, \sigma_b^*) \subset [\inf(\text{sig}_a), \sup(\text{sig}_b)]$.

### 1.2 Does `pb_stageB.py` evaluate on a ball contained in the stored `s` ball?
**Yes.** For any real CLI argument `z` (`"i" not in z` or `s.imag == 0`), `pb_stageB.py:38-42,198` constructs $B_{\text{in}} = \texttt{arb(z)}$ (`B_in` is a non-empty closed interval with `B_in.lower() > 1.5` asserted at `pb_stageB.py:140`), evaluates `v = F(s, t0, U, b, log)` in Arb/Acb ball arithmetic uniformly over $B_{\text{in}}$ (so $F_\chi(\sigma^*) \in \texttt{v.real}$ for **every** $\sigma^* \in B_{\text{in}}$, hence in particular for some $\sigma^* \in B_{\text{in}}$), and writes `s.real.str(30)` (`pb_stageB.py:215`, FLINT default `radius=True`).

By FLINT's `arb_get_str` and `arb_set_str` guarantees, the four-stage inclusion chain
$$B_{\text{in}} \;\subseteq\; I_{\text{JSON}}\bigl(\texttt{s.real.str(30)}\bigr) \;\subseteq\; \texttt{row["\_sig"]} \;\subseteq\; \bigl[\texttt{outward(lo, True)},\; \texttt{outward(hi, False)}\bigr]$$
holds at every `pb_stageB.py` precision and every `pb_check.py` precision. Verified programmatically in exact `fractions.Fraction` arithmetic across **`224` four-stage multi-precision trials** (`stage_prec, check_prec in {128, 256, 512, 4096}`, covering plain decimals up to 46 digits, exact dyadics, `1 + 2^-110`, near-30-digit decimals `1.873 + 1e-40`, powers of 10, and explicit input balls), plus end-to-end execution of `pb_stageB.py --prec=128` on Pass 5's 31-digit near-root point (`100%` pass).

### 1.3 Is the printed hull rounded outward correctly?
**Yes (as an outward enclosure of `[inf s_a, sup s_b]`).**
- `rows[0]['_sig'].lower()` (`ARF_RND_FLOOR`) and `rows[1]['_sig'].upper()` (`ARF_RND_CEIL`) produce zero-radius `arb` bounds $x_{\text{lo}} \le \inf(\text{sig}_a)$ and $x_{\text{hi}} \ge \sup(\text{sig}_b)$.
- `outward(x, down)` (`pb_check.py:260-267`) formats `t = y.str(36, radius=False)` and returns `t` **only if** `arb(t) <= x` (`sup(arb(t)) <= x`, `down=True`) or `arb(t) >= x` (`inf(arb(t)) >= x`, `down=False`) holds in ball arithmetic. Because the exact decimal rational $q(t)$ satisfies $q(t) \in \texttt{arb}(t)$, every returned string `t` is machine-certified to satisfy $q(t_{\text{lo}}) \le \inf(\text{sig}_a) \le \inf(I_{\text{JSON}}(s_a))$ and $q(t_{\text{hi}}) \ge \sup(\text{sig}_b) \ge \sup(I_{\text{JSON}}(s_b))$.
- Furthermore, on any decade $[10^k, 10^{k+1})$ ($k \ge 0$), `step = abs(x) * 10^-34 >= 10^(k-34)` is at least $10\times$ the 36-digit decimal grid spacing $10^{k-35}$, while at `prec >= 128` ($128 \log_{10} 2 \approx 38.53 > 36$), `arb(t)`'s conversion radius is $\le 2^{-127}|x| \approx 5.9 \times 10^{-39}|x| \ll 0.5 \times 10^{-34}|x|$, so iteration 0 or 1 always succeeds without false refusal. Verified across **`4,583` exact rational (`fractions.Fraction`) adversarial trials** (`100%` pass).
- *(Minor boundary note `B6-F1`, `(M)`)*: When `sl > 1.5` lies in $(1.5, 1.5 + 1.5\times 10^{-34})$, `outward(sl, True)` steps slightly below $1.5$ (see `wc1` in Task 3).

---

## Task 2 — Fifth-Pass Wrong Certificates (`V2_agy_B5/wrong_certs`)

Script & raw output: `experiments/PINCE/PB/V2_agy_B6/step1_2_audit.py`, `experiments/PINCE/PB/V2_agy_B6/step1_2_audit_output.txt`.

Independent 333-bit Arb evaluation (`eval_cscl_11_independent`, $N=120, U=50000, \text{GLn}=80$) certifies the true root $\sigma_0$ of $F_\chi$ for CsCl $T=\{11\}$ inside:
$$\sigma_0 \in [1.882892453404397509424294841067323019803428000,\; 1.882892453404397509424294841067323019803428005],$$
and `B/B1_nacl_bracket.json` (verified in Pass 2) certifies a real root of NaCl $T=\{3,5,11,17,29\}$ in $[1.79 - 3\cdot 10^{-34}, 1.815 + 3\cdot 10^{-34}]$.

| Fifth-pass file (`V2_agy_B5/wrong_certs/`) | CLI mode | Pass 5 class | `ec7700f` result | Printed hull `[lo, hi]` contains true root $\sigma_0$? | Status |
|---|---|---|---|---|---|
| `wc1_unmodified_stageB_31digit_s_false_bracket_and_ball.json` | 2-arg | `(S)` `MAJOR` | `ACCEPT` (`rc=0`) | **Yes** (`lo = 1.88289...06598981 < sigma_0`, margin `+1.333e-30`) | **Closed** |
| `wc2_4arg_cli_overlap_false_root_bracket_true_mid_balls.json` | 4-arg `1.88289...4110 1.893` *(2-arg: `REFUSE`)* | `(S)` `MEDIUM` | `ACCEPT` (`rc=0`) | **Yes** (`lo = 1.88289...01499981 < sigma_0`, margin `+5.232e-29`) | **Closed** |
| `wc3_plain_decimal_s_prec128_rounding_false_written_bracket.json` | 2-arg | `(S)` `MEDIUM` | `ACCEPT` (`rc=0`) | **Yes** (`lo = 1.88289...32283 < sigma_0`, margin `+1.898e-34`) | **Closed** |
| `wc4_B4_F4_prec_inflation_alone_flips_mid_bracket_to_false.json` | 2-arg | `(S)` `MEDIUM` | `ACCEPT` (`rc=0`) | **Yes** (`lo = 1.88289...32283 < sigma_0`, margin `+1.898e-34`) | **Closed** |
| `wc5_overlapping_s_balls_undecided_interval_order.json` | 2-arg | `(M)` `MINOR` | `REFUSE` (`rc=1`) | N/A (`the s balls are not disjoint and in increasing order s_a < s_b`) | **Closed** |
| `wc6_prec128_catastrophic_cancellation_impossible_1e75_radius.json` | 2-arg | `(M)` `MINOR` | `ACCEPT` (`rc=0`) | **Yes** (`lo = 1.88289...32283 < sigma_0`, margin `+1.898e-34`) | Open `(M)` (`MINOR`) |
| `wc7_value_im_zero_radius_huge_ball_and_schema_anomalies.json` | 2-arg | `(M)` `MINOR` | `ACCEPT` (`rc=0`) | **Yes** (`[1.87299...951, 1.89300...049]`, margin `+9.892e-3`) | Open `(M)` (`MINOR`) |
| `wc8_4arg_unselected_row_divergent_domain_negative_Wmax_zero_bounds.json` | 4-arg `1.79 1.815` *(2-arg: `REFUSE`)* | `(M)` `MINOR` | `ACCEPT` (`rc=0`) | **Yes** (`[1.78999...952, 1.81500...048]`, margin `+1.800e-34`) | Open `(M)` (`MINOR`) |

*(Also confirmed: `V2_agy_B5/valid_refused/valid_17points_4arg_refused.json 1.87 1.90` is now accepted (`rc = 0`), closing `B5-FR1`.)*

---

## Task 3 — Sixth-Pass Red Team (`V2_agy_B6/wrong_certs`)

Script & raw output: `experiments/PINCE/PB/V2_agy_B6/step3_redteam.py`, `experiments/PINCE/PB/V2_agy_B6/step3_redteam_output.txt`.

Ten brand-new adversarial wrong certificates (`wc1..wc10`, zero midpoint forgery) were generated in `experiments/PINCE/PB/V2_agy_B6/wrong_certs/`:
- **`0` `(S)` soundness acceptances** (`0` `MAJOR`, `0` `MEDIUM`).
- **`6` `(M)` metadata/boundary acceptances (`wc1..wc6`, all `MINOR`)**, every one printing an outward hull verified in exact `Fraction` arithmetic to contain $\sigma_0$ and having valid recomputed bounds on the two selected bracket points.
- **`4` dedicated `(S)`-exploit attempts (`wc7..wc10`)**, every one **cleanly refused (`rc = 1`)** by `pb_check.py`.

| File (`experiments/PINCE/PB/V2_agy_B6/wrong_certs/`) | CLI mode | `pb_check.py` result | Class / Severity | Target & Verification |
|---|---|---|---|---|
| `wc1_s_near_1p5_outward_hull_crosses_abscissa_3_over_2.json` | 2-arg | `ACCEPT` (`rc=0`) | **(M)** `MINOR` | Honest 333-bit $F_\chi$ at $s_a = 1.5 + 10^{-35} > 3/2$ and $s_b = 1.893$. `sl > arb(1.5)` passes (`pb_check.py:198`), then `outward(sl, True)` (`line 269`) subtracts `1.5e-34` and prints `[1.49999999999999999999999999999999986, 1.893...]`, crossing $\le 3/2$; hull still contains $\sigma_0 \approx 1.88289$. |
| `wc2_4arg_max_REL_S_ball_cli_query_above_root_hull_wide.json` | 4-arg `1.8828924534043975110 1.893` | `ACCEPT` (`rc=0`) | **(M)** `MINOR` | Stored `s_0` ball `[1.8828924534043975095 +/- 1.6e-18]` (`REL_S = 2^-60`, `line 142`) straddles $\sigma_0$ with honest value at `...5080 < sigma_0` and `vr = 1e-50`; CLI query is $+1.58\times 10^{-18}$ above $\sigma_0$, yet printed hull `[1.88289245340439750789..., 1.893...]` widens by $1.6\times 10^{-18}$ and contains $\sigma_0$. |
| `wc3_B4_F4_prec4096_near_36digit_boundary_honest_decimal.json` | 2-arg | `ACCEPT` (`rc=0`) | **(M)** `MINOR` | Honest plain-decimal $s_0 = \sigma_0 - 10^{-40}$ (`prec = 128`) subjected only to `B4-F4` edit (`prec = 4096`, `max_abs_diff = "0"`); printed hull `[1.88289...32283, 1.893...]` still contains $\sigma_0$. |
| `wc4_large_t0_1e20_prec128_far_from_root_pole_cancellation.json` | 2-arg | `ACCEPT` (`rc=0`) | **(M)** `MINOR` | Far from any root (`s = 1.873, 1.893`) with `t0 = "1e20", N = 1, GLn = 300, prec = 128`: `W(0) t0^s / s * scale ~ 4e38` forces $> 1.0$ 128-bit Mellin subtraction radius, yet `need` (`line 250`) accepts `vr = 3e-41`; true midpoints keep hull and balls true. |
| `wc5_4arg_unselected_complex_control_missing_phase_zero_bounds.json` | 4-arg `1.873 1.893` | `ACCEPT` (`rc=0`) | **(M)** `MINOR` | Unselected complex control point `s = ["0.1", "[-1000 +/- 5000]"]` has `Re s <= 3/2`, omits `exp(|Im s| pi / 2)` phase in `QERR = "0"`, negative `Wmax`/`SAW`/`U`, `seconds = -0.0`, and `value_re = "[5.0 +/- 0]"` contradicting `sign_re = -1`; selected hull contains $\sigma_0$. |
| `wc6_inflated_stored_tails_1e67x_and_duplicate_unselected_balls.json` | 4-arg `1.873 1.893` | `ACCEPT` (`rc=0`) | **(M)** `MINOR` | Selected rows inflate stored `TAIL_D`, `TAIL_U`, `QERR` up to $10^{67}\times$ above `pb_stageB.py`'s formulas (`5e-30 <= vr/scale`) alongside duplicate/overlapping unselected real `s` balls; selected hull contains $\sigma_0$. |
| `wc7_S_attempt_boundary_touching_s_balls_above_root.json` | 2-arg | `REFUSE` (`rc=1`) | Refused `(S)` attempt | Exact dyadic `s` balls `[2 - 2^-62 +/- 2^-62]` and `[2 + 2^-62 +/- 2^-62]` touching at `2.0 > sigma_0`: refused by `rows[0]["_sig"] < rows[1]["_sig"]` (`line 180`). |
| `wc8_S_attempt_above_36digit_grid_honest_stageB_prec128_plus_B4_F4.json` | 2-arg | `REFUSE` (`rc=1`) | Refused `(S)` attempt | Unmodified `pb_stageB.py --prec=128` at $s_a = 1.88289...323021 > d_{36}^+ > \sigma_0$ + `B4-F4` (`prec = 4096`): 128-bit Arb tracking puts `0 in value_re`, refused (`line 251`). |
| `wc9_S_attempt_4arg_cli_overlapping_but_not_contained_above_root.json` | 4-arg | `REFUSE` (`rc=1`) | Refused `(S)` attempt | CLI `s_a` overlapping upper edge of stored `s_0` ball without containment: refused by `r["_sig"].contains(z)` (`line 175`). |
| `wc10_S_attempt_GLn1_union_segment_underestimated_QERR.json` | 2-arg | `REFUSE` (`rc=1`) | Refused `(S)` attempt | `GLn = 1` + non-dyadic `t0` triggering `(u1 * 2).union(U)` (`line 219`) with `QERR` shaved by 2%: refused (`lines 243, 250`). |

### Assessment of Stated Limitation `B4-F4` (`C-fourier` and `prec` not recomputed)
**`B4-F4` can NO LONGER make a printed hull false.**
- In Pass 5 (`e861727`), `pb_check.py` certified `[mid(s_a), mid(s_b)]`, where `mid(s_a) = arb(row["s"][0]).mid()` depended on `ctx.prec = d["prec"]` (`line 133`), allowing a pure `B4-F4` edit (`prec: 128 -> 4096`) to move `mid(s_a)` across $\sigma_0$.
- In Pass 6 (`ec7700f`), an honest certificate's `value_re_a` and `value_re_b` enclose $F_\chi(\sigma_a^*)$ and $F_\chi(\sigma_b^*)$ at some real points $\sigma_a^* \in I_{\text{JSON}}(s_a)$ and $\sigma_b^* \in I_{\text{JSON}}(s_b)$ of the stored decimal `s` balls. Because FLINT's `arb_set_str` (`arb(r["s"][0])`) produces a binary enclosure $I_{\text{JSON}}(s) \subseteq \text{sig}$ at **every** precision `prec in [128, 4096]`, changing `"prec"` and `"C-fourier"` without falsifying `"values"` preserves $\sigma_a^* \in \text{sig}_a$ and $\sigma_b^* \in \text{sig}_b$. Whenever `sig_a < sig_b` passes at the edited `prec`, $\text{outward\_lo} \le \inf(\text{sig}_a) \le \sigma_a^* < \sigma_0 < \sigma_b^* \le \sup(\text{sig}_b) \le \text{outward\_hi}$ still holds (`wc3`, `wc8`).

---

## Task 4 — Regression Checks (Stage B Certificates, Mutants, Earlier Wrong Certificates)

Script & raw output: `experiments/PINCE/PB/V2_agy_B6/step4_regression.py`, `experiments/PINCE/PB/V2_agy_B6/step4_regression_output.txt`.

- **Integrity:** `sha256sum -c --quiet SHA256SUMS` passes (`rc = 0`).
- **Stage B certificates (`4/4` accepted, `rc = 0`):**
  - `B/B0_cscl_11.json` -> `ACCEPT`, printed hull `[1.87299999999999999999999999999999951, 1.89300000000000000000000000000000049]` (`4.9e-34` outward from nominal `[1.873, 1.893]`).
  - `B/B2_cscl_7_11_19.json` -> `ACCEPT`, printed hull `[2.09999999999999999999999999999999949, 2.13000000000000000000000000000000031]` (`5.1e-34` / `3.1e-34` outward from nominal `[2.10, 2.13]`, matching `RESULT_PB_B.md` §1 & §9).
  - `B/B1_nacl_bracket.json` -> `ACCEPT`, printed hull `[1.78999999999999999999999999999999952, 1.81500000000000000000000000000000048]` (`4.8e-34` outward from nominal `[1.79, 1.815]`).
  - `B/B1_nacl_3_5_11_17_29.json 1.79 1.815` -> `ACCEPT`, identical printed hull `[1.78999999999999999999999999999999952, 1.81500000000000000000000000000000048]`.
- **Valid auxiliary & prior false-refusal certificates (`Passes 3–5`):** **`7/7` accepted (`rc = 0`)**.
- **Mutants & earlier wrong certificates:**
  - `PB/B/mutants/*.json`: **`127/127` refused (`rc = 1`)**.
  - Passes 2–4 wrong certificates (`V2_agy_B2/custom_mutants`, `V2_agy_B2/adapted_first_pass_mutants`, `V2_agy_B3/wrong_certs` incl. 4-arg `wc1`, `V2_agy_B4/wrong_certs` incl. 4-arg `wc9`, excl. `B4-wc4`): **`33/33` refused (`rc = 1`)** (`V2_agy_B4/wrong_certs/wc4` accepted per stated `B4-F4`, printing valid hull `[1.78999...952, 1.81500...048]`).
  - Malformed CLI invocations: **`7/7` refused (`rc = 1`)**.

---

## Findings (Severity, `file:line`, Classification, Evidence)

*(No `MAJOR` and no `MEDIUM` findings; zero `(S)` soundness findings. All items below are `MINOR` `(M)` notes.)*

### B6-F1 — `[MINOR]` `(M)` `outward(rows[0]['_sig'].lower(), True)` can step below the abscissa $3/2$ when `Re s_a` lies in $(1.5,\; 1.5 + 1.5 \times 10^{-34})$
- **Location:** `experiments/PINCE/PB/pb_check.py:198,260-269`
- **Evidence:** (`V2_agy_B6/wrong_certs/wc1_s_near_1p5_outward_hull_crosses_abscissa_3_over_2.json`, `step3_redteam_output.txt`)
  - For $s_a = 1.5 + 10^{-35} > 3/2$, `sl > arb(1.5)` passes (`line 198`), and `outward(sl, True)` subtracts `step = abs(x) * 10^-34 ≈ 1.5e-34`, printing `real root of F in [1.49999999999999999999999999999999986, 1.893...]`. The printed interval remains a true superset containing $\sigma_0 > 3/2$ (`(M)` only), though the printed lower string itself does not witness $> 3/2$ (needed if an external reader plugs the printed lower endpoint directly into Righetti Th. B without `sl > 1.5`).

### B6-F2 — `[MINOR]` `(M)` Relaxing `REL_S` to `2^-60` (`~8.67e-19`) permits stored `s` balls $5 \times 10^{15}\times$ wider than `pb_stageB.py`'s 30-digit output with tiny `value_re` radii
- **Location:** `experiments/PINCE/PB/pb_check.py:2,142,175`
- **Evidence:** (`V2_agy_B6/wrong_certs/wc2_4arg_max_REL_S_ball_cli_query_above_root_hull_wide.json`, `step3_redteam_output.txt`)
  - `pb_stageB.py:215` writes 30-digit `s` balls of relative radius $\sim 10^{-30}$ (`~2^-100`), whereas `REL_S = 2^-60` accepts `s` balls of radius $1.6 \times 10^{-18}$ with `value_re` radius $10^{-50}$ and 4-arg CLI queries shifted by $1.6 \times 10^{-18}$. Soundness is preserved because `pb_check.py` prints the widened outward hull (`1.88289245340439750789... < sigma_0`).

### B6-F3 — `[MINOR]` `(M)` Working-precision radius floor `abs(v.mid()) * 2^-prec` omits pole-term cancellation `W(0) * t0^s / s * scale` far from roots at large `t0`
- **Location:** `experiments/PINCE/PB/pb_check.py:13-14,250`
- **Evidence:** (`V2_agy_B6/wrong_certs/wc4_large_t0_1e20_prec128_far_from_root_pole_cancellation.json`, `step3_redteam_output.txt`)
  - Even far from any root (`s = 1.873, 1.893`, $|F_\chi| \approx 7.6 \times 10^{-3}$), setting `t0 = "1e20", N = 1, GLn = 300, prec = 128` makes `W(0) * t0^s / s * scale ~ 4e38` (128-bit rounding error $> 1.0$), while `need` only floors `vr` by `abs(v.mid()) * 2^-128 ≈ 2.25e-41` (`vr = 3e-41` accepted).

### B6-F4 — `[MINOR]` `(M)` Unselected complex/real rows in 4-arg mode skip domain, complex-phase `QERR`, positivity, disjointness, and sign checks; stored `TAIL_D`/`TAIL_U`/`QERR` on selected rows have no upper-consistency check
- **Location:** `experiments/PINCE/PB/pb_check.py:2-11,67-71,145-180,241-244`
- **Evidence:** (`V2_agy_B6/wrong_certs/wc5_4arg_unselected_complex_control_missing_phase_zero_bounds.json`, `wc6_inflated_stored_tails_1e67x_and_duplicate_unselected_balls.json`, `step3_redteam_output.txt`)
  - Unselected rows in 4-arg mode (including complex control points) bypass `lines 196-255` (`Re s = 0.1 <= 3/2`, wide `Im s`, missing `exp(|Im s| pi / 2)` phase in `QERR = "0"`, negative `Wmax`/`SAW`/`U`, `seconds = -0.0`, zero-radius `value_re`/`value_im`, contradictory `sign_re`, and duplicate/overlapping unselected real `s` balls are accepted), and `st.upper() >= rec.upper()` (`line 243`) permits stored error terms inflated $10^{67}\times$ above `pb_stageB.py`'s formulas as long as `vr >= stored * scale`.

### B6-F5 — `[MINOR]` `(M)` Stale midpoint comment in `pb_check.py:197` and 2-arg invocation of 4-arg `wc8` in `B/check_output.txt:187`
- **Location:** `experiments/PINCE/PB/pb_check.py:197` and `experiments/PINCE/PB/B/check_output.txt:187` (also `experiments/PINCE/RESULT_PB_B.md:151-154`)
- **Evidence:**
  - `pb_check.py:197` retains `# the value is certified at the midpoint of the stored s; bounds are taken over the whole s ball, which contains it`, contradicting the updated contract in `pb_check.py:16-20`.
  - `B/check_output.txt:187` ran Pass 5's 3-point 4-arg test `V2_agy_B5/wrong_certs/wc8_4arg_...json` without CLI endpoints (`REFUSE need exactly two points, found 3`); running it with `1.79 1.815` prints `ACCEPT` with outward hull `[1.78999...952, 1.81500...048]`, which still contains the NaCl root (so `RESULT_PB_B.md:176-177` remains true).

---

## Commands Run

```bash
PY=<python with python-flint>
timeout 240 taskset -c 2,3 nice -n 19 $PY -I experiments/PINCE/PB/V2_agy_B6/step1_2_audit.py
timeout 240 taskset -c 2,3 nice -n 19 $PY -I experiments/PINCE/PB/V2_agy_B6/step3_redteam.py
timeout 240 taskset -c 2,3 nice -n 19 $PY -I experiments/PINCE/PB/V2_agy_B6/step4_regression.py
```

---

## Not verified

- Midpoint evaluations of the twisted crystal Dirichlet series $F_\chi(s)$ on the unchanged committed Stage B certificate JSONs in `experiments/PINCE/PB/B/` (verified independently in `V2_agy_B2/REPORT.md`; out of scope of this checker-only pass, and arbitrary midpoint forgery is outside `pb_check.py`'s scope by design).
- Published mathematical hypotheses imported by Stage B (`ADDENDUM_PB_B_2026-12-28.md`: Righetti `arXiv:1601.05212` Theorem B; analytic literature proof of the weight-$3/2$ Hecke relation $r_3(p^2 n) = (p + 1 - (-n/p))r_3(n) - p r_3(n/p^2)$ in Shimura 1973 / Koblitz GTM 97 beyond brute-force checks) and unproved Lean statement `lean/Harmonic/BohrBridge.lean` (P4).
- Stated limitation `B4-F4` (`C-fourier` and `prec` are not recomputed by `pb_check.py`), except insofar as verified in Task 3 that `B4-F4` can no longer make an accepted certificate's printed hull false.
