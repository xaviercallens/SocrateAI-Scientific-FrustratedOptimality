# Independent Verification Report — VR-25: ZnS with Prime 2 Twisted ($T = \{2, 3, 17\}$)

## Verdict

accept_with_notes

## Metadata
- **Commit under review**: `d80861ba3041e45fdc6f0b7a78d9940afa20a23d`
- **Verifier**: Independent verifier (Gemini model family; adversarial role per `AGENTS.md` Rule 2)
- **Date**: 2026-12-28
- **Epistemic tier**: None promoted (per `AGENTS.md` Rule 3)
- **Scope**: `experiments/PINCE/ADDENDUM_PB_ZNS2_2026-12-28.md` (`prereg/PINCE-PB-ZNS2`), `experiments/PINCE/ADDENDUM_PB_ZNS2b_2026-12-28.md` (`prereg/PINCE-PB-ZNS2b`), `experiments/PINCE/RESULT_PB_ZNS.md` (§§5–8), `experiments/PINCE/PB/pb_stageB2.py`, `experiments/PINCE/PB/pb_check.py` (two-adic mode), `experiments/PINCE/PB/B/Z2_zns_2_3_17.json`, and non-regression across `Z1`, `B0`, `B1`, `B2`, and `B/mutants/*.json`.

## Status Checklist
- [x] 1. Preregistration & Git history audit (`prereg/PINCE-PB-ZNS2`, `prereg/PINCE-PB-ZNS2b`, `C-direct` replacement timing & scientific assessment)
- [x] 2. Mathematical re-derivation (2-adic reduction $\tilde{V} \bmod 4q$, $L = \mathrm{ord}_q(4)$, $D = 1 - 4^{-Ls}$, polar constant $C$, remainder bound $|R(u)|$, fast decay mechanism, Bernstein ellipse validity for complex $z$)
- [x] 3. Independent 320-bit Arb recomputation of $F_\chi(1.93)$ and $F_\chi(1.96)$ (and root location $\sigma_0$)
- [x] 4. Red-team audit of `pb_check.py` two-adic mode (9 adversarial certificates `wc1..wc9` + regression check on `Z2`, `Z1`, `B0`, `B1`, `B2`, and `215/215` mutants)

---

## 1. Preregistration & Git History Audit

### Git Timeline & Tag Ordering
1. **`prereg/PINCE-PB-ZNS2`** → annotated tag (timestamp `1798491376`, `2026-12-28 21:56:16 +0100`) on commit `fd8728a2e4b5da1f7264a19047e2b5dfd15de9c3`.
   - Adds `experiments/PINCE/ADDENDUM_PB_ZNS2_2026-12-28.md` (SHA-256 `bcbde90cd476853c9f50c5e9d46dd0ca926af8b8e07697e9d73441d048fc7f90`, verified against `.sha256`), `zns2_identity_check.py`, and `zns2_identity_check_output.txt`.
   - Neither `pb_stageB2.py` nor `B/Z2_zns_2_3_17.json` exists in this commit tree.
2. **`prereg/PINCE-PB-ZNS2b`** → annotated tag (timestamp `1798491566`, `2026-12-28 21:59:26 +0100`, `+3 min 10 s`) on commit `6d51f3275e3632a98b38bebb38d2aef94a141635`.
   - Adds `experiments/PINCE/ADDENDUM_PB_ZNS2b_2026-12-28.md` (SHA-256 `d0332d79e931243af672cb2a8974a7ffa20e86014c52daebf46f5947704c58e8`, verified against `.sha256`), `pb_stageB2.py`, the $s = 3$ control runs `B/Cdirect_zns2_2.json` and `B/Cdirect_zns2_2_3_17.json`, and `zns2_cdirect_convergence.{py,txt}`.
   - `B/Z2_zns_2_3_17.json` does **not** exist in this commit tree.
3. **`HEAD` (`d80861b`)** → commit at `2026-12-28 22:04:24 +0100` (`+4 min 58 s` after `6d51f32`).
   - Introduces `B/Z2_zns_2_3_17.json` (`38.84 s` wall-clock runtime in `B/Z2_zns_time.txt`), `zns2_cbound.{py,txt}`, two-adic support in `pb_check.py` and `pb_mutants.py`, and `RESULT_PB_ZNS.md` §§5–8.
   - `git diff 6d51f32 d80861b -- experiments/PINCE/PB/pb_stageB2.py` shows **zero mathematical or numerical modifications** to `pb_stageB2.py` after `prereg/PINCE-PB-ZNS2b` (only wrapping `main()` in `if __name__ == "__main__":`).

