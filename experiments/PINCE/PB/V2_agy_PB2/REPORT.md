# Independent Verification Report — VR-27: PB2 Stage X (Complex Angles)

accept_with_notes

- **Target commit**: `1b77fcd055a0e7718c3404228d49605c4302e739` (`1b77fcd`)
- **Frozen protocol**: `experiments/PINCE/ADDENDUM_PB2_X_2026-12-28.md` (tag `prereg/PINCE-PB2-X` -> `487d60b`)
- **Result under review**: `experiments/PINCE/RESULT_PB2_X.md`, `experiments/PINCE/PB/x_complex.py`, and `experiments/PINCE/PB/x_complex_*`
- **Verifier**: Gemini (independent model family; adversarial role per `AGENTS.md` Rule 2), isolated worktree `v2-pince-pb2`
- **Date**: 2026-12-29
- **Epistemic constraint**: Stage X is floating-point exploration (no Stage-B certificate); **no epistemic tier is promoted** (`AGENTS.md` Rule 3).

---

## Status Log

- `[INIT]` Report initialized (`pending`, with `Not verified` section) before running audits and recalculations.
- `[STEP 1 DONE]` Audited git history (`prereg/PINCE-PB2-X` -> `1b77fcd`), SHA-256 integrity, and all protocol deviations (`step1_prereg_audit.py`, `step1_prereg_audit_output.txt`).
- `[STEP 2 DONE]` Built independent exact-integer / smooth-orbit zero finder (`step2_independent_zeros.py`) and 256-bit FLINT Arb Krawczyk slice certifier (`step2b_arb_transverse_proof.py`); confirmed rank-2 transverse zeros of $F_N(\sigma, \phi)$ for NaCl at $\sigma = 1.85$ and up to the fold bifurcation $\sigma_C(200\,000) = 1.8510167$.
- `[STEP 3 DONE]` Completed Riesz smoothing order comparison ($k \in \{0, 1, 2, 3\}$), multi-$N$ truncation drift across $N \in \{25\text{k}, 50\text{k}, 100\text{k}, 200\text{k}, 400\text{k}, 800\text{k}\}$, $s = 3/2$ pole-bias analysis ($\phi_2 \neq 0$ vs $\phi_2 = 0$), minimal-conductor subset search, and full-window $[1.05, 2.40]$ $A_2$ negative control (`step3_smoothing_and_drift.py`, `step3b_a2_and_sparse.py`).
- `[STEP 4 DONE]` Derived and validated in 256-bit FLINT Arb the complex Hecke weight extension of `PB/pb_stageB.py` (`C-fourier`, `C-direct`, `C-deriv`, `C-mutant`) and three Stage-B complex-zero certificates (2D Interval-Krawczyk, 16-segment Centered Phase-Loop Winding Number, and Point-Only Newton–Kantorovich with analytic $D^2 F$ bound; `step4_stageB_complex_prototype.py`).

---

## 1. Preregistration & Protocol Deviations

Script and output: `experiments/PINCE/PB/V2_agy_PB2/step1_prereg_audit.py`, `experiments/PINCE/PB/V2_agy_PB2/step1_prereg_audit_output.txt`.

### 1.1 Git Ancestry and Chronology (`prereg/PINCE-PB2-X`)
**Confirmed: the tag `prereg/PINCE-PB2-X` strictly precedes `PB/x_complex.py`, `RESULT_PB2_X.md`, and every `x_complex_*` output in git history.**
- Annotated tag `prereg/PINCE-PB2-X` (`0b7a735`) points to commit `487d60b512b8fb4e08775e4c826c874a5e961828` (`2026-12-28 22:51:35 +0100`), which introduces only `experiments/PINCE/ADDENDUM_PB2_X_2026-12-28.md` and `ADDENDUM_PB2_X_2026-12-28.md.sha256` (`b635f3e715d6d3b95cffe2bd38c60a7e0dfd2d7ab91f55c0697b971220b36f0f`). At `487d60b`, zero `x_complex*` files and zero `RESULT_PB2_X*` files exist, and `ADDENDUM_PB2_X_2026-12-28.md` has zero diff through `HEAD` (`1b77fcd`).
- Subsequent commits touching PB2 files (all strict descendants of `487d60b`, verified across `git log --all`):
  1. `b0de565` (`2026-12-28 23:48:59 +0100`): adds `experiments/PINCE/PB/x_complex.py` (no outputs yet).
  2. `70b0611` (`2026-12-28 23:55:10 +0100`, 63m 35s after `487d60b`): adds `experiments/PINCE/RESULT_PB2_X.md`, `x_complex_{nacl,cscl,zns}_{100000,200000}.{json,output.txt}`, and `x_complex_a2_100000.json` (omitting `x_complex_a2_100000_output.txt`).
  3. `1b77fcd` (`2026-12-29 00:12:16 +0100`, `HEAD`): commit titled `PINCE-PB Hecke: V2 agy VR-26...` also patches `experiments/PINCE/PB/x_complex.py`, adds `x_complex_a2_100000_output.txt`, and commits an empty 0-byte `x_complex_a2_100000_lo1.05_output.txt`.

