# Cross-Model Independent Verification Report — VR-24 (PINCE PB Stage B for ZnS)

- **Verifier:** Gemini (independent model family; adversarial role per `AGENTS.md` Rule 2; producer: Claude)
- **Date:** 2026-12-28
- **Commit under review:** `eec31cd` (`eec31cd3f7f23cd21d70b6de335392458ed95bf4`, diff against `a341014`)
- **Pre-registration tag:** `prereg/PINCE-PB-ZNS` (`707b44f6d1b8387e5859ec1c95ac428cb15d966d`)
- **Epistemic tier:** None promoted (per `AGENTS.md` Rule 3)

## Verdict

accept_with_notes

---

## Findings (Severity, `file:line`, Classification, Evidence)

*(Zero `MAJOR` findings, zero `MEDIUM` findings, and zero `(S)` soundness findings. All four items below are `MINOR` notes; the only checker finding `F3` is `(M)` metadata-only and matches the already-disclosed contract limits in `RESULT_PB_B.md` §10 and `RESULT_PB_ZNS.md` §3.)*

### F1 — `[MINOR]` Checksum sidecar file lacks filename column for `sha256sum -c`
- **Location:** `experiments/PINCE/ADDENDUM_PB_ZNS_2026-12-28.md.sha256:1`
- **Classification:** Documentation / checksum format (not a checker finding)
- **Evidence:** (`experiments/PINCE/PB/V2_agy_Z/step1_prereg_check_output.txt`)
  - `experiments/PINCE/ADDENDUM_PB_ZNS_2026-12-28.md.sha256:1` contains only the bare 64-hex digest `404b74341a3cbe7d8b5a119f71687f6880d8d28f2fc89de52757c39f77b2880a` without `<two spaces><path>` (unlike `experiments/PINCE/ADDENDUM_PB_B_2026-12-28.md.sha256:1`), so `sha256sum -c experiments/PINCE/ADDENDUM_PB_ZNS_2026-12-28.md.sha256` exits with `no properly formatted checksum lines found`. The digest itself matches `experiments/PINCE/ADDENDUM_PB_ZNS_2026-12-28.md` byte-for-byte, and `SHA256SUMS:2487` validates cleanly.