### Direct Answers to Task 1
- **Do both tags precede `B/Z2_zns_2_3_17.json`?** **Yes.** Both `prereg/PINCE-PB-ZNS2` (`fd8728a`) and `prereg/PINCE-PB-ZNS2b` (`6d51f32`) are strict git ancestors of `d80861b`, the commit that introduces `B/Z2_zns_2_3_17.json`.
- **Was the `C-direct` replacement decided before `Z2` was computed?** **Yes, per git history and wall-clock forensics.** At `6d51f32`, `pb_stageB2.py` was already frozen in its final mathematical form alongside only $s = 3$ evaluations (`Cdirect_zns2_2.json`, `Cdirect_zns2_2_3_17.json`), and the 190-second gap between `fd8728a` (`21:56:16`) and `6d51f32` (`21:59:26`) — spent authoring 203 lines of `pb_stageB2.py`, running `Cdirect` (`15.2 s`), writing/running `zns2_cdirect_convergence.py` up to $N = 3\cdot 10^6$, and writing `ADDENDUM_PB_ZNS2b` — leaves virtually no slack for an unrecorded 39-second `Z2` evaluation prior to `6d51f32`. *(Procedural caveat: `origin/agora/claude/pince-pb-b` sits at `a341014`, so these tags were committed locally rather than externally pushed prior to `d80861b`.)*
- **Is the replacement scientifically acceptable, or is it a moved goalpost? (Plain judgment)**
  - **Plainly: procedurally it relaxed a failed pre-registered control gate, so issuing a dated second addendum (`prereg/PINCE-PB-ZNS2b`) while reporting the failure was required; scientifically, it is completely acceptable and NOT a moved target goalpost.**
  - **Why**:
    1. Neither the target prediction (root in $[1.93, 1.96]$ for $T = \{2, 3, 17\}$) nor the evaluator `pb_stageB2.py` changed.
    2. **Analytical proof that the original `C-direct` gate was mathematically impossible for the true function $F_\chi(3)$**: In untwisted ZnS and odd-prime twists ($Z1$), charge neutrality gives $C(3/2) = 0$ (no pole at $s = 3/2$), so the sharp partial sum at $s = 3$ has truncation tail $O(N^{-2}) \lesssim 10^{-11}$ at $N = 3\cdot 10^5$. Twisting by $2$ ($\chi_2(n) = (-1)^{v_2(n)}$) breaks charge neutrality and creates a genuine simple pole of $F_\chi(s)$ at $s = 3/2$ with residue $\operatorname{Res}_{s=3/2} F_\chi(s) = \frac{\pi^{3/2}}{\Gamma(3/2)} C(3/2) = 2\pi C(3/2) \ne 0$. By lattice counting ($\sum_{n \le X} b(n)\chi(n) \sim \frac{4\pi}{3} C(3/2) X^{3/2}$) and Abel summation at $s = 3$,
       $$F_\chi(3) - \sum_{n \le N} b(n)\chi(n) n^{-3} = \frac{4\pi}{3} C(3/2)\, N^{-3/2} + o(N^{-3/2}).$$
       For $T = \{2\}$, $C(3/2) = -\frac{3}{28}$ exactly, yielding an unavoidable asymptotic truncation error of $-\frac{\pi}{7} N^{-3/2} = -2.7313\times 10^{-9}$ at $N = 3\cdot 10^5$ — matching the observed discrepancy (`-0.1862386382477 - (-0.1862386355164) = -2.7313e-9`) to 4 significant digits. Thus **no** correct evaluator of $F_\chi(3)$ could pass a $10^{-9}$ comparison against the uncalibrated $N = 3\cdot 10^5$ partial sum. Raising $N$ by $10\times$ to $3\cdot 10^6$ shrinks this $N^{-3/2}$ tail by $10^{3/2} \approx 31.62$ to $8.64\times 10^{-11}$ ($T=\{2\}$) and $4.14\times 10^{-11}$ ($T=\{2,3,17\}$), cleanly validating $F_\chi(3)$ below $10^{-9}$. *(See minor prose finding **F1** below regarding the misstated $N^{-1/2}$ rate in `ADDENDUM_PB_ZNS2b:27` and `LL.md:346`.)*

---

## 2. Analytical Re-Derivation (`task2_rederivation_checks.py`)

Script & output: `experiments/PINCE/PB/V2_agy_Z2/task2_rederivation_checks.py`, `experiments/PINCE/PB/V2_agy_Z2/task2_rederivation_checks_output.txt`.

### 2.1 Two-Adic Reduction ($\tilde{V}$ periodic mod $4q$, $L = \operatorname{ord}_q(4)$, $D = 1 - 4^{-Ls}$)
- **Odd-prime Hecke step**: Let $b(n) = [8 \mid n] r_3(n/4) - \frac{1}{2}[n \equiv 3 \pmod 8] r_3(n)$ and $b'(n) = \chi_2(n) b(n)$ with $\chi_2(n) = (-1)^{v_2(n)}$. For every odd prime $p \in T_{\text{odd}}$, $p^2 \equiv 1 \pmod 8$, $\chi_2(p^2 n) = \chi_2(n)$, and $\left(\frac{-(n/4)}{p}\right) = \left(\frac{-n}{p}\right)$ since $4 = 2^2$. Hence $b'(p^2 n) = (p + 1 - (-n/p)) b'(n) - p\,b'(n/p^2)$. Summing on each $p$-adic fiber $p^{2k} n_0$ ($p^2 \nmid n_0$) with $x = p^{-2s}$ and $D_p = (1 - x)(1 - px)$:
  - If $p \parallel n_0$: $\sum_{k \ge 0} b'(p^{2k} n_0) x^k = b'(n_0)/D_p$ with $(-1)^{v_p} = -1$ and $p^{2k} n_0 \equiv 0 \pmod p$ for all $k \ge 0$, satisfied by $\ell_p(0) = \alpha_p + \beta_p = -1$.
  - If $p \nmid n_0$ ($\epsilon = (-n_0/p) \in \{\pm 1\}$): $\sum_{k \ge 0} b'(p^{2k} n_0) x^k = b'(n_0)(1 - \epsilon x)/D_p$ with $(-1)^{v_p} = +1$; since $p^{2k} n_0 \equiv 0 \pmod p$ for $k \ge 1$, $\ell_p(n_0) b'(n_0) + (-1)\sum_{k \ge 1} b'(p^{2k} n_0) x^k = (\ell_p(n_0) + 1 - \frac{1-\epsilon x}{D_p}) b'(n_0) = +\frac{1-\epsilon x}{D_p} b'(n_0)$ iff $\ell_p(n_0) = -1 + \frac{2(1 - \epsilon x)}{D_p} = \alpha_p + \gamma_p \epsilon$.
  By induction across commuting odd primes $p \in T_{\text{odd}}$, $F_\chi(s) = \sum_{n \ge 1} \chi_2(n) b(n) W(n) n^{-s}$ where $W(n) = \prod_{p \in T_{\text{odd}}} \ell_p(n \bmod p)$ has period $q = \prod_{p \in T_{\text{odd}}} p$ ($q = 51$).