### 1.2 Protocol Deviations Found
Every deviation from `ADDENDUM_PB2_X_2026-12-28.md` (and `PREREG_PINCE.md` / `AGENTS.md`) is cataloged with severity, `file:line`, and evidence in **Findings `PB2-F1`..`PB2-F5`** below:
1. **`A2` window & missing $N = 200\,000$ (`PB2-F1`, `MEDIUM`)**: `A2` was run only on `[1.75, 2.40]` and only at $N = 100\,000$, omitting `[1.05, 1.75)` (`ADDENDUM_PB2_X_2026-12-28.md:27` requires $\sigma \ge 1.05$, where truncation errors are largest) and omitting $N = 200\,000$ (`line 18`). Disclosed in `RESULT_PB2_X.md:23-24` and verified clean by our own full-window `[1.05, 2.40]` runs in §3.2.
2. **Post-result patch to `x_complex.py`, 0-byte `lo1.05` artifact, and hardcoded `[1.75, 2.40]` print (`PB2-F2`, `MINOR`)**: `1b77fcd` patched `x_complex.py:58-79` without noting PB2 in the commit message, added a 0-byte `x_complex_a2_100000_lo1.05_output.txt` (`SHA256SUMS:2943`) with no `_lo1.05.json`, and left `no zero found on [1.75, 2.40]` hardcoded at `x_complex.py:68`.
3. **Undisclosed early-stopping rule (`sig > last + 0.03: break`) and path-dependent warm start (`PB2-F3`, `MINOR`)**: `x_complex.py:63` aborts the grid scan after 4 consecutive zero-free steps above `last`, and `x_complex.py:42` prepends `[warm]` as a 66th start.
4. **Smoothed vs unsmoothed $|F|_{\text{ref}}$ (`PB2-F4`, `MINOR`)**: `ADDENDUM_PB2_X_2026-12-28.md:16` writes $|F|_{\text{ref}} = \sum |b(n)| n^{-\sigma}$, whereas `x_complex.py:25,41` sums $|b(n)|(1 - n/N)^2 n^{-\sigma}$ (strictly tighter threshold).
5. **Torus cutoff vs `PREREG_PINCE.md:64`, $\sigma_R(200\text{k})$ table comparison, $p=19$ tangential drift attribution, and `:.4f` lo/hi print collision (`PB2-F5`, `MINOR`)**: detailed below.

---

## 2. Independent Zero Search & Transversality for NaCl ($\sigma \ge 1.85$)

Scripts and outputs:
- `experiments/PINCE/PB/V2_agy_PB2/step2_independent_zeros.py`, `step2_independent_zeros_output.txt`, `step2_independent_zeros.json`
- `experiments/PINCE/PB/V2_agy_PB2/step2b_arb_transverse_proof.py`, `step2b_arb_transverse_proof_output.txt`, `step2b_arb_transverse_proof.json`

### 2.1 Independent Architecture (Zero Shared Code)
- **Exact integer $r_3(n)$ and $b(n)$**: Built in exact `int64` via 2D sum-of-squares `bincount` + 1D convolution (`0.29 s` for $N = 200\,000$, zero float FFT).
- **Exact 37-smooth cofactor grouping**: Factoring $n = s \cdot m$ ($s$ 37-smooth, $\gcd(m, \prod_{p \le 37} p) = 1 \implies \chi_\phi(m) = 1$) compresses $166\,670$ nonzero NaCl terms into $8\,637$ exact smooth orbits ($19.30\times$ compression). Verified against ungrouped brute-force summation (`max rel diff = 4.34e-15`) and central finite-difference Jacobians (`max rel diff = 4.51e-11`).
- **Root-finder & fold climber**: Damped Levenberg–Marquardt (`(J J^T + \lambda I)^{-1}`) + exact $2 \times 2$ Newton slice polishing, paired with analytical second-derivative ascent of $\log\det(J J^T) = \log(s_1^2 s_2^2)$ along $\ker(J)$ during tangent predictor-corrector continuation in $\sigma$. Under the 240-second single-command cap, we ran 128 blind random starts (`seed = 314159265`, no real warm start, no producer seed; `78.13 s` total).

### 2.2 Confirmation of $\sigma_C \ge 1.85$ and Rank-2 Transversality
**Confirmed: $F_N(\sigma, \phi)$ for NaCl has genuine, strongly transverse rank-2 zeros at $\sigma = 1.85$ for both $N = 200\,000$ and $N = 100\,000$, and reaches $\sigma_C(200\,000) = 1.8510167$ and $\sigma_C(100\,000) = 1.8509050$.**

1. **From the rounded phases printed in `PB/x_complex_nacl_200000_output.txt` (Start a, $\sigma = 1.85, N = 200\,000$):**
   - Initial residual at 3-decimal printed phases: $|F_N(1.85, \phi_{\text{txt}})| = 8.597 \times 10^{-3} = 4.016 \times 10^{-4} |F|_{\text{ref,sm}}$.
   - Polished zero $\phi^*_a$: $|F_N(1.85, \phi^*_a)| = 1.797 \times 10^{-15} = 8.395 \times 10^{-17} |F|_{\text{ref,sm}} = 8.311 \times 10^{-17} |F|_{\text{ref,unsm}}$ (ungrouped brute-force check: $3.594 \times 10^{-14}$).
   - Phases $\phi^*_a / \pi$: `2:+0.012914 3:-0.573156 5:+0.959793 7:-0.132837 11:-0.973909 13:+0.045068 17:-0.993701 19:-0.305690 23:-0.376923 29:+0.935535 31:-0.075063 37:+0.012593`.
   - **Jacobian rank 2**: $J(\phi^*_a) \in \mathbb{R}^{2 \times 12}$ has singular values **$s_1 = 5.723777$, $s_2 = 0.145183$** ($\kappa = 39.42$), best $2 \times 2$ minor on primes $(2, 5)$ with $\det J_{\{2,5\}} = +0.609475$.

