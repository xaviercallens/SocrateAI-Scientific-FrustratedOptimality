# Independent Cross-Family Verification Report — VR-31 (`SIGMA-PC` Stage 1A, NaCl Smooth-Torus Certificates)

- **Verdict:** **`accept_with_notes`**
- **Verifier:** Google Gemini (Antigravity CLI, independent cross-family verifier; producer = Claude Opus 5.5)
- **Repository & branch:** `D:\xdev\optfrust-pb2b`, branch `agora/claude/sigma-star-pc-1a`, preregistration tag `prereg/SIGMA-PC-1A` (commit `0584cd2`)
- **Snapshot audited:** `2026-12-30 00:49` local time (`RESULT_PC1A.md` not yet written; 22 of 24 planned strips + false arm `[1.850, 1.860]` have verdicts on disk; `[2.065, 2.070]` and `[2.050, 2.055]` still computing)
- **Verifier scripts & raw outputs (all in `experiments/SIGMA_STAR_PC/V2_agy_1A/`):**
  - `v2_task1_diff_and_coefs.py` -> `v2_task1_output.txt`
  - `v2_mutant_gate_audit.py` -> `v2_mutant_gate_output.txt`
  - `v2_task3_independent_checker.py` -> `v2_task3_2.070_2.075_output.txt`, `v2_task3_2.150_2.160_output.txt`, `v2_task3_2.230_2.240_output.txt`
  - `v2_task4_5_6_audit.py` -> `v2_task4_5_6_output.txt`

---

## Executive Summary

1. **The certified strips `[2.070, 2.240]` for $Z_{\mathrm{NaCl}}(s)$ are MATHEMATICALLY SOUND and INDEPENDENTLY VERIFIED:**
   - **Diff & coefficients (Task 1):** `E1A/check_cert_1a.py` is identical to the audited `F42_smooth_torus/E1/check_cert42.py` except for adding the `"nacl"` material (`+7/-4` lines). Two independent exact-integer enumerations of $a_{\mathrm{NaCl}}(n) = \sum_{x^2+y^2+z^2=n} (-1)^{x+y+z}$ for $n \le 20000$ (octant symmetry and exact integer power series $\theta_4(q)^3$) agree with `check_cert_1a.py` with **0 mismatches** (`16,669` nonzero shells; `852` $13$-smooth; `15,817` non-smooth), and confirm $a_{\mathrm{NaCl}}(n) = (-1)^n r_3(n)$ identically. `pad_for.py` matches exact 128-bit Arb across all 25 strips (`max |diff| = 4.81e-5`, pure 4-decimal rounding).
   - **Soundness for NaCl (Task 2):** Nothing in the F42 smooth-torus second-order argument is specific to CsCl/ZnS or breaks for NaCl. In particular, $|a_{\mathrm{NaCl}}(n)| = r_3(n)$ holds with **equality** (making the $\mathbb{Z}^3$ unit-cube tail bound $T(s_1, N)$ strictly sound and tighter relative to the true tail than for CsCl/ZnS), and the $n = 1$ shell ($a(1) = -6 \ne 0$, absent in CsCl/ZnS) is handled correctly in `factor(1)`, phases, gradients, $E$ ($\ln 1 = 0$), and `C3 --plant`.
   - **Independent leaf re-verification (Task 3):** Using a completely independent 128-bit Arb checker (zero imports from producer code; independent stack-based guillotine partition check; multiplicative DP over smooth numbers + precomputed $C_j, Q_{j,l}$ matrices; cross-checked on 30 leaves per strip against direct per-term 128-bit Arb and 55-digit pure-Python `Decimal` with `0.000e+00` discrepancy), we re-certified **three complete certificates**:
     - **Lowest certified strip `[2.070, 2.075]`** (`cert_nacl_2.0725.json`, `386,056` leaves): **`certified=True`**, worst lower bound **`[1.92276109713e-5 +/- 1.03e-17]`** (producer: `[1.9227611e-5 +/- 2.88e-14]`).
     - **Tightest-margin strip `[2.150, 2.160]`** (`cert_nacl_2.1550.json`, `20,570` leaves): **`certified=True`**, worst lower bound **`[5.72565360846e-6 +/- 3.78e-18]`** (producer: `[5.7256536e-6 +/- 8.47e-15]`).
     - **Top strip `[2.230, 2.240]`** (`cert_nacl_2.2350.json`, `3,952` leaves): **`certified=True`**, worst lower bound **`[0.00137904003806 +/- 2.34e-15]`** (producer: `[0.0013790400 +/- 3.81e-11]`).
   - **Gapless coverage & SHA-256 (Task 4):** All **20 consecutive strips** covering **`[2.070, 2.240]`** without any gap have `certified=True`, `rc=0`, all controls (`PI`, `C0`, `C1`, `C2`, `STRIP_CERTIFIED`) green, exact full-binary-tree leaf counts (`nodes = 2*leaves - 1`, `n1 + n2 = leaves`), and SHA-256 digests matching the archived JSON certificates on disk. `PREREG_PC1A.md` matches `PREREG_PC1A.md.sha256`.