### F2 — `[MINOR]` $10^3$ finite-difference step miscount in `C-vac` log and `RESULT_PB_ZNS.md` (`1.9e-22` reported vs true `1.86e-19`, control still passes)
- **Location:** `experiments/PINCE/PB/B/Cvac_zns_output.txt:6` and `experiments/PINCE/RESULT_PB_ZNS.md:33` (referencing `experiments/PINCE/PB/B/Cvac_zns.json:16,38`)
- **Classification:** Control-log arithmetic / documentation (not a checker finding)
- **Evidence:** (`experiments/PINCE/PB/V2_agy_Z/step3_check_b_and_qexp.py`, `experiments/PINCE/PB/V2_agy_Z/step3_check_b_and_qexp_output.txt`)
  - In `experiments/PINCE/PB/B/Cvac_zns.json:16,38`, the two evaluated points are
    $s_0 = 1.7617316131617681290 + 12.304439467375193626 i$ and
    $s_1 = 1.7617316131617781290 + 12.304439467375193626 i$,
    which differ in the 14th decimal place: $h = s_1 - s_0 = 10^{-14}$ (not $h = 10^{-17}$ as written in `Cvac_zns_output.txt:6`).
  - Dividing $|Z(s_1) - Z(s_0)| \approx 7.8001414 \times 10^{-15}$ by $10^{-17}$ instead of $10^{-14}$ gave `|Z'| ~ 780.01` ($10^3\times$ too large; the true derivative is $|Z'(s_0)| = 0.78001414\dots$, matching `data/zeros/zns.json:18` `"abs_fprime": "[0.78001414 +/- 2.83e-9]"`) and understated the Newton step by $10^3$ (`1.8588e-22` in `Cvac_zns_output.txt:6` and `1,9·10⁻²²` in `RESULT_PB_ZNS.md:33` instead of the true $1.8588 \times 10^{-19}$).
  - Because $1.8588 \times 10^{-19} < 10^{-12}$, the pre-registered `C-vac` criterion (`ADDENDUM_PB_ZNS_2026-12-28.md:49`) still passes with 7 orders of magnitude of margin.

### F3 — `[MINOR]` `(M)` Inherited metadata-only checker limitations (`B4-F4`, `B6-F4`, and bound-only midpoint contract) persist on `zns` without affecting printed-hull soundness
- **Location:** `experiments/PINCE/PB/pb_check.py:21-22,133-142,182-259`
- **Classification:** Checker **(M)** metadata (already disclosed in `RESULT_PB_B.md:171-174` and `RESULT_PB_ZNS.md:43-45`)
- **Evidence:** (`experiments/PINCE/PB/V2_agy_Z/wrong_certs/wc_zns_8_combined_B4F4_B6F4_near_root.json`, `experiments/PINCE/PB/V2_agy_Z/step5_redteam_and_regression_output.txt`)
  - `pb_check.py` trusts declared `prec` and `C-fourier.max_abs_diff` (`lines 133-142`, `B4-F4`) and, in 4-argument CLI mode, applies only schema checks (`lines 148-171`) to unselected rows (`wc_zns_8` combines `prec = 4096`, `max_abs_diff = "0"`, and an unselected complex row at `s = 0.2 + 500i` with `Re s <= 3/2` and `QERR = "0"`). When the two selected bracket points carry honest ZnS evaluations, the printed outward hull `[1.63497935663047602088104574961564984, 1.65000000000000000000000000000000017]` still rigorously encloses the certified ZnS $T=\{11\}$ root $\sigma_0 \approx 1.6349793566304760208810457496157535$ (margin $+1.04 \times 10^{-31}$), confirming `(M)` only.
  - Conversely, relabelling `B2_cscl_7_11_19.json` as `"zns"` is **refused** (`wc_zns_7`), while relabelling `Z1_zns_7_11_19.json` as `"cscl"` is accepted because `pb_check.py` checks error bounds rather than `value_re` midpoints, exactly as disclosed in `RESULT_PB_ZNS.md:43-45`.

### F4 — `[MINOR]` Stale `--U` default formula in `pb_stageB.py` usage line
- **Location:** `experiments/PINCE/PB/pb_stageB.py:27`
- **Classification:** Documentation / docstring comment (not a checker finding)
- **Evidence:** `pb_stageB.py:27` still reads `--U=<float> (default 160*4q^2/pi)`, whereas `pb_stageB.py:25,211` uses `160 * 16 * q^2 / pi` (`160 / c'`) when `X == "zns"`.

---

## Step-by-Step Verification Details

### 1. Pre-registration (`prereg/PINCE-PB-ZNS`) and Addendum Integrity — PASS
- **Script & output:** `experiments/PINCE/PB/V2_agy_Z/step1_prereg_check.py`, `experiments/PINCE/PB/V2_agy_Z/step1_prereg_check_output.txt`.
- Annotated tag `prereg/PINCE-PB-ZNS` (`955fc34dcedf426171ead8c02512a44af044ce3a`) points to commit `707b44f6d1b8387e5859ec1c95ac428cb15d966d` (`2026-12-28 21:30:35 +0100`), whose parent is `a34101469fd211d5ba039672a972fb8f9b058bcb` (VR-23 close).
- Commit `707b44f` added only `experiments/PINCE/ADDENDUM_PB_ZNS_2026-12-28.md` and `.md.sha256`. At `707b44f`, zero Stage-B ZnS code changes or outputs existed in `experiments/PINCE/`; all 63 Stage-B ZnS files and edits were committed later in `eec31cd` (`2026-12-28 21:42:15 +0100`).
- `git diff prereg/PINCE-PB-ZNS eec31cd -- experiments/PINCE/ADDENDUM_PB_ZNS_2026-12-28.md experiments/PINCE/ADDENDUM_PB_ZNS_2026-12-28.md.sha256` is empty, and SHA-256 `404b74341a3cbe7d8b5a119f71687f6880d8d28f2fc89de52757c39f77b2880a` matches `.md.sha256` and `SHA256SUMS:2487` (`3,657/3,657` entries in `SHA256SUMS` pass).

### 2. From-Scratch Re-derivation of the ZnS `u`-Tail Bound and Complex `QERR` — PASS
- **Script & output:** `experiments/PINCE/PB/V2_agy_Z/step2_verify_bounds.py`, `experiments/PINCE/PB/V2_agy_Z/step2_verify_bounds_output.txt`.
- **Setup:** $\Phi_a(t) = \frac{1}{2}\bigl(\theta_3(\tau)^3 + \theta_4(\tau)^3 - \theta_2(\tau)^3\bigr)$ at $\tau = \frac{8a}{q} + \frac{4i}{z}$ ($\operatorname{Re} z > 0$, $t = 1/z$, $q = \prod_{p \in T} p$ odd; for `Z1`, $q = 7 \cdot 11 \cdot 19 = 1463$).
- **Does the $k = 0$ dual term of $\theta_4$ vanish for every $a$?** **Yes.**
  Writing $\theta_4(\tau) = \theta_3(\tau + 1) = \sum_{m \in \mathbb{Z}} e^{2\pi i M m^2/(2q)} e^{-4\pi m^2/z}$ with $M = 8a + q$, the $k = 0$ dual numerator is $G(M; 2q) = \sum_{r=0}^{2q-1} e^{2\pi i M r^2/(2q)}$. Pairing $r$ with $r + q$ ($0 \le r < q$) gives
  $$\frac{M(r+q)^2 - M r^2}{2q} = M r + \frac{M q}{2}.$$
  Since $q$ is odd, $M = 8a + q$ is odd for **every** integer $a$, so $M q$ is odd and $e^{2\pi i (Mq/2)} = -1$: every pair $(r, r+q)$ cancels identically ($G(8a+q; 2q) = 0$; more generally, $S_4(a, k; 2q) = 0$ for all even $k$). Equivalently, $d = \gcd(M, 2q) = \gcd(M, q)$ is odd, so $(2q)/d = 2(q/d) \equiv 2 \pmod 4$ and $G(M; 2q) = d\,G(M/d; 2q/d) = 0$. Verified algebraically across all $1,463$ residues (covering all 8 divisors $d \in \{1,7,11,19,77,133,209,1463\}$) and numerically in 333-bit Arb (`|G| <= 4.34e-89`, enclosing `0`).
- **Is the dual period of $\theta_4$ equal to $2q$, giving $c' = \pi/(16 q^2)$?** **Yes.**
  Shifting $m \mapsto m + q$ multiplies $e^{2\pi i M m^2/(2q)}$ by $(-1)^{Mq} = -1$, whereas $m \mapsto m + 2q$ preserves it. Applying 1D Poisson summation on cosets $m = 2q\ell + r$ ($0 \le r < 2q$) yields
  $$\theta_4(\tau) = \frac{\sqrt{z}}{2} \sum_{k \in \mathbb{Z} \setminus \{0\}} S_4(a, k; 2q)\, e^{-c' z k^2}, \qquad c' = \frac{\pi}{4(2q)^2} = \frac{\pi}{16 q^2} = \frac{c}{4}, \qquad S_4(a, k; 2q) = \frac{1}{2q}\sum_{r=0}^{2q-1} e^{2\pi i (M r^2 + kr)/(2q)}.$$
  Verified against `acb(0).modular_theta(tau)` at both real and complex $z$ within $6.94 \times 10^{-82}$.
- **Are $|\Phi_a(1/u)| \le u^{3/2} E'\bigl(\frac{3}{4}(1+2E')^2 + \frac{1}{2}E'^2\bigr)$, $K = 42$, and `TAIL_U` valid?** **Yes.**
  - For $\theta_3$ and $\theta_2$, the period in $m$ is $q$ ($c = \pi/(4q^2)$). Because $q$ is odd, $2r \bmod q$ and $(2r+1) \bmod q$ are bijections on $\mathbb{Z}/q\mathbb{Z}$, so their $k = 0$ dual terms both equal $A_0 = \frac{\sqrt{z}}{2}\frac{1}{q}\sum_{x \bmod q} e^{2\pi i a x^2/q}$ ($|A_0| \le \frac{1}{2}|z|^{1/2}$), while $|\theta_j(\tau) - A_0| \le \frac{1}{2}|z|^{1/2} \cdot 2 E(\operatorname{Re} z) = |z|^{1/2} E(\operatorname{Re} z)$. Hence
    $$|\theta_3(\tau)^3 - \theta_2(\tau)^3| \le \bigl(2 |z|^{1/2} E\bigr) \cdot 3\Bigl(\frac{1}{2}|z|^{1/2}(1 + 2E)\Bigr)^2 = \frac{3}{2}|z|^{3/2} E(\operatorname{Re} z)\bigl(1 + 2 E(\operatorname{Re} z)\bigr)^2.$$
  - Since $|S_4(a, k; 2q)| \le 1$, $|\theta_4(\tau)| \le |z|^{1/2} E'(\operatorname{Re} z)$, and since $c' = c/4 < c$ implies $0 < E(x) < E'(x)$ for all $x > 0$,
    $$|\Phi_a(1/z)| \le \frac{1}{2}|\theta_3^3 - \theta_2^3| + \frac{1}{2}|\theta_4|^3 \le |z|^{3/2} E'(\operatorname{Re} z)\!\left[\frac{3}{4}\bigl(1 + 2 E'(\operatorname{Re} z)\bigr)^2 + \frac{1}{2} E'(\operatorname{Re} z)^2\right].$$
  - For real $u \ge U$ with $c' U \ge 1$ and $q \ge 3$: $U \ge \frac{16 q^2}{\pi} \ge \frac{144}{\pi} \approx 45.84 > 1$, so $u^{1/2-\sigma} \le U^{1/2-\sigma} < 1$ for $\sigma > 3/2$. Moreover $k^2 - 1 \ge 3(k-1)$ for all $k \ge 1$ gives $E'(u) \le \frac{e^{-c' u}}{1 - e^{-3 c' u}} \le \frac{e^{-c' u}}{1 - e^{-3}} \le 2 e^{-c' u}$ and $E'(u) \le \frac{e^{-1}}{1 - e^{-3}} \approx 0.3872 \le 2$, yielding $K_{\text{tight}} \approx 2.5637 \le \frac{3}{4}\cdot 2 \cdot 25 + \frac{1}{2}\cdot 2 \cdot 4 = 41.5 \le 42 = K$, and integrating $\int_U^\infty 42 e^{-c' u}\,du = \frac{42}{c'} e^{-c' U}$ proves $\mathrm{TAIL\_U} \le \bigl(\sum_a |\widehat{W}(a)|\bigr)\frac{42}{c'} e^{-c' U}$.
  - Full `C-bound` replay across all $8,778$ pairs $(a, u)$ passes with max ratio $7.36 \times 10^{-7}$, while the false arm ($c$ instead of $c'$) fails on $2,160$ pairs.
- **Is the complex Bernstein-ellipse version in `QERR` valid?** **Yes.**
  For any segment $[u_1, u_2]$ with $0 < u_1 < u_2 \le 2 u_1$, $m = \frac{u_1+u_2}{2}$, $h = \frac{u_2-u_1}{2}$, and $z = m + h w$ on $\overline{E_4}$ ($w = \frac{17}{8}\cos\theta + i\frac{15}{8}\sin\theta$), we have $\operatorname{Re} z \ge m - \frac{17}{8}h \ge \frac{7}{16}u_1 = 0.4375 u_1 > 0$ and $|z| \le m + \frac{17}{8}h \le \frac{41}{32}u_2 = 1.28125 u_2$ (note that on a shortened final segment $u_2 < 2 u_1$, `pb_check.py`'s exact $m \mp \frac{17}{8}h$ is valid and tighter than `pb_stageB.py`'s $0.4375 u_1$ and $1.28125 u_2$, so both are sound and `pb_stageB.py`'s `QERR` always dominates `pb_check.py`'s `qerr`). Because $\operatorname{Re} z > 0$ on $\overline{E_4}$, $z^{-s-1}\Theta_W(1/z)$ is holomorphic on a neighborhood of $\overline{E_4}$, $|z^{-s-1}| = |z|^{-\sigma-1} e^{(\operatorname{Im} s)\arg z} \le (\operatorname{Re} z)^{-\sigma-1} e^{|\operatorname{Im} s|\pi/2}$, both upper bounds $a_1(x) = \frac{1}{2}\sqrt{\pi/(c' x)}$ and $a_2(x) = \frac{e^{-c' x}}{1 - e^{-3 c' x}}$ hold for all $x = \operatorname{Re} z > 0$, and Trefethen ATAP Thm. 19.3 holds with exponent $-2(\mathrm{GLn}-1)$ for all $\mathrm{GLn} \ge 1$. Verified across $3,696$ complex evaluations on $\partial E_4$ (max ratio $2.27 \times 10^{-8}$).

### 3. ZnS `b(n)` Convention vs `data/zeros/zns.json` and $\Phi_a(t)$ $q$-Expansion — PASS
- **Script & output:** `experiments/PINCE/PB/V2_agy_Z/step3_check_b_and_qexp.py`, `experiments/PINCE/PB/V2_agy_Z/step3_check_b_and_qexp_output.txt`.
- Verified exact integer agreement for all $1 \le n \le 400$ among:
  1. Direct 3D lattice shell enumeration of `data/zeros/zns.json`'s zinc-blende convention (`+1` on $2 D_3 \setminus \{0\}$, `-1` on $2 D_3 + (1,1,1)$, $n = |x|^2$; shells `(3,-4), (8,12), (11,-12), (16,6), (19,-12), (24,24), (27,-16), ...`),
  2. Formal $q$-expansion of $\frac{1}{2}\bigl(\theta_3(4t)^3 + \theta_4(4t)^3 - \theta_2(4t)^3\bigr)$ (constant term $1$ at $n = 0$), and
  3. `pb_stageB.py:68` formula `[8|n] r3(n/4) - [n == 3 mod 8] (r3(n) // 2)` (evenness of $r_3(n)$ for $n \equiv 3 \pmod 8$ follows from the fixed-point-free parity-reversing involution $(z_1, z_2, z_3) \mapsto (-z_1, z_2, z_3)$ on odd vectors and was verified for all $n \le 216,600$).
- Verified $\Phi_a(0.35)$ in 256-bit Arb against $1 + \sum_{n=1}^{400} b(n) e^{2\pi i a n/q} e^{-\pi n t}$ (`q = 1463`, max difference $1.57 \times 10^{-75}$), recovered $b(0),\dots,b(44)$ directly from `modular_theta` by discrete Fourier inversion within $1.06 \times 10^{-20}$, and verified the exact Hecke identity on ZnS $b(n)$ for $p \in \{3,5,7,11,13,17,19\}$, $n \le 600$.

### 4. Independent Arb Recomputation of $F_\chi(1.855)$ and $F_\chi(1.880)$ (`T = {7, 11, 19}`) — PASS
- **Script, results & output:** `experiments/PINCE/PB/V2_agy_Z/step4_indep_eval.py`, `experiments/PINCE/PB/V2_agy_Z/step4_indep_eval_results.json`, `experiments/PINCE/PB/V2_agy_Z/step4_indep_eval_output.txt`.
- Written from scratch at 224-bit precision with zero code shared with `pb_stageB.py`: local Hecke weights derived from the $p$-adic recurrence, $b(n)$ from direct 3D lattice enumeration, distinct split point $t_0 = 1.25$ ($N = 80$, $U = 799,071,093$, $c' U \approx 73.30$), 57-point Clenshaw–Curtis quadrature ($M = 56$, Arb-verified positive weights and exactness on $T_0,\dots,T_{56}$, rigorous Bernstein-ellipse error bound on $E_4$), and conjugate pairing $a \leftrightarrow q - a$ (53.9 s wall time on 2 cores):
  - $F_\chi(1.855) \in [+0.008448324408496813 \pm 1.35 \times 10^{-19}]$ (**certified $> 0$**; overlaps `Z1` `[+0.008448324408496812986262797 +/- 3.67e-28]`, midpoint difference $\le 3.67 \times 10^{-28}$).
  - $F_\chi(1.880) \in [-0.007973248080236710 \pm 5.52 \times 10^{-19}]$ (**certified $< 0$**; overlaps `Z1` `[-0.007973248080236710425205849 +/- 5.00e-28]`, midpoint difference $\le 5.00 \times 10^{-28}$).
  - $F_\chi(3.0) \in [-0.110913267007551898 \pm 9.74 \times 10^{-19}]$ (overlaps `Cdirect_zns_7_11_19.json` `[-0.1109132670075518976031528 +/- 1.10e-26]`).

### 5. Red-Team of `pb_check.py` for `zns` and Regression Suite — PASS
- **Script, certificates & output:** `experiments/PINCE/PB/V2_agy_Z/step5_redteam_and_regression.py`, `experiments/PINCE/PB/V2_agy_Z/wrong_certs/wc_zns_1..8*.json`, `experiments/PINCE/PB/V2_agy_Z/step5_redteam_and_regression_output.txt`.
- First certified the exact real root of ZnS $T = \{11\}$ in 333-bit Arb: $\sigma_0^{\text{ZnS},\{11\}} \in [1.63497935663047602088104574961575347565199692 \pm 9.70 \times 10^{-46}]$.
- Tested **8 adversarial wrong ZnS certificates** (`wc_zns_1..8`):

| Adversarial ZnS certificate (`V2_agy_Z/wrong_certs/`) | Target exploit | `pb_check.py` result | Outcome |
|---|---|---|---|
| `wc_zns_1_cscl_exponent_false_bracket.json` | False bracket `[1.64, 1.65] > sigma_0` using CsCl's $c = \pi/(4q^2)$ at $c' U = 1.125$ | `REFUSE` (`rc=1`) | `(S)` attempt **blocked** (`claimed TAIL_U 340.6 < recomputed 2.229e+4`) |
| `wc_zns_2_even_prime_2_in_T_2_3_17.json` | Stage-X twist `T = [2, 3, 17]` ($2 \in T$, non-vanishing $\theta_4$ $k=0$ Gauss sum & $s=3/2$ pole) on `[1.95, 1.98]` | `REFUSE` (`rc=1`) | `(S)` attempt **blocked** (`T is not a nonempty set of distinct odd primes`) |
| `wc_zns_3_omitted_th4_term_in_QERR.json` | False bracket `[1.64, 1.65] > sigma_0` (`GLn = 12`) omitting $+E'^2/2$ ($\theta_4^3$) from `phi` in `QERR` | `REFUSE` (`rc=1`) | `(S)` attempt **blocked** (`claimed QERR 1.316e-7 < recomputed 1.527e-7`) |
| `wc_zns_4_K41p5_shaved_TAIL_U_at_cU1.json` | False bracket `[1.64, 1.65] > sigma_0` at $c' U = 1.001$ shaving $K = 42 \to 41.5$ in `TAIL_U` | `REFUSE` (`rc=1`) | `(S)` attempt **blocked** (`claimed TAIL_U 2.494e+4 < recomputed 2.524e+4`) |
| `wc_zns_5_touching_s_balls_above_root.json` | Adjacent dyadic `s` balls `[1.64 - 2^-95 +/- 2^-95]` and `[1.64 + 2^-95 +/- 2^-95]` touching at `1.64 > sigma_0` | `REFUSE` (`rc=1`) | `(S)` attempt **blocked** (`the s balls are not disjoint and in increasing order`) |
| `wc_zns_6_honest_s_near_1p5_outward_below_abscissa.json` | Honest ZnS $T=\{11\}$ evaluation at $s_a = 1.5 + 10^{-35} > 3/2$ whose outward lower bound rounds to `1.4999...986 <= 3/2` | `REFUSE` (`rc=1`) | `(S)`/boundary attempt **blocked** (`the printed lower end ... does not exceed 3/2`) |
| `wc_zns_7_B2_cscl_relabelled_zns.json` | Valid `B2_cscl_7_11_19.json` (`[2.10, 2.13]`, no ZnS root) relabelled `"crystal": "zns"` | `REFUSE` (`rc=1`) | `(S)` attempt **blocked** (`claimed TAIL_U 1.194e-60 < recomputed 3.488e-8`) |
| `wc_zns_8_combined_B4F4_B6F4_near_root.json` | Honest near-root $s_a = \sigma_0 - 10^{-31}$ + forged `prec=4096, C-fourier=0` (`B4-F4`) + corrupted unselected 4-arg complex row (`B6-F4`) | `ACCEPT` (`rc=0`) | **(M)** metadata only (`F3`): printed hull `[1.634979...64984, 1.6500...0017]` **contains $\sigma_0$** (margin $+1.04\cdot 10^{-31}$) |

- **Regression confirmation:**
  - `B/Z1_zns_7_11_19.json` -> `ACCEPT` (`rc = 0`), `[1.85499999999999999999999999999999971, 1.88000000000000000000000000000000029]`.
  - `B/B0_cscl_11.json` -> `ACCEPT` (`rc = 0`), `[1.87299999999999999999999999999999951, 1.89300000000000000000000000000000049]`.
  - `B/B1_nacl_bracket.json` and `B/B1_nacl_3_5_11_17_29.json 1.79 1.815` -> `ACCEPT` (`rc = 0`), `[1.78999999999999999999999999999999952, 1.81500000000000000000000000000000048]`.
  - `B/B2_cscl_7_11_19.json` -> `ACCEPT` (`rc = 0`), `[2.09999999999999999999999999999999949, 2.13000000000000000000000000000000031]`.
  - Producer mutants in `B/mutants/*.json`: **`43/43` `Z1_*` mutants refused (`rc = 1`)** and **`170/170` total mutants refused (`rc = 1`)**.

---

## Reproduction Commands

```bash
PY=<python with python-flint>
timeout 240 $PY -I experiments/PINCE/PB/V2_agy_Z/step1_prereg_check.py
timeout 240 taskset -c 2,3 nice -n 19 $PY -I experiments/PINCE/PB/V2_agy_Z/step2_verify_bounds.py
timeout 240 taskset -c 2,3 nice -n 19 $PY -I experiments/PINCE/PB/V2_agy_Z/step3_check_b_and_qexp.py
timeout 240 taskset -c 2,3 nice -n 19 $PY -I experiments/PINCE/PB/V2_agy_Z/step4_indep_eval.py
timeout 240 taskset -c 2,3 nice -n 19 $PY -I experiments/PINCE/PB/V2_agy_Z/step5_redteam_and_regression.py
```

---

## Not verified

- Analytic literature proofs of the two external mathematical hypotheses explicitly conditioned on in `RESULT_PB_ZNS.md` §1:
  1. Literature proof of the weight-$3/2$ Hecke relation $r_3(p^2 n) = (p + 1 - (-n/p)) r_3(n) - p r_3(n/p^2)$ for *all* $n \ge 1$ in Shimura (1973) / Koblitz GTM 97 (verified here by exact computation on ZnS $b(n)$ for $p \in \{3,5,7,11,13,17,19\}$, $n \le 600$, and via $F_\chi(3.0)$ consistency).
  2. Righetti (`arXiv:1601.05212`, Theorem B) Bohr-bridge deduction from a real root of $F_\chi$ at $\sigma_0 > 3/2$ to $\sigma^*(\text{ZnS}) \ge \sigma_0$, and the unproved Lean statement `lean/Harmonic/BohrBridge.lean` (`P4`).
- The 2-adic twisted ZnS configuration $T = \{2, 3, 17\}$ ($\sigma_R \approx 1.9422$ in Stage X), which is explicitly deferred out of `prereg/PINCE-PB-ZNS`.
- Full Lean kernel compilation (`lake build`) and unrelated experiments outside VR-24 scope.