2. **From independent blind search (Start b, 128 uniform random starts, seed `314159265`, $\sigma = 1.85, N = 200\,000$):**
   - **2 / 128** blind starts converged to genuine zeros ($|F_N| \le 10^{-14} |F|_{\text{ref}}$), at $L^2$ torus separation $4.5459\text{ rad}$ (hitting the conjugate component $-\phi$ of the 10D zero manifold).
   - Best blind zero $\phi^*_b$: $|F_N(1.85, \phi^*_b)| = 2.626 \times 10^{-15} = 1.227 \times 10^{-16} |F|_{\text{ref,sm}}$, **$s_1 = 5.678409$, $s_2 = 0.025096$** ($\kappa = 226.27$, rank 2), best $2 \times 2$ minor on primes $(2, 29)$ with $\det J_{\{2,29\}} = +0.098615$.
   - At $N = 100\,000$, $\sigma = 1.85$, blind search likewise finds a rank-2 zero (`|F|/|F|_ref = 8.67e-16`, $s_1 = 5.57273$, $s_2 = 0.02184$).

3. **256-bit FLINT Arb Interval-Krawczyk Proof of Exact Finite-$N$ Transversality (`step2b_arb_transverse_proof.py`):**
   - Freezing 10 phases at exact rationalized midpoints and running the 2D interval Krawczyk operator on $X = x_0 + [-10^{-10}, 10^{-10}]^2$ in 256-bit Arb proves existence and local uniqueness of an **exact mathematical root** $F_{200000}(\sigma, \phi^*) = 0$ with $\operatorname{rank} J(\phi^*) = 2$:
     - $\sigma = 1.85$ (Start a, slice $(2, 5)$): contraction ratio $2.22 \times 10^{-8}$, $\det J_{\{2,5\}}(X) \subseteq [0.60947503 \pm 4.82 \times 10^{-9}]$.
     - $\sigma = 1.85$ (Blind Start b, slice $(2, 29)$): contraction ratio $1.04 \times 10^{-7}$, $\det J_{\{2,29\}}(X) \subseteq [0.098614544 \pm 9.07 \times 10^{-10}]$.
     - $\sigma = 1.850967 > 1.85$ (near fold top, slice $(2, 5)$): contraction ratio $7.91 \times 10^{-8}$, $\det J_{\{2,5\}}(X) \subseteq [0.17162103 \pm 5.07 \times 10^{-9}]$.