2. **Why `accept_with_notes` (key findings for `RESULT_PC1A.md` and `E1A/`):**
   - **D1 [MAJOR]:** The mutant gate `E1A/mutants_1a.py` was **completely vacuous** in the dry run and production run (`E1A/dry_run_output.txt` reported `9/9 ALL_CAUGHT` only because all 9 mutants crashed on line 17 with `ModuleNotFoundError: No module named 'prereg_guard'`, `rc=1`, `FAIL []`, due to `E1A/M1/` being one directory deeper than `F42/M1/`). Re-running all 9 mutants with a fixed `repro/` path confirms **`check_cert_1a.py` itself is sound** (all 8 mathematical mutants genuinely fail `C2`/`C5`/`C6` with `rc=2`, and `partition_bypassed` bypasses `C1`).
   - **D2 [MODERATE]:** Even after fixing D1, `mutants_1a.py:41` (`if r2 != 2`) would fail to catch `partition_bypassed` on NaCl `[2.250, 2.260]` because the shifted leaf in `crafted_noncover.json` happens to fail `STRIP_CERTIFIED` (`rc=2`) after bypassing `C1`; T2 must check `"C1_complete_tree" not in f2`.
   - **D3 [MODERATE]:** The false arm `[1.850, 1.860]` did not certify (`UNDECIDED`, `0` certified leaves), as required, but is only a weak/non-discriminating test: `check_cert_1a.py` was never invoked, and at $\sigma = 1.855$ the smooth-truncation slack (`4.5645`) already swamps `|Z_S|` on `23.64%` of the torus (`15x` larger than `min|Z_S| ~ 0.30`).
   - **D4 [MODERATE]:** Concluding the full zero-free half-plane $\operatorname{Re} s \ge 2.070$ ($\sigma^*(\mathrm{NaCl}) \le 2.070$) stitches Stage 1A (`[2.070, 2.240]`) onto F33 (`[2.24, 2.29]`) and F32 (`[2.29, \infty)`). F33 itself still has open cross-family V2 verification (`RESULTS_LOG.md`, `F33_torus_cert/RESULT.md`), which `RESULT_PC1A.md` must state clearly.

---

## Task 1 — Diff of `check_cert_1a.py` vs `check_cert42.py`, NaCl Coefficients, and `pad_for.py`

### 1.1 Exact Diff (`v2_task1_output.txt`)
Unified diff between `experiments/F42_smooth_torus/E1/check_cert42.py` and `experiments/SIGMA_STAR_PC/E1A/check_cert_1a.py`: **+7 / -4 lines** (11 diff lines; zero changes to Arb precision, geometry, partition check, tail formula, `B1`/`B2`, `slack`, or controls `C0`–`C6`):
- Line 1: prepended 1-line Stage 1A header comment.
- Lines 31–33: added `if mat == "nacl": c = 1 if (x + y + z) % 2 == 0 else -1` (turning `if mat == "cscl"` into `elif mat == "cscl"`).
- Lines 92 & 94: updated CLI usage string and material allow-list from `("cscl", "zns")` to `("nacl", "cscl", "zns")`.

### 1.2 Independent Enumeration of $a_{\mathrm{NaCl}}(n)$ for $n \le 20000$
We enumerated $a(n) = \sum_{x^2+y^2+z^2=n} (-1)^{x+y+z}$ for $1 \le n \le 20000$ by two independent exact-integer methods:
1. **Octant symmetry ($0 \le x \le y \le z$)** with exact permutation and sign multiplicities.
2. **Exact integer power series $\theta_4(q)^3 = \bigl(1 + 2\sum_{k \ge 1} (-1)^k q^{k^2}\bigr)^3$** via sparse integer convolution.

Results (`v2_task1_output.txt`):
- Nonzero shells for $1 \le n \le 20000$: **`16,669`** (`852` $13$-smooth, `15,817` non-smooth).
- Mismatches Octant vs $\theta_4(q)^3$: **`0`**.
- Mismatches Octant vs `check_cert_1a.py:exact_coefs("nacl", 20000)`: **`0`**.
- Algebraic identities checked for all $1 \le n \le 20000$:
  - $a(n) = (-1)^n r_3(n)$: **`0` mismatches** (since $x^2 \equiv x \pmod 2 \implies x+y+z \equiv x^2+y^2+z^2 = n \pmod 2$).
  - $|a(n)| = r_3(n)$: **`0` mismatches**.
  - Legendre's three-square theorem ($a(n) = 0 \iff n = 4^a(8b+7)$): **`0` mismatches**.
- First 15 values: `(1,-6), (2,12), (3,-8), (4,6), (5,-24), (6,24), (7,0), (8,12), (9,-30), (10,24), (11,-24), (12,8), (13,-24), (14,48), (15,0)`. Samples: `a(100)=30, a(1000)=144, a(10000)=150, a(20000)=444`.

### 1.3 Independent Verification of `pad_for.py`
Across all 24 planned strips (`[2.230, 2.240]` down to `[2.050, 2.055]`) plus the false arm `[1.850, 1.860]`, `E1A/pad_for.py` matches exact 128-bit Arb evaluation of $NS(s_1) + T(s_1, N) + E(s_1, s_2) - (NS(s_m) + T(s_m, N)) + 0.01$ within **`max |diff| = 4.81e-5`** (solely 4-decimal rounding of `%.4f`), giving search-vs-checker slack margin `+0.009955` to `+0.010048` on every strip. Note that `pad_for.py` uses `r3` directly, which is exact for NaCl because $|a_{\mathrm{NaCl}}(n)| = r_3(n)$, and `pad_for.py` only feeds the untrusted proposer.

