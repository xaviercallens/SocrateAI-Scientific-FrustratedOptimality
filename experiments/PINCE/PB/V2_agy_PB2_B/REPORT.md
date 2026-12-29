accept_with_notes

# Independent Verification Report (V2) — VR-28 (PINCE PB2 Stage B)

- **Verifier:** agy (Google Gemini model family, independent from Claude producer)
- **Date:** 2026-12-29
- **Audited commit:** `e3497e7` (branch `agora/agy/pb2-b-v2`), compared against frozen tag `prereg/PINCE-PB2-B` (`27d67c1`)
- **Target claim:** `experiments/PINCE/RESULT_PB2_B.md` — certified zero of the complex-twisted NaCl series $F_\phi(\sigma_0) = \sum_{n \ge 1} (-1)^n r_3(n) \chi_\phi(n) n^{-\sigma_0}$ on $T^* = \{3, 5, 11, 17, 29, 41\}$ at $\sigma_0 = 1.855$ in the box $\phi_3 \in 2.2236327585565 \pm 10^{-5}$, $\phi_5 \in -3.1188028080534 \pm 10^{-5}$ with $\phi_{11} = 3.063003$, $\phi_{17} = 3.035994$, $\phi_{29} = 3.110900$, $\phi_{41} = 3.101266$ fixed.
- **Tier status:** No tier promoted (AGENTS.md rule 3; B remains proposed pending human verdict).
- **Environment:** Windows 11, Python 3.11.9, `python-flint 0.9.0` (venv), `numpy 1.26.4` (system Python), at most 4 worker processes at `BELOW_NORMAL_PRIORITY_CLASS`. Table at `D:\xdev\optfrust-pb2b-run\table` accessed strictly read-only.

## Executive Summary

The core mathematical result and Arb certificate **hold** under complete independent recomputation (zero imports from `pb2_stageB.py`):

1. **Complex local factor & chain identity:** Independently re-derived from the Hecke relation (H) and verified algebraically in exact rational arithmetic (300/300 checks across all $p \in T^*$, $\varepsilon \in \{-1, +1\}$), in 200-bit Arb ($\le 7.34 \times 10^{-59}$), against 32-point Cauchy contour integrals for $\partial\ell_p/\partial\phi_p$ ($\le 4.03 \times 10^{-57}$), directly on exact $b(n) = (-1)^n r_3(n)$ (computed via FLINT `fmpz_poly` cubing) for both $\{3, 5, 11\}$ and all six primes $T^*$, and via CRT Fourier inversion ($\le 1.34 \times 10^{-57}$).
2. **Table integrity & 502 independent $\Psi_a$ recomputations:** All 84 files in `D:\xdev\optfrust-pb2b-run\table` match `table_SHA256SUMS.txt` (whose own SHA-256 matches `RESULT_PB2_B.md` §5), covering $a = 0 \dots 1{,}667{,}572$ contiguously with 0 corrupt/NaN entries. Recomputing 500 random entries (fixed seed `2026122901`) plus $a = 0$ and $a = (q-1)/2 = 1{,}667{,}572$ independently at 160-bit Arb precision yields **502/502 overlapping balls** (`max_mid_diff = 6.88e-25`, `max_table_rad = 7.06e-25`).
3. **Independent direct side & Krawczyk 2D verification:** Using exact FLINT `fmpz_poly` $b(n)$ up to $N = 4{,}589{,}368$ (zero floats, zero numpy), 160-bit Arb direct-side summation, independent read-only table summation, and independent Krawczyk verification:
   - `F_start` and `bounds_start` match `pb2_cert_1.855.json` to every printed digit.
   - At the published 25-digit centre ball (`pb2_cert_1.855.json`): $r = 10^{-6}$ fails (`|K| <= [1.264e-6, 5.944e-7]`), and **$r = 10^{-5}$ succeeds** (`|K| <= [1.563e-6, 7.254e-7] < 10^{-5}`, contraction norm $\|I - R J(X)\|_\infty \le 0.02998 < 1$, $\det J \in [-0.23 \pm 5.08 \times 10^{-3}]$ strictly excluding $0$).
   - At the exact 13-digit decimal centre printed in `RESULT_PB2_B.md` §1 (`2.2236327585565`, `-3.1188028080534`, exact rational fixed phases): **$r = 10^{-5}$ also succeeds** with identical bounds (`|K| <= [1.563e-6, 7.254e-7] < 10^{-5}`, $\|I - R J(X)\|_\infty \le 0.02998 < 1$).
