# Cross-Model Independent Verification Report — `test_tail_assembly.py` (Version 2)

- **Verifier:** Antigravity / Gemini Carbon (High) — distinct model family from the producer (Claude).
- **Posture:** Adversarial cross-family verification (*try to refute, not to confirm*).
- **Repository & Commit Audited:** `CHECKOUT`, detached `HEAD` at `agora/claude/v3-followup2` (`4598340070e2b4e729a209511a8c731be5986011`).
- **Files Audited:**
  - `experiments/F45_alignement_cscl_zns/B/test_tail_assembly.py` (SHA-256: `2b85a7a780497b7a5f46a8a13c0a78ad60fed51f1438c2aa239c4078d952b131`)
  - `experiments/F45_alignement_cscl_zns/B/test_tail_assembly_output.txt` (SHA-256: `669f0746475887aa3afd4169cfd9e25dd4b3e56c5b9f85e6965f553259ab2c16`)
  - `experiments/F45_alignement_cscl_zns/B/f45b_fine.py` (`lam_coeffs`, `G1`, `G2`, `polyline`)
- **Date (UTC):** `2026-12-23` (`20:44Z` – `21:16Z`).
- **Toolchain & Execution Policy:** `PYTHON_ARB -I` (`Python 3.12`, `python-flint 0.9.0`). Light jobs only, strictly **one at a time**, pinned to core `4` (`taskset -c 4 nice -n 19`). Zero tracked files modified; zero commits, pushes, PRs, comments, or external actions. **No epistemic tier promoted.**

---

## Verdict Table

| # | Task / Claim Audited | Verdict | Key Quantitative Finding | Wall Time | Script / Raw Log in `OUT` |
|---:|---|---|---|---:|---|
| 1a | Run default mode (`test_tail_assembly.py`) | **CONFIRMED (`rc = 0`)** | `A: pass`, `B: pass`, `C: pass`; smallest slacks printed: end-to-end `47.7`, `t1` `47.7`, `t2` `1.05` (not archived in `test_tail_assembly_output.txt`, which stores only `mutants` mode). | `22.89 s` | `01a_mode_default.txt`, `01_run_v2_modes.log` |
| 1b | Run `test_tail_assembly.py mutants` vs committed `test_tail_assembly_output.txt` | **CONFIRMED (byte-for-byte)** | `diff -u` returns `0` lines (`rc = 0`); `6/7` producer mutants caught, `/10` survives as expected. | `192.97 s` | `01b_mode_mutants.txt`, `01_run_v2_modes.log` |
| 2 | Replay original `V3c_agy` mutants `M1..M4` verbatim on version 2 | **4/4 CAUGHT (with structural caveat on `M4`)** | `M1`: caught by **`A` only** (`j >= 5`). `M2`: caught by **`A` and `B`** (`j >= 12`). `M3`: caught by **`C`** (and by **`A`**, not `B`, if `C` is bypassed). `M4` (`tail = t1`): caught **solely by syntactic anchor `C`** (`A = True` and `B = True` if `C` is bypassed, as `load(edit)` does). | `144.99 s` | `replay_m1_m4_on_v2.py`, `02_replay_m1_m4.log` |
| 3a | Mathematical & implementation audit of `A`, `B`, `C` | **PARTIALLY SOUND — 5 DEFECTS / GAPS FOUND** | (i) Constant sign at real `c` holds, **but** dropping complex `c` blinds v2 to `Im(c)` and `.imag.rad()` faults; (ii) `[Tc, 6 Tc]` remainder at `j = 24` is **`1.393e5 × e^(-5 a2 Tc2)`**, refuting the literal docstring bound `e^(-5 a Tc)` (still negligible at `5.1e-630`); (iii) `G2` loses ~422 of 800 bits to `- 1` cancellation (`d2` rel. radius `5.2e-108` vs `rel_tol = 1.6e-229`, crashing `assert d2 > 0` for `Tc2 >= 60`); (iv) `load(edit)` bypasses `C` and raises `StopIteration` if `tail = ` is renamed; (v) `A` checks `.real.rad()` only, never `.imag.rad()` or `.mid()`. | `74.60 s` + `54.77 s` | `audit_v2_math_and_slacks.py`, `03_audit_v2_math_and_slacks.log`, `supplemental_checks.py`, `05_supplemental_checks.log` |
| 3b | Independence of direct integrand & slack check (`47.7`, `1.05`) | **SLACKS CONFIRMED; NOT FULLY INDEPENDENT** | Independent 2000-bit cancellation-free $q$-series + composite Gauss-Legendre agrees with v2's `d1, d2` to `81+` digits and gives min slacks **`47.6802120124`** (`47.7`) and **`1.0500062524`** (`1.05`). However, when `edit is None`, `ref = m` shares `f45b_fine.G1/G2` (`acb.modular_theta`, `acb.integral`) and trusts `_REC`'s `Tc1, Tc2` without verifying that `I1, I2` integrated up to `Tc1, Tc2`. | `54.77 s` | `audit_v2_math_and_slacks.py`, `supplemental_checks.py`, `05_supplemental_checks.log` |
| 4 | New faults of `lam_coeffs` (tail part, cut-offs, assembly) on version 2 | **REFUTED AS SUFFICIENT — 8/8 NEW MUTANTS SURVIVE (`5` END-TO-END F45-UNSOUND)** | All 8 new cases (`N1..N7`, incl. `N6a/N6b`) pass v2 (`A=True, B=True, C=pass, exit 0`). Even at `f45b_fine.py`'s exact `polyline` runtime precision, **`N1`, `N2`, `N3`, `N4`, `N6b`** return **false (disjoint) enclosures** in the F45 window (under-enclosed by `2.83×` up to `4.97e178×`); **`N5`** is unsound at `(σ=1.51, t=0, tmax=500)`; **`N6a`** breaks per-term `t2` soundness by up to `6.73×` on `σ in (2.02, 2.35]`; **`N7`** is harmless on F45 only because of `floor_tc`. | `579.05 s` | `test_new_mutants_v2.py`, `04_new_mutants_v2.log`, `05_supplemental_checks.log` |