- **2-adic summation**:
  - For $n \equiv 3 \pmod 8$: $n$ is odd ($\chi_2(n) = +1$), and mod $8$ squares $\{0, 1, 4\}$ satisfy $x_1^2 + x_2^2 + x_3^2 \equiv 3 \pmod 8 \iff x_1, x_2, x_3 \in 2\mathbb{Z} + 1$, giving $-\frac{1}{2}\sum_{y \in (2\mathbb{Z}+1)^3} W(|y|^2)|y|^{-2s}$.
  - For $8 \mid n$: write $n = 4m$ with $m \ge 2$ even, so $\chi_2(4m) = (-1)^{2 + v_2(m)} = (-1)^{v_2(m)}$. Mod $4$ squares $\{0, 1\}$ satisfy $x_1^2 + x_2^2 + x_3^2 \equiv 0 \pmod 4 \iff 2 \mid x_1, x_2, x_3$, proving **$r_3(4m) = r_3(m)$ unconditionally** for all $m \ge 0$. Every even $m \ge 2$ decomposes uniquely either as $m = 4^j r$ with $r$ odd, $j \ge 1$, $\chi_2 = +1$, or as $m = 4^j r$ with $r \equiv 2 \pmod 4$, $j \ge 0$, $\chi_2 = -1$. Since $\gcd(4, q) = 1$, $L = \operatorname{ord}_q(4)$ is well-defined ($4^4 = 256 = 5\cdot 51 + 1 \implies L = 4$). Writing $j = La + (i + 1)$ (for $r$ odd) and $j = La + i$ (for $r \equiv 2 \pmod 4$) with $a \ge 0, 0 \le i < L$, using $W(4^{La + k} r) = W(4^k r)$ and $\sum_{a \ge 0} 4^{-Las} = (1 - 4^{-Ls})^{-1} = D^{-1}$ ($\operatorname{Re} s > 0$) gives
    $$\tilde{V}(r) = [r \text{ odd}] \frac{1}{D}\sum_{i=0}^{L-1} 4^{-(i+1)s} W(4^{i+2} r) - [r \equiv 2 \pmod 4] \frac{1}{D}\sum_{i=0}^{L-1} 4^{-is} W(4^{i+1} r),$$
    and $\tilde{V}(r) = 0$ when $4 \mid r$ (in particular $\tilde{V}(0) = 0$). By CRT ($\gcd(4, q) = 1$), $\tilde{V}(r)$ is periodic mod $M = 4q = 204$. Every sign, shift, and exponent in `ADDENDUM_PB_ZNS2` §2 and `pb_stageB2.py:70-75` is exact.

### 2.2 Polar Constant $C$ (Gauss Sums vs. Density) and Mellin Split
- With DFTs $\tilde{V}(r) = \sum_{c \bmod 4q} \hat{V}(c) e(cr/(4q))$ and $W(r) = \sum_{a \bmod q} \hat{W}(a) e(ar/q)$, $\Theta(t) = \sum_{n \ge 1} \tilde{b}(n) e^{-\pi n t}$ equals
  $$\Theta(t) = \sum_{c \bmod 4q} \hat{V}(c)\,\theta_3\!\left(\frac{c}{2q} + 4it\right)^3 - \frac{1}{2}\sum_{a \bmod q} \hat{W}(a)\,\theta_2\!\left(\frac{8a}{q} + 4it\right)^3, \qquad \Theta(\infty) = \tilde{V}(0) = 0.$$
- For $z \in \mathbb{C}$ with $\operatorname{Re} z > 0$, 1D Poisson summation on $n = M\ell + r$ ($M = 4q$, $\alpha = 4M^2/z$, $\alpha^{-1/2} = z^{1/2}/(8q)$, dual exponent $\frac{\pi}{4M^2} m^2 z = \frac{\pi}{64 q^2} m^2 z = c_2 m^2 z$) yields
  $$\theta_3\!\left(\frac{c}{2q} + \frac{4i}{z}\right) = \frac{z^{1/2}}{8q} \sum_{m \in \mathbb{Z}} G_0(c; m)\,e^{-c_2 m^2 z}, \qquad G_0(c; m) = \sum_{r=0}^{4q-1} e\!\left(\frac{c r^2 + m r}{4q}\right).$$
- For $\theta_2(\frac{8a}{q} + \frac{4i}{z}) = \sum_{k \in 2\mathbb{Z}+1} e(a k^2/q) e^{-\pi k^2/z}$, writing odd $k = 2q\ell + r$ over the $q$ odd residues $r \in \{1, 3, \dots, 2q-1\}$ ($\alpha_2 = 4q^2/z$, $\alpha_2^{-1/2} = z^{1/2}/(2q)$, dual exponent $\frac{\pi}{4q^2} m^2 z = 16 c_2 m^2 z$) and noting that $\{1, 3, \dots, 2q-1\} \bmod q = \mathbb{Z}/q\mathbb{Z}$ for odd $q$ gives $m = 0$ coefficient $\frac{G(a; q)}{2q} z^{1/2}$.
- Cubing and summing yields $\Theta(1/z) = C z^{3/2} + R(z)$ with
  $$C = \sum_{c \bmod 4q} \hat{V}(c)\frac{G_0(c; 0)^3}{(8q)^3} - \frac{1}{2}\sum_{a \bmod q} \hat{W}(a)\frac{G(a; q)^3}{(2q)^3}.$$
