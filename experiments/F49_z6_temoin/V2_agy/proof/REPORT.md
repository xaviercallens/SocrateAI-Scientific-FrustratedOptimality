# Independent Verification Report — F49 (Alternating Sum over $\mathbb{Z}^6$)

- **Repository commit audited**: `a392f52`
- **Verifier model family**: Gemini (cross-model independent audit against Claude-authored proof and scripts)
- **Mode**: Read-only on repository; all verifier scripts, outputs, and this report written strictly under `$OUT/`.

---

## Step 1 — Pen-and-Paper Line-by-Line Audit of `experiments/F49_z6_temoin/PROPOSITION.md`

### Itemized Verdict Table (`proved` / `gap` / `wrong`)

| Proof item | Verdict | Verification summary / missing argument where `gap` |
|---|---|---|
| **Setting: Formula for $F(s)$ in terms of $\zeta$ and $L$** (passage from Jacobi's formula to the alternating series, lines 8–17) | **proved** (conditional on Jacobi's six-square formula, declared Tier L) | For $\operatorname{Re} s > 3$, $\sum_{0 \ne v \in \mathbb{Z}^6} |v|^{-2\sigma} < \infty$ (since $2\sigma > 6$), justifying shell grouping by $n = |v|^2$. Since $v_i^2 \equiv v_i \pmod 2$, $\sum_{i=1}^6 v_i \equiv n \pmod 2$, so $(-1)^{v_1+\dots+v_6} = (-1)^n$. For any absolutely convergent Dirichlet series $D(s) = \sum_{n \ge 1} a(n)n^{-s}$ factoring at $p=2$ as $(1 - c\cdot 2^{-s})^{-1}\sum_{2\nmid m} a(m)m^{-s}$, the even-index subseries is $D_{\mathrm{even}}(s) = c\cdot 2^{-s} D(s)$, hence $\sum_{n \ge 1}(-1)^n a(n)n^{-s} = D_{\mathrm{even}}(s) - (D(s) - D_{\mathrm{even}}(s)) = -(1 - 2c\cdot 2^{-s})D(s)$. For $\operatorname{Re} s > 3$, both $\zeta(s-2)L(s,\chi)$ and $\zeta(s)L(s-2,\chi)$ converge absolutely ($\operatorname{Re}(s-2) > 1$) and have Euler products; since $\chi(2) = 0$, their $2$-factors are $(1 - 4\cdot 2^{-s})^{-1}$ ($c=4$) and $(1 - 2^{-s})^{-1}$ ($c=1$). Applying the identity to $16\zeta(s-2)L(s,\chi) - 4\zeta(s)L(s-2,\chi)$ yields $-16(1 - 2^{3-s})L(s,\chi)\zeta(s-2) + 4(1 - 2^{1-s})\zeta(s)L(s-2,\chi)$. |
| **Step 1a: Non-vanishing of $(1-2^{3-s})L(s,\chi)\zeta(s-2)$ & reduction $F(s)=0 \iff Q(s)=4$** (lines 28–31) | **proved** | For $\operatorname{Re} s > 3$: $|2^{3-s}| = 2^{3-\operatorname{Re} s} < 1$ so $1 - 2^{3-s} \ne 0$; $\operatorname{Re} s > 1$ so $L(s,\chi) \ne 0$; $\operatorname{Re}(s-2) > 1$ so $\zeta(s-2) \ne 0$. Factoring out $4(1-2^{3-s})L(s,\chi)\zeta(s-2)$ gives $F(s)=0 \iff Q(s)=4$. |
| **Step 1b: Cancellation at $p \equiv 1 \pmod 4$ and Euler factors at $p=2$ and $p \equiv 3 \pmod 4$** (lines 33–37) | **proved** | For $\operatorname{Re} s > 3$, all four Euler products converge absolutely. At $p \equiv 1 \pmod 4$, $\chi(p) = +1$, so numerator and denominator both have factor $(1-p^{-s})^{-1}(1-p^{2-s})^{-1}$, which cancels identically. At $p = 2$, $\chi(2) = 0$, and $\frac{1-2^{1-s}}{1-2^{3-s}}\cdot\frac{(1-2^{-s})^{-1}}{(1-2^{2-s})^{-1}} = \frac{(1-2z)(1-4z)}{(1-8z)(1-z)} = f_2(2^{-s})$ ($z=2^{-s}$). At $p \equiv 3 \pmod 4$, $\chi(p) = -1$, giving $\frac{(1-p^{-s})^{-1}(1+p^{2-s})^{-1}}{(1+p^{-s})^{-1}(1-p^{2-s})^{-1}} = \frac{(1+p^{-s})(1-p^{2-s})}{(1-p^{-s})(1+p^{2-s})} = g_p(-p^{-s})$. |
| **Step 1c: Power-series expansions of $f_2(z)$ and $g_p(y)$** (lines 36–41) | **proved** | $(1-2z)(1-4z) - (1-8z)(1-z) = 3z$ and $\frac{1}{(1-8z)(1-z)} = \frac{1}{7}(\frac{8}{1-8z} - \frac{1}{1-z}) = \sum_{m \ge 0}\frac{8^{m+1}-1}{7}z^m$, giving $f_2(z) = 1 + \sum_{n \ge 1}\frac{3(8^n-1)}{7}z^n$. Likewise $(1-y)(1+p^2 y) - (1+y)(1-p^2 y) = 2(p^2-1)y$ and $\frac{1}{(1+y)(1-p^2 y)} = \frac{1}{p^2+1}(\frac{1}{1+y} + \frac{p^2}{1-p^2 y}) = \sum_{m \ge 0}\frac{p^{2m+2}+(-1)^m}{p^2+1}y^m$, so multiplying by $2(p^2-1)y$ and setting $n=m+1$ gives $1 + 2(p^2-1)\sum_{n \ge 1}\frac{p^{2n}-(-1)^n}{p^2+1}y^n$. |
| **Step 1d: Positivity of coefficients, radii of convergence, and absolute convergence of the product** (lines 42–45) | **proved** | For $n \ge 1$: $8^n - 1 \ge 7 > 0$, and for $p \ge 3$, $p^2 - 1 > 0$, $p^2 + 1 > 0$, $p^{2n} - (-1)^n \ge 3^2 - 1 = 8 > 0$; thus every coefficient beyond $1$ is strictly positive. Nearest poles of $f_2(z)$ and $g_p(y)$ are at $z = 1/8$ (vs $z=1$) and $y = p^{-2}$ (vs $y=-1$, since $p \ge 3 \implies p^{-2} \le 1/9 < 1$), giving radii $1/8$ and $p^{-2}$. For $\sigma > 3$ and $p \ge 3$, $0 < g_p(p^{-\sigma}) - 1 = \frac{2(p^2-1)p^{-\sigma}}{(1+p^{-\sigma})(1-p^{2-\sigma})} < 3p^{2-\sigma}$, and $|g_p(-p^{-s}) - 1| \le g_p(p^{-\sigma}) - 1$, which is summable over $p$ since $\sigma - 2 > 1$. |
| **Step 2a: $\|Q(\sigma+it)\| \le f_2(2^{-\sigma})\prod_{p\equiv 3(4)} g_p(p^{-\sigma})$** (line 47) | **proved** (with minor notation note) | Positivity of all Taylor coefficients gives $\|f_2(2^{-\sigma-it})\| \le f_2(2^{-\sigma})$ and $\|g_p(-p^{-\sigma-it})\| \le g_p(p^{-\sigma})$; taking the limit over finite products gives the bound. *(Notation note: line 47 writes $\prod_p$ for $\prod_{p\equiv 3(4)}$.)* |
| **Step 2b: "the same computation of Euler factors read backwards shows that the right side is $M(\sigma)$"** (lines 47–48) | **proved** (with minor wording note) | True as an identity for $\sigma > 3$: at $p \equiv 1 \pmod 4$ the Euler factors of $M(\sigma)$ cancel; at $p \equiv 3 \pmod 4$ they give $\frac{(1-p^{-\sigma})(1+p^{2-\sigma})}{(1+p^{-\sigma})(1-p^{2-\sigma})} = g_p(p^{-\sigma})$ (using $g_p(y) = 1/g_p(-y)$, which flips $\zeta L(\cdot-2)/(L\zeta(\cdot-2))$ to $\zeta(\cdot-2)L/(L(\cdot-2)\zeta)$); at $p=2$, the extra factor $\frac{(1-2^{2-\sigma})^2}{(1-2^{-\sigma})^2}$ in $M(\sigma)$ cancels the flipped $\zeta(\sigma-2)/\zeta(\sigma)$ $2$-factor $(1-4z)^{-1}(1-z)$ and restores $\frac{1-4z}{1-z}$, yielding $f_2(2^{-\sigma})$. *(Wording note: at $p=2$ it is not literally Step 1 read backwards without accounting for the compensating squared factor.)* |
| **Step 2c: Continuity, strict monotonicity, and limits of $M(\sigma)$ at $3^+$ and $+\infty$** (lines 48–52) | **proved** (minor compressed detail on strict monotonicity) | On $(3,\infty)$, each factor $f_2(2^{-\sigma})$ and $g_p(p^{-\sigma})$ is continuous, $> 1$ (from Step 1 positivity), strictly decreasing, and $\to 1$ as $\sigma \to \infty$. On $[\sigma_0,\infty)$ ($\sigma_0 > 3$), $0 < \log g_p(p^{-\sigma}) \le g_p(p^{-\sigma_0}) - 1 = O(p^{2-\sigma_0})$ is summable, so the product converges uniformly on $[\sigma_0,\infty)$; hence $M$ is continuous on $(3,\infty)$ and $\lim_{\sigma\to\infty} M(\sigma) = 1$. Strict monotonicity does not follow from uniform convergence alone, but follows immediately because every factor is $\ge 1$ and $f_2(2^{-\sigma})$ is strictly decreasing $> 1$: for $3 < \sigma_1 < \sigma_2$, $M(\sigma_1)/M(\sigma_2) \ge f_2(2^{-\sigma_1})/f_2(2^{-\sigma_2}) > 1$. Likewise $g_p(p^{-\sigma}) > 1$ implies $M(\sigma) \ge f_2(2^{-\sigma}) \to +\infty$ as $\sigma \to 3^+$ ($2^{-\sigma} \to (1/8)^-$). |
| **Step 3a: Equality case of the bound for an INFINITE product** (lines 54–56) | **gap** (small, easily closed) | The text says "$Q(s) = 4$ would require equality in the triangle inequality for each factor". Two short steps are omitted: (1) Passing from $\|Q(\sigma^*+it)\| = M(\sigma^*)$ (an equality of *infinite products* $\prod_{k=0}^\infty \|u_k\| = \prod_{k=0}^\infty v_k$ with $0 \le \|u_k\| \le v_k$) to factor-by-factor equality $\|u_k\| = v_k$ requires noting that $\prod_{k=0}^\infty v_k = M(\sigma^*) = 4$ is **finite and strictly positive** (if an infinite product is $0$ or $\infty$, product equality does not force factorwise equality). Since $M(\sigma^*) = 4 \in (0,\infty)$ and $v_k > 1$, for each $k_0$ ($p=2,3$ suffice), $4 = \|Q(s)\| \le (\|u_{k_0}\|/v_{k_0})\cdot 4 \implies \|u_{k_0}\| = v_{k_0}$. (2) Within each factor $h(w) = 1 + \sum_{n \ge 1} c_n w^n$ ($c_n > 0$, $0 < \|w\| < R$), $\|h(w)\| \le \|1 + c_1 w\| + \sum_{n \ge 2} c_n \|w\|^n \le h(\|w\|) < \infty$; finiteness of the tail allows subtracting $\sum_{n \ge 2} c_n \|w\|^n$ to get $\|1 + c_1 w\| = 1 + c_1\|w\|$, which (since $1 > 0, c_1 > 0, \|w\| > 0$) forces $\operatorname{Re} w = \|w\|$, i.e. $w = \|w\|$. |
| **Step 3b: Arithmetic $3^{2a} = 2^{2b+1}$** (lines 56–57) | **proved** (with minor note on sign of $a,b$) | $2^{-it} = 1 \implies t\log 2 = 2\pi a$ ($a \in \mathbb{Z}$) and $3^{-it} = -1 \implies t\log 3 = (2b+1)\pi$ ($b \in \mathbb{Z}$). If $t = 0$, then $(2b+1)\pi = 0$, impossible for $b \in \mathbb{Z}$; hence $t \ne 0$. Eliminating $t,\pi$ gives $(2b+1)\log 2 = 2a\log 3$, so $3^{2a} = 2^{2b+1}$ in $\mathbb{Q}_{>0}$. *(Note: when $t < 0$, $a < 0$ and $2b+1 < 0$, so $3^{2a}$ and $2^{2b+1}$ are non-integer rationals in $\mathbb{Q}_{>0}$, not integers; the equation remains impossible for all $(a,b) \in \mathbb{Z}^2$ by $2$-adic valuation $v_2(3^{2a}) = 0 \ne 2b+1 = v_2(2^{2b+1})$.)* |
| **Step 4a: Linear independence of logarithms & exact form of Kronecker's theorem** (lines 62–65) | **proved** | By unique prime factorization in $\mathbb{Z}$, $\{\log 2\} \cup \{\log p : p \le P,\ p \equiv 3 \pmod 4\}$ is linearly independent over $\mathbb{Q}$ ($\sum n_q \log q = 0 \implies \prod q^{n_q} = 1 \implies n_q = 0$). The exact theorem needed is the **continuous-time (flow) Kronecker theorem**: if $\lambda_1,\dots,\lambda_k \in \mathbb{R}$ are $\mathbb{Q}$-linearly independent (note: $1$ need *not* be adjoined, unlike discrete-time Kronecker for $N \in \mathbb{Z}$; dividing by $\lambda_1$ reduces $T = \frac{2\pi}{\lambda_1}(N + \alpha_1)$ to $(k-1)$-dimensional discrete Kronecker), then $\{(e^{-iT\lambda_1},\dots,e^{-iT\lambda_k}) : T \in \mathbb{R}\}$ is dense in $(S^1)^k$. Applied to target $(1,-1,\dots,-1) \in (S^1)^k$, this yields $T \in \mathbb{R}$ with $\|2^{-iT} - 1\| < \delta$ and $\|p^{-iT} + 1\| < \delta$ (so $-p^{-iT} \to +1$, matching $g_p(+p^{-s})$ in $Q^*(s)$). |
| **Step 4b: Uniform tail bound and uniform approximation $\|Q(s+iT)-Q^*(s)\| < \eta$ on $\partial D$** (lines 65–68) | **gap** (small, routine estimates compressed) | Let $Q(s+iT) = H_P(s,T)R_P(s,T)$ and $Q^*(s) = H_P^*(s)R_P^*(s)$ split at $P$. Two short steps are compressed: (1) Passing from single-factor bounds $\|g_p(\pm p^{-s-iT}) - 1\| \le g_p(p^{-\sigma_0}) - 1 \le C_0 p^{2-\sigma_0}$ ($\sigma_0 = \min_D \operatorname{Re} s > 3$) to the *product* tail bound $\|R_P(s,T) - 1\|, \|R_P^*(s) - 1\| \le \exp(\sum_{p>P} C_0 p^{2-\sigma_0}) - 1 = O(\sum_{p>P} p^{2-\sigma_0})$ uniformly in $s \in D, T \in \mathbb{R}$. (2) To choose $P$ *before* $\delta$ and $T$ in $\|H_P R_P - H_P^* R_P^*\| \le \|H_P\|\|R_P - 1\| + \|H_P - H_P^*\| + \|H_P^*\|\|R_P^* - 1\|$, one needs a **$P$- and $T$-independent bound** on $\|H_P(s,T)\|$ and $\|H_P^*(s)\|$ on $D$; this holds because $\|H_P(s,T)\|, \|H_P^*(s)\| \le M(\sigma_0) < \infty$ for all $P, T$, and $s \in D$ by Step 2. Then fix $P$ so $2 M(\sigma_0)\|R_P - 1\| < \eta/2$, and by uniform continuity of the finitely many factors $p \le P$ on compact discs $\overline{B}(0, p^{-\sigma_0}) \subset B(0, p^{-2})$ (and $\overline{B}(0, 2^{-\sigma_0}) \subset B(0, 1/8)$), choose $\delta > 0$ so $\sup_{s\in D}\|H_P(s,T) - H_P^*(s)\| < \eta/2$. |
| **Step 4c: Existence of $D$, use of Rouché's theorem, and $\operatorname{Re} z_0 > \sigma^* - \varepsilon$** (lines 59–70) | **proved** | $Q^*$ is holomorphic on $\{\operatorname{Re} s > 3\}$, equals $M$ on $(3,\infty)$ (strictly decreasing, hence $Q^*$ is non-constant), and $Q^*(\sigma^*) = 4$. By isolated zeros of non-constant holomorphic functions, there exists $r$ with $0 < r < \min(\varepsilon, \sigma^* - 3)$ such that $Q^* - 4 \ne 0$ on $\partial D$ ($D = \overline{B}(\sigma^*, r) \subset \{\operatorname{Re} s > 3\}$), so $\eta = \min_{\partial D} \|Q^* - 4\| > 0$. Both $Q^*(s) - 4$ and $Q(s+iT) - 4$ are holomorphic on $\{\operatorname{Re} s > 3\} \supset D$, and $\|(Q(s+iT)-4) - (Q^*(s)-4)\| < \eta \le \|Q^*(s)-4\|$ on $\partial D$. By Rouché's theorem, since $Q^*(\sigma^*) - 4 = 0$ with $\sigma^* \in \operatorname{int}(D)$, there is $s_0 \in \operatorname{int}(D)$ with $Q(s_0 + iT) = 4$. Setting $z_0 = s_0 + iT$, we have $\operatorname{Re} z_0 = \operatorname{Re} s_0 \ge \sigma^* - r > 3$, so $F(z_0) = 0$, and $\operatorname{Re} z_0 \ge \sigma^* - r > \sigma^* - \varepsilon$. |
| **Step 4d: Whether "$\sigma^*$ is the supremum ... and it is not attained" follows** (lines 24–26, 70) | **proved** | Step 4 with any $\varepsilon > 0$ shows the zero set of $F$ is non-empty and has real parts $> \sigma^* - \varepsilon$ for every $\varepsilon > 0$ ($\sup \ge \sigma^*$). Step 2 ($\operatorname{Re} s > \sigma^* \implies F(s) \ne 0$) and Step 3 ($\operatorname{Re} s = \sigma^* \implies F(s) \ne 0$) show every zero $\rho$ of $F$ satisfies $\operatorname{Re} \rho < \sigma^*$ strictly ($\sup \le \sigma^*$ and no zero has $\operatorname{Re}\rho = \sigma^*$). Note that even if $F$ is analytically continued to an entire function on $\mathbb{C}$ (the prefactors $1-2^{3-s}$ and $1-2^{1-s}$ cancel the poles of $\zeta(s-2)$ and $\zeta(s)$ at $s=3,1$), any zero with $\operatorname{Re} s \ge \sigma^*$ already lies in $\{\operatorname{Re} s > 3\}$ because $\sigma^* > 3$, so both $\sup = \sigma^*$ and non-attainment hold unconditionally on $\mathbb{C}$ as well as on $\{\operatorname{Re} s > 3\}$. |

