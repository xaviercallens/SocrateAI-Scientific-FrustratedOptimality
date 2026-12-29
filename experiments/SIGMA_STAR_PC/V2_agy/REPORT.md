# VR-30 — Independent Verification of P-C Stage 0 ($\sigma^*(\text{NaCl})$ via Hecke Structure)

- **Verifier**: Antigravity (Gemini), independent implementation (no producer modules imported).
- **Target**: `experiments/SIGMA_STAR_PC/` on branch `agora/claude/sigma-star-pc` (`PREREG_PC0.md` tag `prereg/SIGMA-PC-0`, `ADDENDUM_PC0_a1.md` tag `prereg/SIGMA-PC-0a1`, `RESULT_PC0.md`, `pc_coef.py`, `pc_identity.py`, `pc_search.py`, `runs/*.json`).
- **Environment**: `D:\xdev\optfrust-pb2b-run\venv\Scripts\python.exe` (Python 3.11.9, `numpy 2.4.6`, `scipy 1.17.1`, `python-flint 0.9.0`, `OPENBLAS_NUM_THREADS=1`).
- **Date**: 29 Dec. 2026.

## Verdict: `accept_with_notes`

The core mathematical and computational results of Stage 0 are **verified independently**:
1. The Euler-product factorization $Z_\phi(s) = E_\phi(s)^{-1} G_\phi(s)$ and **Identity S** follow rigorously from (H) and $r_3(4n) = r_3(n)$, with exact signs, factor $2$ at $u = 4$, Möbius function, and Jacobi symbols.
2. Recomputing $r_3(0..200000)$ in exact integers (both FLINT `fmpz_poly` and direct integer accumulation, zero FFT) and $g = b * c$ confirms **0 mismatches** for Identity S on all $1 \le n \le 200000$, and reproduces all three false-arm failure counts (`14,295`, `17,829`, `19,084`).
3. Direct ungrouped evaluation of `best.phi`/`best.sigma` from `g_P41_N200000.json` and `g_P199_N200000.json` confirms the zeros on $g$ (`9.10e-15`, `1.00e-13`) and gives the expected $\sim 3 \times 10^{-5}$ finite-$N$ truncation residual on $b$ (NaCl directly).
4. Independent optimization (exhaustive $2^{13}$ real characters, multi-start L-BFGS-B on $\frac{1}{2}|F|^2$, upward continuation + bisection, penalty-method $\max\{\operatorname{Re} F \mid \operatorname{Im} F = 0\}$, support-function probes, and Differential Evolution on $P = 41$) **matches** $\sigma_{\max}(41) = 1.870115$ and $\sigma_{\max}(199) = 1.917380$ and **cannot beat them**.

However, **7 findings (D1–D7, three medium, four minor)** require correction or qualification in `RESULT_PC0.md` before citing Stage 0 numbers — most notably: `RESULT_PC0.md` was written while 4 of 5 addendum runs were still running (D1), 100% of SLSQP runs at $P = 797$ and $P = 1597$ exited unconverged at `maxiter = 500` (`status = 9`, D2), and the headline reading `"Le vrai σ* est probablement près de 1,94"` (`± 0,01`) understates systematic downward biases from fixed-$N$ Cesàro smoothing and SLSQP non-convergence (D3). No epistemic tier is promoted.

---

## Task 1 — Analytical Derivation of $Z_\phi = E_\phi^{-1} G_\phi$ and Identity S

**Status: Verified by hand.**

### 1.1 Unique Decomposition
Every integer $n \ge 1$ decomposes uniquely as
$$n = 4^a \cdot n_0 \cdot \ell^2, \qquad a \ge 0,\quad n_0 = 2^r m \text{ squarefree } (r \in \{0,1\},\; m \text{ odd squarefree}),\quad \ell \ge 1 \text{ odd}.$$
Uniqueness: $r = v_2(n) \bmod 2$, $a = \lfloor v_2(n)/2 \rfloor$, and for each odd prime $p$, $v_p(m) = v_p(n) \bmod 2 \in \{0,1\}$ and $v_p(\ell) = \lfloor v_p(n)/2 \rfloor$.

