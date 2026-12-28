# Cross-Model Independent Verification Report — VR-23 (PINCE / PB, Stage B)

- **Verifier**: Gemini (independent model family; producer: Claude)
- **Date**: 2026-12-28
- **Commit under review**: `745038b0d747d691aacea1590cef7aa19d744784` (freeze tag `prereg/PINCE-PB-B` = `f81902f280f4675591f7f63c66e4fda84e7aeced`)
- **Audited files**: `experiments/PINCE/ADDENDUM_PB_B_2026-12-28.md`, `experiments/PINCE/RESULT_PB_B.md`, `experiments/PINCE/PB/pb_stageB.py`, `experiments/PINCE/PB/pb_check.py`, `experiments/PINCE/PB/B/*`, `experiments/PINCE/PB/EVALUATOR.md`
- **Epistemic tier**: None promoted (per `AGENTS.md` Rule 3).

## Verdict

reject

## Executive Summary

The mathematical method, preregistration blindness (`prereg/PINCE-PB-B`), `TAIL_D`, `TAIL_U`, Bernstein-ellipse integrand bound `Mbound`, and the numerical values and opposite signs of $F_\chi(\sigma)$ across **B0** (`CsCl {11}`), **B2** (`CsCl {7, 11, 19}`), and **B1** (`NaCl {3, 5, 11, 17, 29}`) are **all independently confirmed** (to **26 digits** on B0, **22 digits** on B2 via non-Gauss–Legendre theta-Mellin, and **5–7 digits** across all three via a Hecke-free direct Dirichlet series calculation).

However, the Stage-B Arb certificates as committed must be **rejected** pending a 1-line bound correction and certificate regeneration because of a **false inequality in the Gauss–Legendre error bound (`QERR`)** shared by both `pb_stageB.py` and `pb_check.py` (**Finding F1**):
- `pb_stageB.py:150` constructs a **`GLn`-point** Gauss–Legendre rule (`range(GLn)`), whereas Trefethen (*ATAP*, Theorem 19.3) indexes the **$(n+1)$-point** rule by $n$ ($N_{\text{pts}} = n + 1$). Writing `RHO ** (-2 * GLn)` instead of `RHO ** (-2 * (GLn - 1))` underestimates Trefethen's bound by an exact factor of **$\rho^2 = 16$** on every segment (explicitly refuted by the polynomial counterexample $g(z) = T_{2\,\text{GLn}}(z)$, whose true quadrature error exceeds `pb_stageB.py`'s bound by **$10.95\times$** at `GLn = 28` and **$10.98\times$** at `GLn = 40`).
- Because `pb_check.py:50` duplicates the same `arb(4) ** (-2 * GLn)` exponent, it failed to catch the error; a corrected checker **refuses all three stored JSON certificates** (`B0_cscl_11.json`, `B2_cscl_7_11_19.json`, `B1_nacl_bracket.json`) on `claimed QERR < recomputed`.
- Most critically, on **B1 (`NaCl {3,5,11,17,29}`, `--prec=128 --gl=28`)**, `QERR` dominates the error budget: multiplying `QERR` by $16$ raises the scaled quadrature error bound to **`2.827e-13`** ($\sigma = 1.79$), **`2.901e-13`** ($\sigma = 1.815$), and **`9.989e-13`** ($\sigma = 3$), which **exceed the published Arb ball radii** in `B1_nacl_bracket.json`, `B1_nacl_3_5_11_17_29.json`, and `RESULT_PB_B.md:10,28` (`± 5.00e-14`, `± 4.99e-14`, `± 4.08e-13`) by **$3.3\times$ to $6.4\times$**.
- **All certified signs and root brackets remain mathematically true with $> 10^{11}\times$ margin** after applying the $16\times$ fix (corrected B1 radii are `± 3.16e-13` and `± 3.22e-13` vs $|F_\chi| \approx 0.0958, 0.0856$). Replacing `RHO ** (-2 * GLn)` by `RHO ** (-2 * (GLn - 1))`, hardening `pb_check.py` (**Finding F3**), and regenerating the JSONs/radii will resolve every blocking defect.

---

## Findings (Severity, `file:line`, Evidence)