### Structured Findings from Step 1

#### Finding 1.1
- **(a) File and line / step**: `experiments/F49_z6_temoin/PROPOSITION.md`, lines 54–56 (Step 3).
- **(b) Sentence or formula**: `"Q(s) = 4 would require equality in the triangle inequality for each factor: 2^{−it} = 1 and p^{−it} = −1 for every p ≡ 3 (mod 4), since all coefficients are positive."`
- **(c) Why it is unproved / compressed**: Passing from $|Q(\sigma^* + it)| = M(\sigma^*)$ to factor-wise modulus equality in an *infinite* product requires using that the majorant product $M(\sigma^*) = 4$ converges to a finite, non-zero value, and deducing $w = |w|$ within each factor's infinite power series requires subtracting the finite tail $\sum_{n \ge 2} c_n |w|^n < \infty$ so that $|1 + c_1 w| = 1 + c_1 |w|$ with $c_1 > 0$.
- **(d) Short derivation**: Let $u_0 = f_2(2^{-\sigma^*-it})$, $v_0 = f_2(2^{-\sigma^*})$, and $u_p = g_p(-p^{-\sigma^*-it})$, $v_p = g_p(p^{-\sigma^*})$ for $p \equiv 3 \pmod 4$. Since $0 \le |u_k| \le v_k$, $v_k > 1$, and $\prod_k v_k = M(\sigma^*) = 4 \in (0,\infty)$, for each index $k_0$ (only $k_0 \in \{2,3\}$ are needed) we have $4 = |Q(\sigma^*+it)| \le \frac{|u_{k_0}|}{v_{k_0}} M(\sigma^*) = 4\frac{|u_{k_0}|}{v_{k_0}}$, forcing $|u_{k_0}| = v_{k_0}$. Then for $h(w) = 1 + \sum_{n \ge 1} c_n w^n$ ($c_n > 0$, $0 < |w| < R$), $h(|w|) = |h(w)| \le |1 + c_1 w| + \sum_{n \ge 2} c_n |w|^n \le h(|w|)$ with $\sum_{n \ge 2} c_n |w|^n < \infty$ yields $|1 + c_1 w| = 1 + c_1 |w|$, hence $\operatorname{Re} w = |w|$ and $w/|w| = 1$.
- **(e) Severity**: gap in the proof (minor, elementary 4-line fill; result unaffected).