- Expanding $G_0(c; 0)^3 = \sum_{x \in (\mathbb{Z}/4q\mathbb{Z})^3} e(c|x|^2/(4q))$ and $G(a; q)^3 = \sum_{y \in (\mathbb{Z}/q\mathbb{Z})^3} e(a|y|^2/q)$ and inverting the DFTs gives identically (since $(8q)^3 = 8(4q)^3$ and $2(2q)^3 = 8 \cdot 2 q^3$):
  $$C = \frac{1}{8}\left[\operatorname{mean}_{x \bmod 4q} \tilde{V}(|x|^2) - \frac{1}{2}\operatorname{mean}_{y \bmod q} W(|y|^2)\right].$$
  Verified in 256-bit Arb: $|C_{\text{Gauss}}(1.93) - C_{\text{mean}}(1.93)| \le 3.27\times 10^{-76}$.
- Splitting $\pi^{-s}\Gamma(s) F_\chi(s) = \int_{t_0}^\infty t^{s-1}\Theta(t)\,dt + \int_{1/t_0}^\infty u^{-s-1}(C u^{3/2} + R(u))\,du$ for $\operatorname{Re} s > 3/2$ integrates $\int_{1/t_0}^\infty C u^{1/2 - s}\,du = +\frac{C t_0^{s - 3/2}}{s - 3/2}$, matching `pb_stageB2.py:151`.

### 2.3 Remainder Bound $|R(u)|$, $K = 38$, Fast Decay Mechanism, and Complex Bernstein Ellipse
- **Remainder bound & $K = 38$**: Trivial Gauss-sum bounds $|G_0(c; m)| \le 4q$ and $|G_{\text{odd}}(a; m)| \le q$ give $|A| \le \frac{1}{2}|z|^{1/2}$ for $m = 0$ and, pairing $+m$ with $-m$ ($m \ge 1$) and using $e^{-16 c_2 m^2 \operatorname{Re} z} \le e^{-c_2 m^2 \operatorname{Re} z}$ for $\operatorname{Re} z > 0$, $|B| \le |z|^{1/2}\sum_{m \ge 1} e^{-c_2 m^2 \operatorname{Re} z} = |z|^{1/2} E(\operatorname{Re} z)$. Thus
  $$|(A + B)^3 - A^3| \le 3|A|^2|B| + 3|A||B|^2 + |B|^3 \le |z|^{3/2}\left(\frac{3}{4}E + \frac{3}{2}E^2 + E^3\right) \le |z|^{3/2}\frac{3}{4}E(1 + 2E)^2,$$
  proving $|R(z)| \le \text{SA}\,|z|^{3/2} E(\operatorname{Re} z)\frac{3}{4}(1 + 2 E(\operatorname{Re} z))^2$ with $\text{SA} = \sum_c |\hat{V}(c)| + \frac{1}{2}\sum_a |\hat{W}(a)|$. Since $c_2 = \frac{\pi}{64 q^2} \le \frac{\pi}{64} < 0.05$, the condition $c_2 U \ge 1$ automatically implies $U \ge \frac{64}{\pi} > 20.37 > 1$, so $u^{1/2 - \sigma} < 1$ for all $u \ge U$ and $\sigma > 3/2$. For $c_2 u \ge 1$, $m^2 \ge 3m - 2$ ($\forall m \ge 1$) gives $E(u) \le \frac{e^{-c_2 u}}{1 - e^{-3 c_2 u}} \le 1.0524\,e^{-c_2 u} < 2 e^{-c_2 u}$, and $\frac{3}{4}\cdot 2 \cdot (1 + 4)^2 = 37.5 < 38$, proving `TAIL_U <= SA * 38 / c2 * exp(-c2 * U)`.
- **Why $R(u)$ decays much faster than $e^{-c_2 u}$ (why the `C-bound` $4 c_2$ false arm did not discriminate)**:
  - **Both mechanisms hold simultaneously (primal vs. dual view of the same identity)**:
    1. *True period is $2q$, not $4q$*: For every $c, n \in \mathbb{Z}$, $\frac{c(n + 2q)^2}{4q} - \frac{c n^2}{4q} = c n + c q \in \mathbb{Z}$, so the quadratic phase $n \mapsto e(c n^2 / (4q))$ has primal period **$2q$** (half of $4q$).
    2. *Odd dual terms ($m = \pm 1, \pm 3, \dots$) vanish identically*: Equivalently, in $G_0(c; m) = \sum_{r=0}^{4q-1} e((c r^2 + m r)/(4q))$, pairing $r$ with $r + 2q$ multiplies the summand by $e(2qm/(4q)) = (-1)^m$, so **$G_0(c; m) = 0$ identically for all odd $m$** (verified in Arb: $\max_{c, m \in \{1,3,5\}} |G_0(c; m)| \le 1.44\times 10^{-73}$). At $m = \pm 2$, CRT factorization mod $2 \times q$ gives $|G_0(c; 2)| = 2|1 + i^{cq + 2}| \cdot |G_q(c; 1)| \ne 0$ for $96/204$ residues $c \bmod 204$ ($\max_c |G_0(c; 2)| = 4\sqrt{51} \approx 28.566$ vs. trivial bound $204$).
  - Hence the **exact leading asymptotic** of $|R(u)|$ at $s = 1.93$ is
    $$|R(u)| \sim \left|\sum_{c \bmod 4q} \hat{V}(c)\frac{3 G_0(c; 0)^2 (G_0(c; 2) + G_0(c; -2))}{(8q)^3}\right| u^{3/2} e^{-4 c_2 u} = 1.666078\times 10^{-4}\,u^{3/2} e^{-4 c_2 u},$$
    matching the full Arb evaluation of $|R(u)|$ to 6 significant digits at $c_2 u \in \{5, 10, 20\}$ (`4.68292e-5`, `2.73006e-13`, `3.28048e-30`). Because the **true** decay exponent is **exactly $4 c_2 = \pi/(16 q^2)$** — identical to the exponent chosen for the `C-bound` false arm — and the Gauss-sum prefactor is $7.17\times 10^4$ times smaller than $\frac{3}{2}\text{SA}$ due to $O(q^{-3/2})$ square-root cancellation, the $4 c_2$ "false arm" is actually a valid upper bound on $|R(u)|$. Testing false arms with exponent $> 4 c_2$ (`task2_rederivation_checks.py`) discriminates immediately: $5 c_2$ fails at $2/6$ points and $8 c_2$ fails at $4/6$ points.