### F1 — `[MAJOR]` False Gauss–Legendre error inequality (off by $\rho^2 = 16$), invalidating claimed B1 Arb ball radii
- **Location**: `experiments/PINCE/PB/pb_stageB.py:147,150,167`, `experiments/PINCE/PB/pb_check.py:45,50`, `experiments/PINCE/PB/B/B1_nacl_bracket.json:21,40`, `experiments/PINCE/PB/B/B1_nacl_3_5_11_17_29.json:21,40,59`, `experiments/PINCE/RESULT_PB_B.md:10,12,28`.
- **Evidence**:
  1. *Derivation*: `pb_stageB.py:150` builds `GL = [arb.legendre_p_root(GLn, k, weight=True) for k in range(GLn)]`, which has $N = \text{GLn}$ nodes (roots of $P_{\text{GLn}}$) and polynomial exactness degree $2N - 1$. Expanding $g(w) = \sum_{j \ge 0} a_j T_j(w)$ with $|a_j| \le 2 M \rho^{-j}$ on $E_\rho$ and using symmetry ($I(T_j) = I_{\text{GL}, N}(T_j) = 0$ for odd $j$) plus $|I(T_{2m}) - I_{\text{GL}, N}(T_{2m})| \le \frac{2}{4m^2 - 1} + 2 \le \frac{32}{15}$ for $m \ge N \ge 1$ gives:
     $$|I(g) - I_{\text{GL}, N}(g)| \le \frac{32}{15} \cdot 2M \sum_{m = N}^\infty \rho^{-2m} = \frac{64}{15} M \frac{\rho^{-2N}}{1 - \rho^{-2}} = \frac{64 M}{15(\rho^2 - 1)\rho^{2(N - 1)}}.$$
     In Trefethen (*ATAP*, Ch. 19, Theorem 19.3), $I_n = \sum_{k=0}^n w_k f(x_k)$ has $N = n + 1$ nodes, so $N - 1 = n$. Both `pb_stageB.py:167` and `pb_check.py:50` substituted $n = \text{GLn}$ instead of $n = \text{GLn} - 1$, omitting $\rho^2 = 16$.
  2. *Explicit polynomial refutation* (`V2_agy_B/step2_verify_bounds.py`, `V2_agy_B/step2_verify_bounds_output.txt`): For $g(z) = T_{2\,\text{GLn}}(z)$ on $[-1, 1]$ ($h = 1$, $\rho = 4$, $M = \frac{1}{2}(4^{2\,\text{GLn}} + 4^{-2\,\text{GLn}})$):
     - `GLn = 2`: true $|I - I_{\text{GL},2}| = \frac{64}{45} = 1.4222222$, `pb_stageB` bound $= 0.14222439$ (**violated by $10.00\times$**).
     - `GLn = 28` (used in B1): true $|I - I_{\text{GL},28}| = 1.5570784$, `pb_stageB` bound $= 0.14222222$ (**violated by $10.95\times$**).
     - `GLn = 40` (used in B0, B2): true $|I - I_{\text{GL},40}| = 1.5611302$, `pb_stageB` bound $= 0.14222222$ (**violated by $10.98\times$**).
     - Multiplying by $\rho^2 = 16$ gives $2.2755556 > 1.5611302$, valid for all `GLn >= 1`.
  3. *Impact on stored certificates* (`step2_verify_bounds_output.txt` §4):
     - **B0 & B2** (`prec = 256, GLn = 40`): $16 \times \text{QERR} \times \pi^\sigma/\Gamma(\sigma)$ is `6.80e-41` (B0) and `1.38e-33` (B2), well below the 256-bit roundoff radii (`2.29e-28`..`3.65e-28`), so `value_re` remains valid, but stored `"QERR"` is $16\times$ too small.
     - **B1** (`prec = 128, GLn = 28`): $16 \times \text{QERR} \times \pi^\sigma/\Gamma(\sigma)$ is **`2.827e-13`** at $\sigma = 1.79$ (vs stored `value_re` radius **`5.00e-14`**), **`2.901e-13`** at $\sigma = 1.815$ (vs stored **`4.99e-14`**), and **`9.989e-13`** at $\sigma = 3$ (vs stored **`4.08e-13`**). Corrected valid radii are `3.151e-13`, `3.219e-13`, and `1.344e-12`.