4. **Maximum Reachable $\sigma_C(N)$, Fold Bifurcation, and Torus Dimension $K$:**
   - Both Start (a) and blind Start (b) climb to the **exact same fold apex** $\sigma_{\max}(200\,000) = \mathbf{1.8510167}$ (producer $\ge 1.8510156$) and $\sigma_{\max}(100\,000) = \mathbf{1.8509050}$ (producer $\ge 1.8508594$); CsCl gives $2.1347841$ (producer $\ge 2.1347656$) and ZnS gives $1.9967092$ (producer $\ge 1.9966406$).
   - Along the manifold-centered climb, $s_2(\sigma)$ collapses as $\sqrt{\sigma_{\max} - \sigma}$ ($0.1366$ at $1.8500 \to 0.1052$ at $1.8505 \to 0.0335$ at $1.850967 \to 0.0069$ at $1.8510 \to 0.00104$ at $1.8510167$; $5.57 \times 10^{-4}$ at producer's JSON point), proving $1.8510168\dots$ is a true saddle-node / fold extremum. Post-fold probes at $\sigma \in \{1.853, 1.856, 1.865, 1.890, 1.930\}$ returned `0/64` zeros (`min |F|/|F|_ref >= 3.1e-3`).
   - Across torus prime counts $K$ (NaCl $N = 200\,000$): $K = 10$ ($p \le 29$, original `PREREG_PINCE.md:64`) already reaches **$\mathbf{1.8507935 \ge 1.85}$**; $K = 12$ ($p \le 37$) reaches **$1.8510167$**; $K = 14$ ($p \le 43$, adding $r_3(41) = 48, r_3(43) = 12$) jumps to **$\mathbf{1.8709193}$** ($+0.0199$ above $1.85$).

---

## 3. Soundness of Stage-X Reading, Riesz Smoothing, and Truncation Drift

Scripts and outputs:
- `experiments/PINCE/PB/V2_agy_PB2/step3_smoothing_and_drift.py`, `step3_smoothing_and_drift_output.txt`, `step3_smoothing_and_drift.json`
- `experiments/PINCE/PB/V2_agy_PB2/step3b_a2_and_sparse.py`, `step3b_a2_and_sparse_output.txt`, `step3b_a2_and_sparse.json`

### 3.1 Zero Movement Across $N = 50\,000,\; 100\,000,\; 200\,000$ (and $25\,000 \dots 800\,000$)
Because $\mathcal{M}_{1.85}(N) = F_N(1.85, \cdot)^{-1}(0) \subset \mathbb{T}^{12}$ is 10-dimensional, we measure zero drift via (i) fold extremum $\Delta \sigma_C(N)$, (ii) displacement of the isolated root on the fixed transverse $(2, 5)$ 2-prime slice, (iii) minimum-norm normal distance $\operatorname{dist}_{L^2}(\phi^*_{N_1}, \mathcal{M}_{1.85}(N_2))$ in $\mathbb{T}^{12}$, and (iv) centered apex phase shift:

| Transition $N_1 \to N_2$ | $\Delta \sigma_C = \sigma_C(N_2) - \sigma_C(N_1)$ | Fixed $(2,5)$-slice shift at $\sigma = 1.85$ | Fixed $(2,5)$-slice shift at $\sigma = 1.848$ | 12D manifold normal dist at $\sigma = 1.85$ | Centered apex $\max_p |\Delta \phi_p|/\pi$ |
|---|---|---|---|---|---|
| $50\,000 \to 100\,000$ | **$+0.0001880$** ($1.8507170 \to 1.8509050$) | $1.578 \times 10^{-2}\text{ rad}$ ($0.00502\,\pi$) | $7.078 \times 10^{-3}\text{ rad}$ | $1.049 \times 10^{-2}\text{ rad}$ | $0.0045$ ($p=19$) |
| $100\,000 \to 200\,000$ | **$+0.0001117$** ($1.8509050 \to 1.8510167$) | $7.732 \times 10^{-3}\text{ rad}$ ($0.00246\,\pi$) | $3.942 \times 10^{-3}\text{ rad}$ | $5.607 \times 10^{-3}\text{ rad}$ | $0.0030$ ($p=19$) |
| $50\,000 \to 200\,000$ | **$+0.0002997$** ($1.8507170 \to 1.8510167$) | $2.351 \times 10^{-2}\text{ rad}$ ($0.00748\,\pi$) | $1.102 \times 10^{-2}\text{ rad}$ | $1.610 \times 10^{-2}\text{ rad}$ | $0.0075$ ($p=19$) |
| $200\,000 \to 400\,000$ | **$+0.0000668$** ($1.8510167 \to 1.8510835$) | $4.170 \times 10^{-3}\text{ rad}$ ($0.00133\,\pi$) | $2.221 \times 10^{-3}\text{ rad}$ | $3.132 \times 10^{-3}\text{ rad}$ | $0.0033$ ($p=19$) |
| $400\,000 \to 800\,000$ | **$+0.0000398$** ($1.8510835 \to 1.8511233$) | $2.300 \times 10^{-3}\text{ rad}$ ($0.00073\,\pi$) | $1.230 \times 10^{-3}\text{ rad}$ | $1.759 \times 10^{-3}\text{ rad}$ | $0.0018$ ($p=23$) |

### 3.2 Riesz Smoothing, $s = 3/2$ Pole Bias, $A_2$ `[1.05, 2.40]` Control, and Stage-X Soundness
1. **Why Riesz smoothing leaves a slow tail when $\phi_2 \neq 0$, and why it does NOT fabricate the NaCl zero:**
   - Mellin inversion gives $F_N^{(2)}(\sigma, \phi) = \frac{1}{2\pi i}\int F_\chi(\sigma+z)\frac{2 N^z}{z(z+1)(z+2)}\,dz$. When $\phi_2 \neq 0 \pmod{2\pi}$, the 2-adic mean density of $(-1)^{|x|^2} e^{i\phi_2 v_2(|x|^2)}$ on $\mathbb{Z}^3$ is $M_2(\phi_2) = \frac{(e^{i\phi_2}-1)(3+e^{i\phi_2})}{8 - e^{2i\phi_2}} \neq 0$, creating a simple pole of $F_\chi(s)$ at $s = 3/2$ and a residual power-law tail ($\propto N^{3/2-\sigma}$ in $F_N$; empirically $O(N^{-0.747})$, doubling ratio $r \approx 0.596$, in $\sigma_C(N)$ along the fold where $\phi_2 \approx +0.019\pi$ is tiny).
   - However, across **all four Riesz orders $k \in \{0\text{ (unsmoothed)}, 1, 2, 3\}$** and all $N \in \{50\text{k}, 100\text{k}, 200\text{k}, 400\text{k}, 800\text{k}\}$, $\sigma_C^{(k)}(N) > 1.8505$ and increases **monotonically** with $N$ toward the **same Richardson limit $\sigma_C(\infty) \approx 1.851182 \pm 0.000006 > 1.85$** ($k=0: 1.851096 \to 1.851175$; $k=1: 1.850889 \to 1.851145$; $k=2: 1.850717 \to 1.851123$; $k=3: 1.850561 \to 1.851104$). Riesz smoothing slightly **depresses** $\sigma_C(N)$ from below rather than creating a false zero above $1.85$.
2. **Full-window $[1.05, 2.40]$ $A_2$ negative control (`step3b_a2_and_sparse.py`):**
   - Running 16 starts (`phi_real = 0` + first 15 starts of protocol seed `20261228`; reduced from 65 to stay under 240s) across all 136 grid points of $[1.05, 2.40]$ finds **`0` zeros** for Riesz $k = 2$ at $N = 50\,000, 100\,000, 200\,000$ and unsmoothed $k = 0$ at $N = 100\,000$, with $\min |F_N|/|F|_{\text{ref}} \in [0.116, 0.122]$ (attained at $\sigma = 1.05$, 11 orders of magnitude above $10^{-12}$).
3. **Stage-X reading soundness**: **Sound.** `RESULT_PB2_X.md` follows the frozen §3 rule accurately, keeps PB2 undecided pending Stage B, and discloses the $A_2$ window gap.

---

## 4. Concrete Stage-B Certificate Proposal ($\sigma \ge 1.85$)

Prototype script & output (256-bit FLINT Arb): `experiments/PINCE/PB/V2_agy_PB2/step4_stageB_complex_prototype.py`, `step4_stageB_complex_prototype_output.txt`, `step4_stageB_complex_prototype.json`.

### 4.1 Critical Structural Prerequisite: Conductor $q$ and the $p = 2$ Pole Choice
Directly plugging all 12 primes $P = \{2, 3, \dots, 37\}$ into `PB/pb_stageB.py` fails for **two independent reasons**:
1. **Conductor blow-up**: $q_{\text{odd}} = \prod_{3 \le p \le 37} p = 3\,710\,162\,383\,485 \approx 3.71 \times 10^{12}$ ($4.56 \times 10^7\times$ `B1`'s $q = 81\,345$, i.e. $\sim 10^4$ core-years).
2. **Odd-only cap below $37$ vs $p = 2$ pole**: On odd primes $\le 37$ alone ($\phi_2 = 0$), $\sigma_C(\text{NaCl})$ caps at **$1.84535 < 1.85$** (§3). Keeping $p \le 37$ forces $2 \in T$ ($\phi_2 \neq 0$), which (a) requires at least 9 primes $T = \{2,3,5,7,11,17,19,23,29\}$ ($\sigma_C = 1.85074$, effective modulus $4q_{\text{odd}} = 995\,337\,420$) and (b) creates an **$s = 3/2$ pole** ($M_2(\phi_2) \neq 0$), requiring `pb_stageB2.py`'s mod-$4q$ 2-adic reduction ($c_2 = \pi/(64q^2)$ and polar subtraction $+C t_0^{s-3/2}/(s-3/2)$) rather than `pb_stageB.py`!
3. **Recommended Stage-B target (`2 not in T`, pure odd primes with $p = 41$)**:
   Choose the **6 odd primes $T^* = \{3, 5, 11, 17, 29, 41\}$** (`B1` $\cup \{41\}$, $2 \notin T^*$). Then:
   - $\sigma_C(200\,000) = \mathbf{1.860853}$ (giving a comfortable $+0.0108$ margin above $1.85$, e.g. certify at fixed real $\sigma_0 = \mathbf{1.855} \ge 1.85$ where the zero is deeply transverse!),
   - $2 \notin T^* \implies$ **zero pole at $s = 3/2$** (for every $a \bmod q$, the 1D NaCl Gauss sum $\sum_{r=0}^{2q-1}(-1)^r e^{2\pi i a r^2/q} = 0$ cancels pairwise via $r \leftrightarrow r + q$ for odd $q$, **regardless of complex $\widehat{W}(a)$**!), and
   - Conductor $q = 3 \cdot 5 \cdot 11 \cdot 17 \cdot 29 \cdot 41 = \mathbf{3\,335\,145}$ ($\approx 41\times$ `B1`; **one single cached theta pass** takes $\sim 60$ core-hours in Python-Flint or $\sim 2$ core-hours in Rust/C Arb, under the 72 core-hour gate).

### 4.2 Exact Complex Hecke Weight Extension & Caching of $\phi$-Independent Theta Integrals
1. **Complex Hecke local factor (`pb_stageB.py:64-68`)**: For odd prime $p \in T$, $x = p^{-2s}$, and complex twist $z_p = e^{i\phi_p} \in S^1$, iterating the Shimura–Hecke $T(p^2)$ recurrence (`HECKE.md` §2–3) on even and odd $v_p(n)$ families yields the periodic mod-$p$ weight $\ell_p(r; s, z_p) = N_p(r; s, z_p) / D_p(s, z_p)$:
   $$D_p(s, z_p) = (1 - z_p^2 x)(1 - p z_p^2 x), \qquad N_p(r; s, z_p) = \bigl(1 - z_p x(p + 1 - p x)\bigr) + (z_p - 1)[r \equiv 0] + x z_p (1 - z_p)\left(\frac{-r}{p}\right),$$
   with exact analytical phase derivative $\ell'_p(r; s, e^{i\phi_p}) = \frac{\partial \ell_p}{\partial \phi_p} = i z_p \frac{D_p \partial_z N_p - N_p \partial_z D_p}{D_p^2}$ (where $|D_p| \ge (1 - p^{-3})(1 - p^{-2}) > 0.855$ for $\sigma > 3/2$). Verified in 256-bit Arb at $s = 3.5$ against direct Dirichlet summation (`|F_TM - F_dir| = 2.67e-13`, `|dF_TM - dF_dir| = 9.17e-13`; naive real-$D$ mutant fails by `1.72e-2`).
2. **Single-pass $\Psi_a(\sigma_0)$ caching**: In `pb_stageB.py:173-180`, the expensive dual integrals $\Psi_a(\sigma_0) = \sum_{\text{GL nodes } k} h w_k u_k^{-\sigma_0 - 1} \Phi_a(1/u_k)$ ($a = 0, \dots, q-1$) and direct incomplete-Gamma factors $b(n)(\pi n)^{-\sigma_0}\Gamma(\sigma_0, \pi n t_0)$ ($n \le N$) **do not depend on $\phi$ at all**. Computing and storing $(\Psi_a)_{a=0}^{q-1}$ **once** reduces every subsequent point or interval evaluation of $F_\chi(\sigma_0, \phi)$ and $\partial_{\phi_p} F_\chi(\sigma_0, \phi)$ to an $O(q)$ dot product $\sum_{a=0}^{q-1} \widehat{W}(a; \phi) \Psi_a(\sigma_0)$.

### 4.3 Concrete Certificate Specification & Bounds Needed from `PB/pb_stageB.py`
Fix exact rational $\sigma_0 = 1.855 > 3/2$ (so $\operatorname{Im} s = 0$, `phase = 1`), freeze 4 of the 6 phases in $T^*$ at exact rationalized values $\phi_p^0$, and define $G(\phi_{p_1}, \phi_{p_2}) = (\operatorname{Re} F_{\chi(\phi)}(\sigma_0), \operatorname{Im} F_{\chi(\phi)}(\sigma_0)) : \mathbb{R}^2 \to \mathbb{R}^2$ on a transverse 2-prime slice $(p_1, p_2)$ around $x_0 = (\phi_{p_1}^0, \phi_{p_2}^0)$. Once $G(x^*) = (0, 0)$ is certified, Righetti Theorem B (`PB/literature.md`) immediately yields $\sigma^*(Z_{\text{NaCl}}) \ge \sigma_0 = 1.855 \ge 1.85$.

We compare and prototype **three rigorous Arb certificates** (noting two vital subtleties proved by `step4_stageB_complex_prototype.py`):
- **Subtlety 1 (Non-holomorphicity in $\phi$)**: $(\phi_{p_1}, \phi_{p_2}) \mapsto F_{\chi(\phi)}(\sigma_0)$ is real-analytic $\mathbb{R}^2 \to \mathbb{R}^2$, **not** $\mathbb{C}$-holomorphic in $\phi_{p_1} + i\phi_{p_2}$. Thus a phase-torus loop winding number certifies a root via **2D topological Brouwer degree** ($\deg(G, X, 0) = \pm 1 \neq 0$ from continuity + $0 \notin G(\partial X)$), not Cauchy's holomorphic argument principle. *(Alternative holomorphic option: freeze all 6 phases $\phi^*$ and apply 1D complex Rouché / Cauchy argument principle in $s \in D(\sigma_0, r) \subset \{\operatorname{Re} s \ge 1.85\}$ as in `data/zeros/check_table.py`, paying `phase = exp(|Im s| pi / 2) <= exp(r pi / 2)` in `QERR`.)*
- **Subtlety 2 ($a \bmod q$ interval-cancellation inflation)**: Evaluating $\sum_{a=0}^{q-1} \widehat{W}(a; \Gamma_j) \Psi_a$ directly on an uncentered phase interval $\Gamma_j$ inflates the radius by $\sum_a |\Psi_a|\operatorname{rad}(\widehat{W}(a; \Gamma_j))$ (already `1.42e-5 >> r = 1e-6` at $q = 165$, swallowing $0$!).

| Certificate on $X = x_0 + [-r, r]^2$ | Verification Inequality in Arb | Bounds Required from `PB/pb_stageB.py` | Prototype Result ($q=165, \sigma_0=1.70$) |
|---|---|---|---|
| **Cert C (Recommended for $q = 3.34\times 10^6$): Point-Only Newton–Kantorovich** | Evaluate $G(x_0), DG(x_0)$ at **zero-radius point $x_0$ only**; $\beta \ge \|DG(x_0)^{-1}\|_2$, $\eta \ge \|DG(x_0)^{-1} G(x_0)\|_2$, $L = 2\sqrt{2} H_{\max}$; verify **$h = \beta L \eta \le \frac{1}{2}$** | 1) Point bounds `Wmax`, `SAW`, `TAIL_D`, `TAIL_U`, `QERR` of `pb_stageB.py` (using complex modulus `abs(v)`) for $W$ and $\partial_{\phi_{p_1}} W, \partial_{\phi_{p_2}} W$ (replacing $(W_{\max}, \text{SAW})$ by $(W_{\max}^{(k)}, \text{SAW}^{(k)})$);<br>2) Elementary $q$-free direct Dirichlet bound $H_{\max} = \frac{1}{(\log p_{\min})^2}\sum_{m \ge 1} 26 m^{2 - 2\sigma_0}(\log(3m^2))^2 \ge \sup_{\mathbb{T}^{|T|}} |\partial^2_{\phi_i \phi_j} F_\chi(\sigma_0, \phi)|$. **Zero interval wrapping at any $q$!** | `CERTIFIED` (`h = 4.13e-28 <= 0.5`, root radius `<= 1.73e-32 rad`) |
| **Cert A: 2D Interval Krawczyk** | $R = \operatorname{mid}(DG(x_0)^{-1})$, $K(X) - x_0 = -R G(x_0) + (I - R\,DG(X))[-r,r]^2$; verify **$\|K(X)-x_0\|_\infty < r$** and $0 \notin \det DG(X)$ | Point bounds for $G(x_0)$ + interval box bounds $(W_{\max}^{(k)}(X), \text{SAW}^{(k)}(X))$ in `TAIL_D`, `TAIL_U`, `QERR` for $DG(X)$ (requires $r \sum_a |\Psi_a| \ll 1$) | `CERTIFIED` (`r = 1e-6`, `max|K-x0| = 6.43e-10 < r`, `det J = [0.558 +/- 5.9e-4]`, `0.01 s`) |
| **Cert B: Centered Phase-Loop Winding (Brouwer Degree)** | Split $\partial X$ into $4M$ segments $\Gamma_j$ (midpoint $m_j$); enclose $V_j = F(m_j) + \partial_{\phi_{\text{tan}}} F(\Gamma_j)(\Gamma_j - m_j)$; verify $0 \notin V_j$, $V_j / F(\text{start}_j) \cap (-\infty, 0] = \emptyset$, and $\bigl|\bigl|\frac{1}{2\pi}\sum_j \arg\frac{F(\text{end}_j)}{F(\text{start}_j)}\bigr| - 1\bigr| < 10^{-2}$ | Point bounds for $F(m_j), F(\text{endpoints})$ + 1D segment interval bounds $(W_{\max}^{(k)}(\Gamma_j), \text{SAW}^{(k)}(\Gamma_j))$ in `TAIL_D`, `TAIL_U`, `QERR` for $\partial_{\phi_{\text{tan}}} F(\Gamma_j)$ | `CERTIFIED` (`16` segs, `winding = [1.00000000000000 +/- 3e-20]`, `0.29 s`; naive uncentered fails!) |