---

## 1. Task 1 — Execution of Both Modes and Comparison with Committed Output

Executed sequentially on core 4 (`taskset -c 4 nice -n 19 PYTHON_ARB -I`; logs in `01_run_v2_modes.log`, `01a_mode_default.txt`, `01b_mode_mutants.txt`):

1. **Default mode (`test_tail_assembly.py`):**
   - Completed in **`22.89 s`** with exit code **`0`**.
   - Printed 12 diagnostic rows (`j in {0, 12, 24}` across `("cscl", "1.51")`, `("cscl", "2.0")`, `("zns", "1.51")`, `("zns", "2.0")`), `smallest slack over all points and j = 0..24: end to end 47.7, t1 47.7, t2 1.05`, and `pass` for controls `A`, `B`, and `C`.
2. **Mutant-table mode (`test_tail_assembly.py mutants`):**
   - Completed in **`192.97 s`** (`3m 13s`) with exit code **`0`**.
   - `diff -u experiments/F45_alignement_cscl_zns/B/test_tail_assembly_output.txt OUT/01b_mode_mutants.txt` returned **`0` lines (`diff_rc = 0`)** — an **exact byte-for-byte match**.
   - **Archive layout note:** `test_tail_assembly_output.txt` archives **only** the 9-line output of `test_tail_assembly.py mutants`; the 16-line output of default mode (`test_tail_assembly.py`) is not archived in the repository. All numbers quoted in `program/V3_REVIEW_CLAUDE_2026-12-23.md` §8 (`47,7`, `1,05`, `÷10` surviving, 6 other mutants caught, `j = 0..24`) match the output file.

---

## 2. Task 2 — Replay of Original `V3c_agy` Mutants `M1..M4` on Version 2