- **Validity on the complex Bernstein ellipse $E_4$**:
  - **Yes, rigorously valid.** On every segment $[u_1, u_2]$ ($u_2 \le 2 u_1$), $z(w) = m + h w$ on $E_4$ ($\rho = 4$) satisfies $\operatorname{Re} z \ge m - \frac{17}{8}h > 0$ ($\ge 0.4375 u_1 > 0$) and $|z| \le m + \frac{17}{8}h$. Thus $E_4 \subset \{\operatorname{Re} z > 0\}$ stays strictly off the branch cut $(-\infty, 0]$ of $z^{1/2}$, $z^{3/2} = (z^{1/2})^3$, and $z^{-s-1}$, while $\operatorname{Im}(\frac{c}{2q} + \frac{4i}{z}) = \frac{4\operatorname{Re} z}{|z|^2} > 0$ stays in $\mathcal{H}$. Therefore $f(z) = z^{-s-1} R(z)$ is holomorphic inside and on $E_4$, Poisson summation holds by analytic continuation on $\{\operatorname{Re} z > 0\}$ with dual prefactor $|\alpha^{-1/2}| = |z|^{1/2}/(2M)$ and dual exponential $|e^{-c_2 m^2 z}| = e^{-c_2 m^2 \operatorname{Re} z}$, both upper bounds $a_1 = \frac{1}{2}\sqrt{\pi/(c_2 \operatorname{Re} z)}$ and $a_2 = e^{-c_2 \operatorname{Re} z}/(1 - e^{-3 c_2 \operatorname{Re} z})$ hold for all $\operatorname{Re} z > 0$, and $|z^{-s-1}| = |z|^{-\sigma-1} e^{\gamma\arg z} \le (\operatorname{Re} z)^{-\sigma-1} e^{|\gamma|\pi/2}$ since $\sigma + 1 > 0$ and $|\arg z| < \pi/2$. Verified in Arb across 160 complex points on $E_4$ over 5 segments: $\max |f(z)|/M_b = 4.66\times 10^{-4} < 1$.

---

## 3. Independent Arb Recomputation of $F_\chi(1.93)$ and $F_\chi(1.96)$ (`recompute_z2_independent.py`)

Script & outputs: `experiments/PINCE/PB/V2_agy_Z2/recompute_z2_independent.py`, `recompute_z2_independent_output.txt`, `recompute_z2_independent.json`.

Implemented from scratch at **320-bit precision** with zero code shared with `pb_stageB2.py`:
- Uses a **mod-$q$ ($q = 51$) $(\theta_3, \theta_4)$ decomposition** via $[r \text{ odd}] = \frac{1 - (-1)^r}{2}$ and $[r \equiv 2 \pmod 4] = \frac{1 + (-1)^r - i^r - (-i)^r}{4}$ (`153` `modular_theta` evaluations per node, no $4q$-point DFT $\hat{V}(c)$), CRT-factorized mod-$4 \times \text{mod-}51$ polar constant $C$, 48-node Gauss–Legendre quadrature on $1.5\times$ geometric segments with the proven $2q$-period exponent $c_{\text{true}} = \pi/(16 q^2)$, cross-checked on $[1, 4]$ against FLINT's built-in adaptive validated integrator `acb.integral` (agreement $\le 1.8\times 10^{-51}$), and evaluated across **three distinct Mellin split points** $t_0 \in \{0.75, 1.0, 1.5\}$:

| $s$ | $t_0$ | Independent 320-bit $F_\chi(s)$ | Stored `B/Z2_zns_2_3_17.json` (256-bit) | Overlap | Sign |
|---|---|---|---|---|---|
| `1.93` | `0.75` | `[-0.021792044827471921982702556129845283 +/- 3.81e-37]` | `[-0.02179204482747192198270256 +/- 3.88e-27]` | **Yes** | **`-1`** |
| `1.93` | `1.0` | `[-0.021792044827471921982702556129845283 +/- 3.81e-37]` | idem (`|diff| <= 7.75e-27`) | **Yes** | **`-1`** |
| `1.93` | `1.5` | `[-0.021792044827471921982702556129845283 +/- 3.81e-37]` | idem (mutual $t_0$ diff $\le 3.70\times 10^{-48}$) | **Yes** | **`-1`** |
| `1.96` | `0.75` | `[+0.011194666920453610078301502924347159 +/- 3.92e-37]` | `[0.01119466692045361007830150 +/- 2.93e-27]` | **Yes** | **`+1`** |
| `1.96` | `1.0` | `[+0.011194666920453610078301502924347159 +/- 3.92e-37]` | idem (`|diff| <= 5.85e-27`) | **Yes** | **`+1`** |
| `1.96` | `1.5` | `[+0.011194666920453610078301502924347159 +/- 3.92e-37]` | idem (mutual $t_0$ diff $\le 3.79\times 10^{-48}$) | **Yes** | **`+1`** |