---

## Findings

### PB2-F1 — `[MEDIUM]` Negative control $A_2$ omitted the frozen low-$\sigma$ window $[1.05, 1.75)$ and $N = 200\,000$
- **Location**: `experiments/PINCE/PB/x_complex.py:58,68` and `experiments/PINCE/RESULT_PB2_X.md:16,23-24` (vs `experiments/PINCE/ADDENDUM_PB2_X_2026-12-28.md:18,27-28`)
- **Evidence**: Frozen protocol §4 requires testing $A_2$ on $\sigma \ge 1.05$ ("Un seul zéro trouvé signale que le détecteur voit des artefacts de troncature, et invalide la lecture de §3") and §2 specifies $N \in \{100\,000, 200\,000\}$. In `70b0611`, `x_complex.py` scanned only `[1.75, 2.40]` at $N = 100\,000$ (disclosed in `RESULT_PB2_X.md:23-24`). Our independent full-window `[1.05, 2.40]` runs at $N = 50\text{k}, 100\text{k}, 200\text{k}$ (`step3b_a2_and_sparse_output.txt`) find `0` zeros with $\min |F_N|/|F|_{\text{ref}} \ge 0.116$ at $\sigma = 1.05$, confirming no invalidation occurs.

### PB2-F2 — `[MINOR]` Undisclosed post-result edit to `x_complex.py`, empty 0-byte `x_complex_a2_100000_lo1.05_output.txt`, and hardcoded `[1.75, 2.40]` output string
- **Location**: `experiments/PINCE/PB/x_complex_a2_100000_lo1.05_output.txt:1`, `experiments/PINCE/PB/x_complex.py:58-79`, `SHA256SUMS:2943`
- **Evidence**: Commit `1b77fcd` (commit message mentioning only `PINCE-PB Hecke` / `VR-26`) patched `x_complex.py` to read `LO = float(sys.argv[3])` and committed an empty 0-byte file `x_complex_a2_100000_lo1.05_output.txt` (SHA-256 `e3b0c442...`, no matching `_lo1.05.json`). Moreover, `x_complex.py:68` still prints hardcoded `no zero found on [1.75, 2.40]` even when `LO != 1.75`.