4. **Bounds & symmetry audit:** `TAIL_D`, `TAIL_U`, `QERR` (including Trefethen's $\frac{64}{15} M \rho^{-2(\text{GLn}-1)}/(\rho^2-1)$ for complex analytic functions and $E_4$ geometry) and the cache symmetry $\Psi_{q-a} = \overline{\Psi_a}$ (verified across all 720 nodes for 20 values of $a$) are mathematically sound for real $\sigma_0 > 3/2$ and odd $q$.

The verdict is `accept_with_notes` due to a factual swap of the two mutants' numbers in `RESULT_PB2_B.md` §3 (D1), weak/non-discriminating controls (`C-deriv`, `C-false`, `C-conj`) demonstrated by explicit surviving mutants (D2), and minor code-hardening/procedural notes (D3–D4), none of which affect the validity of the certificate.

---

## 1. Commands Executed

All verifier scripts and outputs reside exclusively under `experiments/PINCE/PB/V2_agy_PB2_B/`:

```powershell
# 1. Table SHA-256 verification and full structural scan (READ-ONLY)
D:\xdev\optfrust-pb2b-run\venv\Scripts\python.exe -I experiments\PINCE\PB\V2_agy_PB2_B\v1_check_table_hashes.py

# 2. Independent local factor, exact rational & Arb C-chain, Cauchy derivative, multi-prime FLINT r3, CRT Fourier
D:\xdev\optfrust-pb2b-run\venv\Scripts\python.exe -I experiments\PINCE\PB\V2_agy_PB2_B\v2_local_and_chain.py

# 3. Bounds audit (36 segments, E_4 geometry, Poisson bound, GL20 vs GL40, full 720-node Psi_{q-a}=conj(Psi_a))
D:\xdev\optfrust-pb2b-run\venv\Scripts\python.exe -I experiments\PINCE\PB\V2_agy_PB2_B\v3_audit_bounds_and_symmetry.py

# 4. Independent 160-bit recomputation of 500 random Psi_a (seed=2026122901) + a=0 + a=1667572 (4 workers, BelowNormal)
D:\xdev\optfrust-pb2b-run\venv\Scripts\python.exe -I experiments\PINCE\PB\V2_agy_PB2_B\v4_recompute_psi_sample.py

# 5. Independent 160-bit direct side (FLINT fmpz_poly r3, N=4589368) + table sum + Krawczyk at r=1e-6 and r=1e-5
D:\xdev\optfrust-pb2b-run\venv\Scripts\python.exe -I experiments\PINCE\PB\V2_agy_PB2_B\v5_direct_and_krawczyk.py

# 6. Control discrimination mutant matrix (10 mutants) + RESULT §3 swap check + pb2_start.py reproduction
D:\xdev\optfrust-pb2b-run\venv\Scripts\python.exe -I experiments\PINCE\PB\V2_agy_PB2_B\v6_control_discrimination.py
python -I experiments\PINCE\PB\pb2_start.py 3,5,11,17,29,41 1.855 experiments\PINCE\PB\V2_agy_PB2_B\v6_repro_start.json 200000

# 7. Exact replay of producer controls (clean, PB2_MUTANT=realD, PB2_MUTANT=conj)
$env:NUMPY_PYTHON='python'; $env:PB2_MUTANT=''
D:\xdev\optfrust-pb2b-run\venv\Scripts\python.exe -I experiments\PINCE\PB\pb2_stageB.py controls experiments\PINCE\PB\V2_agy_PB2_B\v6_repro_controls.json
$env:PB2_MUTANT='realD'
D:\xdev\optfrust-pb2b-run\venv\Scripts\python.exe -I experiments\PINCE\PB\pb2_stageB.py controls experiments\PINCE\PB\V2_agy_PB2_B\v6_repro_mutant_realD.json
$env:PB2_MUTANT='conj'
D:\xdev\optfrust-pb2b-run\venv\Scripts\python.exe -I experiments\PINCE\PB\pb2_stageB.py controls experiments\PINCE\PB\V2_agy_PB2_B\v6_repro_mutant_conj.json

# 8. Git diff audit since frozen tag prereg/PINCE-PB2-B
git diff prereg/PINCE-PB2-B HEAD -- experiments/PINCE/PB/pb2_stageB.py experiments/PINCE/PB/pb2_start.py experiments/PINCE/ADDENDUM_PB2_B_2026-12-29.md
```

---

## 2. Key Outputs & Independent Re-derivations

### 2.1 Complex Local Factor & Chain Identity (`v2_local_and_chain.py`)

For an odd prime $p$, $b(n) = (-1)^n r_3(n)$ satisfies the Hecke recurrence $b(p^2 n) = (p + 1 - (-n/p)) b(n) - p b(n/p^2)$ (since $p^2 \equiv 1 \pmod 8$). Along each chain $n = p^j m$ ($p \nmid m$, $\varepsilon = (-m/p)$), the even subchain $e_k = b(p^{2k} m)$ and odd subchain $o_k = b(p^{2k+1} m)$ decouple with generating functions (for $|y| < 1/p$):
$$E(y) = e_0 \frac{1 - \varepsilon y}{(1-y)(1-py)}, \qquad O(y) = \frac{o_0}{(1-y)(1-py)}.$$
With $w = p^{-s}$, $x = w^2 = p^{-2s}$, $z = e^{i\phi_p}$, $D_z = (1 - z^2 x)(1 - p z^2 x)$, matching coefficients of $e_0$ and $o_0$ in $E(z^2 x) + z w O(z^2 x) = \ell_p(r) e_0 + \ell_p(0)((E(x) - e_0) + w O(x))$ uniquely yields:
$$\ell_p(0) = \frac{z(1-x)(1-px)}{D_z}, \qquad \ell_p(r) = \frac{1 - \varepsilon z^2 x - z x (p + 1 - \varepsilon - px)}{D_z} \quad (p \nmid r).$$
For any other odd prime $p' \neq p$, $\ell_{p'}(n \bmod p')$ depends on $n$ only through $p' \mid n$ and $(-n/p')$, which is invariant under $n \mapsto p^2 n$; hence $\ell_{p'}$ is constant on each even subchain and on each odd subchain of $p$, justifying the product $W(n) = \prod_{p \in T^*} \ell_p(n \bmod p)$ by absolute convergence for $\operatorname{Re}(s) > 3/2$.

Observed output (`v2_local_and_chain.py`):
```text
Exact rational generating-function identity: 300/300 PASS (0 error)
Max chain diff across all p in T* (K=60): [7.34209e-59 +/- 4.24e-66]
Max derivative diff vs 32-pt Cauchy integral: [4.02627e-57 +/- 1.81e-63]
T=[3, 5, 11], s=4.5, N=100000: |sum_chi - sum_W| <= [4.63285e-19 +/- 3.95e-25], rigorous tail bound <= [5.40026e-9 +/- 3.70e-15]
T*=[3, 5, 11, 17, 29, 41], s=5.5, N=50000: |sum_chi - sum_W| <= [7.53409e-22 +/- 4.82e-28], rigorous tail bound <= [2.88001e-13 +/- 4.46e-19]
Max |What_CRT(a) - What_DFT(a)| over all a in [0, 165): [1.33537e-57 +/- 2.09e-63]
SAW exact bijection check |sum|What| - prod sum|lhat|| <= [6.03948e-57 +/- 4.82e-63]
STEP 2 ALL PASS
```

### 2.2 Table Checksums & 502 Independent $\Psi_a$ Checks (`v1_check_table_hashes.py`, `v4_recompute_psi_sample.py`)

```text
table_SHA256SUMS.txt SHA-256: 60346ba931f8505a735142b2a15e5f9f3fe3e5c5c906d92a6c4547c03d50bff1
Matches RESULT_PB2_B.md §5 hash: True
Expected files: 84, Actual files in table dir: 84
Total table size: 149607859 bytes (142.68 MiB)
SHA-256 mismatches: 0
Total entries parsed: 1667573 (expected 1667573), non_ascii: 0, bad_lines: 0
TABLE INTEGRITY: PASS

Recomputing 502 Psi_a entries (seed=2026122901, prec=160, jobs=4)...
Done in 2.89s: overlaps_ok = 502/502, failures = 0
max_mid_diff = [6.8815728e-25 +/- 1.72e-33] (at a=516269)
max_ball_upper_diff = [1.5231662e-24 +/- 1.46e-32]
max_table_rad = [7.0600000e-25 +/- 1.91e-33], max_verifier_rad = [9.4200000e-35 +/- 1.93e-43]
Endpoint a=0: overlaps=(True, True), mid_diff=[3.6516339e-67326 +/- 2.01e-67334]
Endpoint a=1667572: overlaps=(True, True), mid_diff=[2.4050772e-25 +/- 4.79e-34]
```
Full JSON log: `v4_psi_sample_results.json`.

### 2.3 Direct Side & Krawczyk Verification (`v5_direct_and_krawczyk.py`)

```text
Unit bounds: nseg=36, U=2265998101734015.5, qerr_unit=[1.34775e-10 +/- 7.98e-17], tail_d_unit=[3.34635e-91 +/- 3.98e-97], tail_u_unit=[2.95259e-55 +/- 4.87e-61]
FLINT exact b(n) for N=4589368 computed & cross-checked in 4.84s
Direct side (13 specs, N=4589368) done in 115.3s
Table side (1667573 entries, 13 specs) done in 22.9s

F_start mine:   [[0.001210 +/- 7.34e-7], [-0.000178 +/- 6.35e-7]]
F_start cert:   ['[0.001210 +/- 7.34e-7]', '[-0.000178 +/- 6.35e-7]']  overlaps=True
bounds_start:   QERR=3.14214e-8, TAIL_D=3.58526e-91, TAIL_U=6.88366e-53, Wmax=1.071394, SAW=233.1400

Krawczyk [pub_25digit_r1e-6]: ok=False, |K|=['[1.26396e-6 +/- 1.31e-12]', '[5.94394e-7 +/- 4.26e-13]'], ||I-RJ||_inf=[0.000685957 +/- 9.44e-11], detJ=[-0.232 +/- 5.56e-4]
Krawczyk [pub_25digit_r1e-5]: ok=True,  |K|=['[1.56304e-6 +/- 2.74e-12]', '[7.25372e-7 +/- 4.92e-13]'], ||I-RJ||_inf=[0.0299770 +/- 1.37e-10],   detJ=[-0.23 +/- 5.08e-3]
Krawczyk [result_13digit_r1e-5]: ok=True, |K|=['[1.56304e-6 +/- 2.76e-12]', '[7.25373e-7 +/- 4.70e-13]'], ||I-RJ||_inf=[0.0299770 +/- 1.37e-10], detJ=[-0.23 +/- 5.08e-3]
STEP 5 VERDICT: PASS
```
*(Note: our independent `JX` ball radius is ~7x wider than the producer's because `v5_direct_and_krawczyk.py` sums direct terms individually per $n$ without pre-grouping by $n \bmod q$, preventing sign cancellation between $n$ and $n+q$ before multiplying by the box weight; even with this more conservative enclosure, Krawczyk passes with >6x margin and $\|I - R J(X)\|_\infty \le 0.030 < 1$.)*
Full JSON log: `v5_krawczyk_results.json`.

### 2.4 Bounds, Symmetry, and Krawczyk Audit (`v3_audit_bounds_and_symmetry.py`)

- **`Wmax` & `SAW` for complex weights and box inputs:** By CRT bijection, $\sum_{a=0}^{q-1} |\widehat{W}_\phi(a)| = \prod_{p \in T^*} \sum_{b=0}^{p-1} |\widehat{\ell}_p(b; \phi_p)|$ holds identically for complex weights and for derivative weights $\partial W/\partial\phi_p$. Taking Arb upper bounds on box inputs yields valid uniform majorants over the box $X$.
- **`TAIL_D`:** Uses $|b(n)| = r_3(n) \le (2\sqrt{n}+1)^3 \le 27 n^{3/2} \le 54 n^{3/2}$, $\Gamma(\sigma, y) \le 2 y^{\sigma-1} e^{-y}$ for $y \ge 2(\sigma-1)$ (verified: $\pi N t_0 \approx 220 \gg 1.71$), and geometric ratio $\rho_D = e^{-\pi t_0}\sqrt{1+1/N} < 1$. Valid for complex weights via $|W(n)| \le W_{\max}$.
- **`TAIL_U` & Poisson bound:** For odd $q$ and $\operatorname{Re}(z) > 0$, Poisson summation on $\theta_3(1 + 2a/q + i/z)$ with period $2q$ gives Gauss sums $G(a, k)$ that vanish identically for all **even** $k$ (including $k=0$), and satisfy $|G(a, k)|/(2q) \le 1$, giving $|\Phi_a(1/z)| \le 8 |z|^{3/2} E(\operatorname{Re} z)^3$ with $c = \pi/(4q^2)$ and $E(x) \le \min\big(\frac{1}{2}\sqrt{\pi/(cx)},\; e^{-cx}/(1 - e^{-3cx})\big)$ (using $k^2 \ge 3k-2$ for $k \ge 1$). For $c U \ge 1$ ($U \ge 4q^2/\pi > 1$) and $\sigma > 3/2$, $E(u) \le 2 e^{-cu}$ and $u^{1/2-\sigma} \le 1$, giving $\text{TAIL}_U \le \text{SAW} \cdot \frac{64}{c} e^{-c U}$ (conservative by $3 e^{2cU} U^{\sigma-1/2}$).
- **`QERR`:** Re-derived Trefethen's bound from Chebyshev expansion for **complex-valued** analytic $f$ on $E_\rho$: $|a_k| \le 2M\rho^{-k}$, exactness of $\text{GLn}$-point Gauss-Legendre through degree $2\text{GLn}-1$, $|I(T_k) - I_{\text{GL}}(T_k)| \le 2 + \frac{2}{k^2-1} \le \frac{32}{15}$ for even $k \ge 2\text{GLn} \ge 4$ (requires $\text{GLn} \ge 2$), summing to $\frac{64}{15} M \frac{\rho^{-2(\text{GLn}-1)}}{\rho^2-1} h$. For $\rho = 4$ ($a_4 = 17/8$, $b_4 = 15/8$) and $u_2 \le 2 u_1$, $\min_{E_4} \operatorname{Re}(m + hx) \ge \frac{7}{16} u_1 = 0.4375 u_1$ and $\max_{E_4} |m + hx| \le \frac{41}{32} u_2 = 1.28125 u_2$. Numerically verified across all 36 segments (`max |Phi_a| / bound = 1.16e-11`, actual `|Psi(GL20) - Psi(GL40)| <= 7.83e-32` vs `qerr_unit = 1.35e-10`). All 36 segment endpoints have exact radius 0.
- **Cache symmetry $\Psi_{q-a} = \overline{\Psi_a}$:** Exact for real $s$ (since $w_k \in \mathbb{R}$, $\theta_3(\tau+2)=\theta_3(\tau)$, and $\overline{\theta_3(1+2a/q+it)} = \theta_3(1-2a/q+it) = \theta_3(1+2(q-a)/q+it)$). In `Evaluator.F`, `What(a)` and `What(q-a)` are rightly evaluated separately (they are not conjugates for complex $W$). Verified with all 720 nodes on 20 values of $a$ (`max_mid_diff = 1.18e-35`, all overlapping).
- **Krawczyk soundness:** In `krawczyk()`, `abs(K[k]).upper() < r` checks `< r.lower() < 1e-5` while `box` uses `arb(0, r)` of radius `>= r.upper() > 1e-5`, and implies $\|I - R J(X)\|_\infty < 1$, which guarantees invertibility of $R$ and $J(x)$ on $X$, existence, and uniqueness. (We also confirmed that `C-false`'s `"detJ_box": "[+/- 0.851]", "detJ_box_excludes_0": true` is **not** a bug: Arb formats a ball like `[0.45 +/- 0.40]` as `[+/- 0.851]` even though `0.45 - 0.40 > 0` excludes $0$.)

### 2.5 Discrimination Power of `C-deriv`, `C-t0`, `C-pos`, `C-false` (`v6_control_discrimination.py`)

Measured mutant matrix on $T = \{3, 5, 11\}$ (`v6_mutant_matrix.json`):

| Mutant | Description | `C-deriv` | `C-t0` | `C-pos` | `C-false` |
|---|---|---:|---:|---:|---:|
| `CLEAN` | Unmodified evaluator | PASS | PASS | PASS | PASS |
| `realD` | Denominator $D$ without $z^2$ (`dD = 0`) | PASS | PASS | PASS | PASS |
| `conj` | $z \mapsto \bar{z}$ (and `dl *= -1`) | PASS | PASS | PASS | PASS |
| `bad_deriv_p3` | Negate $\partial \ell_3 / \partial \phi_3$ | **FAIL** | PASS | PASS | PASS |
| `bad_deriv_p5` | Negate $\partial \ell_5 / \partial \phi_5$ | PASS | PASS | PASS | PASS |
| `bad_pole` | Flip sign of pole term $-W(0) t_0^s/s$ | PASS | **FAIL** | **FAIL** | PASS |
| `no_conj_sym` | Drop `.conjugate()` on $\Psi_a$ for $q-a$ | PASS | **FAIL** | **FAIL** | PASS |
| `bad_scale` | Multiply $F$ by $2$ | PASS | PASS | PASS | PASS |
| `zero_bounds` | Set `QERR = TAIL_D = TAIL_U = 0` | PASS | PASS | PASS | PASS |
| `kraw_drop_M` | Drop $(I - R J(X)) d$ term in Krawczyk | PASS | PASS | PASS | PASS |
| `kraw_no_box` | Use midpoint $J_0$ instead of box $J(X)$ | PASS | PASS | PASS | PASS |

**Assessment of each control:**
- **`C-deriv`** discriminates derivative bugs on $p = 3$ only (`bad_deriv_p3`), but is blind to $p \neq 3$ (`bad_deriv_p5`), to any consistently differentiated wrong weight (`realD`, `conj`), to global scaling (`bad_scale`), and to error-ball corruption because it checks only `.mid()`.
- **`C-t0`** genuinely discriminates Mellin-split, pole, and cache-symmetry bugs (`bad_pole`, `no_conj_sym`) at $\sigma = 1.70$ where `C-direct` cannot run, but cannot discriminate any wrong $q$-periodic weight (`realD`, `conj`), scaling (`bad_scale`), or dropped error bounds (`zero_bounds`).
- **`C-pos`** catches gross evaluator/Newton failures (`bad_pole`, `no_conj_sym`), but cannot discriminate `realD` (since $F_{\text{realD}}(\phi) = C(\phi) F(\phi)$ with $C(\phi) \neq 0$, preserving the exact zero set!), `conj` ($F_{\text{conj}} = \overline{F}$, same zero set), `bad_scale`, `zero_bounds`, or broken Krawczyk contraction terms.
- **`C-false`** discriminates almost nothing beyond an unconditionally-`True` Krawczyk: because it tests a point $0.05\text{ rad} = 50 r$ away where $|y_0| \approx 0.05 \gg r = 10^{-3}$, it passes even if the entire $(I - R J(X)) d$ term or box evaluation of $J(X)$ is deleted (`kraw_drop_M`, `kraw_no_box`).

### 2.6 Audit of Declared Deviations (`RESULT_PB2_B.md` §4) & Control Replay

- `git diff prereg/PINCE-PB2-B HEAD` confirms **only** the two declared code edits in `pb2_stageB.py`: three `.conj()` $\to$ `.conjugate()` fixes (Deviation #1, LL-51) and `"fork"` $\to$ `"fork" if "fork" in mp.get_all_start_methods() else "spawn"` (Deviation #2). `pb2_start.py` and `ADDENDUM_PB2_B_2026-12-29.md` are untouched since `prereg/PINCE-PB2-B`.
- Replaying `pb2_start.py` and `pb2_stageB.py controls` (clean, `realD`, `conj`) produced canonical JSONs **identical** to `PB2_B/pb2_start_1.855.json`, `pb2_controls.json`, `pb2_mutant_realD.json`, and `pb2_mutant_conj.json` (exit codes `0`, `1`, `1`).
- Deviations #3–#6 (Windows machine without `--require-hashes`, 5 workers instead of $\le 4$, `--gl=20` overriding script default 22 to match the addendum, recalculated `start.json`) are accurately declared and have zero mathematical impact on the certificate.

---

## 3. Defects Ranked by Severity

### Moderate

- **D1 — Swapped mutant values in `RESULT_PB2_B.md` §3 (factual reporting error, LL-19):**
  `RESULT_PB2_B.md` §3 reports `realD` failing with `(2.5e-2, 1.6e-2, 0.11)` and `conj` failing with `(1.7e-3, 8.1e-5, 1.7e-2)`. In the actual archived outputs (`PB2_B/pb2_mutant_realD.json`, `PB2_B/pb2_mutant_conj.json`, confirmed by replay), these are **swapped**:
  - `realD`: C-chain `1.7386e-3`, C-direct $s=6$: `8.0600e-5`, $s=3.5$: `1.7203e-2`.
  - `conj`: C-chain `2.5310e-2`, C-direct $s=6$: `1.6447e-2`, $s=3.5$: `1.0793e-1`.

- **D2 — Control suite blind spots (`C-deriv`, `C-false`, `C-conj`, error bounds):**
  1. `C-deriv` checks only `dp = 3` and `.mid()`, missing `bad_deriv_p5` and error-ball bugs.
  2. `C-false` tests only a point $50r$ away, so `kraw_drop_M` and `kraw_no_box` survive all controls.
  3. `zero_bounds` (`QERR = TAIL_D = TAIL_U = 0`) survives all controls (no mutant tests bound sufficiency).
  4. `C-conj` (`pb2_stageB.py:347`) tests only `GLn = 8` and the first 40 of 288 nodes (`[:40]`), leaving segments 5–35 ($u$ up to $2.27 \times 10^{15}$) and the actual `GLn = 20` table quadrature untested by `controls`.

### Minor

- **D3 — Code-hardening defects in `pb2_stageB.py` (no impact on this run):**
  1. **Silent `--prec` drop under Windows `spawn` (Deviation #2 side-effect):** `_chunk()` reads `OPT.get("prec", 128)` from module-level `sys.argv` parsing; under `spawn`, worker processes do not inherit parent CLI flags, so `--prec=<N>` would be silently ignored during `table`. (Harmless here because the default 128 bits was used and verified against 160-bit Arb.)
  2. **Missing precondition assertions:** `setup()` and `Evaluator.__init__()` omit `assert s.imag == 0` (required by both `QERR` without the `exp(|Im s| pi/2)` factor and `Psi[a].conjugate()`) and `assert GLn >= 2` (required for Trefethen's `64/15` constant).
  3. **NaN-unsafe `amax` / `amax_list` (`pb2_stageB.py:28-35`):** `return a if a > b else b` can drop a `NaN` if followed by a finite ball (LL-49). Verified no NaNs occurred in the certificate.
  4. **`min(u1 * 2, U)` on `arb` balls in `setup()`:** Safe here because `t0 = 2^-16` and `U = 2265998101734015.5` are exact dyadics (verified 0 radius on all 36 segments), but fragile for non-dyadic `t0`.

- **D4 — Minor procedural & precision-reporting notes:**
  1. Frozen script at `prereg/PINCE-PB2-B` crashed on `.conj()` (already declared in §4 and LL-51).
  2. `pb2_cert_1.855.json` prints `phis_center` to 25 digits rather than the exact 128-bit dyadic midpoint certified by `krawczyk`, and `RESULT_PB2_B.md` §1 rounds it further to 13 digits (`~4e-14` shift). Because $|K| \le 1.56 \times 10^{-6} \ll 10^{-5}$, we explicitly verified that Krawczyk succeeds at both the 25-digit ball and the exact 13-digit decimal centre printed in `RESULT_PB2_B.md` §1.
  3. Script default `--gl=22` differed from the addendum's `20` (resolved via `--gl=20`, declared in §4).

---

## 4. What Was NOT Verified

1. **The remaining 1,667,071 of 1,667,573 table entries $\Psi_a$:** Only 502 entries (500 uniform random with seed `2026122901`, plus $a = 0$ and $a = 1{,}667{,}572$) were independently recomputed from scratch. All 84 files were verified for SHA-256 integrity, exact contiguous indexing, and finiteness.
2. **External published theorems used for the consequence $\sigma^*(\text{NaCl}) \ge 1.855$:** Righetti's Theorem B (complex unimodular twists) was neither re-proved nor formalized in Lean here. The Hecke relation (H) (`PB/HECKE.md`, V2-verified in VR-26) was taken as established for general $n$ (and checked computationally via the multi-prime identity on FLINT `fmpz_poly` $r_3(n)$ up to $N = 100{,}000$).
3. **FLINT / Arb C library (`python-flint 0.9.0`, FLINT 3.6.0) and PyPI wheel hashes:** Treated as TCB (after spot-checking `gamma_upper`, `modular_theta`, and `rgamma` against direct formulas); the installed Windows wheel was not re-hashed against `repro/requirements.lock`.
4. **Pre-freeze exploratory results (`ADDENDUM_PB2_B` §0):** Did not re-verify the 5-prime subset non-existence search or the float $\sigma_C(T^*) \ge 1.8607$ search at $N = 100{,}000$.
5. **Lean formalization / tier promotion:** None exists for PB2 stage B; no tier was promoted.

---

## 5. Artifacts Produced in `experiments/PINCE/PB/V2_agy_PB2_B/`

- `v1_check_table_hashes.py` — SHA-256 and structural scan of `D:\xdev\optfrust-pb2b-run\table`.
- `v2_local_and_chain.py` — exact rational & 200-bit Arb chain identity, Cauchy derivative, FLINT `fmpz_poly` multi-prime test, CRT Fourier & SAW bijection.
- `v3_audit_bounds_and_symmetry.py` — 36-segment $E_4$ geometry, Poisson bound, `GL20` vs `GL40`, full 720-node conjugate symmetry.
- `v4_recompute_psi_sample.py` & `v4_psi_sample_results.json` — 502 independent 160-bit $\Psi_a$ recomputations (seed `2026122901`).
- `v5_direct_and_krawczyk.py` & `v5_krawczyk_results.json` — independent 160-bit FLINT `fmpz_poly` direct side, read-only table sum, and Krawczyk verification at `start`, `pub_25digit` ($r=10^{-6}, 10^{-5}$), and `result_13digit` ($r=10^{-5}$).
- `v6_control_discrimination.py` & `v6_mutant_matrix.json` — 10-mutant discrimination matrix and `RESULT_PB2_B.md` §3 swap check.
- `v6_repro_start.json`, `v6_repro_controls.json`, `v6_repro_mutant_realD.json`, `v6_repro_mutant_conj.json` — exact replays matching `PB2_B/`.
- `REPORT.md` — this report.