### F2 — `[MEDIUM]` Input-validation and domain loopholes in `pb_check.py` allow forged certificates to pass (`rc=0`)
- **Location**: `experiments/PINCE/PB/pb_check.py:1,13,39,41-43,54,60-61`.
- **Evidence** (`V2_agy_B/step4_checker_audit.py`, `V2_agy_B/step4_checker_audit_output.txt` §3, adversarial JSONs in `V2_agy_B/custom_mutants/`):
  1. *Unchecked `q == prod(T)`, `T` distinct odd primes, and `crystal in ("nacl", "cscl")`* (`pb_check.py:13`): `q` is trusted directly from `d["q"]`. Setting `T = [7, 11, 19]` with forged `q = 1` (`loophole1_unchecked_q.json`) makes `pb_check.py` print `ACCEPT` (`rc=0`) with artificially tiny `TAIL_U` and `QERR`.
  2. *Unchecked `s_a < s_b`* (`pb_check.py:1,60-61`): Docstring line 1 specifies *"two real points s_a < s_b"*, and line 60 stores `(sig, sign)`, but line 61 only tests `len(signs) != 2 or signs[0][1] == signs[1][1]`, never comparing `signs[0][0] < signs[1][0]`. Both reversed brackets $s_a = 1.893 > s_b = 1.873$ (`loophole2a_reversed_bracket.json`) and **identical points $s_a = s_b = 1.873$ with opposite-sign values** (`loophole2b_identical_s_opposite_values.json`) return `ACCEPT` (`rc=0`).
  3. *Missing domain assertions for `TAIL_D` and `TAIL_U`* (`pb_check.py:41-43`): `pb_check.py` omits `pb_stageB.py`'s checks `PI * N * t0 > 2 * (sig.upper() - 1)`, `ratio < 1`, and `c * U >= 1`. Setting `t0 = "0.0001", N = 1` makes `1 - exp(-pi*t0)*sqrt(2) < 0`, so `tail_d` becomes **negative** (`< 0`), cancelling `tail_u + qerr` and causing `pb_check.py` to `ACCEPT` (`rc=0`) a certificate whose **`TAIL_D` is `"0"` and whose `value_re` radius is `0`** (`loophole3_negative_tail_d_zero_radius.json`).
  4. *Truncated `U` serialization & `0.999` slack* (`pb_stageB.py:178`, `pb_check.py:39,54`): `pb_stageB.py` logs `"U": U.str(5)` (`[1.3480e+12 +/- 6.02e+6]`), and `pb_check.py` uses `U = arb(row["U"]).mid()` plus a `0.999` slack multiplier instead of storing exact `U` and bounding outward.

### F3 — `[MINOR]` Wrong ball endpoint `sig = s.real.lower()` when `rez < 1` on segment 1 (and if `t0 > 1`)
- **Location**: `experiments/PINCE/PB/pb_stageB.py:129,140,142,160`, `experiments/PINCE/PB/pb_check.py:40-41,50`.
- **Evidence**: On segment 1 ($u_1 = 1/t_0 = 1$), `rez = 0.4375 < 1`, so $\sigma \mapsto (\text{rez})^{-\sigma - 1}$ is **strictly increasing** in $\sigma$, meaning `s.real.lower()` evaluates the minimum rather than the maximum over the `s.real` ball (similarly `t0 ** (sig - 1)` in `TAIL_D` would underestimate if $t_0 > 1$, and `PI * N * t0 > 2 * (sig - 1)` should check `s.real.upper()`). Numerically negligible here ($\operatorname{rad}(s) \le 3 \times 10^{-34} \implies$ relative shift $\sim 2.5 \times 10^{-34}$); fix by evaluating `rez ** (-s.real - 1)` and `t0 ** (s.real - 1)` directly on the Arb ball `s.real`.