### PB2-F3 — `[MINOR]` Undisclosed early-stopping rule (`sig > last + 0.03: break`) and path-dependent warm-start
- **Location**: `experiments/PINCE/PB/x_complex.py:42,63` (vs `experiments/PINCE/ADDENDUM_PB2_X_2026-12-28.md:15-18`)
- **Evidence**: `x_complex.py:63` breaks out of the `[LO, 2.40]` grid loop after 4 consecutive zero-free steps above `last`, and `x_complex.py:42` prepends `[warm]` as a 66th start. Our post-fold blind probes (`step2_independent_zeros_output.txt`) confirm no higher NaCl branch was missed above `1.8510`, though on `A2` (`LO = 1.05`) any isolated false zero would halt scanning above `last + 0.03`.

### PB2-F4 — `[MINOR]` Riesz-smoothed $|F|_{\text{ref}}$ in code vs unsmoothed $|F|_{\text{ref}}$ in protocol text
- **Location**: `experiments/PINCE/PB/x_complex.py:25,41` (vs `experiments/PINCE/ADDENDUM_PB2_X_2026-12-28.md:16-17`)
- **Evidence**: Protocol §2 writes $|F|_{\text{ref}} = \sum |b(n)| n^{-\sigma}$, whereas `x_complex.py:41` sums $|b(n)|(1 - n/N)^2 n^{-\sigma}$. Since $(1 - n/N)^2 < 1$, the code applies a strictly tighter zero tolerance (`8.40e-17` vs `8.31e-17` on our refined $\sigma = 1.85$ root).