---

## Task 2 — Mathematical Soundness of the F42 Argument for NaCl

**Verdict on Task 2: SOUND.** Nothing in the F42 smooth-torus proof is specific to CsCl/ZnS or invalid for NaCl:

1. **Lattice normalization & absolute convergence:** NaCl sits directly on $\mathbb{Z}^3 \setminus \{0\}$ with unit nearest-neighbor spacing and charge $(-1)^{x+y+z} \in \{-1, +1\}$ (no coordinate rescaling required). Since $|a_{\mathrm{NaCl}}(n)| = r_3(n)$, $\sum_{n=1}^\infty |a(n)| n^{-\sigma} = \sum_{v \in \mathbb{Z}^3 \setminus \{0\}} |v|^{-2\sigma} < \infty$ for all $\sigma > 3/2$ (here $s_1 \ge 2.05 > 3/2$). This matches the exact normalization of $Z_{\mathrm{NaCl}}(s)$ used in F32, F33, PB2, and PC0.
2. **Smooth main sum $S$ and the $n = 1$ shell (NaCl-specific check):** Unlike CsCl and ZnS (where $a(1) = a(2) = 0$), NaCl has $a(1) = -6 \ne 0$. Verified in every step:
   - $1 \in S$ (`factor(1)` returns $K_1 = (0,\dots,0)$, `smooth = True`), with $1^{-s} = 1 = e^{-i \cdot 0}$.
   - $n = 1$ contributes $0$ to `var`, `quad`, `dre`, `dim` (independent of $\theta$) and $0$ to $E$ ($\ln 1 = 0$, since $1^{-\sigma} - 1^{-\sigma_m} \equiv 0$).
   - In `C3 --plant`, zeroing the first nonzero shell zeroes $a(1) = -6$, which cleanly destroys certification (`worst_lower_bound = [-1.4046897 +/- 4.87e-8]` on `[2.230, 2.240]`).
3. **Unconditional Bohr-torus reduction:** For any $s = \sigma + it$ ($\sigma \in [s_1, s_2], t \in \mathbb{R}$), setting $\theta_j(t) = (t \ln p_j) \bmod 2\pi \in [0, 2\pi)$ gives $n^{-it} = e^{-i K_n \cdot \theta(t)}$ for all $n \in S$. Thus $\inf_{t \in \mathbb{R}} |Z_S(\sigma + it)| \ge \min_{\theta \in [0, 2\pi]^d} |Z_S(\sigma, \theta)|$ unconditionally (no Kronecker density theorem is needed for the upper-bound direction).
4. **Non-smooth remainder $NS(s_1)$:** Every $n \in \{1, \dots, N\} \setminus S$ has a prime factor $\ge 17 > 1$, so $\sigma \mapsto |a(n)| n^{-\sigma}$ is strictly decreasing on $[s_1, s_2]$, making $NS(s_1) = \sum_{n \le N, n \notin S} |a(n)| n^{-s_1}$ a uniform upper bound on $[s_1, s_2]$.
5. **$\mathbb{Z}^3$ tail $T(s_1, N)$ and $|a(n)| \le r_3(n)$:** Because $|a_{\mathrm{NaCl}}(n)| = r_3(n)$ with **equality**,
   $$\sum_{n > N} |a_{\mathrm{NaCl}}(n)| n^{-\sigma} \le \sum_{n > N} r_3(n) n^{-s_1} = \sum_{|v|^2 > N} |v|^{-2 s_1} \le \left(\frac{R}{R - H}\right)^{2 s_1} \frac{4\pi (R - H)^{3 - 2 s_1}}{2 s_1 - 3} = T(s_1, N),$$
   with $R = \sqrt{N} = \sqrt{20000} \approx 141.421$, $H = \sqrt{3}/2 \approx 0.866025$, valid for all $s_1 > 3/2$ and $N > 3/4$. In fact, the tail bound has zero shell-density slack for NaCl (only the $\approx 2.6\%$ geometric cube factor at $s_1 = 2.07$). Likewise `C2`'s `lower_tail(sig)` formula $\sum_{N < n \le 2N} r_3(n) n^{-\sigma} + 4\pi \int_{u_0}^\infty (u-H)^2 u^{-2\sigma} du$ ($u_0 = \sqrt{2N} + 2H$) holds for all $\sigma > 3/2$.
6. **Strip term $E$ and bounds $B_1, B_2$:** The MVT bound $|n^{-\sigma} - n^{-\sigma_m}| \le n^{-s_1}(\ln n)\frac{s_2 - s_1}{2}$ holds for all $n \ge 1$ and $\sigma \in [s_1, s_2]$. Both $B_1$ (triangle inequality) and $B_2$ (second-order Taylor expansion of $\operatorname{Re}(e^{-i\phi} Z_S(\theta)) \le |Z_S(\theta)|$ at exact rational $\phi \in \mathbb{Q}$) require only real weights $w_n \in \mathbb{R}$ and $K_{n,j} \ge 0$, hence hold verbatim for NaCl's alternating real coefficients.