### 1.2 The 2-adic Chain ($4^a$)
From $r_3(4n) = r_3(n)$ (since $x^2+y^2+z^2 \equiv 0 \pmod 4 \iff 2 \mid x,y,z$), induction gives $r_3(4^a N') = r_3(N')$ for all $a \ge 0$, $N' \ge 1$. Let $Y = \chi(4) 4^{-s} = \chi(2)^2 4^{-s}$; for $\sigma > 3/2$, $|Y| = 4^{-\sigma} < 1/8$.
- **Case $r = 0$ ($N' = m\ell^2$ odd)**: $b(N') = -r_3(N')$ at $a = 0$, while $4^a N'$ is even for $a \ge 1$, so $b(4^a N') = +r_3(N')$:
  $$\sum_{a=0}^{\infty} b(4^a N') \chi(4)^a 4^{-as} = r_3(N') \left(-1 + \sum_{a=1}^{\infty} Y^a\right) = r_3(N') \frac{-1 + 2Y}{1 - Y} = r_3(N') \frac{-(1 - 2Y)}{1 - Y}.$$
  Multiplying by $(1 - Y)$ leaves $-1 + 2\chi(4)4^{-s}$: sign $-1$ at $u = 1$, factor $+2$ at $u = 4$, and $0$ for $a \ge 2$.
- **Case $r = 1$ ($N' = 2m\ell^2 \equiv 2 \pmod 4$, even)**: $4^a N'$ is even for all $a \ge 0$, so $b(4^a N') = +r_3(N')$:
  $$\sum_{a=0}^{\infty} b(4^a N') \chi(4)^a 4^{-as} = r_3(N') \frac{1}{1 - Y}.$$
  Multiplying by $(1 - Y)$ leaves $+1$ at $u = 2$ and $0$ for $a \ge 1$.

Thus $v_2(n) \ge 3$ gives coefficient $0$, and only $u = 2^{v_2(n)} \in \{1, 2, 4\}$ survives.

### 1.3 Odd Prime Chains from (H)
Fix squarefree $n_0 = 2^r m$ and an odd prime $p$. Let $M$ be any positive integer with $p^2 \nmid M$ of the form $M = n_0 (\ell')^2$ ($p \nmid \ell'$). Apply relation (H),
$$r_3(p^2 n) = \left(p + 1 - \left(\frac{-n}{p}\right)\right) r_3(n) - p\, r_3(n/p^2):$$
- At $j = 0$ ($n = M$): $M/p^2 \notin \mathbb{Z}$, so $r_3(M/p^2) = 0$. Since $\gcd(\ell', p) = 1$, $\left(\frac{-M}{p}\right) = \left(\frac{-n_0}{p}\right) \left(\frac{(\ell')^2}{p}\right) = \left(\frac{-n_0}{p}\right) =: \varepsilon_p$ (this holds both for $p \nmid n_0$ and for $p \mid n_0$, where both sides vanish). Thus
  $$r_3(p^2 M) = (p + 1 - \varepsilon_p) r_3(M).$$
- At $j \ge 1$ ($n = p^{2j} M$): $p \mid n$, so $\left(\frac{-n}{p}\right) = 0$, and $n/p^2 = p^{2(j-1)} M \in \mathbb{Z}$, giving
  $$r_3(p^{2(j+1)} M) = (p + 1) r_3(p^{2j} M) - p\, r_3(p^{2(j-1)} M).$$

Hence $r_3(p^{2j} M) = r_3(M) f_{p, n_0}(j)$, where $f(0) = 1$, $f(1) = p + 1 - \varepsilon_p$, and $f(j+1) = (p+1)f(j) - p f(j-1)$ for $j \ge 1$. Since $f_{p, n_0}$ depends only on $(p, n_0)$ and not on $\ell'$, induction on the number of distinct odd prime factors of $\ell = \prod_{p \text{ odd}} p^{j_p}$ gives
$$r_3(n_0 \ell^2) = r_3(n_0) \prod_{p \mid \ell} f_{p, n_0}(j_p).$$
Solving the recurrence gives $f(j) = \frac{p^{j+1}-1}{p-1} - \varepsilon_p \frac{p^j-1}{p-1} \le 2 p^j$, so with $X = \chi(p)^2 p^{-2s}$ we have $|pX| = p^{1-2\sigma} < 1$ for $\sigma > 1$ (in particular $\sigma > 3/2$). Multiplying $S(X) = \sum_{j \ge 0} f(j) X^j$ by $1 - (p+1)X + pX^2 = (1 - X)(1 - pX)$ kills all terms $X^j$ for $j \ge 2$ and leaves $1 + (f(1) - (p+1))X = 1 - \varepsilon_p X$:
$$\sum_{j=0}^{\infty} f_{p, n_0}(j) \chi(p)^{2j} p^{-2js} = \frac{1 - \left(\frac{-n_0}{p}\right) \chi(p)^2 p^{-2s}}{(1 - \chi(p)^2 p^{-2s})(1 - p\chi(p)^2 p^{-2s})}.$$