Both values and opposite signs (`-1` at `1.93`, `+1` at `1.96`) are confirmed. Secant warm-up followed by certified 320-bit Arb sign-bracketing (`task4_redteam_and_regression.py`) further pinpoints the certified root $\sigma_0$ to 39 decimal digits:
$$\sigma_0 \in [1.94916383796393851516617800547099763305914,\; 1.94916383796393851516617800547099763306114].$$

---

## 4. Red-Team Audit of `pb_check.py` Two-Adic Mode & Non-Regression

Scripts & outputs: `experiments/PINCE/PB/V2_agy_Z2/task4_redteam_and_regression.py`, `task4_redteam_and_regression_output.txt`, `test_wc4_wc5_exact.py`, `test_wc4_wc5_exact_output.txt`, `wrong_certs/wc1..wc9`.

### 4.1 Nine Adversarial Two-Adic Wrong Certificates (`V2_agy_Z2/wrong_certs/`)
- **Under `pb_check.py`'s honest-enclosure contract** (`pb_check.py:18-26`, `RESULT_PB_B.md` §10: each `value_re` encloses the full ball evaluation of the formula at some real point of its stored `s` ball), **zero `(S)` soundness failures exist**: all 4 honest-enclosure false-bracket attacks (`wc1..wc4`) are **refused (`rc = 1`)**, and since $F_\chi(\sigma)$ is real-analytic and pole-free on $(3/2, \infty)$ ($D(\sigma) > 7/8 > 0$, $D_p(\sigma) > 0$, and `arb(lo) > 1.5` blocks crossing the $s = 3/2$ pole), IVT guarantees a root in `[lo, hi]`.
- **Attacking stored two-adic polar uncertainty (`wc5`)**: When `C_polar_re` is an **honest, true Arb ball** (`[C_true - 3.0e-11 +/- 3.4e-11]`, satisfying `tight(..., REL_ERR = 2^-30)` and `.overlaps(Crec)`) and `value_re`'s midpoint is the **exact 256-bit evaluation of the Stage-B2 formula using `mid(C_polar_re)`** without propagating `rad(C_polar_re)` into `vr` (`vr = 2 * need ~ 1.3e-36`), `pb_check.py` **ACCEPTS (`rc = 0`)** and prints the **false bracket** `[1.9491638379640385..., 1.9600...]` (`lo - sigma_0 = +1.0000e-13 > 0`), because `pb_check.py:316` omits `rad(C_polar_re)` (and `rad(C_polar_im)`) from `need`. Under `RESULT_PB_B.md` §10 (`B6-F3`), dropping a ball's radius during evaluation violates the producer's enclosure premise (and unmodified `pb_stageB2.py` never does so), so we classify **F2** as **`(M)`** under the stated contract while flagging its false-bracket mechanism for untrusted producers.
- **Four additional two-adic schema/metadata wrong certificates (`wc6..wc9`)** are **accepted (`rc = 0`)** with valid brackets containing $\sigma_0$ (pure **`(M)`** findings **F3–F5**).