#### Finding 1.2
- **(a) File and line / step**: `experiments/F49_z6_temoin/PROPOSITION.md`, lines 65–68 (Step 4).
- **(b) Sentence or formula**: `"On D the factors with p > P of Q(s + iT) and of Q*(s) are within O(Σ_{p>P} p^{2−σ₀}) of 1, uniformly in T, where σ₀ > 3 is the least real part on D; the finitely many other factors of Q(s + iT) tend to those of Q*(s) uniformly on D as δ → 0. Choosing P and then δ, |Q(s + iT) − Q*(s)| < η on the boundary of D"`
- **(c) Why it is unproved / compressed**: Two routine estimates are left implicit when choosing $P$ *before* $\delta$ and $T$: (i) exponentiating single-factor bounds $|g_p - 1| = O(p^{2-\sigma_0})$ into a bound on the *tail product* $R_P - 1$, and (ii) bounding the finite *head product* $|H_P(s,T)|$ on $D$ uniformly in both $P$ and $T$ so that $|H_P(s,T)|\cdot |R_P(s,T) - 1| \to 0$ as $P \to \infty$ independently of $T$.
- **(d) Short derivation**: By Step 2, $|H_P(s,T)| \le f_2(2^{-\sigma_0})\prod_{p \le P, p\equiv 3(4)} g_p(p^{-\sigma_0}) \le M(\sigma_0) < \infty$ and $|H_P^*(s)| \le M(\sigma_0)$ for all $P$, $T \in \mathbb{R}$, and $s \in D$. Also $|R_P(s,T) - 1| \le \exp(\sum_{p>P} (g_p(p^{-\sigma_0}) - 1)) - 1 = O(\sum_{p>P} p^{2-\sigma_0})$ uniformly in $s \in D, T \in \mathbb{R}$, and likewise for $R_P^*(s)$. Hence $|Q(s+iT) - Q^*(s)| \le 2 M(\sigma_0)\max(|R_P - 1|, |R_P^* - 1|) + |H_P(s,T) - H_P^*(s)|$, justifying fixing $P$ first and $\delta$ second.
- **(e) Severity**: gap in the proof (minor, routine analytic fill; result unaffected).