### 1.4 Factorization, Convergence, and Identity S
Since $r_3(n) \ll n^{1/2+\varepsilon}$, $Z_\phi(s)$ converges absolutely for $\sigma > 3/2$. The Euler factor
$$E_\phi(s) := (1 - \chi(4)4^{-s}) \prod_{p \text{ odd}} (1 - \chi(p)^2 p^{-2s})(1 - p\chi(p)^2 p^{-2s}) = \sum_{n=1}^{\infty} c(n)\chi(n) n^{-s}$$
converges absolutely and is non-zero for all $\sigma > 1$ (since $\sum_p p^{1-2\sigma} < \infty$). Rearranging the absolutely convergent sum for $\sigma > 3/2$ yields $Z_\phi(s) = E_\phi(s)^{-1} G_\phi(s)$, i.e., $G_\phi(s) = Z_\phi(s) E_\phi(s)$ with Dirichlet coefficients $g = b * c$, and $Z_\phi(s) = 0 \iff G_\phi(s) = 0$ for $\sigma > 3/2$.

Expanding the numerator product for fixed squarefree $n_0 \in \{m, 2m\}$:
$$\prod_{p \text{ odd}} \left(1 - \left(\frac{-n_0}{p}\right)\chi(p)^2 p^{-2s}\right) = \sum_{\substack{k \ge 1 \\ k \text{ odd sqfree}}} \left(\prod_{p \mid k} (-1)\left(\frac{-n_0}{p}\right)\right) \chi(k^2) k^{-2s} = \sum_{\substack{k \ge 1 \\ k \text{ odd sqfree} \\ \gcd(k, m) = 1}} \mu(k) J(-n_0, k) \chi(k^2) k^{-2s},$$
where $\prod_{p \mid k} (-1) = \mu(k)$ and $\prod_{p \mid k} \left(\frac{-n_0}{p}\right) = J(-n_0, k)$, which vanishes whenever $\gcd(k, m) > 1$. Combining with §1.2 gives $g(n) = 0$ unless $n = u \cdot m \cdot k^2$ with $u \in \{1, 2, 4\}$, $m$ odd squarefree, $k$ odd squarefree, $\gcd(m, k) = 1$ (uniquely determined by $v_p(n)$), in which case:
$$g(m k^2) = -r_3(m)\mu(k)J(-m, k), \qquad g(4 m k^2) = 2 r_3(m)\mu(k)J(-m, k), \qquad g(2 m k^2) = r_3(2m)\mu(k)J(-2m, k).$$
All signs, the factor $2$ at $u = 4$, and the support condition match `PREREG_PC0.md` §3 exactly.

*Minor notational note*: In the $L$-function rewriting in `PREREG_PC0.md` §3, $1/L^{(2m)}_\phi(2s, (-m/\cdot))$ twists by $\chi_\phi(k^2) = \chi_\phi(k)^2 = \chi_{2\phi}(k)$ rather than $\chi_\phi(k)$; in `RESULT_PC0.md` §1, the shorthand $\sum_m r_3(m)\chi(m)m^{-s}/L(2s, (-m/\cdot))$ also drops both the $\chi^2$ twist and the omitted Euler factor at $p = 2$.

---

## Task 2 — Exact-Integer Verification of Identity S ($n \le 200000$)

**Status: Verified (0 mismatches).**
Script: `v2_task2_identity.py`; output: `v2_task2_output.txt`.

- **Exact $r_3(0..200000)$ (no FFT)**: computed twice independently in exact integer arithmetic:
  1. FLINT `fmpz_poly` exact polynomial cubing of $\theta(q) = 1 + 2\sum_{k=1}^{447} q^{k^2}$ truncated at $q^{200000}$ (0.25 s);
  2. Direct exact `int64` square accumulation $r_2(n)$ then shift-add convolution $r_3 = r_2 * r_1$ (0.27 s).
  Result: **0 mismatches** between the two methods; $\max_{n \le 200000} r_3(n) = 10728$; $r_3(4n) = r_3(n)$ verified for all $1 \le n \le 50000$.
- **Exact $b, c, g = b * c$**: $c$ constructed by explicit integer Dirichlet multiplication of $(1 - 4^{-s})$ and $\prod_{3 \le p \le 447} (1 - (p+1)p^{-2s} + p p^{-4s})$ (`320` nonzero entries), convolved with $b(n) = (-1)^n r_3(n)$ (`166,670` nonzero entries) to yield $g$ (`136,675` nonzero entries). First 12 values:
  - $b(1..12) = [-6, 12, -8, 6, -24, 24, 0, 12, -30, 24, -24, 8]$
  - $g(1..12) = [-6, 12, -8, 12, -24, 24, 0, 0, -6, 24, -24, 16]$
- **Identity S and false arms ($1 \le n \le 200000$)**:

| Arm | Definition | Mismatches (V2 exact) | Producer (`pc_identity_output.txt`) | First 5 mismatches `(n, g_exact, pred)` |
|---|---|---:|---:|---|
| **S** | Identity S | **0** | 0 | — |
| **a** | $J(m, k)$ instead of $J(-m, k)$ | **14,295** | 14,295 | `(9,-6,6), (18,-12,12), (36,12,-12), (45,24,-24), (49,-6,6)` |
| **b** | factor $1$ instead of $2$ at $u=4$ | **17,829** | 17,829 | `(4,12,6), (12,16,8), (20,48,24), (36,12,6), (44,48,24)` |
| **c** | $\mu(k)$ omitted | **19,084** | 19,084 | `(9,-6,6), (18,-12,12), (25,6,-6), (36,12,-12), (45,24,-24)` |

Exact agreement on every count and index.

---

## Task 3 — Independent Evaluation of Reported Zeros ($x = g$ and $x = b$)

**Status: Verified.**
Script: `v2_task3_zeros.py`; output: `v2_task3_output.txt`.

Evaluated directly over all $1 \le n \le 200000$ (no torus-class grouping, using our exact `g` and `b` tables):
$$F(\sigma, \phi) = \sum_{n=1}^{N} x(n) \left(1 - \frac{n}{N}\right)^2 n^{-\sigma} \exp\!\left(i \sum_{p \le P} \phi_p v_p(n)\right).$$

| Source JSON (`best`) | $\sigma$ | Series $x$ | $\|F(\sigma, \phi)\|$ | $\sum \|x w n^{-\sigma}\|$ | $\|F\| / \sum \|x w n^{-\sigma}\|$ | $\|F\| / \sum \|x n^{-\sigma}\|$ | Producer `rel_residual` |
|---|---:|---|---:|---:|---:|---:|---:|
| `g_P41_N200000.json` | `1.8701` | **$g$** | `1.7620e-13` | `19.364212` | **`9.0991e-15`** | `9.0326e-15` | `7.345e-15` |
| `g_P41_N200000.json` | `1.8701` | **$b$ (NaCl)** | `5.7992e-04` | `20.546377` | **`2.8225e-05`** | `2.7986e-05` | — |
| `g_P199_N200000.json` | `1.9173` | **$g$** | `1.7921e-12` | `17.865476` | **`1.0031e-13`** | `9.9821e-14` | `1.007e-13` |
| `g_P199_N200000.json` | `1.9173` | **$b$ (NaCl)** | `6.2424e-04` | `18.799890` | **`3.3205e-05`** | `3.3015e-05` | — |
| `b_P41_N200000.json` (C-Z) | `1.8700` | **$b$ (NaCl)** | `4.2262e-10` | `20.550478` | **`2.0565e-11`** | `2.0391e-11` | `2.056e-11` |
| `b_P41_N200000.json` (C-Z) | `1.8700` | **$g$** | `5.3403e-04` | `19.367719` | **`2.7573e-05`** | `2.7372e-05` | — |

Additional checks:
- **Euler factor**: $|E_\phi(1.8701)| = 0.95553$ ($P=41$) and $|E_\phi(1.9173)| = 0.95492$ ($P=199$), well away from $0$.
- **Why $|F_b| \approx 6 \times 10^{-4}$ at a zero of $G_N$**: $G_N$ and $Z_N E$ agree asymptotically as $N \to \infty$, not identically at finite $N = 200000$ with $(1-n/N)^2$ smoothing; the $\sim 3 \times 10^{-5}$ relative discrepancy is of the same order as the truncation residual at the PB2 certified zero.
- **PB2 certified point** ($\sigma = 1.855$): direct sum reproduces the producer's values to all reported digits:
  - $N = 200000$: $x = g \implies 9.4430 \times 10^{-6}$ (unweighted $9.3646 \times 10^{-6}$); $x = b \implies 5.7763 \times 10^{-5}$ ($5.7208 \times 10^{-5}$).
  - $N = 100000$: $x = g \implies 2.4201 \times 10^{-5}$; $x = b \implies 1.0727 \times 10^{-4}$.
- **Phase clustering across all 64 producer starts**: all 64 runs in `g_P41_N200000.json` (34 near $+\phi_0$, 30 near $-\phi_0$) and `g_P199_N200000.json` (31 near $+\phi_0$, 33 near $-\phi_0$) land on the same conjugate pair of basins.

---

## Task 4 — Independent $\sigma_{\max}$ Optimization ($P = 41$ and $P = 199$, $N = 200000$)

**Status: Verified — producer's values confirmed, not beaten.**
Scripts: `v2_task4_opt.py`, `v2_task4_cleft_test.py`; outputs: `v2_task4_output.txt`, `v2_task4_cleft_output.txt`, `v2_task4_results.json`.