### PB2-F5 — `[MINOR]` Reporting and diagnostic nuances (`PREREG_PINCE` 10-prime vs 12-prime cutoff, $\sigma_R(200\text{k})$ column, tangential $p=19$ drift, and `:.4f` bracket formatting)
- **Location**: `experiments/PINCE/ADDENDUM_PB2_X_2026-12-28.md:10` (vs `experiments/PINCE/PREREG_PINCE.md:64`, `AGENTS.md:45`), `experiments/PINCE/RESULT_PB2_X.md:13,18,20,26`, `experiments/PINCE/PB/x_complex.py:76`
- **Evidence**:
  - `PREREG_PINCE.md:64` specified primes $p \le 29$ (10 primes) vs 12 primes ($p \le 37$) in `ADDENDUM_PB2_X` (our $K=10$ check gives $\sigma_C(200\text{k}) = 1.8507935 \ge 1.85$, so the verdict is robust), and preregistration is stored in `experiments/PINCE/ADDENDUM_PB2_X_2026-12-28.md` rather than `program.md` (`AGENTS.md:45`).
  - `RESULT_PB2_X.md:13,26` compares both $N$ against $\sigma_R(200\,000)$ only (using `x_scan` drifts for $\sigma_R(100\,000)$ leaves all $\sigma_C - \sigma_R \ge 0.0065 > 0.005$).
  - `RESULT_PB2_X.md:18` notes a $0.05\pi$ shift at $p = 19$ between $N = 100\text{k}$ and $200\text{k}$; manifold-centering (`step3_smoothing_and_drift_output.txt`) shows the true normal zero-manifold shift is only $0.0018\pi$ ($0.0030\pi$ at the centered apex), the rest being tangential drift along $\ker(J)$.
  - `x_complex.py:76` formats both `lo` and `hi` to 4 decimal places, printing `sigma_C >= 1.8509 (no zero found at 1.8509)` in `x_complex_nacl_100000_output.txt:1` (and similarly in `x_complex_cscl_200000_output.txt:1`).