#### Finding 1.3
- **(a) File and line / step**: `experiments/F49_z6_temoin/PROPOSITION.md`, lines 47, 48–50, 56–57, 59 (Steps 2, 3, 4).
- **(b) Sentence or formula**: (i) `Π_p g_p(p^{−σ})` / `Π_p g_p(p^{−s})`; (ii) `"the same computation of Euler factors read backwards shows that the right side is M(σ)"` and `"so M is continuous and strictly decreasing"`; (iii) `"3^{2a} = 2^{2b+1}, impossible"`.
- **(c) Why it is notable**: (i) $\prod_p$ in Steps 2 and 4 drops the condition $p \equiv 3 \pmod 4$ written in Step 1; (ii) at $p=2$, matching $M(\sigma)$ uses the compensating squared factor $(1-2^{2-\sigma})^2/(1-2^{-\sigma})^2$ rather than literally inverting $f_2$, and strict monotonicity of $M$ relies on each factor being $\ge 1$ (from Step 1 positivity), not merely uniform convergence of strictly decreasing functions; (iii) when $t < 0$, $a < 0$ and $2b+1 < 0$, so $3^{2a} = 2^{2b+1}$ holds in $\mathbb{Q}_{>0}$ rather than $\mathbb{Z}$ (still impossible by $v_2(3^{2a}) = 0 \ne 2b+1$).
- **(d) Short derivation**: See itemized table above (Steps 2a–2c, 3b).
- **(e) Severity**: note.

---

## Step 2 — Independent Recomputation (`scripts/step2_recompute.py`, `outputs/step2_output.txt`)