We wrote our own evaluator (verified against the ungrouped direct sum to $|dF| \le 9.3 \times 10^{-14}$) and avoided SLSQP completely, using five independent search families:
1. **Real characters** ($\phi_p \in \{0, \pi\}$): exhaustive over all $2^{13} = 8192$ characters for $P = 41$; 30-start greedy coordinate ascent for $P = 199$.
2. **Multi-start L-BFGS-B minimizing $\frac{1}{2}|F(\sigma, \phi)|^2$** directly at fixed $\sigma$ above and below the producer's values (up to 290 starts per $\sigma$, from uniform random, perturbed top real characters, and lifted $P=41$ solutions).
3. **Upward continuation + bisection** (L-BFGS-B + damped Gauss-Newton polisher, tolerance $10^{-6}$) from 40 diverse starts ($P=41$) and 20 diverse starts ($P=199$), plus `scipy` `trust-constr` (10 starts on $P=41$).
4. **Support-function probe** $\max_\phi \operatorname{Re}(e^{-i\alpha} F(\sigma, \phi))$ and **penalty-method** $\max_\phi \{\operatorname{Re} F(\sigma, \phi) - \frac{\mu}{2}(\operatorname{Im} F(\sigma, \phi))^2\}$ ($\mu = 1 \to 20000$) starting from the global $\operatorname{Re} F$ maximizers and their midpoints (70 starts per $\sigma$).
5. **Global Differential Evolution** (`popsize=15`, `maxiter=120`, followed by L-BFGS-B) at $\sigma = 1.87015$ ($P = 41$), plus 60 large-perturbation escape trials around the best $P = 199$ zero at $\sigma = 1.9175, 1.920$.

### Summary of Results

| Torus | Producer polished / SLSQP | V2 real-char $\sigma_{\max}$ | V2 upward cont. max (direct $\|F\|/\text{ref}$) | Probe just above fold | Min $\|F\|$ & $\max\{\operatorname{Re} F \mid \operatorname{Im} F \approx 0\}$ above fold | Beaten? |
|---|---|---|---|---|---|---|
| **$P = 41$** ($d=13$) | `1.8701` / `1.8701156` | `1.8274723` (exact over $2^{13}$) | **`1.8701154`** (`1.163e-16`, 40/40 starts agree) | $\sigma = 1.87015$ (`+3.4e-5`) | $\min\|F\| = 2.488\times 10^{-4}$ (DE: $2.489\times 10^{-4}$); $\max\operatorname{Re} = -2.54\times 10^{-4}$ | **No** |
| **$P = 199$** ($d=46$) | `1.9173` / `1.9173801` | `1.8847502` (greedy 30 starts) | **`1.9173798`** (`1.301e-15`, 20 starts, med `1.9173773`) | $\sigma = 1.91740$ (`+2.0e-5`) | $\min\|F\| = 1.606\times 10^{-4}$; $\max\operatorname{Re} = -1.64\times 10^{-4}$ | **No** |