---

## Commands Executed

```bash
timeout 240 python3 -I experiments/PINCE/PB/V2_agy_PB2/step1_prereg_audit.py | tee experiments/PINCE/PB/V2_agy_PB2/step1_prereg_audit_output.txt
timeout 240 taskset -c 2,3 nice -n 19 bash -o pipefail -c 'python3 -I -u experiments/PINCE/PB/V2_agy_PB2/step2_independent_zeros.py | tee experiments/PINCE/PB/V2_agy_PB2/step2_independent_zeros_output.txt'
timeout 240 taskset -c 2,3 nice -n 19 bash -o pipefail -c '$ARB_PYTHON -I -u experiments/PINCE/PB/V2_agy_PB2/step2b_arb_transverse_proof.py | tee experiments/PINCE/PB/V2_agy_PB2/step2b_arb_transverse_proof_output.txt'
timeout 240 taskset -c 2,3 nice -n 19 bash -o pipefail -c 'python3 -I -u experiments/PINCE/PB/V2_agy_PB2/step3_smoothing_and_drift.py | tee experiments/PINCE/PB/V2_agy_PB2/step3_smoothing_and_drift_output.txt'
timeout 240 taskset -c 2,3 nice -n 19 bash -o pipefail -c 'python3 -I -u experiments/PINCE/PB/V2_agy_PB2/step3b_a2_and_sparse.py | tee experiments/PINCE/PB/V2_agy_PB2/step3b_a2_and_sparse_output.txt'
timeout 240 taskset -c 2,3 nice -n 19 bash -o pipefail -c '$ARB_PYTHON -I -u experiments/PINCE/PB/V2_agy_PB2/step4_stageB_complex_prototype.py | tee experiments/PINCE/PB/V2_agy_PB2/step4_stageB_complex_prototype_output.txt'
```

---

## Not verified

- **Full-conductor Stage-B Arb certification of NaCl at $\sigma \ge 1.85$** (e.g., on $T^* = \{3, 5, 11, 17, 29, 41\}$, $q = 3\,335\,145$, at $\sigma_0 = 1.855$): requires $\sim 60$ core-hours in Python-Flint (or $\sim 2$ core-hours in Rust/C Arb), outside the 240-second single-command verification limit; validated instead via our 256-bit Arb prototype on NaCl $T = \{3, 5, 11\}$ ($q = 165$) at $\sigma_0 = 1.70$ (`10.82 s`).
- **65-start replay of $A_2$ on $[1.05, 1.75)$**: we used 16 starts (`phi_real = 0` + first 15 starts of protocol seed `20261228`) across all 136 grid points of $[1.05, 2.40]$ to stay within the 240-second command cap (`min |F|/|F|_ref >= 0.116` shows no start comes within 11 orders of magnitude of a zero).
- **Byte-for-byte replay of `PB/x_complex.py nacl 200000`** (~27 min single-core runtime exceeds the 240-second hard cap; verified instead with our independent exact-integer smooth-orbit solver in `78.13 s` plus direct audit of the committed JSON coordinates).
- **Global optimality of $\sigma_C(N)$ over $\mathbb{T}^{12}$**: multi-start local optimization provides rigorous lower bounds on $\sigma_C(N)$ (via our 256-bit Arb Krawczyk proofs on $F_{200000}$), not an exhaustive interval cover of $\mathbb{T}^{12}$ proving no higher disconnected component exists.
- **Imported analytic theorems for Stage B** (Righetti `arXiv:1601.05212` Theorem B and Lean formalization of `BohrBridge.Statement` / weight-$3/2$ Shimura–Hecke theory, out of scope for VR-27 Stage X).