### F4 — `[MINOR]` Conditionality phrasing in `RESULT_PB_B.md` §1, downward radius rounding at $\sigma = 3$, and 3-point `B1.json` reproduction snag
- **Location**: `experiments/PINCE/RESULT_PB_B.md:16,28,38-41,55-57`.
- **Evidence** (`V2_agy_B/step5_check_result_pbb.py`, `V2_agy_B/step5_check_result_pbb_output.txt`):
  1. *Dual conditionality (§1 vs §3)*: In `RESULT_PB_B.md:16`, the bold consequence paragraph states *"Conséquence (conditionnelle à un théorème publié, non formalisé)"* naming only Righetti Theorem B (`arXiv:1601.05212`), while deferring the second unformalized/unverified-at-source dependency — the **Hecke $T(p^2)$ relation** $r_3(p^2 n) = (p + 1 - (-n/p))r_3(n) - p r_3(n/p^2)$ needed to equate the periodic series $\sum b(n) W_\sigma(n) n^{-\sigma}$ with $F_\chi(\sigma)$ — to §3 (`RESULT_PB_B.md:38-41`, *"Tous les certificats de l'étage B en dépendent"*). Both conditions should be stated together in §1 (as already done in commit message `f5ea51f6`).
  2. *Downward rounding of B1 $\sigma = 3$ radius*: `RESULT_PB_B.md:28` formats `[-4.031534892839 +/- 4.08e-13]` as `± 4·10⁻¹³` (rounding `4.08` down to `4`, unlike B0/B2 where `2.29 -> 3`, `3.19 -> 4`, `3.28 -> 4`, `3.65 -> 4` were all rounded outward; after **F1**'s $16\times$ fix this becomes `± 1.4·10⁻¹²`).
  3. *Reproduction command compatibility with `pb_check.py`*: `RESULT_PB_B.md:56` instructs running `pb_stageB.py nacl 3,5,11,17,29 B1.json 1.79 1.815 3 ...` followed by `pb_check.py <certificat>`, but passing that 3-point `B1.json` (`B1_nacl_3_5_11_17_29.json`) directly to `pb_check.py` fails (`rc=1: REFUSE | no sign change between the two points`) because `len(values) == 3 != 2` (as noted on line 14, `pb_check.py` requires the 2-point `B1_nacl_bracket.json`).

### F5 — `[NOTE]` Minor drift between `ADDENDUM_PB_B_2026-12-28.md` prose and Stage-B execution
- **Location**: `experiments/PINCE/ADDENDUM_PB_B_2026-12-28.md:25,40-41`, `experiments/PINCE/PB/cdirect_float.py:1-4`.
- **Evidence**:
  1. `ADDENDUM_PB_B_2026-12-28.md:25` specifies *"256 bits, avec intégration validée (`acb.integral`)"*, whereas `pb_stageB.py` (even at the freeze tag `f81902f2`) uses pinpoint Gauss–Legendre quadrature + Bernstein bound (we confirmed empirically in Step 3 that `acb.integral` on `acb.modular_theta` yields wide `[+/- 0.047]` balls due to wide-box theta evaluation), and B1 was run at `--prec=128 --gl=28` (disclosed in `RESULT_PB_B.md:43-45,53-56`).
  2. `ADDENDUM_PB_B_2026-12-28.md:40-41` specifies `C-direct` at $N = 200\,000$ agreeing *"à la borne de troncature près"*, whereas `cdirect_float.py` uses $N = 300\,000$ in `float64` without a rigorous truncation bound (`cdirect_float.py:2`).

---

## Step-by-Step Verification Summary

### Step 1 — Preregistration Blindness (`PASS`)
- Tag `prereg/PINCE-PB-B` (`f81902f280f4675591f7f63c66e4fda84e7aeced`, `2026-12-28 12:13:12 +0100`) froze `ADDENDUM_PB_B_2026-12-28.md` (`0` bytes diff to `HEAD`; `sha256sum -c` passes) before any file in `experiments/PINCE/PB/B/` existed (`git ls-tree` empty on `PB/B/` at tag; all 25 files in `PB/B/` committed at `f5ea51f6` at `13:41:20 +0100`).
- Certified brackets in `PB/B/` match the frozen addendum intervals identically: B0 `[1.873, 1.893]`, B1 `[1.79, 1.815]` (explicitly flagged non-blind from PREREG 0.3 in both addendum and result), B2 `[2.10, 2.13]`.

### Step 2 — Hand Re-derivation of Bounds (`FAIL` on `QERR` factor of 16; `PASS` on all other bounds)
- **Verified valid by hand & dense ellipse sampling** (`V2_agy_B/step2_verify_bounds.py`):
  - Single-prime Hecke weight $\ell_p$, multi-prime pointwise product invariance ($p_2^2 \in (\mathbb{F}_{p_1}^\times)^2$ preserves $[r \equiv 0]$ and $(-r/p_1)$), CRT factorization of $\widehat{W}(a)$, constant term $W(0)$ for both NaCl and CsCl, and Mellin split at $t_0$ with polar term $-W(0) t_0^s / s$.
  - `TAIL_D`: $|b(n)| \le 2(2\sqrt{n}+1)^3 \le 54 n^{3/2}$ ($n \ge 1$); $|\Gamma(s, y)| \le \Gamma(\sigma, y) \le 2 y^{\sigma-1} e^{-y}$ for $y \ge 2(\sigma-1) > 1$ via $(1 + w/y)^{\sigma-1} \le e^{w/2}$; geometric tail bound valid (conservative by $e^{\pi t_0} \approx 23.14$).
  - `TAIL_U`: 1D Poisson mod $2q$ ($q$ odd) with $c = \pi/(4q^2)$. For NaCl, pairing $r$ with $r + q \pmod{2q}$ flips $(-1)^r$ while preserving $r^2 \bmod q$, killing $k = 0$ (and all even $k$) and giving $|\theta_3| \le 2\sqrt{u} E(u)$, $|\Phi_a(1/u)| \le 8 u^{3/2} E(u)^3$. For CsCl, $q$ odd makes $\{2r \bmod q\}$ and $\{s \bmod q : s \text{ odd} < 2q\}$ identical complete residue systems mod $q$, cancelling the $k = 0$ Gauss sum $g_0(a)$ ($|g_0| \le 1$) in $\theta_3^3 - \theta_2^3$ and giving $|\Phi_a(1/u)| \le \frac{u^{3/2}}{8}(4E)\cdot 3(1+2E)^2 = \frac{3}{2} u^{3/2} E(1+2E)^2$. For $c u \ge 1$ (`U >= 4q^2/pi > 1`, so $u^{1/2-\sigma} \le 1$), $E(u) < 2 e^{-cu}$ and $1 + 2E < 5$ yield $K_{\text{NaCl}} = 64$ and $K_{\text{CsCl}} = 75$.
  - Bernstein ellipse ($\rho = 4$, semi-axes $17/8$ and $15/8$) on $[u_1, u_2]$ ($u_1 < u_2 \le 2 u_1$): $\min \operatorname{Re} z = \frac{25 u_1 - 9 u_2}{16} \ge \frac{7}{16} u_1 = 0.4375 u_1 > 0$, $\max |z| = \frac{25 u_2 - 9 u_1}{16} \le \frac{41}{32} u_2 = 1.28125 u_2$; complex analyticity on $\{\operatorname{Re} z > 0\}$ and `Ebound(rez)` verified.
- **Refuted inequality**: `RHO ** (-2 * GLn)` in `pb_stageB.py:147,167` and `pb_check.py:45,50` is false by a factor of $\rho^2 = 16$ (**Finding F1**; plus minor endpoint direction **Finding F3**).

### Step 3 — Independent Numerical Recomputation (`PASS` — 22 to 26 digits on B0 & B2; Hecke-free 5–7 digits on B0, B2, B1)
- **Method A (`V2_agy_B/step3a_direct_richardson.py`)**: Pure Python/NumPy direct Dirichlet series $S(M) = \sum_{n=1}^{2\cdot 10^6} b(n) \chi(n) n^{-\sigma} e^{-(n/M)^2}$ with exact non-FFT $r_3(n)$ and no Hecke/theta formulas.
- **Method B (`V2_agy_B/step3b_independent_theta_mellin.py`)**: Independent Arb theta-Mellin using Double-Exponential Tanh-Sinh ($t_0 = 0.65$ and $t_0 = 1.35$) and Clenshaw–Curtis ($M = 16, 24$ at $t_0 = 0.005$, $N = 4142$).
- **Results**:
  - **B0** `CsCl {11}`: $\sigma = 1.873 \to +0.007659131428756325957018469$ (`|diff| = 2.63e-27` vs certified `+0.0076591314...`; Hecke-free `+0.007659128`); $\sigma = 1.893 \to -0.007586158173433573748234060$ (`|diff| = 2.89e-27` vs certified `-0.0075861582...`; Hecke-free `-0.007586168`).
  - **B2** `CsCl {7,11,19}`: $\sigma = 2.10 \to +0.01080173806163369331818596$ (`|diff| = 1.07e-23` vs certified `+0.0108017381...`; Hecke-free Aitken `+0.010801762`); $\sigma = 2.13 \to -0.01069616842363858876173497$ (`|diff| = 9.94e-24` vs certified `-0.0106961684...`; Hecke-free Aitken `-0.010696151`).
  - **B1** `NaCl {3,5,11,17,29}`: Hecke-free Aitken $\Delta^2$ gives `+0.095790` at $\sigma = 1.79$ (`|diff| = 2.0e-5` vs `+0.0957702955`), `-0.085538` at $\sigma = 1.815$ (`|diff| = 1.5e-5` vs `-0.0855524747`), and `-4.03153489284` at $\sigma = 3.0$ (`|diff| = 3.3e-12`).

### Step 4 — Certificate Checker Audit & New Wrong Certificates (`PASS` on required negative tests; `FAIL` on checker soundness **F1, F2**)
- Confirmed `pb_check.py` ignores stored `"Wmax"`, `"sum_abs_What"`, and `"sign_re"` and recomputes `SAW`, `Wm`, `tail_d`, `tail_u`, `qerr`, and `scale` from parameters.
- All 3 valid certificates accepted (`rc=0`), all 8 producer mutants refused (`rc=1`), and our new wrong certificates in `V2_agy_B/custom_mutants/` — `wrong_B1_radius_shrunk_10x.json` (B1 radius shrunk $10\times$), `wrong_B0_different_T_stored_bounds.json` ($T = [11, 13], q = 143$ with B0 bounds), and `wrong_B0_T11_13_same_q_stored_bounds.json` ($T = [11, 13], q = 11$ with B0 bounds) — are **all refused (`rc=1`)** (`V2_agy_B/step4_checker_audit_output.txt` §2).
- Exposed 3 executable false-accept loopholes in `pb_check.py` (`loophole1_unchecked_q.json`, `loophole2a/2b`, `loophole3_negative_tail_d_zero_radius.json` all return `rc=0`; **Finding F2**) in addition to the shared $16\times$ `QERR` bug (**Finding F1**).

### Step 5 — Conditional Statements & Line-by-Line Numerical Cross-Check of `RESULT_PB_B.md` (`PASS WITH NOTES`)
- Every midpoint, control value (`C-direct`, `C-vac` $|Z(s_0)| = 3.1\cdot 10^{-14}$, centered-difference $Z'(s_0) \approx -6.37 - 1.84i$, Newton step $4.7\cdot 10^{-15}$, `C-mut` 8/8, `C-mut2` `-0.173512` vs `-0.155745`, `C-fourier` `1.3e-30` `false`), Paper-1 baseline (`1.8549`, `2.310`, `1.7521`, `2.24`), and runtime (`2 s`, `147 s`, `1 h 20 m 37 s` $\approx$ `1 h 21`, `11824.48 s` = `3.285 h` $\approx$ `3.3 h` / `1.1 h` per point, `~3.4 h` total) matches the archived files (`V2_agy_B/step5_check_result_pbb_output.txt`), subject to **F1** (B1 ball radii) and **F4** (§1 conditionality phrasing, $\sigma=3$ downward radius rounding `4.08e-13 -> 4e-13`, and 3-point `B1.json` reproduction note).

---

## Not verified

- Full 128-bit Arb theta-Mellin replay of `B1_nacl_3_5_11_17_29.json` ($q = 81\,345$, ~3.3 core-hours / 80m37s wall-clock on 4 cores), excluded by the 4-minute per-command hard cap (`timeout 240`); B1 midpoints and signs were instead cross-checked to ~5 digits (and 12 digits at $\sigma = 3$) via Hecke-free direct Aitken $\Delta^2$ in `step3a_direct_richardson.py`.
- Original published proofs in Righetti (`arXiv:1601.05212v3`, Theorem B) and Bohr (*Math. Ann.* 79, 1918), and formal Lean proof of `lean/Harmonic/BohrBridge.lean` (`Statement` P4 is unproved by design).
- Exact proposition numbers in Shimura (*Ann. of Math.* 97, 1973) and Koblitz (GTM 97, Ch. IV §3) for $T(p^2)(\theta^3) = (p+1)\theta^3$ (though the Hecke relation was verified analytically via $\dim M_{3/2}(\Gamma_0(4)) = 1$ in `V2_agy/REPORT.md` and empirically up to $N = 2\cdot 10^6$ via Hecke-free direct sums here).
- ZnS twisted configurations ($2 \in T$), explicitly deferred in `ADDENDUM_PB_B_2026-12-28.md`.
