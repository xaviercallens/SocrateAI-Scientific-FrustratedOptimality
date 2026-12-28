# Independent Cross-Family Verification Report — VR-20 (`experiments/PINCE/PC`)

- **Task ID**: VR-20 (`PINCE` lot `PC` — Zinc-blende dominance threshold `2.196` vs `2.2065`)
- **Verifier**: Independent verifier from another model family (Gemini Carbon High; producer = Claude)
- **Date**: 2026-12-28
- **Commit under review**: `3eb59c96e3634c41a07a8baa6082d93ba2a4fa07` (`3eb59c9`, branch `agora/agy/v2-pince-pc`, parent `74acbea` above tag `prereg/PINCE` @ `57e056e`)
- **Verdict**: **`accept_with_notes`**
- **Tier status**: **No tier promoted** (Rule 3 of `AGENTS.md`).

---

## Executive Summary

1. **Main Task — Paper re-derivation and numerical stress-test of `tail3` (`round10_lib.py:184-200`) for zinc-blende (`m = 4`, density `1/8`)**:
   - **Analytical verdict**: `tail3(s, root, 4, F(1, 8), F(1, 8), W(N), W(N))` with $N = \text{root}^2$ and $W(N) = \sum_{0 \le n \le N} |a_{\mathrm{zns}}(n)|$ is a **mathematically rigorous two-sided enclosure (BOTH a valid upper bound AND a valid lower bound)** of the infinite Dirichlet tail $\sum_{n > N} |a_{\mathrm{zns}}(n)| n^{-s}$ for every rational $s > 3/2$ and integer $\text{root} \ge 4$ ($> c = \frac{17321}{5000} = 3.4642 > 2\sqrt{3}$).
   - **Numerical stress-test up to $N_{\max} = 1000^2 = 1{,}000{,}000$ (~49.6× `h117.py`'s $N = 142^2 = 20{,}164$)**:
     - The underlying continuous ball-counting inequality (T2), $\frac{\pi}{6}(\sqrt{x} - c)^3 \le W(x) \le \frac{\pi}{6}(\sqrt{x} + c)^3$, holds at **every real $x \in [13, 1{,}000{,}000]$** (checked across all $999{,}988$ jump subintervals $[n-1, n)$, worst-case margins $+28.919$ at $x = 16^-$ and $+156.017$ at $x = 13$).
     - Both implied block bounds $T_{\mathrm{LB}}(r^2) - T_{\mathrm{UB}}(1000^2) \le \sum_{r^2 < n \le 1000^2} |a_{\mathrm{zns}}(n)| n^{-\sigma} \le T_{\mathrm{UB}}(r^2) - T_{\mathrm{LB}}(1000^2)$ hold strictly across **all 10 tested cutoffs** $r \in \{35, 71, 100, 141, 142, 200, 300, 400, 500, 700\}$ and **all 5 tested abscissas** $\sigma \in \{2.195, 2.1955, 2.196, 2.200, 2.2065\}$. At $N = 142^2$, the true infinite tail sits almost dead-center (`49.14%`) inside `tail3`'s `[lo, hi]` interval.
2. **Independent recomputation of $|a(n)|$, $S(2.195)$, and $S(2.196)$ (zero producer code imported, two independent libraries: `python-flint` 256-bit `arb` and `mpmath.iv` 100-digit interval arithmetic)**:
   - $|a_{\mathrm{zns}}(n)| = a_{\mathrm{diamond}}(n) = [8 \mid n] r_3(n/4) + [n \equiv 3 \pmod 8] r_3(n)/2$: **0 mismatches** across $1 \le n \le 25{,}000$ (direct 3D lattice enumeration) and across $0 \le n \le 1{,}000{,}000$ (1D mod-4 residue polynomials via `fmpz_poly` vs closed $r_3$ formula).
   - At $N = 142^2 = 20{,}164$ with `c = 17321/5000`:
     $$S_{\mathrm{zns}}(2.195) \in [1.0008846951753256885\dots,\, 1.0012847489497347337\dots] > 1,$$
     $$S_{\mathrm{zns}}(2.196) \in [0.9988575045465705661\dots,\, 0.9992538970855762007\dots] < 1.$$
   - Via $N = 1000^2 = 1{,}000{,}000$ (narrowing the tail uncertainty by $107\times$):
     $$S_{\mathrm{zns}}^{\mathrm{true}}(2.195) \in [1.00107940214530,\, 1.00108316943679] > 1 \quad (\text{and finite partial sum alone at } N = 10^6 \text{ is } 1.0008683069 > 1),$$
     $$S_{\mathrm{zns}}^{\mathrm{true}}(2.196) \in [0.99905043599990,\, 0.99905415426956] < 1,$$
     $$\sigma_{\mathrm{dom}}^{\mathrm{true}} \in [2.1955295430,\, 2.1955355431] \quad (\text{midpoint } 2.1955325431).$$
3. **Assessment of `'same quantity, no computation wrong, the gap is only the tail'`**:
   - **Substantively TRUE.** `F41` (`dom_diamond_v3.py`) and `PR 57` (`h117.py`) certify the exact same first-shell dominance inequality ($\text{margin}_{\mathrm{F41}}(\sigma) = 4^{\sigma + 1} 3^{-\sigma}(1 - S_{\mathrm{F41}}^{\mathrm{UB}}(\sigma)) > 0 \iff S_{\mathrm{F41}}^{\mathrm{UB}}(\sigma) < 1$) for the exact same coefficients $|a(n)|$. Both `2.2065` (`4413/2000`) and `2.196` (`4392/2000`) are valid certified upper bounds on $\sigma_{\mathrm{dom}}^{\mathrm{true}} \approx 2.1955325431$. A $2 \times 3$ factorial ablation across cutoffs $N \in \{19881, 20000, 20164\}$ and tail bounds proves that **100% of the 21-grid-step difference (`4413/2000` vs `4392/2000`) comes from the tail bound** (density $1$ on $\mathbb{Z}^3$ vs density $1/8$ on the 8 mod-4 cosets); neither the cutoff difference ($20{,}000$ vs $20{,}164$) nor the grid step ($1/2000$ vs $1/1000$, since $S_{\mathrm{zns}}(2.1955) \approx 1.000066 > 1$) accounts for even one grid step.
4. **Notes / defects found (`accept_with_notes`)**:
   - **F1 (Low — `PC.md:37, 47`)**: Inward (upward) 6-decimal rounding of the lower endpoints of `S_zns(2.195)` (`1.000884695... -> 1,000885`) and `S_zns(2.196)` (`0.998857504... -> 0,998858`), inconsistent with outward rounding used for `K3` (`[0,97793 ; 0,97830]`) on the same line.
   - **F2 (Low — `PC/pc_bridge.py:16-17, 25-26`, `PC.md:47`)**: `pc_bridge.py` exits with `rc = 0` even when a coefficient mismatch is injected (Mutant M1), checks `n <= 20,000` rather than `n <= 20,164`, formats `RI` ratios via IEEE-754 `float` + round-to-nearest `%f` instead of `RI` division with outward decimal rounding, and omits printing `p117 / d117` (`0.99587404`), leaving `h117`'s `partielle / premier terme` cell blank in `PC.md:47`.
   - **F3 (Informational — `PC.md:30-31`)**: `F32/E1` (`dom_arb.py`) differs from `F41` by the coordinate factor $4^s$ and by adding `+1e-8` to the first shell `|a(3)| = 4.00000001` (`F32/VERIFY.md` Minor 1), which shifts `F32/E1`'s margin upward in the unsound direction by `+6.46e-10` relative to `F32/E2_exact` (`4^{-s} * margin_F41`), harmless only because the exact margin `+3.395e-4` at `2.2065` is $5.25 \times 10^5$ times larger.

---

## Findings (Ranked by Severity)

| ID | Severity | Location | Finding & Evidence |
|---|---|---|---|
| **F1** | **Low** | `experiments/PINCE/PC.md:37`<br>`experiments/PINCE/PC.md:47` | **Inward 6-decimal rounding of certified lower bounds for `S_zns(2.195)` and `S_zns(2.196)`.**<br>In `PC/h117_replay_output.json:1` (confirmed by our 256-bit Arb / 100-digit `mpmath.iv` recomputation), `S_zns(2.195)` is enclosed in `[1.0008846951753256, 1.0012847489497347]` and `S_zns(2.196)` in `[0.9988575045465705, 0.9992538970855762]`. True outward 6-decimal enclosures are **`[1,000884 ; 1,001285]`** and **`[0,998857 ; 0,999254]`**, whereas `PC.md:37` and `PC.md:47` write `[1,000885 ; 1,001285]` and `[0,998858 ; 0,999254]` (rounding both lower bounds **upward/inward** by $+3.05 \times 10^{-7}$ and $+4.95 \times 10^{-7}$ via round-to-nearest). On the same line `PC.md:37`, `K3 : S_zns(2,2065) ∈ [0,97793 ; 0,97830]` *does* round outward (`0.9782921... -> 0,97830`, whereas round-to-nearest is `0,97829`), making the rounding rule inconsistent. *(Because the true values are $1.0010813\dots$ and $0.9990523\dots$, membership `∈` and `< 1` / `> 1` remain true, so no claim is falsified.)* |
| **F2** | **Low** | `experiments/PINCE/PC/pc_bridge.py:16-17`<br>`experiments/PINCE/PC/pc_bridge.py:25-26`<br>`experiments/PINCE/PC.md:47` | **Missing non-zero exit on failure, IEEE-754 `float`/`%f` display of `RI` quotients, and omitted `h117` partial-sum ratio.**<br>1. `pc_bridge.py:16-17` computes `diff` on `1..20000` (skipping `20001..20164`) and prints `len(diff)` with **no assertion or `sys.exit(1)`**: injecting `ABS[11] += 1` (`V2_agy/mutants/m1_pc_bridge_corrupt_shell11.py`) prints `coefficient mismatches for n <= N41: 1 [11]` and exits with **`rc = 0`**.<br>2. `pc_bridge.py:25-26` divides `RI` integer endpoints with Python `float((p117 + t117).lo / d117.hi)` and formats with round-to-nearest `"%.8f"` / `"%.6f"` rather than `RI` division and outward decimal rounding. (At $\sigma = 2.196$, the exact endpoints `0.9988575045...`, `0.9992538970...`, `0.0029834670...`, `0.0033798595...` happen by the digits `4` and `9` to round outward in `pc_bridge_output.txt:5`, `[0.99885750, 0.99925390]` and `[0.002983, 0.003380]`.)<br>3. `pc_bridge.py:24` computes `p117` (`n <= 20,164`) without printing `p117 / d117` (`0.9958740376...`), so `PC.md:47` leaves `h117`'s `partielle / premier terme` column blank (`(n ≤ 20 164)`). |
| **F3** | **Info** | `experiments/PINCE/PC.md:30-31` | **Minor precision gloss on `F32/E1` vs `F41`.**<br>`PC.md:30-31` states that `F32` (`dom_arb.py:9-14`) performs the same calculation as `F41` with `tail(s)` on $\mathbb{Z}^3$ and `|a| + 1e-8`. Two nuances: (a) `F32` uses integer norms $n$ (no $4^s$), whereas `F41` uses quarter-integer norms $n/4$ (`margin_F41(s) = 4^s * margin_F32_exact(s)`, factor $4^{2.2065} \approx 21.3032$); (b) adding `+1e-8` to *all* nonzero shells including the first shell `|a(3)| = 4.00000001` (`F32/VERIFY.md` Minor 1) shifts `F32/E1`'s margin **upward (unsoundly)** by $+10^{-8}(3^{-s} - \sum_{3 < n \le 20000, a(n)\ne 0} n^{-s}) = +6.461 \times 10^{-10}$ at $s = 2.2065$ relative to `F32/E2_exact` (`0.000339457916` vs `0.000339457269`). Since the exact margin at `2.2065` is $5.25 \times 10^5$ times larger (and `-4.652e-5 < 0` at `2.2060`), both `F32/E1` and `F32/E2_exact` give `2.2065`. |

---

## Task 1 — Paper Re-Derivation and Numerical Stress-Test of `tail3` (`round10_lib.py:184-200`)

### 1.1 Exact Crystallographic Shell Formula and Modulo-4 Class Density $1/8$

In the integer coordinates $v = (x, y, z) \in \mathbb{Z}^3$ of `h117.py` and `F32/E2_exact/coef.py` (twice the half-integer diamond coordinates $(a/2, b/2, c/2)$ of `dom_diamond_v3.py:22-23`, so $|v_{\mathrm{diamond}}|^2 = (x^2+y^2+z^2)/4 = n/4$), the zinc-blende sites are partitioned into two disjoint sublattices:
- **Cation sublattice ($\mathrm{Zn}$, charge $+1$, containing $(0,0,0)$)**:
  $$L_+ = 2 D_3 = \{(x,y,z) \in (2\mathbb{Z})^3 : x + y + z \equiv 0 \pmod 4\}.$$
- **Anion sublattice ($\mathrm{S}$, charge $-1$)**:
  $$L_- = 2 D_3 + (1,1,1) = \{(x,y,z) \in (2\mathbb{Z}+1)^3 : x + y + z \equiv 3 \pmod 4\}.$$

**Proof of the closed shell-count identity for all $n \ge 0$**:
1. **Even shells ($L_+$)**: Writing $v = 2u$ with $u \in \mathbb{Z}^3$ gives $|v|^2 = 4|u|^2 = n$ (so $4 \mid n$) and $(x+y+z)/2 = u_1+u_2+u_3 \equiv u_1^2+u_2^2+u_3^2 = n/4 \pmod 2$. Hence $u_1+u_2+u_3$ is even for *every* $u$ on $|u|^2 = n/4$ when $8 \mid n$, and for *no* $u$ when $n \equiv 4 \pmod 8$. Thus, for all $n \ge 0$ (including $n = 0$, where $v = (0,0,0)$ gives $1 = r_3(0)$):
   $$\#\{v \in L_+ : |v|^2 = n\} = [8 \mid n]\, r_3(n/4).$$
2. **Odd shells ($L_-$)**: Every odd square is $\equiv 1 \pmod 8$, so $v \in (2\mathbb{Z}+1)^3 \implies |v|^2 \equiv 3 \pmod 8$. Conversely, since squares modulo $4$ lie in $\{0, 1\}$, $x^2+y^2+z^2 \equiv 3 \pmod 8 \implies x^2 \equiv y^2 \equiv z^2 \equiv 1 \pmod 4 \implies v \in (2\mathbb{Z}+1)^3$. On any shell $S_n = \{v \in \mathbb{Z}^3 : |v|^2 = n\}$ with $n \equiv 3 \pmod 8$, every vector is all-odd so $x+y+z \in \{1, 3\} \pmod 4$, and the norm-preserving involution $v \mapsto -v$ (fixed-point-free since $n \ge 3$) bijects $\{x+y+z \equiv 3 \pmod 4\} = S_n \cap L_-$ onto $\{x+y+z \equiv 1 \pmod 4\} = S_n \setminus L_-$. Thus, for all $n \ge 0$:
   $$\#\{v \in L_- : |v|^2 = n\} = [n \equiv 3 \pmod 8]\, \frac{r_3(n)}{2}.$$
3. **Disjointness and origin count**: Since $n \equiv 0 \pmod 8$ and $n \equiv 3 \pmod 8$ are disjoint, $L_+$ and $L_-$ never share a distance shell. Hence for all $n \ge 1$, $a_{\mathrm{zns}}(n) = [8 \mid n] r_3(n/4) - [n \equiv 3 \pmod 8] r_3(n)/2$ has **zero intra-shell cancellation**, so
   $$w(n) := |a_{\mathrm{zns}}(n)| = [8 \mid n]\, r_3(n/4) + [n \equiv 3 \pmod 8]\, \frac{r_3(n)}{2} = a_{\mathrm{diamond}}(n) \qquad (\forall n \ge 1),$$
   and at $n = 0$, `ABS["zns"][0] = r3[0] = 1 = #{(0,0,0)}`.
4. **Modulo-4 class weights and density $D = 1/8$**:
   Membership in $L_+$ and $L_-$ depends only on $v \bmod 4 \in (\mathbb{Z}/4\mathbb{Z})^3$ ($m = 4$, $m^3 = 64$ cosets of $(4\mathbb{Z})^3$):
   - $L_+$ consists of the $4$ cosets $C_+ = \{(0,0,0), (0,2,2), (2,0,2), (2,2,0)\} \bmod 4$;
   - $L_-$ consists of the $4$ cosets $C_- = \{(1,1,1), (1,3,3), (3,1,3), (3,3,1)\} \bmod 4$.
   Whether one uses the direct indicator $\omega_A = \mathbf{1}_{C_+ \sqcup C_-} \in \{0, 1\}$ ($4 + 4 = 8$ cosets of weight $1$) or the symmetrized weight $\omega_B$ of `h117.py:6-7` ($4$ cosets of $C_+$ with weight $1$ and all $8$ odd cosets $\{1,3\}^3$ with weight $1/2$), we have $\omega(K) \ge 0$ for every coset $K \in \mathbb{Z}^3/(4\mathbb{Z})^3$, exact shell sum $w(n) = \sum_{|v|^2 = n} \omega(v \bmod 4)$ for **all $n \ge 0$**, and exact mean class density:
   $$D = \text{dens\_lo} = \text{dens\_hi} = \frac{1}{4^3} \sum_{K \in (\mathbb{Z}/4\mathbb{Z})^3} \omega(K) = \frac{8}{64} = \frac{1}{8}.$$
   Crucially, `h117.py:44` computes `w = sum(ABS[x][:root * root + 1], F(0))`, summing indices `0` through `N = root^2` **including $n = 0$** (`ABS["zns"][0] = 1`), which matches the origin $(0,0,0) \in K_{(0,0,0)}$ counted inside every ball $|v| \le \sqrt{x}$.

### 1.2 Two-Sided Coset Ball-Counting Inequality (T2)

Fix $m = 4$ and any coset $K = u_0 + (4\mathbb{Z})^3$. Associate to each $v \in K$ the half-open $4 \times 4 \times 4$ cube $Q_v = \prod_{i=1}^3 [v_i - 2, v_i + 2)$.
- The cubes $\{Q_v : v \in K\}$ are pairwise disjoint, partition $\mathbb{R}^3$, and each has $\operatorname{Vol}(Q_v) = m^3 = 64$.
- Every $y \in Q_v$ satisfies $|y - v| \le \sqrt{2^2 + 2^2 + 2^2} = 2\sqrt{3} = \frac{m\sqrt{3}}{2} =: c_0 \approx 3.464101615\dots$
- `round10_lib.py:180,189` sets `SQRT3_UP = F(17321, 10000)` and `c = SQRT3_UP * m / 2 = F(17321, 5000) = 3.4642`. Since $17321^2 = 300{,}017{,}041 > 3 \cdot 10^8$, $c > c_0$ strictly.

For any real $x \ge N = \text{root}^2$ with $\text{root} > c$ (`assert root > c` on `round10_lib.py:190`; for `root = 142` or `71`, $\sqrt{x} \ge 71 > 3.4642$), let $R = \sqrt{x} > c$ and $U_K(R) := \bigsqcup_{v \in K, |v| \le R} Q_v$, which has $\operatorname{Vol}(U_K(R)) = m^3 N_K(x)$ where $N_K(x) = \#\{v \in K : |v|^2 \le x\}$:
1. **Upper bound**: If $v \in K$ with $|v| \le R$ and $y \in Q_v$, then $|y| \le |v| + |y - v| \le R + c_0 < R + c$, so $U_K(R) \subseteq B(0, R + c)$, giving $m^3 N_K(x) \le \frac{4\pi}{3}(R + c)^3$.
2. **Lower bound**: Since $R - c > 0$, take any $y \in \overline{B}(0, R - c)$. Because $\{Q_v : v \in K\}$ partitions $\mathbb{R}^3$, $y \in Q_v$ for a unique $v \in K$, and $|v| \le |y| + |v - y| \le (R - c) + c_0 < R$. Hence $y \in U_K(R)$, so $\overline{B}(0, R - c) \subseteq U_K(R)$, giving $\frac{4\pi}{3}(R - c)^3 \le m^3 N_K(x)$.
3. **Weighted sum over cosets**: Multiplying by $\omega(K) \ge 0$ and summing over all $m^3 = 64$ cosets cancels $m^3$ via $\sum_K \omega(K) = m^3 D$:
   $$D \frac{4\pi}{3} (\sqrt{x} - c)^3 \le W(x) := \sum_{0 \le n \le x} w(n) \le D \frac{4\pi}{3} (\sqrt{x} + c)^3 \qquad (\forall x \ge N).$$
   Note that replacing $c_0 = 2\sqrt{3}$ by $c = 3.4642 > c_0$ simultaneously *increases* $(\sqrt{x} + c)^3$ and *decreases* $(\sqrt{x} - c)^3$, preserving soundness on **both** ends.

### 1.3 Abel Partial Summation (T3) and Outward `RI` Rounding

For any integer $M > N$ and real $s > 3/2$:
$$\sum_{n = N + 1}^{M} w(n) n^{-s} = \sum_{n = N + 1}^{M} (W(n) - W(n-1)) n^{-s} = W(M) M^{-s} - W(N) N^{-s} + \sum_{n = N}^{M - 1} W(n)\bigl(n^{-s} - (n+1)^{-s}\bigr).$$
Because $W(x) \equiv W(n)$ is constant on $[n, n+1)$ and $n^{-s} - (n+1)^{-s} = \int_n^{n+1} s x^{-s-1}\,dx$, the finite sum equals $\int_N^M s x^{-s-1} W(x)\,dx$. Since $0 \le W(M) = O(M^{3/2})$ and $s > 3/2$, $W(M) M^{-s} = O(M^{3/2 - s}) \to 0$ as $M \to \infty$, yielding the exact identity:
$$T(N, s) := \sum_{n = N + 1}^{\infty} w(n) n^{-s} = \int_{N}^{\infty} s x^{-s-1} W(x)\,dx - N^{-s} W(N).$$
Since $s x^{-s-1} > 0$ on $[N, \infty)$, substituting the pointwise lower and upper bounds on $W(x)$ and expanding $(\sqrt{x} \pm c)^3 = x^{3/2} \pm 3 c x + 3 c^2 x^{1/2} \pm c^3$ with $\int_N^\infty s x^{a - s - 1}\,dx = N^{-s} \frac{s N^a}{s - a}$ (valid for all $a \in \{3/2, 1, 1/2, 0\}$ since $s > 3/2$) gives for $N = \text{root}^2$:
$$T(N, s) \le \frac{4\pi}{3} D N^{-s} \left(\frac{\text{root}^3\, s}{s - \frac{3}{2}} + \frac{3 c N s}{s - 1} + \frac{3 c^2\,\text{root}\, s}{s - \frac{1}{2}} + c^3\right) - N^{-s} W(N),$$
$$T(N, s) \ge \frac{4\pi}{3} D N^{-s} \left(\frac{\text{root}^3\, s}{s - \frac{3}{2}} - \frac{3 c N s}{s - 1} + \frac{3 c^2\,\text{root}\, s}{s - \frac{1}{2}} - c^3\right) - N^{-s} W(N).$$
These four terms match `main`, `t1`, `t2`, `t3` on `round10_lib.py:193-198` symbol for symbol. Moreover, we audited `round6_lib.py`'s 128-bit fixed-point interval class `RI` (`_fl`, `_ce`, `__add__`, `__sub__`, `__mul__`, `inv`, `_exp_pt` including negative exponents, `_log_pt`, and Machin `pi_iv`): every operation rounds outward, interval dependency between the two occurrences of `ns = npow(n, s)` only widens `[lo.lo, up.hi]` conservatively by a few ULPs at $2^{-128} \approx 2.9 \times 10^{-39}$, and `lo_v = max(lo.lo, 0)` (`round10_lib.py:199-200`) is valid because $w(n) n^{-s} \ge 0 \implies T(N, s) \ge 0$.

**Conclusion for Task 1**: `tail3` is **rigorously both an upper AND a lower enclosure** of the zinc-blende tail.

### 1.4 Numerical Test Against Partial Sums up to $N_{\max} = 1000^2 = 1{,}000{,}000$

At $\sigma = 2.196$ (`v2_tail_and_recompute.py`), normalized by the first shell $4 \cdot 3^{-2.196} = 0.3583453026882994076\dots$ (all intervals below rounded strictly outward to 8 decimal places):

| Cutoff `root` ($N = \text{root}^2$) | `tail3(2.196, root) / first` (`[LB, UB]`) | True tail `(sum_{n>N}^{10^6} + tail3(1000)) / first` | Position of true tail inside `tail3` | Resulting outward enclosure of $S_{\mathrm{zns}}(2.196)$ |
|---|---|---|---|---|
| `35` ($1{,}225$) | `[0.01704125, 0.02835779]` | `[0.02230370, 0.02230743]` | `46.52%` | `[0.99378798, 1.00510452]` |
| `71` ($5{,}041$) | `[0.00734026, 0.00942155]` | `[0.00834324, 0.00834697]` | `48.28%` | `[0.99804745, 1.00012874]` |
| `100` ($10{,}000$) | `[0.00473102, 0.00564819]` | `[0.00517654, 0.00518027]` | `48.78%` | `[0.99860490, 0.99952208] < 1` |
| `141` ($19{,}881$) | `[0.00301154, 0.00341470]` | `[0.00320776, 0.00321149]` | `49.13%` | `[0.99885420, 0.99925736] < 1` |
| **`142` ($20{,}164$)** | **`[0.00298346, 0.00337986]`** | **`[0.00317639, 0.00318012]`** | **`49.14%`** | **`[0.99885750, 0.99925390] < 1`** |
| `200` ($40{,}000$) | `[0.00188682, 0.00206154]` | `[0.00197126, 0.00197498]` | `49.39%` | `[0.99896600, 0.99914072] < 1` |
| `400` ($160{,}000$) | `[0.00073528, 0.00076857]` | `[0.00074996, 0.00075369]` | `49.71%` | `[0.99903575, 0.99906904] < 1` |
| `700` ($490{,}000$) | `[0.00034063, 0.00034937]` | `[0.00034313, 0.00034686]` | `49.88%` | `[0.99904794, 0.99905667] < 1` |
| `1000` ($1{,}000{,}000$) | `[0.00020812, 0.00021185]` | `[0.00020812, 0.00021185]` | `50.00%` | `[0.99905043, 0.99905416] < 1` |

Every single cutoff's lower and upper bounds enclose the true infinite tail with ~49% centering.

---

## Task 2 — Independent Two-Library Recomputation of $|a(n)|$, $S(2.195)$, and $S(2.196)$

Using `v2_tail_and_recompute.py` (zero imports from repository scripts):
1. **Coefficients $|a_{\mathrm{zns}}(n)|$ and $a_{\mathrm{diamond}}(n)$**:
   - **Method A** (literal 3D loop over $[-158, 158]^3$ for $1 \le n \le 25{,}000$): signed $a_{\mathrm{zns}}(n)$ and unsigned $a_{\mathrm{diamond}}(n)$ satisfy $|a_{\mathrm{zns}}(n)| = a_{\mathrm{diamond}}(n)$ identically (`4,794` nonzero shells up to $20{,}000$; `4,834` up to $20{,}164$; first nonzero shells $(3, -4), (8, +12), (11, -12), (16, +6), (19, -12), (24, +24), (27, -16)$).
   - **Method B** (1D mod-4 residue polynomials $G_+ = P_0^3 + 3 P_0 P_2^2$ and $G_- = P_1^3 + 3 P_1 P_3^2$ via `flint.fmpz_poly` up to $N_{\max} = 1{,}000{,}000$, `239,586` nonzero shells) vs **Method C** ($[8 \mid n] r_3(n/4) + [n \equiv 3 \pmod 8] r_3(n)/2$): **0 mismatches across all $0 \le n \le 1{,}000{,}000$**.
2. **$S_{\mathrm{zns}}(\sigma)$ in `flint.arb` (256-bit) and `mpmath.iv` (100 decimal digits)**:
   - The two libraries agree to **$> 70$ decimal digits** on all partial sums and tail enclosures:

| Quantity | `N = 142^2`, `c = 3.4642` (`arb` 256-bit & `mpmath.iv` 100-digit) | `h117_replay_output.json` (`RI` 128-bit display) | `N = 1000^2`, `c = 2*sqrt(3)` (true value pin) |
|---|---|---|---|
| `partial(4..20164)/first` at `2.195` | `0.99787028075439831178...` | *(not printed separately)* | `partial(4..10^6)/first = 1.000868306895864... > 1` |
| **`S_zns(2.195)`** | **`[1.00088469517532568850, 1.00128474894973473370]`** | `[1.0008846951753256, 1.0012847489497347]` | **`[1.001079402145303, 1.001083169436786] > 1`** |
| `S_zns(2.1955)` (`4391/2000`) | `[0.99987034238982783821, 1.00026856131437099150]` | *(not evaluated)* | **`[1.000064159559890, 1.000067902259967] > 1`** |
| `partial(4..20164)/first` at `2.196` | `0.995874037584604920...` | *(not printed separately)* | `partial(4..10^6)/first = 0.998842309652641...` |
| **`S_zns(2.196)`** | **`[0.99885750454657056611, 0.99925389708557620075]`** | `[0.9988575045465705, 0.9992538970855762]` | **`[0.999050435999904, 0.999054154269557] < 1`** |
| `S_zns(2.2065)` (`K3`, `4413/2000`) | `[0.97793218709502267164, 0.97829211276814696237]` | `[0.9779321870950227, 0.978292112768147]` | `[0.978107429135487, 0.978110669740568] < 1` |

Notice that `h117.py`'s 128-bit `RI` float display encloses our exact 256-bit endpoints (`...56 <= ...568851` and `...473370 <= ...47` in IEEE-754 binary64, specifically `1.0008846951753256 <= 1.0008846951753256885...` and `0.9988575045465705 <= 0.9988575045465705661...`), confirming `RI`'s outward rounding to 16 digits.

---

## Task 3 — Is `'same quantity, no computation wrong, the gap is only the tail'` True?

**Yes.** Our script `v2_ablation_and_claims.py` verified all three clauses independently:

1. **Same quantity**:
   In `dom_diamond_v3.py:56-58`, every shell has norm $n/4$ with multiplicity $k_n = |a_{\mathrm{zns}}(n)|$ and `tail_d(s) = 4^s * tail3_Z3(s)`. Factoring out $4^s > 0$:
   $$\text{margin}_{\mathrm{F41}}(s) = 4^s \left[4 \cdot 3^{-s} - \left(\sum_{3 < n \le 20000} |a_{\mathrm{zns}}(n)| n^{-s} + \text{tail3}_{\mathbb{Z}^3}(s)\right)\right] = 4^{s+1} 3^{-s}\bigl(1 - S_{\mathrm{F41}}^{\mathrm{UB}}(s)\bigr).$$
   Verified numerically across $k \in \{4390, 4392, 4412, 4413\}$ to $< 10^{-68}$. Both scripts certify $S(\sigma) < 1$ for the exact same infinite Dirichlet series $S_{\mathrm{zns}}(\sigma) = \sum_{n > 3} |a_{\mathrm{zns}}(n)| n^{-\sigma} / (4 \cdot 3^{-\sigma})$.
2. **No computation wrong**:
   Since $S_{\mathrm{zns}}(\sigma) = \sum_{n > 3} \frac{|a_{\mathrm{zns}}(n)|}{4} (3/n)^\sigma$ is strictly decreasing on $(3/2, \infty)$ with unique root $\sigma_{\mathrm{dom}}^{\mathrm{true}} = 2.1955325431\dots \in ]2.195, 2.196[$, both `2.2065` (`F41`) and `2.196` (`h117`) are **sound certified upper bounds** on $\sigma_{\mathrm{dom}}^{\mathrm{true}}$. Hence `PC1`'s conditional *"Si c'est la même quantité, l'un des deux calculs est faux"* was indeed false, while `PC1` holds by its second branch (*"la queue est traitée autrement"*).
3. **The gap is ONLY the tail ($2 \times 3$ factorial ablation on `F41`'s `1/2000` bisection grid)**:

| Tail bound method | Class density | Cutoff $N$ | Certified `k_hi` on `1/2000` grid | Certified $\sigma_{\mathrm{dom}}$ | $S_{\mathrm{UB}}(k_{\mathrm{hi}}/2000)$ (midpoint) | $S_{\mathrm{UB}}((k_{\mathrm{hi}}-1)/2000)$ (midpoint) |
|---|---|---|---|---|---|---|
| `F41` $\mathbb{Z}^3$ unit-cube integral | $1$ | $141^2 = 19{,}881$ | `4413` | **`2.2065`** | `0.999132750 < 1` | `1.000222681 > 1` |
| **`F41` $\mathbb{Z}^3$ unit-cube integral (F41 actual)** | **$1$** | **$20{,}000$** | **`4413`** | **`2.2065`** | **`0.999041718 < 1`** | **`1.000131248 > 1`** |
| `F41` $\mathbb{Z}^3$ unit-cube integral | $1$ | $142^2 = 20{,}164$ | `4413` | **`2.2065`** | `0.998917809 < 1` | `1.000006793 > 1` |
| `F41` cube-integral adapted to 8 mod-4 cosets ($H_4 = 2\sqrt{3}$) | $1/8$ | $20{,}000$ | `4392` | **`2.1960`** | `0.999545366 < 1` | `1.000561449 > 1` |
| `round10_lib.tail3` Abel coset bound | $1/8$ | $141^2 = 19{,}881$ | `4392` | **`2.1960`** | `0.999257359 < 1` | `1.000272038 > 1` |
| **`round10_lib.tail3` Abel coset bound (`h117` actual)** | **$1/8$** | **$142^2 = 20{,}164$** | **`4392`** | **`2.1960`** | **`0.999253897 < 1`** | **`1.000268561 > 1`** |

Varying $N \in \{19881, 20000, 20164\}$ shifts `k_hi` by **0 grid steps**; switching the grid from `1/1000` to `1/2000` shifts `k_hi` by **0 grid steps** (because at `4391/2000 = 2.1955`, $S_{\mathrm{zns}}^{\mathrm{true}}(2.1955) = 1.0000660\dots > 1$); even keeping `F41`'s cube-integral method and $N = 20{,}000$ while replacing $\mathbb{Z}^3$ (density $1$) by the $8$ modulo-4 cosets (density $1/8$) drops `k_hi` all the way from `4413` (`2.2065`) to `4392` (`2.1960`). Thus **100% of the gap is the density-$1$ vs density-$1/8$ tail**.

---

## Task 4 — Number-by-Number Comparison of `PC.md` and `RESULT_PC.md` Against Output Files

| Location | Quoted number / claim in `PC.md` / `RESULT_PC.md` | Value in committed output file / repo | Match status |
|---|---|---|---|
| `PC.md:1`, `RESULT_PC.md:3` | `2,196` (PR 57) vs `2,2065` (F41) | `h117_replay_output.json`: `S_zns(2.196) < 1 < S_zns(2.195)`; `f41_v3_replay_output.txt:11`: `4413/2000 = 2.2065` | **Exact** |
| `PC.md:3-4`, `RESULT_PC.md:20` | `PREREG_PINCE.md` sha256 `ad87494ed4f984b3…` (`ad87494...1f068`) | `ad87494ed4f984b39e06c8f254b2264d9fb824f1121164be4209fbb21911f068` (`PREREG_PINCE.md.sha256`, `SHA256SUMS`) | **Exact** (all 6 hashes in `RESULT_PC.md:20-25` and all 9 `PINCE` entries in `SHA256SUMS` match) |
| `PC.md:15`, `64` | `σ_dom ≈ 2,19553` / `2,19553254307…` (`F41_diamond_dominance/RESULT.md`) | `F41_diamond_dominance/RESULT.md:10`: `2.19553254307…`; our $N=10^6$ bracket: `[2.1955295430, 2.1955355431]` (mid `2.1955325431`) | **Exact** |
| `PC.md:17` | `environ 8 fois trop large` (`2,196 = 4392/2000`) | $4392/2000 = 2.196$; exact tail ratio at `2.196`: $0.026496095 / 0.003178258 = 8.337$ (or $0.026496095 / 0.003181663 = 8.328$) | **Exact** |
| `PC.md:21-30` | Commits `2959e0e`, `fbb3b58` (F41), `8105005` (h117), `80afd14` (F32) and all 11 `file:line` citations | Checked via `git log` and `nl -ba` on `dom_diamond_v3.py`, `h117.py`, `round10_lib.py`, `dom_arb.py` | **Exact** *(see **F3** on `F32/E1`'s `4^s` and `+1e-8` on `|a(3)|`)* |
| `PC.md:33` | Tag `prereg/PINCE` posé le `28 déc. à 10:11:05 +0100` | `git tag -l prereg/PINCE --format="%(creatordate:iso8601)"` → `2026-12-28 10:11:05 +0100` (tag `ca91feb` → commit `57e056e`) | **Exact** |
| `PC.md:35-36`, `RESULT_PC.md:12` | `h117.py` `rc = 0 en 8 s`, identical to `outputs/h117_output.json` except `seconds` | `PC/h117_replay_output.json`: `"seconds": 7.7` (rounds to `8 s`); type-strict JSON diff vs `outputs/h117_output.json` (`"seconds": 11.2`) = **0 differences** | **Exact** |
| `PC.md:37` | `S_zns(2,195) ∈ [1,000885 ; 1,001285] > 1` | `h117_replay_output.json`: `[1.0008846951753256, 1.0012847489497347]` | **Note F1**: lower bound rounded **inward** (`1,000885` vs outward `1,000884`) |
| `PC.md:37`, `47` | `S_zns(2,196) ∈ [0,998858 ; 0,999254] < 1` | `h117_replay_output.json`: `[0.9988575045465705, 0.9992538970855762]`; `pc_bridge_output.txt:5`: `[0.99885750, 0.99925390]` | **Note F1**: lower bound rounded **inward** (`0,998858` vs outward `0,998857`) |
| `PC.md:37` | `témoin K3 : S_zns(2,2065) ∈ [0,97793 ; 0,97830]` | `h117_replay_output.json`: `[0.9779321870950227, 0.978292112768147]` | **Exact outward 5-d.p. enclosure** |
| `PC.md:38-40`, `RESULT_PC.md:12-13` | `dom_diamond_v3.py`, `python-flint 0.9.0`, `200 bits`, `rc = 0 en 43 s`, identical to `E1/v3_run_output.txt` except `time` line; `k = 4413`, `σ_dom = 2,2065`, marge `[0,007231534864 ± 9,44e-15]` | `venv-arb` has `python-flint 0.9.0`; `dom_diamond_v3.py:7` `ctx.prec = 200`; `PC/f41_v3_replay_output.txt` lines 1–12 byte-identical to `E1/v3_run_output.txt`, line 13 = `42.63 s` (rounds to `43 s`), margin `[0.007231534864 +/- 9.44e-15]` | **Exact** |
| `PC.md:41-43`, `RESULT_PC.md:4` | `pc_bridge.py`: `0 écart` for `n ≤ 20 000`, first shell `n = 3`, coefficient `4` | `pc_bridge_output.txt:1-2`: `N41 = 20000 N117 = 20164 coefficient mismatches for n <= N41: 0 []`, `first shell: F41 (3, 4) h117 |a_zns(3)| = 4` | **Exact** *(see **F2** on `rc = 0` mutant)* |
| `PC.md:46`, `49` | At `σ = 2,196`, F41: `0,99586` (`partielle/premier`), `0,026496` (`queue/premier`), `1,02235 > 1` (`S`) | `pc_bridge_output.txt:4,6`: `[0.9958559437 +/- 2.71e-11]`, `[0.026496095 +/- 1.36e-10]`, `[1.022352039 +/- 1.93e-10]` | **Exact** (5/6/5-d.p. display roundings of Arb midpoints) |
| `PC.md:47` | At `σ = 2,196`, h117: `(n ≤ 20 164)` (no value), `[0,002983 ; 0,003380]` (`queue/premier`), `[0,998858 ; 0,999254] < 1` (`S`) | `pc_bridge_output.txt:5`: `tail/first in [0.002983, 0.003380]`, `S ... in [0.99885750, 0.99925390]` (exact `0.0029834670...`, `0.0033798595...`) | `tail/first` is outward at 6 d.p.; **Notes F1 & F2** on `S` lower bound and omitted `0,99587` partial ratio |
| `PC.md:49`, `RESULT_PC.md:6` | `0,0265 / 0,0032 ≈ 8` (`0,0265 contre 0,0032`) | `0.026496...` rounds to `0.0265`; midpoint of `[0.0029835, 0.0033799]` is `0.0031817` (rounds to `0.0032`); ratio $= 8.28$ (`≈ 8`) | **Consistent** |
| `PC.md:66-67` | `F42` half-plane `2,200` and `six bandes de F42 en échec sous 2,200` | `experiments/F42_smooth_torus/RESULT.md:8`: `[2.200, 2.210] certified`, `The six strips [2.170, 2.200] failed` | **Exact** |

---

## Commands Run and Raw Outputs

All heavy jobs were run **one at a time** prefixed with `taskset -c 2,3 nice -n 19`, each taking between 12s and 73s (well under the 5-minute limit), using `$PY -I` (`Python 3.14.7`, `python-flint 0.9.0`, `mpmath 1.4.1`). Zero existing files were modified (`git status --short --ignored` shows only `?? experiments/PINCE/PC/V2_agy/`).

### Command 1 — Independent 3-Method Coefficient Enumeration, Continuous `(T2)` Check, and Two-Library (`arb` + `mpmath.iv`) Long-Sum Tail Audit ($N = 1000^2 = 1{,}000{,}000$)

```bash
taskset -c 2,3 nice -n 19 $PY -I -u \
  experiments/PINCE/PC/V2_agy/v2_tail_and_recompute.py \
  > experiments/PINCE/PC/V2_agy/v2_tail_and_recompute_output.txt 2>&1
```

Raw output (`experiments/PINCE/PC/V2_agy/v2_tail_and_recompute_output.txt`, exit code `0`, `50.98 s`):
```text
[1] Independent 3D point-by-point enumeration for 1 <= n <= 25000...
    Done in 7.90s. First nonzero shells (n, a_zns(n)): [(3, -4), (8, 12), (11, -12), (16, 6), (19, -12), (24, 24), (27, -16), (32, 12), (35, -24)]
[2] Independent 1D mod-4 residue polynomials (fmpz_poly) up to N_max = 1000000 = 1000^2...
    Done in 13.15s. 0 mismatches across 0..1000000 (3D, mod-4 poly, closed r_3).
    Nonzero shells: n<=20000 -> 4794; n<=20164 -> 4834; n<=1000000 -> 239586.
[3] Testing continuous pointwise ball-counting inequality (T2) on [13, 1000000]...
    Done in 3.92s. Continuous T2 verified on [13, 1000000]:
      c = 3.4642:   min(W(n-1) - W_LB(n)) = 28.919461 at n=16; min(W_UB(n) - W(n)) = 156.016741 at n=13
      c = 2*sqrt3:  min(W(n-1) - W_LB(n)) = 28.919417 at n=16; min(W_UB(n) - W(n)) = 156.009017 at n=13
[4] Recomputing S_zns(sigma) and multi-cutoff tail tests in Arb (256-bit) AND mpmath.iv (100 digits)...
  sigma = 2.195 (3.64s):
    partial(n<=20164)/first  = [0.997870280754398 +/- 3.12e-16]
    partial(n<=1000^2)/first = [1.00086830689586 +/- 4.28e-15]
    S(N=142^2, c=3.4642)     in [1.0008846951753257, 1.0012847489497347]
    S_true (via N=1000^2)    in [[1.00107940214530 +/- 3.96e-15], [1.00108316943679 +/- 4.82e-15]]
  sigma = 2.1955 (3.77s):
    partial(n<=20164)/first  = [0.996871442403288 +/- 3.75e-16]
    partial(n<=1000^2)/first = [0.999854554072271 +/- 1.63e-17]
    S(N=142^2, c=3.4642)     in [0.99987034238982784, 1.000268561314371]
    S_true (via N=1000^2)    in [[1.00006415955989 +/- 1.62e-16], [1.00006790225997 +/- 3.47e-15]]
  sigma = 2.196 (3.82s):
    partial(n<=20164)/first  = [0.995874037584605 +/- 8.01e-17]
    partial(n<=1000^2)/first = [0.998842309652641 +/- 2.36e-16]
    S(N=142^2, c=3.4642)     in [0.99885750454657057, 0.9992538970855762]
    S_true (via N=1000^2)    in [[0.999050435999904 +/- 8.83e-17], [0.999054154269556 +/- 2.44e-16]]
  sigma = 2.200 (3.96s):
    partial(n<=20164)/first  = [0.987946070132389 +/- 4.89e-16]
    partial(n<=1000^2)/first = [0.990798275635951 +/- 1.97e-16]
    S(N=142^2, c=3.4642)     in [0.99080895168015443, 0.99119103317103812]
    S_true (via N=1000^2)    in [[0.990994942153774 +/- 3.30e-17], [0.990998470649917 +/- 4.83e-16]]
  sigma = 2.2065 (3.91s):
    partial(n<=20164)/first  = [0.975254761483999 +/- 4.19e-16]
    partial(n<=1000^2)/first = [0.977928042067722 +/- 2.18e-16]
    S(N=142^2, c=3.4642)     in [0.97793218709502267, 0.97829211276814696]
    S_true (via N=1000^2)    in [[0.978107429135488 +/- 1.46e-16], [0.978110669740567 +/- 2.12e-16]]
[5] Bracketing the true infinite-series dominance threshold sigma_dom_true via N = 1,000,000...
    Certified at N=1,000,000 (6.89s): sigma_dom_true in [2.1955295430, 2.1955355431] (midpoint ~ 2.1955325431)
      S_LB(2.1955295430) = [1.00000422050 +/- 3.25e-12] > 1
      S_UB(2.1955355431) = [0.999995788648 +/- 1.48e-14] < 1

ALL CHECKS PASSED in 50.98s. Wrote $REPO/experiments/PINCE/PC/V2_agy/v2_tail_and_recompute_results.json
```

### Command 2 — Coordinate Scaling Identity, `F32` Comparison, $2 \times 3$ Factorial Ablation, and Number/Hash/Rounding Audit

```bash
taskset -c 2,3 nice -n 19 $PY -I -u \
  experiments/PINCE/PC/V2_agy/v2_ablation_and_claims.py \
  > experiments/PINCE/PC/V2_agy/v2_ablation_and_claims_output.txt 2>&1
```

Raw output (`experiments/PINCE/PC/V2_agy/v2_ablation_and_claims_output.txt`, exit code `0`, `12.47 s`):
```text
[1] Independent 3D enumeration of |a_zns(n)| for 0 <= n <= 20,164...
[2] Task 3a: Testing algebraic coordinate equivalence (F41 quarter-units vs h117 integer-units vs F32)...
    Coordinate scaling identity verified (< 10^-70).
    At s = 2.2065 (k=4413):
      F32/E2_exact margin (int units) = [0.000339457269424 +/- 9.82e-18]
      F32/E1 (+1e-8) margin           = [0.000339457915569 +/- 3.26e-16] (diff = [6.46145e-10 +/- 3.36e-16])
      F41 margin = 4^s * F32/E2_exact = [0.00723153486399058 +/- 2.37e-19]
[3] Task 3b: Factorial 3x3 ablation across Tail Method x Cutoff N on F41's 1/2000 grid...
    1_Z3_density1_N19881_141sq                     -> k_hi = 4413 (4413/2000 = 2.2065), S_UB(k_hi) = [0.999132750031 +/- 4.69e-13]
    2_Z3_density1_N20000_F41_actual                -> k_hi = 4413 (4413/2000 = 2.2065), S_UB(k_hi) = [0.999041718353 +/- 9.80e-14]
    3_Z3_density1_N20164_142sq_h117N               -> k_hi = 4413 (4413/2000 = 2.2065), S_UB(k_hi) = [0.998917809405 +/- 4.87e-13]
    4_CubeIntegral_mod4_dens1_8_N20000_F41N        -> k_hi = 4392 (4392/2000 = 2.1960), S_UB(k_hi) = [0.999545365886 +/- 6.28e-14]
    5_Abel_tail3_dens1_8_N19881_141sq_below_F41N   -> k_hi = 4392 (4392/2000 = 2.1960), S_UB(k_hi) = [0.999257359443 +/- 1.71e-13]
    6_Abel_tail3_dens1_8_N20164_142sq_h117_actual  -> k_hi = 4392 (4392/2000 = 2.1960), S_UB(k_hi) = [0.999253897086 +/- 4.24e-13]
[4] Task 4: Exhaustive verification of hashes, replay outputs, pc_bridge_output.txt, PC.md, and RESULT_PC.md...
    Hash checks: 6/6 RESULT_PC.md hashes OK; all PINCE entries in root SHA256SUMS OK.
    Replay checks: h117_replay_output.json type-strict equal (except seconds=7.7 vs 11.2); f41_v3_replay_output.txt lines 1..12 identical.
    Rounding audit highlights:
      S_zns(2.195): exact 142^2 bounds = [1.000884695175, 1.001284748950]
        outward 6dp = ('1.000884', '1.001285'), PC.md:37 wrote [1,000885 ; 1,001285] (lower bound rounded UP/inward by +3.05e-7)
      S_zns(2.196): exact 142^2 bounds = [0.998857504547, 0.999253897086]
        outward 6dp = ('0.998857', '0.999254'), PC.md:37,47 wrote [0,998858 ; 0,999254] (lower bound rounded UP/inward by +4.95e-7)
      tail/first(2.196): exact 142^2 bounds = [0.0029834670, 0.0033798595]
        outward 6dp = ('0.002983', '0.003380'), pc_bridge_output.txt & PC.md:47 wrote [0.002983, 0.003380] (lower bound rounded UP/inward from 0.002983467... -> 0.002983 is actually DOWN/outward, upper bound 0.003379859... -> 0.003380 is UP/outward!)

ALL CHECKS PASSED in 12.47s. Wrote $REPO/experiments/PINCE/PC/V2_agy/v2_ablation_and_claims_results.json
```

### Command 3 — Live Isolated Replay of `h117.py`, `pc_bridge.py`, and `dom_diamond_v3.py` + Mutation Checks

```bash
taskset -c 2,3 nice -n 19 $PY -I -B -u \
  experiments/PINCE/PC/V2_agy/v2_replay_and_mutants.py \
  > experiments/PINCE/PC/V2_agy/v2_replay_and_mutants_output.txt 2>&1
```

Raw output (`experiments/PINCE/PC/V2_agy/v2_replay_and_mutants_output.txt`, exit code `0`, `73.05 s`):
```text
[1] Live replay of h117.py (as documented in PC.md:35: python3 h117.py in experiments/XCHECK_ramanujan_round10/)...
    h117.py rc=0 in 5.83s (reported seconds=5.5); exact match with PC/h117_replay_output.json.
[2] Live replay of PC/pc_bridge.py...
    pc_bridge.py rc=0 in 10.47s; byte-for-byte identical to PC/pc_bridge_output.txt.
[3] Live replay of dom_diamond_v3.py on an isolated copy inside V2_agy/replay_f41/...
    dom_diamond_v3.py rc=0 in 39.08s; byte-for-byte identical to E1/v3_run_output.txt and PC/f41_v3_replay_output.txt[:12].
[4] Mutation tests on isolated copies in V2_agy/mutants/...
    Mutant M1 (corrupt shell 11 in pc_bridge.py): rc=0 (SURVIVES exit code! Prints 'N41 = 20000  N117 = 20164  coefficient mismatches for n <= N41: 1 [11]')
    Mutant M2 (optimistic density 1/16 in h117.py): KILLED with rc=1 (consistent['zns at 2.2'] = False)

ALL REPLAYS AND MUTANT TESTS COMPLETED in 73.05s. Wrote $REPO/experiments/PINCE/PC/V2_agy/v2_replay_and_mutants_results.json
```

---

## What Was NOT Verified

1. **Lots `PA` and `PB` of `PREREG_PINCE.md` and `experiments/PINCE/estim_nacl.py`**: Not part of lot `PC` (`estim_nacl.py` was explicitly frozen as an unexecuted pre-registration rough estimate in `PC.md:75`; only its SHA-256 hash was verified).
2. **Lean 4 formalization (`lean/`)**: No Lean files were touched or claimed by lot `PC`; `lake build` was not run.
3. **LaTeX paper (`paper/frustrated_optimality.tex`)**: Untouched by lot `PC` (`PC.md:5`); not compiled or audited.
4. **CsCl dominance threshold (`2.362` vs `2.361`) in `h117.py`**: Replayed identically via `h117.py`, `rc = 0`, as part of Command 3, but our independent $N = 1{,}000{,}000$ two-library recomputation and paper derivation focused specifically on zinc-blende/diamond (`zns`, density $1/8$, `2.195` vs `2.196` vs `2.2065`) as requested by VR-20.
5. **Smooth-torus certificates of `F42` (`[2.200, 2.210]` certified and 6 failed strips `[2.170, 2.200]`) and `F22b`'s theta-function evaluation of $Z_{\mathrm{diamond}}(4)$**: Verified that `PC.md:66-67` accurately quotes `experiments/F42_smooth_torus/RESULT.md`, and replayed `dom_diamond_v3.py`'s `C2` check, without regenerating `F42`'s 160 MB strip certificates or re-running `F22b`.
6. **Location or existence of zeros of $Z_{\mathrm{zns}}(s)$ in $\operatorname{Re} s < 2.196$**: First-shell dominance $S_{\mathrm{zns}}(\sigma) < 1$ implies $Z_{\mathrm{zns}}(s) \ne 0$ for $\operatorname{Re} s \ge 2.196$, whereas $S_{\mathrm{zns}}(\sigma) > 1$ for $\sigma \le 2.195$ only proves failure of the triangle-inequality dominance method there, not the presence of zeros near $2.195$.