All computations below were executed with our own standalone code (`$OUT/scripts/step2_recompute.py`, zero imports from repository code) under `taskset -c 2,3 $PY -I`, using Python `fractions.Fraction` for exact rationals and `python-flint` (`arb`/`acb` at 256-bit precision, `fmpz_poly` cross-checked against pure-Python 6-fold discrete convolution).

### 2.1 First 12 non-constant Taylor coefficients ($n = 0\dots 12$) of $f_2$, $g_3$, $g_7$
Computed directly by exact rational power-series recurrence $(1 + q_1 x + q_2 x^2)\sum r_n x^n = p_0 + p_1 x + p_2 x^2$ and compared by exact `Fraction == Fraction` equality against the closed forms $\frac{3(8^n-1)}{7}$ and $\frac{2(p^2-1)(p^{2n}-(-1)^n)}{p^2+1}$: **100% exact match for $n = 0, 1, \dots, 12$** (and all $n \ge 1$ coefficients strictly positive):
- $f_2(z)$ ($n=0\dots 12$): `1, 3, 27, 219, 1755, 14043, 112347, 898779, 7190235, 57521883, 460175067, 3681400539, 29451204315`
- $g_3(y)$ ($n=0\dots 12$): `1, 16, 128, 1168, 10496, 94480, 850304, 7652752, 68874752, 619872784, 5578855040, 50209695376, 451887258368`
- $g_7(y)$ ($n=0\dots 12$): `1, 96, 4608, 225888, 11068416, 542352480, 26575271424, 1302188299872, 63807226693632, 3126554107988064, 153201151291415040, 7506856413279337056, 367835964250687515648`

### 2.2 Majorant $M(\sigma)$: closed form vs. truncated Euler product ($P = 2{,}000{,}000$)
- **Truncation**: $M_P(\sigma) = f_2(2^{-\sigma}) \prod_{p \le P,\, p \equiv 3 \pmod 4} g_p(p^{-\sigma})$ with $P = 2{,}000{,}000$ ($74{,}516$ primes $p \equiv 3 \pmod 4$).
- **Rigorous elementary tail bound**: Every prime $p > P \ge 13$ with $p \equiv 3 \pmod 4$ is coprime to $2\cdot 3\cdot 5\cdot 7\cdot 11\cdot 13 = 30030$ and $\equiv 3 \pmod 4$, hence lies in one of $\phi(30030)/2 = 2880$ residue classes mod $60060$ ($2880/60060 = 48/1001$). Using $\log g_p(p^{-\sigma}) < g_p(p^{-\sigma}) - 1 < \frac{2 p^{2-\sigma}}{1 - P^{2-\sigma}}$ and integral comparison per residue class yields
  $$0 < \log \frac{M(\sigma)}{M_P(\sigma)} \le U_P(\sigma) := \frac{2}{1 - P^{2-\sigma}}\left(2880 P^{2-\sigma} + \frac{48}{1001}\frac{P^{3-\sigma}}{\sigma - 3}\right),$$
  so $M(\sigma) \in [M_P(\sigma),\ M_P(\sigma) e^{U_P(\sigma)}]$.

| $\sigma$ (exact $\mathbb{Q}$) | $M_{\mathrm{closed}}(\sigma)$ (256-bit Arb) | $M_{P=2\cdot 10^6}(\sigma)$ (256-bit Arb) | Actual $(M - M_P)/M_P$ | Rigorous upper bound $e^{U_P(\sigma)} - 1$ | Certified enclosure |
|---|---|---|---|---|---|
| `3.2` (`16/5`) | `13.8071771063498513756560652780` | `13.6044523545314473816744594272` | `1.490135336e-2` | `2.685148233e-2` | PASS |
| `3.47141` (`347141/100000`) | `3.99999924253337117329687397474` | `3.99944554742150693356853584464` | `1.384429680e-4` | `2.209137434e-4` | PASS |
| `3.5` (`7/2`) | `3.72005182930796115245249582729` | `3.71972920790546177987995558591` | `8.673249704e-5` | `1.376748170e-4` | PASS |
| `4` | `1.83781722518536309152085176970` | `1.83781716570695507237952534007` | `3.236361545e-8` | `4.939204917e-8` | PASS |
| `6` | `1.07887542175669145996058588823` | `1.07887542175669145995755469803` | `2.809583149e-21` | `4.356003996e-21` | PASS |

### 2.3 Root $\sigma^*$ of $M(\sigma) = 4$
- At exact rational endpoints of the producer's claimed interval $[3.4714099284605,\ 3.4714099284611]$:
  - $M(3.4714099284605) = 4.00000000000593480794949100057 \pm 1.83\times 10^{-31} > 4$
  - $M(3.4714099284611) = 3.99999999999958190318787469862 \pm 4.94\times 10^{-30} < 4$
- Together with continuity and strict monotonicity of $M$ on $(3,\infty)$, this rigorously certifies $\sigma^* \in (3.4714099284605,\ 3.4714099284611)$.
- 160-step exact-rational Arb bisection refines the root to:
  $$\sigma^* = 3.471409928461060512852515711946975247227 \pm 4.94\times 10^{-40}.$$

### 2.4 $F(5)$ and $F(9)$: $\zeta/L$ formula vs. direct alternating sum via 6-fold convolution
- Pure-Python 6-fold discrete convolution $r_1^{*6}(n)$ matched exact polynomial convolution `(theta(x))^6 mod x^{N+1}` identically for all $0 \le n \le 25{,}000$; direct alternating sums $\sum_{n=1}^{N} (-1)^n r_6(n) n^{-s}$ were evaluated up to $N = 200{,}000$ with rigorous volume-packing + Abel-summation tail bound $\sum_{n>N} r_6(n)n^{-s} \le \frac{\pi^3}{6}\int_N^\infty (\sqrt{x} + \frac{\sqrt{6}}{2})^6 s x^{-s-1}\,dx$:
  - **$F(5)$**:
    - $\zeta/L$ formula: `-10.601533905410081953481856869949130 +/- 9.04e-35`
    - Direct sum ($N = 200{,}000$): `-10.601533905410081125639873546998538 +/- 4.20e-34`
    - Actual difference: `8.278419833e-16` $\le$ rigorous tail bound `3.272520576e-10` (**PASS**)
  - **$F(9)$**:
    - $\zeta/L$ formula: `-11.890103410498115059481277507786872 +/- 3.77e-34`
    - Direct sum ($N = 200{,}000$): `-11.890103410498115059481277507786872 +/- 3.76e-34`
    - Actual difference: `5.173927186e-37` $\le$ rigorous tail bound `1.229670732e-31` (**PASS**)