We applied the exact four replacements `M1..M4` verbatim as written in `experiments/F46_F47_certify/V3c_agy/audit_tail_assembly.py` (lines 111–180) in memory (`InMemorySrcPatch`, never touching `f45b_fine.py` on disk) and ran unmodified `test_tail_assembly.py` v2 (`replay_m1_m4_on_v2.py`, `02_replay_m1_m4.log`). For `M3` and `M4`, where Control `C` halts via `SystemExit` before `A` and `B` run, we also evaluated `A` and `B` post-anchor (matching `load(edit)`'s behavior in `mutants` mode):

| Mutant (verbatim from `V3c_agy`) | Caught by v2? | Control(s) Catching It | Exact Behavior of `A`, `B`, `C` |
|---|---|---|---|
| **M1** (`(I1 + I2 + acb(sym(tail), sym(tail))) / fac`: dividing `tail` by $j!$ twice) | **YES** | **`A` only** | `C = pass`, `B = pass` (`t1, t2` local variables are unaltered: min slacks `47.68`, `1.05`), **`A = FAIL`** starting at `cscl, c = 1.51, j = 5` (`rad / (d1 + d2) = 47.70 / 5! = 0.3974 < 1`; min slack `7.691e-23` at `j = 24`). |
| **M2** (`L4 = arb(Tc1).log()` instead of `(arb(4) * Tc1).log()`) | **YES** | **`A` and `B`** | `C = pass`, **`A = FAIL`** and **`B = FAIL`** (`B_t1 = False, B_t2 = True`), both first failing at `cscl, c = 1.51, j = 12` (`ratio = 0.9981 < 1`; min slack `0.0209` at `j = 24`). |
| **M3** (`Tc2 = 8` and `tail = t1`) | **YES** | **`C`** *(and **`A`** if `C` is bypassed)* | Normal run: **`C = FAIL`** (`SystemExit` before `survey()` runs because `tail = t1 + t2` was replaced by `tail = t1`). If `C` is bypassed: **`A = FAIL`** at `j = 0` (`rad / (d1 + d2) = 1.813e-20`, since `d2(Tc2=8) ~ 10^-33 >> t1(Tc1=38) ~ 10^-52`), whereas **`B = pass`** (`_REC` records the unused local variable `t2`, which is still valid for `Tc2 = 8`). |
| **M4** (`tail = t1`, dropping `t2` completely) | **YES** | **`C` ONLY** | Normal run: **`C = FAIL`** (`SystemExit` on missing `tail = t1 + t2`). **Critical observation:** if `C` is bypassed (as `v2.load(("        tail = t1 + t2\n", "        tail = t1\n"))` itself does!), **`A = pass` AND `B = pass`** with slacks `47.68, 47.68, 1.05` identical to unmodified `f45b_fine.py`. Neither `A` nor `B` detects that `t2` was dropped from `out[j]`. |

---

## 3. Task 3 — Critical Mathematical and Implementation Audit of Version 2

Audited analytically and via independent 2000-/2500-bit calculations in `audit_v2_math_and_slacks.py` (`03_audit_v2_math_and_slacks.log`) and `supplemental_checks.py` (`05_supplemental_checks.log`):

### 3.1 Constant sign of the integrands at real $c$
- **Mathematically true on the unmodified ranges $[T_{c1}, \infty)$ ($T_{c1} \ge 8 > 1/4$) and $[T_{c2}, \infty)$ ($T_{c2} \ge 8 > 1$):**
  - For real $v > 1/4$ ($0 < q = e^{-\pi v} < 1$): $\log(4v) > 0$, $(4v)^{-c} v^{1/2} > 0$, $\theta_3(v) > 1 > \theta_4(v) > 0$ (by the Jacobi triple product), and $\theta_2(v) > 0$. Hence $G_1(\text{kind}, v) > 0$ and $(-1)^j f_1(v) > 0$ strictly on $(1/4, \infty)$.
  - For real $t \ge 1$ ($w = 4t \ge 4$, $q_w = e^{-4\pi t} < 3.5 \times 10^{-6}$): $(\log t)^j > 0$ (for $t > 1$), $t^{c-1} > 0$, while $\theta_3(4t)^3 - 1 \le 6.01 e^{-4\pi t}$, $|\theta_4(4t)^3 - 1| \le 6 e^{-4\pi t}$, and $\theta_2(4t)^3 > 8 e^{-3\pi t}$. Thus $G_2(\text{cscl}, t) \le (6.01 e^{-\pi t} - 8) e^{-3\pi t} \le -7.74\, e^{-3\pi t} < 0$ and $G_2(\text{zns}, t) \le (3.005 e^{-\pi t} - 4) e^{-3\pi t} \le -3.87\, e^{-3\pi t} < 0$, so $f_2(t) < 0$ strictly on $(1, \infty)$.
- **Testing price paid for restricting `POINTS` to real $c \in \{1.51, 2.0\}$:**
  1. Because $\operatorname{Im} c = 0$ at every test point, any fault in `lam_coeffs` involving $\operatorname{Im} c$ (such as $|c|$ vs $\operatorname{Re} c$ in `N4`) or the imaginary radius `out[j].imag.rad()` (`N1`) is **100% invisible**.
  2. Because $\max \sigma = 2.0$ ($e_2 = \sigma - 1 \le 1$), the regime $\sigma \in (2.0, 2.35]$ ($e_2 > 1$) used by F45 is **never tested** (`N6a`, `N6b`).
  3. If a cut-off mutant ever lowered $T_{c1} < 1/4$ or $T_{c2} < 1$, $-\log(4v)$ or $\log t$ would change sign inside $[T_c, 6 T_c]$ for odd $j$, breaking the constant-sign assumption.

### 3.2 Truncation of the direct integral at $6 T_c$
- Because $|f_k|$ is strictly positive on $[T_{ck}, \infty)$, truncating at $6 T_{ck}$ makes $d_k = \frac{1}{j!}\int_{T_{ck}}^{6 T_{ck}} |f_k| < |\text{true tail}_k|$ a **strict lower bound** on the true tail.
  - **Soundness direction:** No valid bound can ever be falsely rejected (`bound >= true_tail > d_k >= d_k.lower()`), while a slightly too-small bound in $[d_k.\text{lower}(), |\text{true tail}_k|)$ could in principle slip through.
- **Refutation of the docstring's literal asymptotic bound at $j = 24$:**
  Line 8 claims *"the integral over `[Tc, 6 Tc]` is, up to a relative `e^(-5 a Tc)`, the exact tail."* That omits the polynomial-logarithmic growth $6^{\sigma-1}(\frac{\log 6 T_{c2}}{\log T_{c2}})^j$ (and $6^{1/2-\sigma}(\frac{\log 24 T_{c1}}{\log 4 T_{c1}})^j$). At 2500-bit precision (`03_audit_v2_math_and_slacks.log` §2):
  - For `d2` at `c = 2.0, Tc2 = 31, j = 24`: actual relative remainder on $[6 T_{c2}, \infty)$ is **`5.116e-630`** vs $e^{-5 a_2 T_{c2}} =$ **`3.673e-635`** — **`139,297×` larger** than $e^{-5 a_2 T_{c2}}$ (and `5.98×` larger already at `j = 0`).
  - For `d1` at `c = 1.51, j = 24`: actual relative remainder is **`240.5×`** larger than $e^{-5 a_1 T_{c1}}$ for CsCl (`1.411e-257` vs `5.868e-260`) and **`173.3×`** larger for ZnS (`2.620e-254` vs `1.512e-256`).
  - Numerically, $10^{-254}$ and $10^{-630}$ remain completely negligible (far smaller than the `PREC = 800` ball radius), so the `[Tc, 6 Tc]` truncation is numerically sound for $T_c \ge 31$, even though the literal $e^{-5 a T_c}$ wording is off by $1.39 \times 10^5$.

### 3.3 Working precision `PREC = 800`
- At `TMAX = 1.0` ($T_{c1} \in \{38, 50\}$, $T_{c2} = 31$), `PREC = 800` ($\approx 240.8$ decimal digits) is adequate for the unmodified file (`assert d1 > 0 and d2 > 0` holds), **but interacts badly with `ref.G2(kind, t)`**:
  - `f45b_fine.G2` computes `q[2]**3 - q[1]**3 - 1` where `q[2] = \theta_3(4t) = 1 + O(e^{-4\pi t})`. At 800-bit precision, subtracting `1` from `q[2]**3` incurs catastrophic cancellation of floor error $\sim 2^{-800} \approx 1.5 \times 10^{-241}$.
  - At $T_{c2} = 31, j = 24$, `d2 * 24! \approx 2.537 \times 10^{-113}`, so `d2` achieves a relative ball radius of only **`5.23e-108`** (~356 bits), **`3.2 × 10^{121}×` worse** than the requested `rel_tol = 2^{-760} = 1.65e-229` (and `abs_tol = 3.16e-403`). As a result, `acb.integral` cannot reach its target tolerance and spends **760 integrand evaluations per `(point, j)`** (explaining the 193-second runtime of `mutants` mode).
  - **Breakdown threshold (`05_supplemental_checks.log` §2):** As soon as $T_{c2} \ge 60$ (i.e. `TMAX >= 59`, since $3\pi \cdot 60 / \ln 2 = 815.8 > 800$ bits), `G2` loses **all** 800 bits (`d2 = [9.448e-237 +/- 9.448e-237]`, `d2.lower() = -1.26e-243 < 0`) and `assert d1 > 0 and d2 > 0` crashes. Thus v2 with hardcoded `PREC = 800` cannot be run at F45's actual heights ($t \in [200, 500], T_{c2} \in [130, 281]$).

### 3.4 Use of `.lower()` and interval comparisons
- In `python-flint 0.9.0`, `d1.lower()` and `d2.lower()` return zero-radius `arb` balls at the rigorous lower endpoints of `d1` and `d2`.
- In `b = (t1 >= d1.lower()) and (t2 >= d2.lower())`, `arb >= arb` tests `t_k.lower() >= d_k.lower()`, which is **rigorous in direction** (note `f45b_fine.sym(tail)` actually adds `tail.upper()` to the coefficient radius, so checking `t_k.lower()` is slightly stricter on `t_k`, while `d_k.lower()` relaxes by `d_k.rad() ~ 10^{-108} d_2`, negligible compared with the `0.05 d_2` slack).
- **Critical defect in Control `A` (`rad = out[j].real.rad(); a = rad >= d1.lower() + d2.lower()`):**
  1. `A` inspects **only `out[j].real.rad()`**, completely ignoring `out[j].imag.rad()` (exploited by **`N1`**) and completely ignoring `out[j].mid()` (exploited by **`N2`** and **`N3`**).
  2. Because $d_1 \sim 10^{-54} \gg d_2 \sim 10^{-127}$ and `t1` has slack $47.7\times$, `t1` alone exceeds $d_1 + d_2$ by $46.7\, d_1 \approx 10^{74}\, d_2$. Hence **Control `A` remains 100% blind to `t2`** at `TMAX = 1.0` (as visible in `test_tail_assembly_output.txt` itself, where `t2 = 0` and `t2 / 10` both report `A = True`).

### 3.5 Insertion of the recording line (`load()` and Control `C`)
- **Defect 1 — Control `C` is bypassed by `load(edit)` (`03_audit_v2_math_and_slacks.log` §5):** `load(edit)` checks `if src.count(LINE) != 1` **before** `src = src.replace(old, new)`. Thus in `mutants` mode any edit replacing `LINE` with another `"        tail = ..."` line (including `M4: tail = t1`) skips Control `C`; and any edit renaming `tail` (e.g. `tail_sum = t1 + t2`) crashes with an unhandled `StopIteration` on `next(i for i, l in ...)` instead of reporting `caught = True`.
- **Defect 2 — `_REC` records pre-assembly locals and trusts `Tc1, Tc2` (`N3`, `N7`):** Inserting `_REC.append((j, Tc1, Tc2, t1, t2))` right after `tail = t1 + t2` verifies neither that `tail` (rather than `t1`, or real-only `sym(tail)`) was actually added to `out[j]` on the next line, nor that `I1` and `I2` on the preceding lines were actually integrated up to `Tc1` and `Tc2`.

### 3.6 Is the direct integrand really independent of the code under test? — **NO**
- In normal verification mode (`edit is None`), line 55 executes `ref = m`: `ref.G1` and `ref.G2` are the **exact functions of `f45b_fine.py` under test** (not an independent implementation). Any bug in `G1` or `G2` that scales or alters an integrand (e.g. wrong denominator or missing theta term) alters `d1`/`d2` identically.
- Even in `mutants` mode (`ref = load()`), both sides share the `f45b_fine.py` definitions of `G1, G2` and the library routines `acb.modular_theta` and `acb.integral`.
- Moreover, the integration intervals `[Tc1, 6*Tc1]` and `[Tc2, 6*Tc2]` of the direct test are **driven by `Tc1, Tc2` read out of `m._REC`**, coupling the test oracle to the internal cut-off variables of `lam_coeffs` without checking the finite integrals `[1/4, Tc1]` and `[1, Tc2]`.

### 3.7 Independent verification of the measured slacks (`47.7` and `1.05`)
Using a 2000-bit cancellation-free Jacobi $q$-series (`g1_qseries`, `g2_qseries`, evaluating $(1 + \delta)^3 - 1 = \delta(3 + 3\delta + \delta^2)$ with explicit $q^{49}$ / $q_w^{25}$ remainder balls and zero `modular_theta` calls) integrated by our own 32-point composite Gauss-Legendre routine (`05_supplemental_checks.log` §1):
- Maximum relative discrepancy against v2's `d1, d2` across `j in {0, 12, 24}` and all 4 points: **`1.93e-81`** (`d1`) and **`9.35e-82`** (`d2`).
- Minimum slacks across all 4 points and `j = 0..24` (attained at `kind = "cscl", c = "1.51", j = 0, Tc1 = 38, Tc2 = 31`):
  - **End-to-end (`A`):** **`47.6802120124`** $\to$ rounds to **`47.7`** (`.3g`). *(Note: in `V3c_agy` on v1, `47.695` was at complex $c = 1.51 + 3i$; removing $\operatorname{Im} c = 3$ removes the tiny $|\pi - 3i/38|/\pi = 1.000315$ phase factor, shifting `47.695` to `47.680`, which still prints as `47.7`.)*
  - **First tail (`t1`):** **`47.6802119031`** $\to$ rounds to **`47.7`** (`.3g`). (For ZnS at `1.51, j = 0`: `97.0331230657`.)
  - **Second tail (`t2`):** **`1.0500062524`** $\to$ prints as **`1.05`** in Python `.4g` (trailing zero stripped from `1.050`). (For ZnS at `1.51, j = 0`: `1.0750064013`, printing as `1.075`.)

---

## 4. Task 4 — New `lam_coeffs` Faults (`N1..N7`) Tested on Version 2 and Evaluated in the F45 Window

We constructed **8 new mutant cases** (`N1..N7`, splitting `N6` into 1-line `N6a` and 2-line `N6b`) spanning **assembly**, **cut-offs**, and **tail part**, ran **unmodified `test_tail_assembly.py` v2** (all three controls `A`, `B`, `C`) on each in memory (`test_new_mutants_v2.py`, `04_new_mutants_v2.log`), and checked every survivor by Arb computation in the F45 window ($\sigma \in [1.51, 2.35]$, $t \le 500$, $j \le 24$):

| ID | Category | Exact Fault in `f45b_fine.lam_coeffs` | Survives v2 (`A, B, C`)? | v2 Min Slacks (`A, t1, t2`) | F45 Window Verdict ($\sigma \in [1.51, 2.35], t \le 500, j \le 24$) | Quantitative Arb Proof in F45 Window |
|---|---|---|---|---|---|---|
| **N1** | Assembly | `+ sym(tail)` instead of `+ acb(sym(tail), sym(tail))` (zero tail radius on `.imag`, matching line 209 style) | **SURVIVES** (`True, True, pass`) | `47.68, 47.68, 1.05` | **REAL UNSOUNDNESS (end-to-end disjoint even at `polyline` `prec`)** | At `cscl, c = 1.55 + 200i, tmax = 200.04, prec = 673` (`j = 24`): `overlaps = False`, `\|im_err\| = 6.633e-195` vs `im_rad = 2.154e-206` (**under-enclosed by `3.08e11×`**; ZnS `j = 22` by **`1.23e10×`**; at `prec = 900` by **`1.45e52×`**). |
| **N2** | Assembly | `(I1 - I2) / fac` instead of `(I1 + I2) / fac` in `out.append(...)` | **SURVIVES** (`True, True, pass`) | `47.68, 47.68, 1.05` | **REAL UNSOUNDNESS (catastrophic midpoint error)** | At `c = 1.55 + 200i, tmax = 200.04, prec = 673` (`j = 0`): `overlaps = False`, `\|re_err\| = 2.425e-7` vs `rad = 1.255e-184` (**under-enclosed by `4.97e178×`** on CsCl, **`5.35e173×`** on ZnS). |
| **N3** | Cut-offs | `I1 = acb.integral(f1, 1/4, Tc2, ...)` instead of `Tc1` (omitting `[Tc2, Tc1]`) | **SURVIVES** (`True, True, pass`) | `47.68, 47.68, 1.05` | **REAL UNSOUNDNESS (unintegrated gap `[Tc2, Tc1]`)** | At `c = 1.55 + 200i, tmax = 200.04, prec = 673`: `overlaps = False` for all `j`; CsCl (`Tc2=131 < Tc1=137`) **under-enclosed by `1.94e3×` (`j=0`) to `4.03e5×` (`j=24`)**; ZnS (`Tc2=131 < Tc1=183`) **by `6.64e47×` (`j=0`) to `9.74e49×` (`j=24`)**. |
| **N4** | Tail part | `/ (arb(4) ** abs(c) * (a1 - b))` instead of `/ (8 * (a1 - b))` in `t1` ($|4^{-c}| \ne 4^{-|c|}$ for $\operatorname{Im} c \ne 0$) | **SURVIVES** (`True, True, pass`) | `47.02, 47.02, 1.05` | **REAL UNSOUNDNESS (end-to-end disjoint even at `polyline` `prec`)** | At real test points `abs(c) == c.real`; at `c = 1.55 + 200i, tmax = 200.04, prec = 673`: $4^{|c|} \approx 2.6 \times 10^{120}$ collapses `t1` below quadrature noise; `overlaps = False` (`j = 24` CsCl **under-enclosed by `3.08e11×`**, ZnS `j = 22` by **`9.92e10×`**; at `prec = 900` by **`1.45e52×`**). |
| **N5** | Tail part | Dividing `t1` by `arb(Tc1) ** arb('1.06')` (passes at `Tc1 = 38` since $38^{1.06} = 47.26 < 47.68$) | **SURVIVES** (`True, True, pass`) | `1.009, 1.009, 1.05` | **CONDITIONAL UNSOUNDNESS in $\sigma \in [1.51, 2.35]$ (marginal on `polyline`)** | At `cscl, c = 1.51 + 0i, tmax = 500` ($T_{c1} = 287$): `overlaps = False` (`\|re_err\| / rad = 1.1048 > 1`, **unsound**). Along `polyline` at `c = 1.51 + 500i, tmax = 500.04`, complex phase oscillation reduces `\|true_tail\|` by $\sim 0.875$, leaving `err / rad = 0.962 < 1` (`overlaps = True` with 3.8% margin). |
| **N6a** | Tail part | Omitting `** e2` on `arb(Tc2)` in `t2` (`arb(Tc2)` instead of `arb(Tc2) ** e2`) | **SURVIVES** (`True, True, pass`) | `47.68, 47.68, 1.05` | **PER-TERM `t2` UNSOUND on $\sigma \in (2.02, 2.35]$; end-to-end `out[j]` masked by `floor_tc`** | v2 tests only $\sigma \le 2.0$ ($e_2 \le 1$). On F45 right strip (`05_supplemental_checks.log` §3), `t2 / \|true_tail2\|` drops to **`0.3746`** on ZnS (`2.20+360i`, **`2.67×` too small**), **`0.1861`** on CsCl (`2.31+500i`, **`5.37×` too small**), and **`0.1485`** at `2.35+500i` (**`6.73×` too small**). End-to-end `out[j]` still overlaps (`err/rad <= 1.6e-5`) only because `floor_tc` suppresses `tail2 << t1`. |
| **N6b** | Tail part + Cut-offs | `N6a` (missing `** e2` on `Tc2`) + `Tc2 = max(8, ceil(need / (3*pi)))` (removing redundant `floor_tc` on `Tc2` per `TAIL_BOUNDS.md` §4) | **SURVIVES** (`True, True, pass`) | `2.221, 47.68, 1.05` | **REAL UNSOUNDNESS (end-to-end disjoint on F45 CsCl right boundary)** | On actual F45 boundary segment `cscl:right:102` (`c = 2.31 + 302.5i, tmax = 303.04, polyline prec = 906`, where $T_{c1} = 189 = 3 T_{c2}$): `overlaps = False`, `\|re_err\| = 1.936e-255 > rad = 6.836e-256` (**under-enclosed by `2.83×`** at `j = 2`, **`2.92×`** at `j = 0`, and **`4.02×`** at $\sigma = 2.35$). |
| **N7** | Assembly | `acb(sym(t1), sym(t1))` instead of `acb(sym(tail), sym(tail))` on line 107 (right after `tail = t1 + t2`) | **SURVIVES** (`True, True, pass`) | `47.68, 47.68, 1.05` | **HARMLESS EDIT in current F45 `floor_tc` regime** *(structural `C`-anchor bypass)* | Completely defeats Control `C`'s `tail = t1 + t2` anchor (`t2` becomes dead code), yet across F45 corners (`2.35+200i`, `2.31+500i`, `2.20+360i`) `any_disjoint = False` (`err / rad <= 2.47e-5 < 1`) because `floor_tc` forces $T_{c2} \ge t/2 + 30$, keeping $|\text{tail}_2| \ll t_1$. |

*(Why `N1` and `N4` fail end-to-end even at `polyline`'s `ctx.prec = prec_for(200.04) = 673`: although `lam_coeffs` passes `tol = 2^{-(673-80)} = 3.16e-179` to `acb.integral` while the true tail at $T_{c1} = 137$ is $\sim 10^{-195}$, adaptive Gauss-Legendre quadrature doubles degree until below `tol` and overshoots to near machine precision `im_rad ~ 2.15e-206 << |im_tail| ~ 6.63e-195`. Hence omitting the imaginary tail radius (`N1`) or collapsing `t1` via $4^{|c|}$ (`N4`) leaves `out[j]` disjoint from the true Taylor coefficient by $>10^{11}\times$ in actual F45 runs.)*

---

## 5. Task 5 — What Is NOT Verified

1. **Unmodified `f45b_fine.py` itself is NOT refuted — and its full F45 run is NOT replayed here:** All faults in §4 are synthetic mutants injected into copies of `lam_coeffs` to test whether `test_tail_assembly.py` v2 catches bugs. Unmodified `f45b_fine.py` passed every check we ran on it, but we did **not** replay the 78.2-core-hour F45 Stage B fine-piece run (`out_fine/shard_*_of_6.jsonl`, `f45b_results.json`), nor did we audit `horner`, `piece`, `seg`, `polyline`, `join`, or the Cauchy bound $M = \zeta_{\mathbb{Z}^3}(1.51) \le 632.14354365$.
2. **`TAIL_BOUNDS.md` §1 theta-series constants (`14.2, 7.3, 8.4, 4.3`) and Jacobi-Mellin identity are not formally verified in Lean 4:** We checked $G_1(v)$ and $G_2(t)$ independently from their defining $q$-series on $v, t \ge 1$ in 2000-bit Arb, not in Lean 4 (Tier A).
3. **`test_tail_assembly.py` v2 is NOT an end-to-end test of `lam_coeffs(kind, c, tmax)`:** Even on unmodified `f45b_fine.py`, v2 never compares `out[j]` (for $j = 0..24$ at complex $c$ across $\sigma \in [1.51, 2.35]$) against an independent Taylor/Dirichlet evaluation (e.g. $\frac{1}{j!}\sum_{n \ge 1} (-\log n)^j a_X(n) n^{-c}$ at $\sigma = 5 + 2i$, or a direct contour/high-cutoff reference checking **both** `.mid()` containment and `.imag.rad()` at complex $c$ and $\sigma = 2.35$).
4. **Library trust base:** `python-flint 0.9.0` / FLINT-Arb (`acb.integral`, `acb.modular_theta`, `acb_series`, `rgamma`) and the C/Python runtime remain in the unverified trust base (mitigated in our Task 3 slack audit by our independent $q$-series + composite Gauss-Legendre cross-check).
5. **No tier promotion:** Per `AGENTS.md` Rule 3, no epistemic tier is set or promoted by this report.