*(Note: `scipy` `trust-constr` on $P=41$ converged slowly with linear objective and stopped below the fold at `1.8495..1.8668`; L-BFGS-B upward continuation + bisection hit `1.8701154` on all 40/40 starts and `1.9173798` on $P=199$, matching the producer's SLSQP folds to within our $10^{-6}$ bisection tolerance. Above the folds, $\min |F(\sigma, \phi)|$ grows linearly with slope $|\partial G/\partial \sigma| \approx 7.3$ for $P=41$ and $\approx 8.0$ for $P=199$: e.g., $6.11\times 10^{-4}$ at $1.8702$, $6.40\times 10^{-3}$ at $1.8710$, $3.52\times 10^{-2}$ at $1.8750$ for $P=41$; $1.61\times 10^{-4}$ at $1.91740$, $9.65\times 10^{-4}$ at $1.91750$, $4.99\times 10^{-3}$ at $1.91800$, $2.10\times 10^{-2}$ at $1.92000$ for $P=199$.)*

### Geometric Finding (Relevant to Future Stage 1A)
The support-function probes revealed that the image $K(\sigma) = \{F(\sigma, \phi) : \phi \in \mathbb{T}^d\} \subset \mathbb{C}$ is **non-convex near the origin**:
- At $P = 41, \sigma = 1.87012$, all 120 random starts maximizing $\operatorname{Re} F$ land on a single conjugate pair of lobes at $\operatorname{Re} F = +0.17509$, $\operatorname{Im} F = \pm 1.7649$. The real-axis maximum only turns negative near $\sigma \approx 1.893$ (`+0.0964` at $1.880$, `-0.0576` at $1.900$), while the real-axis cleft crosses $0$ already at $\sigma = 1.8701156$.
- At $P = 199, \sigma = 1.91738$, the exact same conjugate-lobe structure appears at $\operatorname{Re} F = +0.15072$, $\operatorname{Im} F = \pm 1.5804$, with $\max \operatorname{Re} F$ remaining positive past $1.925$ (`+0.0847`) and turning negative before $1.940$ (`-0.0414`).

Thus $0 \in \operatorname{conv} K(\sigma)$ for a gap of $\sim 0.02$ above $\sigma_{\max}(P)$: any future Stage 1A upper-bound method based on separating hyperplanes or convex relaxations cannot certify tight upper bounds without subdivision that resolves the non-convex cleft.

---

## Task 5 — Critical Audit of `RESULT_PC0.md`

Script: `v2_task5_audit.py`; output: `v2_task5_audit_output.txt`.

### Overall Assessment of Honesty
- **What is honest and well-handled**: Prediction scoring for P1, P3a–d, H_sat, and A1–A3 is transparent (A1–A3 are explicitly scored as losses and called a forecast failure). No tier promotion is claimed (no Tier A/B claim, `paper/` untouched, certified bracket `[1.855, 2.24]` explicitly preserved). The non-claim on Identity S ("rien n'est revendiqué pour elle") is appropriately modest, and the caveats in "Ce que cela ne dit pas" acknowledge that $1.9344$ is floating-point / truncated / possibly local.
- **What is defective or overstated**: Listed below as **D1–D7**.

### Findings (D1–D7)

#### **D1 (medium) — Premature reporting of incomplete addendum runs and inaccurate control figures**
File timestamps prove `RESULT_PC0.md` was written at `21:34:13`, **before 4 of the 5 addendum runs completed**:
- `g_P401_N200000.json`: finished `21:36:34` (at `21:34`, only 13/16 starts existed, no JSON);
- `g_P797_N100000.json`: finished `21:37:31` (11/16 starts, no JSON);
- `g_P797_N200000.json`: finished `21:42:08` (6/16 starts, no JSON);
- `g_P1597_N200000.json`: finished `21:53:02` (3/16 starts, no JSON).

Yet `RESULT_PC0.md` only marked `P = 1597` as `(en cours de confirmation)` and claimed under `Contrôles (tous verts)`:
- `"Les 64 (ou 16) départs donnent chaque fois la même valeur à 10⁻⁴ près"` — unverified for 4 of 5 addendum runs when written (all 16 starts did subsequently match to $10^{-4}$ on the polished grid once completed).
- `"Résidu relatif des zéros retenus : ≤ 7·10⁻¹¹"` — **false** across the completed JSONs: three files exceed `7e-11`, namely `b_P41_N200000.json` (`7.144e-11`), `g_P797_N200000.json` (`7.379e-11`), and `g_P1597_N200000.json` (`8.204e-11`) (all remain below the preregistered `1e-10` threshold).

#### **D2 (medium) — Unreported 100% SLSQP non-convergence (`status = 9`, `maxiter = 500`) at $P = 797$ and $P = 1597$**
Inspecting `slsqp_status` across all 13 completed JSONs (`v2_task5_audit.py`):
- `g_P797_N100000.json`: **16/16** runs exited with `status = 9` (iteration limit reached), `slsqp_sigma` in `[1.930537, 1.930551]`.
- `g_P797_N200000.json`: **16/16** runs exited with `status = 9`, `slsqp_sigma` in `[1.930754, 1.930772]`.
- `g_P1597_N200000.json`: **16/16** runs exited with `status = 9`, `slsqp_sigma` spread across `[1.934437, 1.934497]` (`6e-5` spread).
- Smaller fractions also hit `status = 9` in `g_P41_N100000` (7/64), `b_P41_N200000` (3/64), `g_P401_N100000` (2/16), and `g_P401_N200000` (1/16).

`RESULT_PC0.md` never mentions `status = 9`. Because SLSQP stopped before converging at $P = 797$ and $P = 1597$, those $\sigma_{\max}$ values are systematically biased downward by an unmeasured amount, weakening the reported decay of increments.

#### **D3 (medium) — Overconfident headline `"Le vrai σ* est probablement près de 1,94"` (`± 0,01`) and hidden fixed-$N$ smoothing bias**
Although `RESULT_PC0.md` notes that the extrapolation is a posteriori and non-certified, headlining `"Le vrai σ* est probablement près de 1,94"` and `"± 0,01 selon le modèle"` is overstated for four concrete reasons:
1. **Zero-DOF a-posteriori refit after forecast failure**: Fitting a 3-parameter power law to `(401, 797, 1597)` gives $\sigma_\infty = 1.9417, \alpha = 0.591$ (`geom_lim = 1.9420`), with 0 degrees of freedom — right after the identical 3-point fit `M1` on `(41, 97, 199)` ($\sigma_\infty = 2.095, \alpha = 0.149$) missed A1–A3 by `0.010–0.030`. Moreover, `ADDENDUM_PC0_a1.md` explicitly stipulated that $\sigma_\infty$ `"n'est rapportée qu'avec l'écart entre M1 et M2"`; `RESULT_PC0.md` omitted the M1–M2 gap and instead headlined an unregistered a-posteriori fit.
2. **Hidden fixed-$N$ Cesàro smoothing bias (missed by the drift control)**: The `N = 10^5 -> 2·10^5` drift control (`≤ 2e-4`) only measures truncation at *fixed $P$*, where unselected primes $p > P$ have $\phi_p = 0$ and oscillate/cancel. For *selected* primes ($p \le P$) aligned constructively by the optimizer, the Cesàro weight $(1 - n/N)^2$ at fixed $N = 200000$ increasingly suppresses higher prime shells (`v2_task5_audit_output.txt`, $\sigma = 1.93$):
   - `(41, 97]`: unweighted `0.51807` vs smoothed `0.51193` (`-1.2%`);
   - `(97, 199]`: `0.30690` vs `0.29886` (`-2.6%`);
   - `(199, 401]`: `0.17220` vs `0.16421` (`-4.6%`);
   - `(401, 797]`: `0.12074` vs `0.11266` (`-6.7%`);
   - `(797, 1597]`: `0.08064` vs `0.07305` (`-9.4%`);
   - `lpf > 1597` within $n \le 200000$: `0.14314` unweighted vs `0.10836` smoothed (`-24.3%`), plus `~0.068` unweighted tail beyond $N = 200000$ (`-100%`).
   Together with D2 (`status = 9`), this artificially inflates the fitted exponent $\alpha$ from the heuristic $\sigma - 3/2 \approx 0.44$ (plus $\ln P$ factor) up to `0.59`, biasing the asymptote downward. With the empirical efficiency $\Delta \sigma / \text{shell} \approx 0.050$ observed on `(199, 1597]`, the unweighted infinite tail beyond $P = 1597$ (`~0.21`) adds `~+0.0105` (`~1.945`), and with theoretical $\alpha \approx 0.44$ and smoothing-corrected increment `~0.0041` the geometric estimate is `~1.946` — before any unquantified global-optimality risk at $P > 199$.
3. **Downward `1e-4` floor quantization**: `pc_search.py` takes `floor(s_hi * 1e4) / 1e4`, clipping `7.5e-5` ($P=401$), `7.2e-5` ($P=797$), and `9.7e-5` ($P=1597$, `1.934497 -> 1.9344`).
4. **A4 scoring**: M1 only "wins" A4 over M2 (logarithmic, unbounded) while itself missing all three targets by `0.010–0.030`; `RESULT_PC0.md` notes this honestly in the table, which makes the confident `"probablement près de 1,94"` in the summary all the more jarring.

#### **D4 (minor) — Unread citations and shorthand formula in `RESULT_PC0.md` §1**
Substantively, the untwisted factorization of $\sum r_3(n) n^{-s}$ via Hurwitz class numbers / Shintani zeta functions of binary quadratic forms / Borwein–Choi (2003, *Ramanujan J.* 7, 95–130) **is** classical, so calling it `"probablement classique"` and claiming nothing for it is scientifically honest. However, `PREREG_PC0.md` §1 explicitly disclosed `"Je n'ai lu ni l'un ni l'autre"`, whereas `RESULT_PC0.md` §1 cites Borwein–Choi and Shintani without repeating that neither was read (cf. `AGENTS.md` Tier L rule). Also, `RESULT_PC0.md` §1 writes `Σ_m r₃(m)χ(m)m^{-s}/L(2s, (−m/·))`, omitting both the $\chi^2$ twist and the omitted Euler factor at $2$.

#### **D5 (minor) — `"exact"` wording for float-FFT $r_3$ and epistemic tier labeling**
`pc_identity.py` and `RESULT_PC0.md` call the Identity S check `"exact"` / `"tenue exactement"` while `pc_coef.py` computes $r_3$ via floating-point FFT rounded to integers (same minor issue as F3 in VR-26; now resolved by our exact-integer V2 check). Also, Identity S is given no epistemic tier label in `RESULT_PC0.md` (it is a theorem conditional on (H), with exact finite check to $2\cdot 10^5$), and `"palier X"` is used for floating-point search (consistent with PINCE conventions, though outside the A/B/L/C table of `AGENTS.md`; no tier is promoted).

#### **D6 (minor) — Protocol wording shifts, cost figure, and cosmetic logging bug**
1. **Rust threshold shifted silently**: `PREREG_PC0.md` §7 stated `"port en Rust si un σ_max dépasse 10 min"`. Three runs exceeded 10 min (`g_P797_N100000`: 615 s; `g_P797_N200000`: 891 s; `g_P1597_N200000`: 1545 s), and `RESULT_PC0.md` silently rewrote the rule as `"aucun calcul n'a dépassé 10 min par départ"`.
2. **Residual denominator wording**: `PREREG_PC0.md` §4 wrote `|G| < 10^-10 Σ|g n^{-σ}|` (unweighted), while `pc_search.py` uses `Σ|x(n) w(n)| n^{-σ}` (weighted) — slightly stricter (`~0.5–0.8%`), safe direction.
3. **Original P-C wording**: `SIGMA_STAR_PRIOR_ART.md` §3 wrote `"borne haute analytique < 2,24 sur le tore des premiers ≤ 41"`; `"sur le tore des premiers ≤ 41"` was dropped in `PREREG_PC0.md` §5 and `RESULT_PC0.md`.
4. **Reported CPU cost**: `RESULT_PC0.md` states `"environ 4 h-cœur"`; the sum of `seconds` across all 13 completed JSONs is `5187.8 s ≈ 1.44 h-core`.
5. **Cosmetic log bug**: `pc_search.py` line 131 hardcodes `/64`, printing `starts with a zero: 16/64` for all `NSTART = 16` runs.

#### **D7 (minor) — Control scope and overstatement of P-C first-member conclusion**
- `C-Z` (`x = b`) and `A₂` negative control were run only at $P = 41$ (as preregistered), not at $P \ge 199$.
- In `"Prédiction d'origine de P-C"`, concluding `"σ* dépend de premiers arbitrairement grands"` from `H_sat` losing at $P = 797$ overstates what a finite-$P$ test proves (it shows non-saturation up to $P = 797$; the infinite-sum structure of $G$ is the actual theoretical reason Bombieri–Ghosh Th. 7 does not apply directly).

---

## Commands Run & Artifacts in `V2_agy/`

All scripts and outputs are kept exclusively inside `D:\xdev\optfrust-pb2b\experiments\SIGMA_STAR_PC\V2_agy\`:
- `v2_task2_identity.py` → `v2_task2_output.txt`, `exact_tables_N200000.npz`
- `v2_task3_zeros.py` → `v2_task3_output.txt`
- `v2_task4_opt.py` → `v2_task4_output.txt`, `v2_task4_results.json`
- `v2_task4_cleft_test.py` → `v2_task4_cleft_output.txt`
- `v2_task5_audit.py` → `v2_task5_audit_output.txt`

Exact commands executed (PowerShell, `OPENBLAS_NUM_THREADS=1`):
```powershell
$env:OPENBLAS_NUM_THREADS="1"
D:\xdev\optfrust-pb2b-run\venv\Scripts\python.exe -I D:\xdev\optfrust-pb2b\experiments\SIGMA_STAR_PC\V2_agy\v2_task2_identity.py | Tee-Object -FilePath D:\xdev\optfrust-pb2b\experiments\SIGMA_STAR_PC\V2_agy\v2_task2_output.txt
D:\xdev\optfrust-pb2b-run\venv\Scripts\python.exe -I D:\xdev\optfrust-pb2b\experiments\SIGMA_STAR_PC\V2_agy\v2_task3_zeros.py | Tee-Object -FilePath D:\xdev\optfrust-pb2b\experiments\SIGMA_STAR_PC\V2_agy\v2_task3_output.txt
D:\xdev\optfrust-pb2b-run\venv\Scripts\python.exe -I -u D:\xdev\optfrust-pb2b\experiments\SIGMA_STAR_PC\V2_agy\v2_task4_opt.py | Tee-Object -FilePath D:\xdev\optfrust-pb2b\experiments\SIGMA_STAR_PC\V2_agy\v2_task4_output.txt
D:\xdev\optfrust-pb2b-run\venv\Scripts\python.exe -I -u D:\xdev\optfrust-pb2b\experiments\SIGMA_STAR_PC\V2_agy\v2_task4_cleft_test.py | Tee-Object -FilePath D:\xdev\optfrust-pb2b\experiments\SIGMA_STAR_PC\V2_agy\v2_task4_cleft_output.txt
D:\xdev\optfrust-pb2b-run\venv\Scripts\python.exe -I D:\xdev\optfrust-pb2b\experiments\SIGMA_STAR_PC\V2_agy\v2_task5_audit.py | Tee-Object -FilePath D:\xdev\optfrust-pb2b\experiments\SIGMA_STAR_PC\V2_agy\v2_task5_audit_output.txt
```