---

## Step 3 — Numerical Stress-Test of Majorant Bound & Independent Zero Certification (`scripts/step3_numeric_and_zeros.py`, `outputs/step3_output.txt`)

### 3.1 Sampling $|Q(\sigma + it)| / M(\sigma)$ on $t \in [0, 2000]$
For each $\sigma \in \{3.3, 3.4714, 3.6, 4\}$ (exact rationals in 128-bit Arb/Acb ball arithmetic), we evaluated $|Q(\sigma + it)| / M(\sigma)$ at **2,901 distinct heights $t \in [0, 2000]$**:
- $2{,}001$ uniform integer points $t = 0, 1, \dots, 2000$;
- $500$ golden-ratio quasi-random points $2000\cdot (\{k\varphi\})$ ($k = 1\dots 500$);
- all $221$ heights $t_a = \frac{2\pi a}{\log 2} \in [0, 2000]$ where the dominant factor $f_2(2^{-\sigma-it})$ attains its maximum $f_2(2^{-\sigma})$ ($2^{-it_a} = +1$);
- dense local sweeps ($\pm 0.15$ in steps of $0.01$) around the top $6$ simultaneous Diophantine alignments of $2^{-it} \approx +1$ and $p^{-it} \approx -1$ ($p \in \{3, 7, 11\}$) in $[0, 2000]$.

| $\sigma$ | $M(\sigma)$ | Max observed $\|Q(\sigma+it)\|/M(\sigma)$ | Attained at $t$ | Certified $< 1$ on all $2{,}901$ Arb balls |
|---|---|---|---|---|
| `3.3` | `7.392155821353971` | `0.733359122342852` | `163.174965` | **PASS** (`violations=0, uncertain=0`) |
| `3.4714` | `4.000105127233068` | `0.857980115948580` | `163.174965` | **PASS** (`violations=0, uncertain=0`) |
| `3.6` | `3.007287031633653` | `0.907873719623622` | `163.174965` | **PASS** (`violations=0, uncertain=0`) |
| `4` | `1.837817225185363` | `0.975771022028729` | `1015.238672` | **PASS** (`violations=0, uncertain=0`) |

### 3.2 Independent Verification of the Two Zeros in `E2/known_output.txt`
Using 256-bit Acb ball arithmetic and a standalone interval Argument Principle verifier around closed square contours ($128$ boundary interval segments for $r = 10^{-12}$ centered at the exact printed decimal $c_{\mathrm{printed}}$, and $64$ boundary interval segments for $r = 10^{-35}$ centered at our secant-refined root $\rho$), certifying $0 \notin F(I_k)$ and half-plane phase containment $\operatorname{Re}(\overline{F(z_k)} F(I_k)) > 0$ on every segment:

1. **`H83` (`3.314864430569252 + 8.953504442999017 i`)**:
   - At printed decimal: $|F(c_{\mathrm{printed}})| = 4.270139031\times 10^{-15}$, $Q(c_{\mathrm{printed}}) = 3.999999999999999 + 3.6348\times 10^{-15} i$.
   - Winding number on $|s - c_{\mathrm{printed}}|_\infty = 10^{-12}$: **$1$** (certified unique simple zero).
   - 35-digit certified root ($r = 10^{-35}$, winding number $= 1$):
     $$\rho_{\mathrm{H83}} = 3.3148644305692519540564890525359757 + 8.9535044429990173740158983668390442\,i$$
     ($|F'(\rho_{\mathrm{H83}})| \approx 11.33182434$, matching `11.331824` in `E2/known_output.txt`).
   - Certified $\operatorname{Re}(\rho_{\mathrm{H83}}) < \sigma^*$ with margin $\sigma^* - \operatorname{Re}(\rho_{\mathrm{H83}}) \ge 0.156545497891 > 0$.

2. **`H102` (`3.387732633313452 + 208.4799769618222 i`)**:
   - At printed decimal: $|F(c_{\mathrm{printed}})| = 2.779275213\times 10^{-13}$, $Q(c_{\mathrm{printed}}) = 4.000000000000015 + 2.4298\times 10^{-13} i$.
   - Winding number on $|s - c_{\mathrm{printed}}|_\infty = 10^{-12}$: **$1$** (certified unique simple zero).
   - 35-digit certified root ($r = 10^{-35}$, winding number $= 1$):
     $$\rho_{\mathrm{H102}} = 3.3877326333134520380612021954603913 + 208.47997696182222474292948842045084\,i$$
     ($|F'(\rho_{\mathrm{H102}})| \approx 11.23259041$, matching `11.232590` in `E2/known_output.txt`).
   - Certified $\operatorname{Re}(\rho_{\mathrm{H102}}) < \sigma^*$ with margin $\sigma^* - \operatorname{Re}(\rho_{\mathrm{H102}}) \ge 0.0836772951470 > 0$.

---

## Step 4 — Line-by-Line Audit of `RESULT.md` Against Output Files (`scripts/step4_check_result.py`, `outputs/step4_output.txt`)

### 4.1 Automated and Manual Comparison Summary
- **Generated tables (`RESULT.md` lines 74–154)**: Running `python3 -I experiments/F49_z6_temoin/summarise.py` reproduces lines 74–154 of `RESULT.md` **byte-for-byte** (`PASS`).
- **Verdicts table (`RESULT.md` lines 14–27)**:
  - **P1**: `σ* ∈ [3.4714099284605, 3.4714099284611]`, `13` lines starting with `ok`, `0` lines starting with `WRONG`, `E1 exit 0` — exact match to `E1/majorant_output.txt`.
  - **P2**: Both `H83` and `H102` marked `CERTIFIED`, `control (not a zero, 1/2 higher): correctly not certified`, `E2 known exit 0` — matches `E2/known_output.txt` (radius $10^{-8}$ comes from `E2/zeros.py` line 29; see Finding 4.1).
  - **P3 (a, b, c)**: `12 of 12` heights certified; largest certified real part `3.432362680966756` (`3.4323626810` to 10d) at `t = 10188.77220782041` (`10188.77` to 2d), `k = 1124`; $\sigma^* - 3.432362680966756 = 0.0390472475\dots$ (`0.0390` to 4d); all 12 rows have $\operatorname{Re} c < 3.47141$ and all 12 values of $\sigma^* - \operatorname{Re} c$ round to the exact 4-decimal values printed; `E2 search exit 0` — exact match to `E2/search_output.txt`.
  - **P4 & P4′**: In `E3/torus_output_run2.txt`, both `3.70` and `3.65` are certified (`CERT_NO_ZERO(f64)` and `cert_check_g` `certified=True`, `check rc=0`) at `pad 0.20`, so P4 (`3.70 undecided`) indeed missed and P4′ (`σ_c = 3.65`) held.
  - **P5 (a) restated**: `z6alt sigma=3.4714 UNDECIDED nodes=200001 open=29 min|Ztrunc| centre=4.7082 slack=5.4885` (`4.7082 < 5.4885`) — exact match to `E3/torus_output_run2.txt` line 118.
  - **P5 (b)**: $6 \text{ certs} \times 3 \text{ strips} = 18$ cases (`[3.4690, 3.4740]` containing $\sigma^*$, `[3.3852, 3.3902]` containing $\operatorname{Re}\rho_{\mathrm{H102}}$, `[3.3124, 3.3174]` containing $\operatorname{Re}\rho_{\mathrm{H83}}$), all 18 print `control STRIP_CERTIFIED: FAIL` and `check rc=1` — exact match to `E3/torus_output_run2.txt` lines 120–173.
  - **C3**: `12` cases in `torus_output_run2.txt` (`10` in `torus_output_run1.txt`), `0` lines with `certified=True`; `--plant` exits `0` with `certified=False` and `drop_leaf` exits `2` — exact match.
  - **C4**: `e8` strip `[4.5975, 4.6025]` at `pad 0.25`: `nodes=106543`, `leaves=53272` ($2\times 53272 - 1 = 106543$, full binary tree invariant holds on all 7 certified strips), `worst_lower_bound=[0.0023981738 +/- 3.97e-12]`, `check rc=0` — exact match.
- **Measured loss & deviations (`RESULT.md` lines 33–59)**:
  - Loss $3.65 - \sigma^* = 0.1785900715\dots$, which rounds to `0.1786` (4d) and `0.18` (2d).
  - Node counts `94 023` at `3.70` and `1 444 947` at `3.65` match `torus_output_run2.txt` lines 49, 58.
  - Floor probe pairs `(centre, slack)` at `3.60`, `3.55`, `3.50` (`2.8184` vs `2.8205`; `3.6036` vs `3.6061`; `4.6853` vs `4.6862`) match `torus_output_run2.txt` lines 178–186.
  - `torus_output_run2.txt` ends at line 188 with `-- probe M=19` and has `0` `ALLDONE` lines; `torus_output_run1.txt` has `6` `printf:` locale errors and `0` ladder checker verdicts; `E3/certs2_sha256.txt` lists `7` SHA-256 hashes (1 `e8` + 6 `z6alt`).

### Structured Findings from Step 4 (and Cross-Check of `E1/majorant.py`)

#### Finding 4.1
- **(a) File and line / step**: `experiments/F49_z6_temoin/RESULT.md`, lines 17, 48, 119, 134, 143 (Step 4).
- **(b) Sentence or formula**: (i) Line 17: `"both certified in discs of radius 10⁻⁸"`; (ii) Line 48: `"with heights up to 1.7·10⁴"`; (iii) Lines 119, 134, 143: column `slack` and section label `P5` in the `summarise.py` tables.
- **(c) Why it is notable**: (i) `E2/known_output.txt` prints `R1=[0.0100 +/- 1e-9]` and does not print `r = 1e-8` explicitly (though `r = 10^-8` is fixed in `E2/zeros.py` line 29 and visible from `rhs / |F'(c)| = 10^-8`); (ii) `1.7·10⁴` is the maximum height among the 12 certified zeros in `E2/search_output.txt` (`k = 1871`, $t = 16960.08$), whereas the score scan `search 1 2000 12` scanned $k \le 2000$ up to $2000 T_2 \approx 1.81\cdot 10^4$; (iii) in `torus_output_run2.txt` two slacks exist per strip (the f64 search slack *including* `pad = 0.20`, e.g. `0.8534` at `3.90`, and the Arb checker slack *excluding* pad, e.g. `0.6993193`), and `summarise.py` prints the search slack without noting `(pad included)` in the header, while `split("(")[0]` in `summarise.py` line 66 truncates `P5(a) restated` to `P5`.
- **(d) Command / verification**: `python3 -I experiments/F49_z6_temoin/summarise.py` vs `E2/known_output.txt`, `E2/search_output.txt`, and `E3/torus_output_run2.txt`.
- **(e) Severity**: wording.

#### Finding 4.2
- **(a) File and line / step**: `experiments/F49_z6_temoin/E1/majorant.py`, lines 93–95 (cross-checked against `PREREG.md`, lines 40 and 82–84).
- **(b) Sentence or formula**: `# F against the direct sum of (-1)^n r6(n) n^-s at s = 9 (n <= 400, tail bound 2 pi^2 N^(3-s)/(s-3))` and `tail = arb("19.73921") * arb(400) ** (-6) / 6`.
- **(c) Why it is unproved in the producer's files**: `PREREG.md` line 40 states the proved coefficient bound used in the Rust checker as $r_6(n) \le (5\pi^2/2)n^2$, and `PREREG.md` lines 83–84 explicitly declare that the smaller constant $2\pi^2$ (`"second divisor sum forgotten"`) is `"unproven term by term"`. Yet `E1/majorant.py` lines 93–95 still uses $2\pi^2 \approx 19.73921$ without proof. (In addition, `E1/majorant.py` line 57 loops over `p <= 200000` while line 68 prints `product over p < 200000`; harmless since $200{,}000$ is composite.)
- **(d) Short derivation showing the bound actually holds anyway**: Write $n = 2^a u$ with $u$ odd. From Jacobi's formula and complete multiplicativity of $\chi$ on odd integers, $\sum_{d\mid u}\chi(d)d^2 = \chi(u)\sum_{d\mid u}\chi(u/d)d^2$, whence
  $$\frac{r_6(2^a u)}{(2^a u)^2} = \left(16 - \frac{4\chi(u)}{4^a}\right)\prod_{p^e \parallel u}\left(1 + \frac{\chi(p)}{p^2} + \dots + \frac{\chi(p)^e}{p^{2e}}\right).$$
  If $\chi(u) = +1$, this is $< 16\prod_{p\equiv 1(4)}(1-p^{-2})^{-1} < 16\cdot \frac{3}{4}\zeta(2) = 2\pi^2$. If $\chi(u) = -1$, at least one prime $q_0 \equiv 3 \pmod 4$ divides $u$ to an odd power $f \ge 1$, contributing $\frac{1 - q_0^{-2(f+1)}}{1 + q_0^{-2}} < \frac{1}{1 + 1/9} = \frac{9}{10}$, while $\prod_{p\equiv 1(4)}(1-p^{-2})^{-1} < (1-\frac{1}{4})(1-\frac{1}{9})\zeta(2) = \frac{\pi^2}{9}$, so $\frac{r_6(n)}{n^2} < 20\cdot\frac{9}{10}\cdot\frac{\pi^2}{9} = 2\pi^2 < 19.73921$ for every $n \ge 1$. Thus `tail` in `E1/majorant.py` is mathematically valid despite being flagged as unproved in `PREREG.md`.
- **(e) Severity**: note.

---

## Step 5 — Re-run of `E1/majorant.py` and Code Inspection Notes (`outputs/step5_majorant_rerun.txt`)

### 5.1 Exact Replay of `E1/majorant.py`
Command executed:
```sh
taskset -c 2,3 bash -c 'cd experiments/F49_z6_temoin && { $PY -I E1/majorant.py; echo "E1 exit $?"; } > $OUT/outputs/step5_majorant_rerun.txt && diff -u E1/majorant_output.txt $OUT/outputs/step5_majorant_rerun.txt'
```
- Exit code of `E1/majorant.py`: `0` (`E1: ALL OK`).
- `diff -u` against `experiments/F49_z6_temoin/E1/majorant_output.txt`: **0 differences (byte-for-byte identical across all 20 lines)**.

### Structured Finding from Code Review of `E2/zeros.py`

#### Finding 5.1
- **(a) File and line / step**: `experiments/F49_z6_temoin/E2/zeros.py`, line 72 (inspected alongside Step 4/5).
- **(b) Sentence or formula**: `box = acb(arb(c.real.mid(), R1.mid()), arb(c.imag.mid(), R1.mid()))` with `R1 in (arb("0.01"), arb("0.001"), arb("0.0001"))`.
- **(c) Why it is fragile**: Non-dyadic decimal radii `"0.01"`, `"0.001"`, `"0.0001"` have non-zero rounding radius at 300-bit precision, so `R1.mid()` can be up to $2^{-301}$ smaller than `R1.upper()` used in the Cauchy denominators on lines 78–80. Containment of the closed disc $\overline{D}(c, R_1)$ inside `box` holds only because Arb's 30-bit `mag_t` radius conversion rounds upward by $\sim 2^{-37} \gg 2^{-300}$. Using dyadic radii (e.g. `arb(1)/128`) or `R1.upper()` avoids relying on `mag_t` granularity.
- **(d) Command showing soundness holds for all three radii used**:
  `taskset -c 2,3 $PY -I -c 'from flint import arb, ctx; ctx.prec = 300; print([bool(arb(arb(arb(3).mid(), arb(s).mid()).rad()) >= arb(arb(s).upper())) for s in ("0.01","0.001","0.0001")])'` $\to$ `[True, True, True]`.
- **(e) Severity**: note.

---

## Summary of What Was Checked
1. **Pen-and-paper proof check (`PROPOSITION.md`)**: Every equation and step (alternating series formula from Jacobi's six-square identity, non-vanishing and reduction $F=0 \iff Q=4$, Euler-factor cancellation at $p \equiv 1 \pmod 4$, exact expansions/positivity/radii of $f_2$ and $g_p$, product convergence, majorant identity for $M(\sigma)$, continuity/strict monotonicity/limits, non-vanishing on $\operatorname{Re} s = \sigma^*$, $\mathbb{Q}$-linear independence of $\{\log 2\}\cup\{\log p : p\le P, p\equiv 3(4)\}$, continuous-time Kronecker theorem, tail/head approximation on $D$, Rouché's theorem, $\operatorname{Re} z_0 > \sigma^* - \varepsilon$, and non-attainment of $\sigma^*$). No errors; two minor easily-closed compression gaps (Findings 1.1 and 1.2).
2. **Independent recomputation (`scripts/step2_recompute.py`)**: Exact rational Taylor coefficients $n=0\dots 12$ of $f_2, g_3, g_7$; $M(\sigma)$ at $\sigma \in \{3.2, 3.47141, 3.5, 4, 6\}$ in closed form vs. truncated Euler product ($P = 2\cdot 10^6$) with an elementary 13-smooth wheel tail bound; root $\sigma^* = 3.471409928461060512852515711946975247227 \pm 4.94\times 10^{-40} \in [3.4714099284605, 3.4714099284611]$; $F(5)$ and $F(9)$ via $\zeta/L$ formula vs. direct sum ($N = 200{,}000$) from our own 6-fold discrete convolution.
3. **Numerical refutation attempt & zero verification (`scripts/step3_numeric_and_zeros.py`)**: Certified $|Q(\sigma+it)|/M(\sigma) < 1$ across $4 \times 2{,}901 = 11{,}604$ rigorous Arb balls on $t \in [0, 2000]$ (including all 221 $2$-aligned heights and local sweeps around top Diophantine alignments, reaching $0.975771$ at $\sigma=4$); independently refined and certified both `E2/known_output.txt` zeros (`H83` and `H102`) by interval Argument Principle and confirmed $\operatorname{Re}(\rho) < \sigma^*$.
4. **Wording vs. outputs (`scripts/step4_check_result.py`)**: Byte-for-byte match of `summarise.py` against `RESULT.md` lines 74–154, and line-by-line check of every number, count, tree relation (`nodes = 2*leaves - 1`), rounding, and exit code in `RESULT.md` lines 1–73 against `E1/majorant_output.txt`, `E2/known_output.txt`, `E2/search_output.txt`, `E3/torus_output_run1.txt`, `E3/torus_output_run2.txt`, and `E3/certs2_sha256.txt`.
5. **Exact script replay (`outputs/step5_majorant_rerun.txt`)**: Re-ran `E1/majorant.py` unchanged; byte-for-byte match with `E1/majorant_output.txt`.

VERDICT: accept_with_notes
NOT CHECKED: Re-running E2/zeros.py as-is and independently certifying the 12 zeros in E2/search_output.txt; Rust binaries rust/frustopt/src/bin/torus_g.rs and cert_check_g.rs (their z6alt code, tail/C2 bounds, unit tests), re-running E3/run_torus*.sh, and verifying the uncommitted 45 MB JSON certificates behind E3/certs2_sha256.txt; primary literature checks of Jacobi's six-square theorem, Bombieri-Mueller (2008), and Righetti (2017) (no network used).