| Certificate (`V2_agy_Z2/wrong_certs/`) | CLI mode | `pb_check.py` | Printed hull contains $\sigma_0$? | Class | Attack Vector & Outcome |
|---|---|---|---|---|---|
| `wc1_false_bracket_T2_rootless_q1_GLn1_c2U_boundary.json` | 2-arg | `REFUSE` (`rc=1`) | N/A | Refused `(S)` attempt | Rootless $T=[2], q=1, L=1$ ($F_\chi < 0$ on all $(3/2,\infty)$) at extreme boundary $N=1, \text{GLn}=1, c_2 U = 1.03$ with honest Stage-B2 balls: bounds hold, refused (`no sign change`). |
| `wc2_false_bracket_above_root_honest_prec128_inflated_4096.json` | 2-arg | `REFUSE` (`rc=1`) | N/A | Refused `(S)` attempt | False bracket $[\sigma_0 + 10^{-34}, 1.96]$ evaluated honestly at `prec=128` then inflated to `prec=4096` (`B4-F4`): 128-bit ball contains `0`, refused (`value interval contains 0`). |
| `wc3_false_bracket_touching_s_balls_above_root.json` | 2-arg | `REFUSE` (`rc=1`) | N/A | Refused `(S)` attempt | False bracket above $\sigma_0$ with boundary-touching `s` balls `[1.955 - 2^-93 +/- 2^-93]` and `[1.955 + 2^-93 +/- 2^-93]` (`< REL_S = 2^-90`): refused (`s balls are not disjoint`). |
| `wc4_false_bracket_near_pole_1p5_outward_crosses_pole.json` | 2-arg | `REFUSE` (`rc=1`) | N/A | Refused `(S)` attempt | Two-adic pole-crossing test at $s_a = 1.5 + 10^{-35} > 3/2$ with exact two-adic bounds at $s_a$: outward rounding steps to `1.4999...986 < 1.5` (across the $s=3/2$ simple pole), refused at `pb_check.py:333` (`B6-F1`). |
| `wc5_false_bracket_Cpolar_REL_ERR_shift_unpropagated_radius.json` | 2-arg | **`ACCEPT` (`rc=0`)** | **No** (`lo - sigma_0 = +1.0e-13`) | **`(M)`** *(contract `B6-F3`; `(S)` if producer drops `rad(C)`)* | True `C_polar_re` ball `[C_true - 3e-11 +/- 3.4e-11]` (`< 2^-30|C|`) + exact 256-bit Stage-B2 formula at `mid(C_polar_re)` with `vr = 2*need` at $s_a = \sigma_0 + 10^{-13}$: shifts formula by $-4.8\times 10^{-13}$ (`U^(3/2-s)/(s-3/2)` leakage) because `pb_check.py:316` omits `rad(C_polar_re)` from `need`. |
| `wc6_M_T_float_2p0_accepted.json` | 2-arg | **`ACCEPT` (`rc=0`)** | **Yes** | **`(M)`** | `"T": [2.0, 3, 17]` accepted (`2 in T` and `p != 2` strip float `2.0` before `is_int` check, `pb_check.py:129-131`). |
| `wc7_M_Cpolar_control_nonnumeric_inf_accepted.json` | 2-arg | **`ACCEPT` (`rc=0`)** | **Yes** | **`(M)`** | `"C-polar": [{"s": "NOT_A_NUMBER", "gauss": "inf", "mean": "-999999.0", "ok": true}]` accepted (`pb_check.py:140-144`). |
| `wc8_M_Cpolar_im_1e200_radius_accepted.json` | 2-arg | **`ACCEPT` (`rc=0`)** | **Yes** | **`(M)`** | `"C_polar_im": "[-1e200 +/- 2e200]"` accepted on both bracket points (`pb_check.py:161, 268`). |
| `wc9_M_4arg_unselected_invalid_L_Cpolar_domain_accepted.json` | 4-arg `1.93 1.96` | **`ACCEPT` (`rc=0`)** | **Yes** | **`(M)`** | Unselected 3rd row with `Re s = 0.5 < 3/2`, `"L": -999999`, `"C_polar_re": "999999.0"`, `"C_polar_im": "999999.0"` accepted (`pb_check.py:157-178, 265-269`). |

### 4.2 Non-Regression & Integrity Confirmation
- **`SHA256SUMS`**: `sha256sum -c --quiet SHA256SUMS` → **`rc = 0`** (all tracked files intact).
- **Committed Stage-B certificates (`6/6` accepted, `rc = 0`)**:
  - `B/Z2_zns_2_3_17.json` → `ACCEPT`, `[1.92999999999999999999999999999999951, 1.96000000000000000000000000000000050]`
  - `B/Z1_zns_7_11_19.json` → `ACCEPT`, `[1.85499999999999999999999999999999971, 1.88000000000000000000000000000000029]`
  - `B/B0_cscl_11.json` → `ACCEPT`, `[1.87299999999999999999999999999999951, 1.89300000000000000000000000000000049]`
  - `B/B1_nacl_bracket.json` → `ACCEPT`, `[1.78999999999999999999999999999999952, 1.81500000000000000000000000000000048]`
  - `B/B1_nacl_3_5_11_17_29.json 1.79 1.815` → `ACCEPT`, `[1.78999999999999999999999999999999952, 1.81500000000000000000000000000000048]`
  - `B/B2_cscl_7_11_19.json` → `ACCEPT`, `[2.09999999999999999999999999999999949, 2.13000000000000000000000000000000031]`
- **Committed mutants (`215/215` refused, `rc = 1`)**: including `45/45` `Z2_*` mutants and `43/43` `Z1_*` mutants.

---

## Findings (Severity, `file:line`, Classification, Evidence)

- **[F1 — MINOR | Documentation]** `experiments/PINCE/ADDENDUM_PB_ZNS2b_2026-12-28.md:27` and `LL.md:346`
  - **Evidence**: Both texts state that the `C-direct` sharp-sum residual for $T = \{2\}$ at $s = 3$ decays as $N^{-1/2}$ with values `≈ 2,7 → 1,1 → 0,1 ·10⁻⁹` at $N \in \{3\cdot 10^5, 10^6, 3\cdot 10^6\}$. From the table at `ADDENDUM_PB_ZNS2b_2026-12-28.md:23`, $|-0.1862386377989 - (-0.1862386382477)| = 4.488\times 10^{-10}$ (not $1.1\times 10^{-9}$), and the sequence $2.731\times 10^{-9} \to 4.488\times 10^{-10} \to 8.637\times 10^{-11}$ decays as **$N^{-3/2}$** (factor $10^{3/2} \approx 31.62$ across $3\cdot 10^5 \to 3\cdot 10^6$), matching the exact analytical polar-residue tail $\frac{\pi}{7} N^{-3/2}$. Does not affect any certificate or Arb bound.