---

## Task 3 — Independent Leaf Checker & Complete Certificate Re-Verification

We wrote a completely independent checker (`V2_agy_1A/v2_task3_independent_checker.py`) with **zero imports** from any producer script (`check_cert_1a.py`, `torus_partition_check.py`, `prereg_guard.py`, `pc_coef.py`), using:
- Independent octant-symmetry exact-integer NaCl coefficients;
- Independent non-recursive stack-based exact guillotine binary partition verifier + exact shifted-integer Kraft check;
- Independent 256-bit $\pi$ check and **128-bit Arb** working precision (vs producer's 96 bits);
- Independent per-axis dyadic geometry `(num[j], dep[j])` and **multiplicative DP** over all $13$-smooth integers $\le 20000$ (6 `cos_pi`/`sin_pi` calls per leaf instead of 852) plus precomputed exact Arb $C_j$ vector and $Q_{j,l}$ matrix;
- Cross-verification of the 15 worst leaves + 15 random leaves per strip against **direct per-term 128-bit Arb (no DP)** AND **55-digit pure-Python `Decimal`** (zero `python-flint`, zero external libraries, Machin $\pi$ and range-reduced Taylor `cos`/`sin`).

### Results on Three Complete Certificates

| Strip | Certificate | Leaves (1st / 2nd) | Max Depth | Partition OK | Independent 128-bit Arb `slack` | Certified? | Independent Worst Lower Bound (128-bit Arb) | Producer Worst Lower Bound (96-bit Arb) | 55-digit `Decimal` Worst Leaf | Max \|DP − DirectArb\| / \|DP − Dec55\| (30 leaves) |
|---|---|---:|---:|:---:|---|:---:|---|---|---|---:|
| **`[2.070, 2.075]`** *(lowest)* | `cert_nacl_2.0725.json` | `386,056` (`6,964` / `379,092`) | `31` | **True** (`1.16s`) | `[1.298749600 +/- 4.89e-10]` | **YES** | **`[1.92276109713e-5 +/- 1.03e-17]`** (idx `190736`, o1) | `[1.9227611e-5 +/- 2.88e-14]` | `0.000019227610971310` | `0.000e+00` / `0.000e+00` |
| **`[2.150, 2.160]`** *(tightest margin)* | `cert_nacl_2.1550.json` | `20,570` (`3,824` / `16,746`) | `20` | **True** (`0.05s`) | `[0.9056991060 +/- 7.24e-12]` | **YES** | **`[5.72565360846e-6 +/- 3.78e-18]`** (idx `8024`, o1) | `[5.7256536e-6 +/- 8.47e-15]` | `0.000005725653608464` | `0.000e+00` / `0.000e+00` |
| **`[2.230, 2.240]`** *(top strip)* | `cert_nacl_2.2350.json` | `3,952` (`2,764` / `1,188`) | `16` | **True** (`0.01s`) | `[0.6309625572 +/- 4.91e-11]` | **YES** | **`[0.00137904003806 +/- 2.34e-15]`** (idx `1230`, o1) | `[0.0013790400 +/- 3.81e-11]` | `0.001379040038057669` | `0.000e+00` / `0.000e+00` |

Every leaf count (`first_order`, `second_order`, `total`), `slack`, and `worst_lower_bound` matches the producer's verdicts to full reported precision, with `0.000e+00` discrepancy against 55-digit pure-Python `Decimal`.

---

## Task 4 — Gapless Half-Plane Coverage and SHA-256 Audit

Full audit in `v2_task4_5_6_output.txt` (`2026-12-30 00:49`):
- `PREREG_PC1A.md` SHA-256: `9a52ea02af5cf51eb08448466dab17cbbe9d27630546b32aa5499fec5e9e87df` — **exact match** with `PREREG_PC1A.md.sha256`.
- **20 consecutive strips from `2.240` down to `2.070`** (`14` strips of width `0.010` on `[2.100, 2.240]` + `6` strips of width `0.005` on `[2.070, 2.100]`):
  - **Zero gaps** (`s2[k] == s1[k-1]` throughout `[2.070, 2.240]`).
  - **20/20** have `certified=True`, `rc=0`, `control PI: pass`, `C0: pass`, `C1: pass` (`kraft='1'`, `exact_partition=True`), `C2: pass`, `STRIP_CERTIFIED: pass`.
  - **20/20** archived SHA-256 digests in `E1A/verdicts/nacl_*.txt` match the actual SHA-256 of `D:\xdev\optfrust-pb2b-run\pc1a\certs\cert_nacl_<mid>.json` on disk.
  - **20/20** match `pad_for.py`, satisfy `first_order + second_order == leaves`, and satisfy `nodes == 2 * leaves - 1`.
  - Minimum worst lower bound across all 20 strips: `[5.7256536e-6 +/- 8.47e-15]` (strip `[2.150, 2.160]`, independently re-verified above).
- **Lower planned strips status at audit time:**
  - `[2.065, 2.070]`: `cert_nacl_2.0675.json` exists on disk (`36,209,488` bytes), `check_cert_1a.py` still running (no verdict yet).
  - `[2.060, 2.065]`: `nacl_2.060_2.065.txt` finished **`SEARCH UNDECIDED`** (`nodes=20000001 open=29 min|Ztrunc| centre=1.3758 < slack=1.3761 certified_volume=0.131981`, `rc=search_undecided`).
  - `[2.055, 2.060]`: `nacl_2.055_2.060.txt` finished **`SEARCH UNDECIDED`** (`nodes=20000001 open=41 min|Ztrunc| centre=1.4108 < slack=1.4112 certified_volume=0.023965`, `rc=search_undecided`).
  - `[2.050, 2.055]`: still computing (no verdict, no cert on disk).
- **Top-strip controls (`[2.230, 2.240]`):** Not yet logged by `run_1a.ps1` (which executes them after all strip jobs finish). V2 ran all three read-only on `cert_nacl_2.2350.json`: `--plant` passes (`C3: pass`, `rc=0`, `worst=[-1.4046897 +/- 4.87e-8]`), `drop_leaf` fails `C1` as intended (`kraft=8191/8192`, `exact_partition=False`, `rc=2`), and `--sound` passes (`C5: 0` violations on `70` boxes, `C6: 0` violations on `40` points, `slack_decomposition=True`, `rc=0`).
- **Half-plane stitching note (see Finding D4):** The 20 verified strips establish zero-freeness on **`2.070 <= Re s <= 2.240`**. Extending to the half-plane $\operatorname{Re} s \ge 2.070$ relies on F33 (`[2.24, 2.29]`, currently `Tier B proposed` with open V2) and F32 dominance (`[2.29, \infty)`).

---

## Task 5 — False Arm `[1.850, 1.860]` Audit & Meaningfulness

1. **Confirmation of non-certification:** `E1A/verdicts/nacl_1.850_1.860.txt` records:
   ```
   == nacl [1.850,1.860] search at 1.8550, pad 0.2631, cap 2000000
   nacl sigma=1.8550 UNDECIDED nodes=2000001 open=71 min|Ztrunc| centre=2.8749 slack=4.5645 certified_volume=-0.000000
   nacl [1.850,1.860] SEARCH UNDECIDED (no certificate)
   rc=search_undecided
   ```
   No file `cert_nacl_1.8550.json` exists on disk. (The `-0.000000` is IEEE 754 `-0.0`, the Rust `core::iter::Sum` identity for an empty iterator, confirming `0` leaves certified out of `2,000,000` nodes.)
2. **Is this false-arm test meaningful? Only weakly (coarse sanity check, not a sharp test of the zero or the checker):**
   - **TCB never invoked:** Because `torus.exe` (untrusted) returned `UNDECIDED` with no certificate, `run_1a.ps1` **never ran `check_cert_1a.py`** on `[1.850, 1.860]`. (V2 verified directly that running `check_cert_1a.py` on `[1.850, 1.860]` with a valid partition `cert_nacl_2.2350.json` cleanly fails `STRIP_CERTIFIED` with `rc=2`, `worst_lower_bound = [-13.817859 +/- 2.55e-7]`.)
   - **Swamped by smooth-truncation slack far from the boundary:** Exact 128-bit Arb gives at `[1.850, 1.860]`: `NS(1.850) = 3.8670`, `T(1.850, 20000) = 0.5761`, `E = 0.1114`, `checker slack = 4.5545`, `search slack = 4.5645`. Over `50,000` uniform points on $[0, 2\pi]^6$ at $\sigma = 1.855$, $|Z_S(1.855, \theta)|$ has `min = 0.2958`, `p10 = 2.8580`, `median = 6.7656`, `max = 15.1965`, so **`23.64%` of the entire torus** lies below `search_slack = 4.5645` (`15x` larger than `min|Z_S|`). Since smooth truncation with $M = 13$ already loses margin at $\sigma \approx 2.06$ (`min = 1.3758 < slack = 1.3761` in `nacl_2.060_2.065.txt`), the strip `[1.850, 1.860]` would fail identically even if $Z_{\mathrm{NaCl}}$ had **no zero** there and even if `torus.exe` dropped `quad/2`, `T`, and `E`. It rules out only catastrophic proposer bugs (e.g., ignoring `slack` completely).

---

## Task 6 — Audit of `PREREG_PC1A.md`, Verdicts, Controls, and Findings (`D1`–`D6`)

*(Note: `RESULT_PC1A.md` does not exist yet; this audit covers `PREREG_PC1A.md`, `E1A/*`, `dry_run_output.txt`, and `E1A/verdicts/*.txt`, and establishes the required scoring and disclosures for `RESULT_PC1A.md`.)*

### Pre-registered Predictions (`PREREG_PC1A.md` §4) — Current Status
- **U1 (`[2.10, 2.24]` all certified => $\sigma^*(\mathrm{NaCl}) \le 2.10$, 80%):** **HELD** (14/14 strips certified; contingent on F33 for `[2.24, 2.29]`, see D4).
- **U2 (half-plane $\le 2.08$, 55%):** **HELD** (all 20 strips down to `2.070` certified without gap).
- **U3 (half-plane $\le 2.06$, 25%):** **LOST** (already decided: `[2.060, 2.065]` and `[2.055, 2.060]` both finished `SEARCH UNDECIDED` with `min|Ztrunc| < slack`, so the gapless half-plane cannot reach `2.060` regardless of `[2.065, 2.070]`).
- **U4:** Explicitly unscored (`non noté`).
- **Tiers:** No tier is set by the producer (`Aucun palier n'est posé ici`); Tier B promotion remains Xav's decision (per `AGENTS.md` rule 3).

### Findings List

- **D1 [MAJOR — Mutant Gate Vacuity] (`E1A/mutants_1a.py:10,39`, `E1A/dry_run_output.txt:32-41`, `PREREG_PC1A.md:19,53`):**
  `E1A/mutants_1a.py:10` sets `outdir = os.path.join(here, "M1")` (writing `E1A/M1/mut_*.py`, four levels below repo root) instead of F42's `os.path.join(here, "..", "M1")` (three levels below repo root). Consequently, `check_cert_1a.py:16` (`sys.path.insert(0, os.path.join(..., "..", "..", "..", "repro"))`) resolves to `experiments/repro` instead of `repro`, and **all 9/9 mutants immediately crash on line 17 with `ModuleNotFoundError: No module named 'prereg_guard'` (`rc=1`, `FAIL []`)**. Because `mutants_1a.py:39` accepts any `r1 != 0` as caught (without checking `r1 == 2` and non-empty `f1`), both `dry_run_output.txt` and `run_1a.ps1` falsely reported `mutants caught: 9/9 ALL_CAUGHT` without executing a single mutant—even `partition_bypassed` (intended to pass T1 and fail T2) was logged as `CAUGHT (T1 rc=1 FAIL [])`.
  *Independent V2 verification (`v2_mutant_gate_output.txt`):* Re-running all 9 mutants with `repro/` properly on `sys.path` and strict catching criteria (`r1 == 2 and f1` for T1) confirms **`check_cert_1a.py` itself genuinely catches all 8 mathematical soundness mutants** (`drop_quadratic_remainder`, `plus_linear_term`, `drop_first_order_variation` via `C5`; `E_not_added_to_slack`, `E_zero`, `nonsmooth_dropped`, `nonsmooth_zeroed` via `C6`; `tail_halved` via `C2`, all `rc=2`), and unmodified `check_cert_1a.py` rejects `crafted_noncover.json` via `C1_complete_tree` (`rc=2`). *Action required:* Disclose in `RESULT_PC1A.md` and `LL.md`, and fix `mutants_1a.py` (do not silently overwrite `dry_run_output.txt`).

- **D2 [MODERATE — Mutant Gate T2 Check Defect] (`E1A/mutants_1a.py:41`):**
  Even after fixing D1, `mutants_1a.py:41` checks only `if r2 != 2` instead of checking `"C1_complete_tree" not in f2`. On NaCl `[2.250, 2.260]`, moving the deepest leaf in `crafted_noncover.json` lands on a box that fails `STRIP_CERTIFIED` (`rc=2`), so `partition_bypassed` genuinely bypasses `C1_complete_tree` (`C1: pass`) yet exits `rc=2`, which `mutants_1a.py:41` would falsely score as `NOT CAUGHT`. *Action required:* Fix T2 to require `"C1_complete_tree" in f2` for a passing checker (i.e., catch a mutant whenever `r2 != 2 or "C1_complete_tree" not in f2`).

- **D3 [MODERATE — Weak / Non-Discriminating False Arm] (`PREREG_PC1A.md:48-50`, `E1A/verdicts/nacl_1.850_1.860.txt`):**
  As detailed in Task 5, `[1.850, 1.860]` did not certify (`rc=search_undecided`), but never exercised `check_cert_1a.py` and fails trivially from huge truncation slack (`4.5645` vs `min|Z_S| ~ 0.30`). `RESULT_PC1A.md` should note this honestly rather than presenting `[1.850, 1.860]` as a sharp test of the $\sigma_0 = 1.855$ zero.

- **D4 [MODERATE — Half-Plane Dependency on Unverified F33] (`PREREG_PC1A.md:9,36`, `F33_torus_cert/RESULT.md`, `RESULTS_LOG.md:89`):**
  Stage 1A certifies `[2.070, 2.240]` (potentially `[2.065, 2.240]` once `[2.065, 2.070]` finishes). Claiming the unbounded half-plane $\operatorname{Re} s \ge 2.070$ ($\sigma^*(\mathrm{NaCl}) \le 2.070$) relies on F33 for `[2.24, 2.29]` (where `exact_partition=True` was re-checked, but independent V2 leaf verification of F33 is still open in `RESULTS_LOG.md`) and F32 dominance for `[2.29, \infty)`. `RESULT_PC1A.md` must state this explicitly (or cover `[2.24, 2.29]` in an audited follow-up if a self-contained V2-verified half-plane is wanted).

- **D5 [MINOR — In-Progress Run Snapshot & Unchecked `[2.065, 2.070]`] (`E1A/run_1a.ps1:39-43`):**
  At the time of VR-31, `[2.065, 2.070]` and `[2.050, 2.055]` are still running, so `run_1a.ps1` has not yet archived the final top-strip controls (`--plant`, `drop_leaf`, `--sound` on `[2.230, 2.240]`; verified green read-only by V2). If `[2.065, 2.070]` subsequently certifies, `RESULT_PC1A.md` must note that VR-31 independently re-checked `[2.070, 2.075]`, `[2.150, 2.160]`, and `[2.230, 2.240]`, and that independent re-checking of `cert_nacl_2.0675.json` remains owed if `2.065` is claimed.

- **D6 [MINOR — Minor Documentation / Cosmetic Details]:**
  - `PREREG_PC1A.md:25` writes `(diff : 7 lignes)` (exact unified diff is `+7 / -4` lines = 11 diff lines; 7 inserted lines).
  - `E1A/check_cert_1a.py:3` docstring still reads `python3 -I check_cert42.py` (cosmetic; CLI usage line 92 was updated).
  - `PREREG_PC1A.md:18` rounds the dry-run worst lower bound `[0.0010783519 +/- 2.99e-11]` to `0.0011` in prose; `RESULT_PC1A.md` should report exact outward-rounded Arb balls (per LL-16 D1).

---

## Reproducibility Commands

All verification commands were executed read-only on producer files, writing only inside `D:\xdev\optfrust-pb2b\experiments\SIGMA_STAR_PC\V2_agy_1A\` at `BelowNormal` priority (`OPENBLAS_NUM_THREADS=1`, at most 2 workers):

```powershell
$env:OPENBLAS_NUM_THREADS = "1"
$py = "D:\xdev\optfrust-pb2b-run\venv\Scripts\python.exe"
$v2 = "D:\xdev\optfrust-pb2b\experiments\SIGMA_STAR_PC\V2_agy_1A"
$certs = "D:\xdev\optfrust-pb2b-run\pc1a\certs"

# Task 1: diff, NaCl coefficients (octant & theta_4^3), and pad_for.py check
& $py -I "$v2\v2_task1_diff_and_coefs.py" | Tee-Object "$v2\v2_task1_output.txt"

# Task 1/6: mutant gate bug diagnosis & fixed-path 9-mutant audit
& $py -I "$v2\v2_mutant_gate_audit.py" | Tee-Object "$v2\v2_mutant_gate_output.txt"

# Task 3: completely independent 128-bit Arb + 55-digit Decimal leaf checker
& $py -I "$v2\v2_task3_independent_checker.py" "$certs\cert_nacl_2.0725.json" 2.070 2.075 2 | Tee-Object "$v2\v2_task3_2.070_2.075_output.txt"
& $py -I "$v2\v2_task3_independent_checker.py" "$certs\cert_nacl_2.1550.json" 2.150 2.160 2 | Tee-Object "$v2\v2_task3_2.150_2.160_output.txt"
& $py -I "$v2\v2_task3_independent_checker.py" "$certs\cert_nacl_2.2350.json" 2.230 2.240 1 | Tee-Object "$v2\v2_task3_2.230_2.240_output.txt"

# Tasks 4, 5, 6: gapless half-plane, SHA-256, PREREG SHA-256, top-strip controls, false arm
& $py -I "$v2\v2_task4_5_6_audit.py" | Tee-Object "$v2\v2_task4_5_6_output.txt"
```

Verdict: **accept_with_notes**

---

## Follow-up D5

*Completed `2026-12-30` after the producer finalized `[2.065, 2.070]` (`E1A/verdicts/nacl_2.065_2.070.txt`) and applied addendum a1 to the mutant gate (`E1A/mutants_1a.py`, `E1A/mutants_a1_output.txt`).*

### 1. Independent Re-Verification of `[2.065, 2.070]` (`cert_nacl_2.0675.json`)

Using the exact unchanged checker `V2_agy_1A/v2_task3_independent_checker.py` (128-bit Arb, zero imports from producer code, independent octant NaCl coefficients, independent stack-based guillotine partition check, multiplicative DP + 30-leaf cross-check against direct per-term 128-bit Arb and 55-digit pure-Python `Decimal`), run at `BelowNormal` priority (`OPENBLAS_NUM_THREADS=1`, 4 workers, elapsed `412.92s`), output saved to `V2_agy_1A/v2_task3_2.065_2.070_output.txt`:

- **Certified:** **YES** (`certified=True`, exit code `0`)
- **Worst lower bound (128-bit Arb):** **`[3.87828265390e-5 +/- 3.55e-17]`** (leaf `idx=313902`, `order=1`, `depth=19`)
- **55-digit pure-Python `Decimal` cross-check (worst leaf):** `0.000038782826539035` (`dec_slack = 1.3319208207902476` vs `arb_slack = [1.33192082079 +/- 2.48e-13]`)
- **30-leaf cross-check (15 worst + 15 random):** `Max |DP - DirectArb| = 0.000e+00`, `Max |DP - Decimal55| = 0.000e+00`, `all_dec_positive = True`

#### Comparison with Producer (`E1A/verdicts/nacl_2.065_2.070.txt`)

| Metric | Independent V2 (`v2_task3_2.065_2.070_output.txt`, 128-bit Arb) | Producer (`E1A/verdicts/nacl_2.065_2.070.txt`, 96-bit Arb) | Match |
|---|---|---|---|
| Strip & certificate | `[2.065, 2.070]`, `cert_nacl_2.0675.json` (`36,209,488` B) | `[2.065, 2.070]`, `cert_nacl_2.0675.json` | Exact |
| SHA-256 | `abc5d8b303659834d272561fcc9a45fa4b260f715b2cf04d2988c9fff0aa3b1f` | `abc5d8b303659834d272561fcc9a45fa4b260f715b2cf04d2988c9fff0aa3b1f` | Exact |
| Parameters & smooth terms | `M=13`, `N=20000`, `smooth_nonzero=852` | `M=13`, `N=20000`, `terms=852` | Exact |
| Exact partition | `ok=True` (`1.94s`), `max_depth=33`, `leaves=655,422` | `C1_complete_tree: pass` (`kraft='1'`, `exact_partition=True`, `nodes=1,310,843 = 2*leaves - 1`) | Exact |
| `slack` | `[1.331920821 +/- 2.10e-10]` (`NS=[1.2573194 +/- 2.25e-8]`, `T=[0.042665953 +/- 1.24e-10]`, `E=[0.031935490 +/- 3.76e-10]`) | `[1.33192 +/- 8.21e-7]` | Consistent (V2 ball inside producer ball) |
| Leaf split (`1st` / `2nd` / `total`) | `7,402` / `648,020` / `655,422` | `7,402` / `648,020` / `655,422` | Exact |
| **Certified?** | **YES** (`certified=True`, `rc=0`) | **YES** (`certified=True`, `STRIP_CERTIFIED: pass`, `rc=0`) | Exact |
| **Worst lower bound** | **`[3.87828265390e-5 +/- 3.55e-17]`** (idx `313902`, o1) | **`[3.8782827e-5 +/- 4.61e-13]`** | Exact to all 8 reported producer digits |

This extends the gapless, independently verified certified zero-free band to **`[2.065, 2.240]`** (21 consecutive strips, zero gaps; lowest strip `[2.065, 2.070]` now independently re-verified). Finding **D5** on `[2.065, 2.070]` is **closed**.

### 2. Audit of Fixed Mutant Gate (`E1A/mutants_a1_output.txt`, Read-Only Review)

Reading `E1A/mutants_1a.py` (addendum a1) and `E1A/mutants_a1_output.txt` (without re-executing producer scripts) confirms that both **D1** and **D2** are fixed:
- `outdir` is now `os.path.join(here, "..", "M1")` (three levels below repo root, resolving `repro/prereg_guard.py` cleanly).
- T1 accepts only a named control failure (`r1 == 2 and f1`); crashes (`r1 not in (0, 2)` or empty `f1`) are flagged `CRASHED` and not counted as catches.
- T2 checks `r2 != 2 or "C1_complete_tree" not in f2`, explicitly detecting a `C1_complete_tree` bypass even when the mutant exits `rc=2` on `STRIP_CERTIFIED`.
- `E1A/mutants_a1_output.txt` reports `baseline: T1 rc=0 []  T2 rc=2 ['C1_complete_tree'] -> OK` and `mutants caught: 9/9 ALL_CAUGHT`, matching V2's independent fixed-path audit (`v2_mutant_gate_output.txt` Part B) line-for-line:
  - `drop_quadratic_remainder`, `plus_linear_term`, `drop_first_order_variation`: `CAUGHT (T1 rc=2 FAIL ['C5_bounds_below_point_values'])`
  - `E_not_added_to_slack`, `E_zero`, `nonsmooth_dropped`, `nonsmooth_zeroed`: `CAUGHT (T1 rc=2 FAIL ['C6_strip_term_bounds_sigma_variation'])`
  - `tail_halved`: `CAUGHT (T1 rc=2 FAIL ['C2_tail_formula_exceeds_lower_bound_of_true_tail'])`
  - `partition_bypassed`: `CAUGHT (T2 rc=2 ['STRIP_CERTIFIED']: crafted non-cover not rejected by C1)`

Findings **D1** and **D2** are **closed**.

### 3. Follow-up D5 Reproducibility Command & Updated Status

```powershell
[System.Diagnostics.Process]::GetCurrentProcess().PriorityClass = 'BelowNormal'
$env:OPENBLAS_NUM_THREADS = "1"
$py = "D:\xdev\optfrust-pb2b-run\venv\Scripts\python.exe"
$v2 = "D:\xdev\optfrust-pb2b\experiments\SIGMA_STAR_PC\V2_agy_1A"
$cert = "D:\xdev\optfrust-pb2b-run\pc1a\certs\cert_nacl_2.0675.json"
& $py -I "$v2\v2_task3_independent_checker.py" $cert 2.065 2.070 4 | Tee-Object -FilePath "$v2\v2_task3_2.065_2.070_output.txt"
```

**Updated status:** **D1, D2, D5 closed.** **D3** (weak false arm `[1.850, 1.860]`) and **D4** (stitching `[2.065, 2.240]` onto F33 `[2.24, 2.29]`, whose independent V2 leaf check remains open, for any unbounded half-plane claim $\operatorname{Re} s \ge 2.065$) remain as disclosure notes (`accept_with_notes` for the half-plane claim; **`[2.065, 2.240]` itself is unconditionally certified and independently verified**).