- **[F2 — MINOR | Checker `(M)` under `RESULT_PB_B.md` §10 honest-enclosure contract (`(S)` if an external producer omits ball propagation of `C_polar_re`)]** `experiments/PINCE/PB/pb_check.py:161,268,316`
  - **Evidence**: `wrong_certs/wc5_false_bracket_Cpolar_REL_ERR_shift_unpropagated_radius.json`, `wrong_certs/wc8_M_Cpolar_im_1e200_radius_accepted.json`, `test_wc4_wc5_exact_output.txt`.
  - Line `161` allows `C_polar_re` to have relative radius up to `REL_ERR = 2^-30` ($\approx 9.31\times 10^{-10}$, i.e. $\pm 3.59\times 10^{-11}$ for `Z2`) and parses `C_polar_im` with `num()` (allowing radius $2\times 10^{200}$ in `wc8` as long as `0` is contained, line `268`), while line `316` (`need = (up(tail_d + tail_u + qerr, stored) * scale).upper()`) does not include any polar-constant uncertainty term from `rad(C_polar_re)`, `rad(C_polar_im)`, or `rad(Crec)`. In `wc5`, `C_polar_re` is a valid ball `[C_true - 3.0e-11 +/- 3.4e-11]` containing $C_{\text{true}}(s_a)$ at $s_a = \sigma_0 + 10^{-13}$, and evaluating the exact Stage-B2 Mellin+GL40 formula at `mid(C_polar_re)` without propagating `rad(C_polar_re)` shifts the formula by $\delta_C \frac{U^{3/2 - s}}{s - 3/2}\frac{\pi^s}{\Gamma(s)} \approx -4.8\times 10^{-13}$ (`vr = 2*need ~ 1.3e-36`), causing `pb_check.py` to print `ACCEPT` on `[1.9491638379640385..., 1.9600...]` (`10^{-13}` above $\sigma_0$). Unmodified `pb_stageB2.py` propagates `C`'s full `acb` ball radius (`rad(C) ~ 3e-42` in `Z2`) and cannot produce `wc5`.

- **[F3 — MINOR | Checker `(M)`]** `experiments/PINCE/PB/pb_check.py:129-131`
  - **Evidence**: `wrong_certs/wc6_M_T_float_2p0_accepted.json`, `task4_redteam_and_regression_output.txt`.
  - `TWO = type(T) is list and 2 in T and X == "zns"` and `TO = [p for p in T if p != 2]` match JSON float `2.0` (`2 == 2.0` in Python) and strip it before `all(is_odd_prime(p) for p in TO)` checks `type(p) is int`. Thus `"T": [2.0, 3, 17]` is accepted (`rc = 0`), contradicting `pb_check.py:3` (`JSON types exact`) and the refusal of `Z2_q_float.json` / `Z2_GLn_float.json`.

- **[F4 — MINOR | Checker `(M)`]** `experiments/PINCE/PB/pb_check.py:140-144`
  - **Evidence**: `wrong_certs/wc7_M_Cpolar_control_nonnumeric_inf_accepted.json`, `task4_redteam_and_regression_output.txt`.
  - `controls["C-polar"]` only checks `type(e[k]) is str and e[k].isascii()` for `k in ("s", "gauss", "mean")` with `e["ok"] is True`, never calling `num()` or `.overlaps()`. Non-numeric, infinite, and contradictory strings (`{"s": "NOT_A_NUMBER", "gauss": "inf", "mean": "-999999.0", "ok": true}`) are accepted (`rc = 0`), contradicting `pb_check.py:3-4` (`every number finite`).

- **[F5 — MINOR | Checker `(M)`]** `experiments/PINCE/PB/pb_check.py:157-178,265-269`
  - **Evidence**: `wrong_certs/wc9_M_4arg_unselected_invalid_L_Cpolar_domain_accepted.json`, `task4_redteam_and_regression_output.txt`.
  - Consistent with known Pass-6 limitation `B6-F4`, unselected rows in 4-arg mode (`pb_check.py cert.json 1.93 1.96`) also skip the new two-adic checks `L == ord_q(4)`, `C_polar_re.overlaps(Crec)`, `C_polar_im.contains(0)`, and `Re s > 3/2`, accepting `"L": -999999`, `"C_polar_re": "999999.0"`, `"C_polar_im": "999999.0"`, and `Re s = 0.5`.

---

## Commands Run

```bash
PY=<python with python-flint>
timeout 240 taskset -c 2,3 nice -n 19 $PY -I experiments/PINCE/PB/V2_agy_Z2/task2_rederivation_checks.py
timeout 240 taskset -c 2,3 nice -n 19 $PY -I experiments/PINCE/PB/V2_agy_Z2/recompute_z2_independent.py
timeout 240 taskset -c 2,3 nice -n 19 $PY -I experiments/PINCE/PB/V2_agy_Z2/task4_redteam_and_regression.py
timeout 240 taskset -c 2,3 nice -n 19 $PY -I experiments/PINCE/PB/V2_agy_Z2/test_wc4_wc5_exact.py
```

---

## Not verified
- Imported conditional mathematical hypotheses stated in `RESULT_PB_ZNS.md` §1 & §5: Righetti (`arXiv:1601.05212`, Theorem B) linking twisted Dirichlet series roots on $(3/2, \infty)$ to the Bohr abscissa $\sigma^*(\text{ZnS})$, and a full analytic/Lean proof of the weight-$3/2$ Hecke relation $r_3(p^2 n) = (p + 1 - (-n/p))r_3(n) - p\,r_3(n/p^2)$ for odd primes $p \in \{3, 17\}$ beyond fiber verification and finite checks. (The 2-adic step $r_3(4m) = r_3(m)$ itself **was** verified analytically without conditions.)
- Zero-free half-plane upper jaw $\sigma^*(\text{ZnS}) \le 2.200$ from `PINCE-PC` (outside VR-25 scope).
- Midpoint recomputation of earlier certificates `Z1`, `B0`, `B1`, `B2` (covered by VR-23 and VR-24; only `pb_check.py` non-regression acceptance was verified here).
- External timestamp notarization of local tags `prereg/PINCE-PB-ZNS2` and `prereg/PINCE-PB-ZNS2b` prior to `d80861b` (verified only against local git commit/tag DAG, SHA-256 digests, and wall-clock runtime consistency).
