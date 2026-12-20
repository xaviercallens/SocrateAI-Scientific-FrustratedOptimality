# Independent Adversarial Verification Report — F42 (`prereg/F42`, commit `b02fa12`)

- **Verifier model family:** Google Gemini (Antigravity CLI, cross-family independent verifier; producer = Claude Opus 5.5)
- **Reviewed checkout:** `/mnt/data/xdev-cache/agora-wt/agy/SocrateAI-Scientific-FrustratedOptimality/v2-f42-checker` at commit `b02fa12` (tag `prereg/F42`)
- **Dry-run certificate audited:** `/mnt/data/xdev-cache/v2-f42/cert_cscl_2.400.json` (`30,398` leaves, `cscl`, $M = 13$, $N = 20000$)
- **Verification scripts & raw outputs:** `verify_v2/` (`q3_q4_q5_audit.py`, `q3_q4_q5_output.txt`, `c1_exploit_live_demo.py`, `c1_exploit_output.txt`, `q6_mutants.py`, `q6_mutants_output.txt`, `explain_surviving_mutants.py`, `explain_surviving_mutants_output.txt`, `q7_independent_numeric.py`, `q7_mpmath_check.py`, `q7_output.txt`)

---

## Executive Summary

1. **Mathematics, coefficients, Arb arithmetic, and the `torus.rs`-emitted dry certificate are SOUND:**
   - The second-order leaf bound $B_2$, first-order bound $B_1$, strip-widening term $E$, non-smooth remainder at $s_1$, and $\mathbb{Z}^3$ unit-cube tail $T(s_1, N)$ are mathematically valid for $N = 20000, \sigma \ge 2.17 > 3/2$.
   - Independent crystallographic primitive-basis enumerations of `cscl` and `zns` match `check_cert42.py` and `torus.rs` with **0 differences** for all $n \le 2000$ (`668` and `480` nonzero shells) and all $n \le 20000$ (`6,669` and `4,794` nonzero shells).
   - Independent `numpy` and 50-digit `mpmath` evaluations (zero `python-flint`) at $20 \times 200 = 4,000$ random points on 20 uniform random leaves (plus $4,000$ points on the 20 deepest `o2` leaves) at $\sigma = 2.3975$ and $\sigma = 2.4025$ confirm $|Z_S(\sigma, \theta)| > \text{slack}$ everywhere (`min = 0.14501983` random, `0.13163598` deepest, vs 50-digit `slack = 0.0614880256325717033...`).
   - Verified with our own recursive partition check, the dry certificate `cert_cscl_2.400.json` *is* a valid single-axis binary partition of $[0, 2\pi]^6$, with true worst Arb lower bound $+1.425921 \times 10^{-7} > 0$ on `[2.3975, 2.4025]`.

2. **Why the frozen checker `check_cert42.py` MUST BE REJECTED before Tier B certification:**
   - **Critical TCB Soundness Bug (`experiments/F42_smooth_torus/E1/check_cert42.py:85-87`, inherited from `experiments/F34_ionic_cert/E1/check_cert.py:43-45`):** `PREREG.md:12` and `check_cert42.py:3` declare `torus.rs` **untrusted** and rely on `C1_complete_tree` (`kraft == 1 and prefix_free`) to verify that the certificate's leaves cover $[0, 2\pi]^d$. Over the $2d$-symbol edge alphabet `e = 2*axis + side` ($2d = 12$ for $M = 13$), **prefix-freeness plus $\sum_\ell 2^{-|\ell|} = 1$ does NOT imply disjointness or torus coverage**. For example, `leaves = [[0], [2]]` has Kraft sum $1/2 + 1/2 = 1$ and is prefix-free, yet double-covers $[0,\pi]^2 \times [0,2\pi]^{d-2}$ and leaves $[\pi,2\pi]^2 \times [0,2\pi]^{d-2}$ completely uncovered. Worse, because splits on different axes commute geometrically, we generated a 512-leaf JSON certificate (`verify_v2/exploit_depth9_512leaves.json`) whose 512 distinct paths all represent **1 single box covering $1/512$ ($0.195\%$) of $[0, 2\pi]^6$**: **unmodified `check_cert42.py` exits `0` with `certified=True`, `STRIP_CERTIFIED: pass`, and passes all controls (`PI`, `C0`, `C1`, `C2`, `C3 --plant`, `C4 drop_leaf`, `C5 --sound`)**.
   - **Major Control Gaps (`experiments/F42_smooth_torus/E1/check_cert42.py:75, 112, 116-124`):** Two **unsound** formula-deletion mutants survive **every** control (`PI`, `C0`, `C1`, `C2`, `C3 --plant`, `C4 drop_leaf`, `C5 --sound`) and certify `True` (`rc=0`) on `cert_cscl_2.400.json`:
     1. **`M2b_drop_quad_term` (deleting `- quad / 2` at line 75)** passes `C5 (--sound)` with `{'violations': 0}`, directly violating repository rule **LL-31** (`LL.md:277`: *"un mutant qui retire le terme de reste, qui doit échouer"*), because `C5` samples only 10 uniform interior points and 0 corners. Adding 1 adversarial gradient corner $c - \operatorname{sgn}(g) h$ on those exact same 40 leaves immediately catches `M2b` (`1/40` violations, `+2.898e-3` overshoot; `0/40` on unmodified `check_cert42.py`).
     2. **`M3_drop_strip_E` (deleting the strip term $E$ at line 112)** passes every control because no control checks the assembled `slack` or evaluates away from `sm`.
   - **Moderate / Minor Checker Defects:** Unchecked $s_1 \le s_2$ allows reversed CLI bounds `2.4025 2.3975` to make $E < 0$ and certify with reduced `slack` (`check_cert42.py:91, 112`); unknown CLI modes like `--drop_leaf` silently run normal certification and exit `0` (`check_cert42.py:79`); late `G.require()` crashes with `TypeError` (`rc=1`) on `leaves: []` (`check_cert42.py:88, 134, 137`); `(re*re + im*im).sqrt()` yields `nan` if `re, im` cross `0`, silently bypassing `C5`'s `< best` check (`check_cert42.py:65, 123`); and `worst_lower_endpoint` rounds to nearest instead of `floor`, contrary to **LL-16 D1** (`check_cert42.py:134`).

---

## Detailed Answers to Questions 1–7

### 1. Mathematics of $B_2$ and Derivative Sign Conventions

**Verdict on Q1: VALID.**

For $Z_S(\theta) = \sum_{n \in S} w_n \exp(-i \, K_n \cdot \theta)$ with real weights $w_n = a(n) n^{-\sigma_m} \in \mathbb{R}$ and prime-exponent vectors $K_n \in \mathbb{Z}_{\ge 0}^d$:

1. **Value and partial derivatives:**
   $$\operatorname{Re} Z_S(\theta) = \sum_{n \in S} w_n \cos(K_n \cdot \theta), \qquad \operatorname{Im} Z_S(\theta) = -\sum_{n \in S} w_n \sin(K_n \cdot \theta).$$
   Differentiating with respect to $\theta_j$:
   $$\frac{\partial Z_S}{\partial \theta_j}(\theta) = \sum_{n \in S} w_n (-i K_{n,j}) e^{-i K_n \cdot \theta} = \sum_{n \in S} \bigl(-w_n K_{n,j} \sin(K_n \cdot \theta) - i \, w_n K_{n,j} \cos(K_n \cdot \theta)\bigr).$$
   Both real and imaginary parts carry a minus sign:
   - `experiments/F42_smooth_torus/E1/check_cert42.py:62`: `re += w[i] * cs; im -= w[i] * sn` (where `cs = cos(K_i.c)`, `sn = sin(K_i.c)`). **Matches.**
   - `experiments/F42_smooth_torus/E1/check_cert42.py:73`: `dre[j] = dre[j] - w[i] * k * sn; dim[j] = dim[j] - w[i] * k * cs`. **Matches.**
   - `experiments/F42_smooth_torus/E1/check_cert42.py:69, 74-75`: For any $\phi \in \mathbb{R}$ and $W = W_r + i W_i$, $\operatorname{Re}(e^{-i\phi} W) = \cos(\phi) W_r + \sin(\phi) W_i$. With `u_r, u_i = P.cos(), P.sin()`, `u_r * re + u_i * im` and `u_r * dre[j] + u_i * dim[j]` match $\operatorname{Re}(e^{-i\phi} Z_S(c))$ and $\operatorname{Re}(e^{-i\phi} \partial_{\theta_j} Z_S(c))$.
   - `rust/frustopt/src/bin/torus.rs:37-41`: Sets `gre[j] -= w * kj * sn; gim[j] -= w * kj * cs`, `(ur, ui) = (re / a, -im / a)` ($= \cos\phi, -\sin\phi$, i.e. $u = e^{-i\phi}$), and `ur * gre[j] - ui * gim[j]` $= \cos\phi \, \text{gre}_j + \sin\phi \, \text{gim}_j$. **Consistent.**

2. **Proof of $B_2$ on the box $B = \{\theta = c + \delta : |\delta_j| \le h_j\}$ for ANY real $\phi \in \mathbb{R}$:**
   Since $|e^{-i\phi}| = 1$ for every $\phi \in \mathbb{R}$, $|Z_S(\theta)| = |e^{-i\phi} Z_S(\theta)| \ge \operatorname{Re}(e^{-i\phi} Z_S(\theta)) =: f(\theta) = \sum_{n \in S} w_n \cos(\phi + K_n \cdot \theta)$.
   Fix $\delta$ with $|\delta_j| \le h_j$ ($h_j \ge 0$) and let $g(t) := f(c + t\delta)$ for $t \in [0, 1]$. By Taylor's theorem with integral remainder:
   $$f(c + \delta) = g(0) + g'(0) + \int_0^1 (1 - t) g''(t) \, dt.$$
   - $g(0) = \operatorname{Re}(e^{-i\phi} Z_S(c))$.
   - $g'(0) = \sum_{j=0}^{d-1} \operatorname{Re}(e^{-i\phi} \partial_{\theta_j} Z_S(c)) \, \delta_j \ge -\sum_{j=0}^{d-1} \left|\operatorname{Re}(e^{-i\phi} \partial_{\theta_j} Z_S(c))\right| h_j$.
   - $g''(t) = -\sum_{n \in S} w_n (K_n \cdot \delta)^2 \cos(\phi + K_n \cdot c + t K_n \cdot \delta)$. Since $K_{n,j} \ge 0$ (prime exponents of $n \ge 1$) and $|\delta_j| \le h_j$, $|K_n \cdot \delta| \le \sum_j K_{n,j} |\delta_j| \le K_n \cdot h$, so $|g''(t)| \le \sum_{n \in S} |w_n| (K_n \cdot h)^2$ for all $t \in [0, 1]$. Because $\int_0^1 (1 - t) \, dt = \frac{1}{2}$,
     $$\left|\int_0^1 (1 - t) g''(t) \, dt\right| \le \frac{1}{2} \sum_{n \in S} |w_n| (K_n \cdot h)^2.$$
   Crucially, `check_cert42.py:75` evaluates the zeroth-order term as `u_r * re + u_i * im` $= \operatorname{Re}(e^{-i\phi} Z_S(c))$ at the **same** exact rational $\phi \in \mathbb{Q}$ used in `lin` (rather than $|Z_S(c)|$), so no angle-approximation error enters $B_2$.

---

### 2. Strip Term $E$, Non-Smooth Remainder, and $\mathbb{Z}^3$ Tail at $s_1$

**Verdict on Q2: MATHEMATICALLY VALID for $3/2 < s_1 \le s_2$ (with $N = 20000, s_1 \ge 2.17$), EXCEPT `check_cert42.py:91` does not assert $s_1 \le s_2$ (see Finding F3).**

1. **Strip term $E$:**
   Assuming $s_1 \le \sigma \le s_2$ and $\sigma_m = (s_1 + s_2)/2$, we have $|\sigma - \sigma_m| \le (s_2 - s_1)/2$. For each $n \in S$ ($n \ge 1$), applying the Mean Value Theorem to $u \mapsto n^{-u}$ between $\sigma$ and $\sigma_m$ gives $\xi \in [s_1, s_2]$ (so $\xi \ge s_1$ and $n^{-\xi} \le n^{-s_1}$) such that
   $$|n^{-\sigma} - n^{-\sigma_m}| = (\ln n) n^{-\xi} |\sigma - \sigma_m| \le n^{-s_1} (\ln n) \frac{s_2 - s_1}{2}.$$
   Summing over $n \in S$ with $|e^{-i K_n \cdot \theta}| = 1$ gives $|Z_S(\sigma, \theta) - Z_S(\sigma_m, \theta)| \le \sum_{n \in S} |a(n)| n^{-s_1} (\ln n) \frac{s_2 - s_1}{2} = E$.
   *(Defect F3: if a caller passes $s_1 > s_2$ on the CLI, `HW = (s2 - s1)/2 < 0` at `check_cert42.py:91, 112`, making $E < 0$ and unsoundly reducing `slack`; verified in `verify_v2/c1_exploit_output.txt` where `[2.4025, 2.3975]` drops `slack` from `0.0614880` to `0.0518849` and exits `rc=0`.)*

2. **Monotonicity of non-smooth remainder and $\mathbb{Z}^3$ tail at $s_1$:**
   - Every $n \in \{1, \dots, N\} \setminus S$ satisfies $n > M \ge 2 > 1$, so $\sigma \mapsto |a(n)| n^{-\sigma}$ is strictly decreasing when $a(n) \ne 0$; taking it at $s_1$ upper-bounds the whole strip $[s_1, s_2]$.
   - For both `cscl` (doubled coordinates in $\mathbb{Z}^3$) and `zns` ($\times 4$ coordinates in $\mathbb{Z}^3$), every contributing lattice site $(x, y, z) \in \mathbb{Z}^3 \setminus \{0\}$ has charge $c(x, y, z) \in \{-1, 0, +1\}$, so $|a(n)| \le r_3(n)$ for every $n \ge 1$. Rescaling coordinates multiplies $Z(s)$ by $4^{-s}$ (`cscl`) or $16^{-s}$ (`zns`), which has no zeros in $\mathbb{C}$.
   - For $\sigma \in [s_1, s_2]$ with $s_1 > 3/2$, the true tail satisfies $\sum_{n > N} |a(n)| n^{-\sigma} \le \sum_{n > N} |a(n)| n^{-s_1} \le \sum_{|v|^2 > N} |v|^{-2 s_1}$. Furthermore, the closed-form bound $T(\sigma, N) = \frac{4\pi(R-H)^3}{2\sigma - 3} \bigl(\frac{R}{(R-H)^2}\bigr)^{2\sigma}$ is itself strictly decreasing on $\sigma > 3/2$ since $\frac{R}{(R-H)^2} \approx 0.007158 < 1$ at $N = 20000$.

3. **Validity of $T(s, N)$ for $N = 20000, \sigma \ge 2.17$:**
   Let $R = \sqrt{N} \approx 141.421356$ and $H = \sqrt{3}/2 \approx 0.866025$, so $R - H \approx 140.555331 > 0$. Disjoint open unit cubes $Q_v = v + (-\frac{1}{2}, \frac{1}{2})^3$ around $v \in \mathbb{Z}^3$ with $|v| > R$ lie inside $\{w \in \mathbb{R}^3 : |w| > R - H\}$, and every $w \in Q_v$ satisfies $|w| \le |v| + H \implies \frac{|w|}{|v|} \le 1 + \frac{H}{R} = \frac{R + H}{R} < \frac{R}{R - H}$ (since $\frac{R}{R-H} - \frac{R+H}{R} = \frac{H^2}{R(R-H)} > 0$). Hence $|v|^{-2\sigma} \le \left(\frac{R}{R-H}\right)^{2\sigma} \int_{Q_v} |w|^{-2\sigma} \, dw$. Summing over $|v|^2 > N$ and integrating in spherical coordinates for $\sigma \ge 2.17 > 3/2$:
   $$\sum_{|v|^2 > N} |v|^{-2\sigma} \le \left(\frac{R}{R-H}\right)^{2\sigma} 4\pi \int_{R-H}^\infty r^{2 - 2\sigma} \, dr = \left(\frac{R}{R - H}\right)^{2\sigma} \frac{4\pi (R - H)^{3 - 2\sigma}}{2\sigma - 3} = T(\sigma, N).$$
   Matches `check_cert42.py:40-42` and `torus.rs:24-25`.

---

### 3. Geometry: Box Reconstruction, Kraft + Prefix-Free Covering, and Phase Periodicity

1. **Box reconstruction (`check_cert42.py:45-51` vs `torus.rs:80, 89`) — MATCHES:**
   - Both start at root centre $(\pi, \dots, \pi)$ and half-width $(\pi, \dots, \pi)$, i.e. $[0, 2\pi]^d$.
   - In `torus.rs:89`, splitting axis `bj` pushes `2*bj + 0` for `sg = -1.0` ($c' = c - h/2$) and `2*bj + 1` for `sg = +1.0` ($c' = c + h/2$).
   - In `check_cert42.py:50`, `j, side = e // 2, e % 2; hn[j] //= 2; cn[j] = cn[j] + hn[j] if side else cn[j] - hn[j]`. Since axis `j` can be split at most `len(path) <= D` times and `hn[j]` starts at $2^D$, `hn[j]` is always an even power of $2$ before `//= 2` (exact integer halving). Across all `30,398` leaves of `cert_cscl_2.400.json` (depths `8..23`, max splits on one axis `7`), `max |Rust_f64_centre - dyadic_pi_f64| = 8.882e-16` and `max |Rust_f64_halfwidth - dyadic_pi_f64| = 0.0` (`verify_v2/q3_q4_q5_output.txt:15-19`).

2. **Does Kraft sum $1$ + prefix-freeness guarantee covering the whole torus? — REFUTED (NO!):**
   - **Mathematical refutation:** In `check_cert42.py:85-87` (and `F34/E1/check_cert.py:43-45`), leaf paths are tuples over the $2d$-symbol alphabet $\{0, 1, \dots, 2d-1\}$ ($2d = 12$ for $d = 6$), **not** a binary alphabet $\{0, 1\}$. Prefix-freeness of strings over $\{0, \dots, 2d-1\}$ plus $\sum_{\ell} 2^{-|\ell|} = 1$ only forces disjoint covering if every internal node branches along **one single axis** $j$ into $2j$ and $2j+1$. Without single-axis sibling enforcement:
     - **2-leaf counterexample:** `leaves = [[0], [2]]` has `kraft = 1/2 + 1/2 = 1` and `prefix_free = True` (`(0,) != (2,)`), yet `[0]` is $[0,\pi]\times[0,2\pi]^{d-1}$ and `[2]` is $[0,2\pi]\times[0,\pi]\times[0,2\pi]^{d-2}$, overlapping on $[0,\pi]^2\times[0,2\pi]^{d-2}$ and leaving $(\pi,2\pi)^2\times[0,2\pi]^{d-2}$ ($25\%$ of the torus) completely uncovered (`verify_v2/q3_q4_q5_output.txt:20`).
     - **Live end-to-end exploit on unmodified `check_cert42.py`:** Because splits on different axes commute (`[1, 3]` and `[3, 1]` produce the exact same geometric box!), the depth-9 certified leaf `[1, 3, 1, 3, 0, 3, 1, 3, 9]` from `cert_cscl_2.400.json` (4 splits on axis 0, 4 on axis 1, 1 on axis 4) has $\frac{9!}{4!4!1!} = 630 \ge 512 = 2^9$ distinct order-preserving interleavings that **all reconstruct to 1 single box of volume $1/512$ ($0.195\%$) of $[0, 2\pi]^6$**. Taking 512 of them (`verify_v2/exploit_depth9_512leaves.json`), unmodified `check_cert42.py` prints `control C1_complete_tree: pass {'kraft': '1', 'leaves': 512}`, `certified=True`, `control STRIP_CERTIFIED: pass` (`rc=0`), and **also passes `--sound`, `--plant`, and `drop_leaf`** while leaving $99.805\%$ of the torus unchecked (`verify_v2/c1_exploit_output.txt:1-27`).
     - Also, `check_cert42.py:50, 83-87` does not validate `type(e) is int and 0 <= e < 2 * d` (negative integers `-2` index `hn[-1]` in Python without error; booleans satisfy `isinstance(True, int)`).
   - **Status of the dry certificate:** Testing `/mnt/data/xdev-cache/v2-f42/cert_cscl_2.400.json` with a sound recursive single-axis partition verifier (`true_recursive_partition_check` in `verify_v2/q3_q4_q5_audit.py:130-162`) confirms `cert_cscl_2.400.json` **is** a genuine single-axis partition of $[0, 2\pi]^6$ (`True (ok)`). Thus `torus.rs:89` emits valid trees, but `check_cert42.py` fails its stated TCB role of untrusted-tree verification (`PREREG.md:12`, `check_cert42.py:3`).

3. **Is $[0, 2\pi]^d$ a full period for every phase $K_n \cdot \theta$? — YES:**
   Because $n \in S \subset \mathbb{Z}_{\ge 1}$ is a positive integer, every prime exponent $K_{n,j} = v_{p_j}(n) \in \mathbb{Z}_{\ge 0}$ is a non-negative integer. Shifting $\theta_j \mapsto \theta_j + 2\pi$ shifts $K_n \cdot \theta \mapsto K_n \cdot \theta + 2\pi K_{n,j} \equiv K_n \cdot \theta \pmod{2\pi}$, so $\exp(-i K_n \cdot \theta)$ is $2\pi\mathbb{Z}^d$-periodic on $\mathbb{R}^d$, and for every $t \in \mathbb{R}$, $\theta_j(t) = (t \ln p_j) \bmod 2\pi \in [0, 2\pi) \subset [0, 2\pi]$ satisfies $n^{-it} = \exp(-i K_n \cdot \theta(t))$.

---

### 4. Coefficients: Independent Enumeration vs `check_cert42.py` and `torus.rs`

**Verdict on Q4: EXACT MATCH (`0` discrepancies for $n \le 2000$ and $n \le 20000$).**

1. **Rust vs Python integer-division check (`torus.rs:17-18` vs `check_cert42.py:32-33`):**
   In `torus.rs:17-18`, `/` is truncating division toward zero whereas Python `//` floors toward $-\infty$. However, `x / 2` is only executed under `ev(x)` (`x` even), and `(x - 1) / 2` is only executed under `!ev(x)` (`x` odd $\implies x - 1$ even, e.g. `x = -1 -> (-2)/2 = -1 == (-2)//2`). Both divide even integers by `2` with zero remainder, and `.rem_euclid(2) == 0` agrees identically with `% 2 == 0`. Sums of $\pm 1.0$ up to $r_3(n) < 2000 \ll 2^{53}$ are bit-exact in `f64`.

2. **Independent primitive-basis enumeration (`verify_v2/q3_q4_q5_audit.py:25-71`, `verify_v2/q3_q4_q5_output.txt:1-12`):**
   Without using $\mathbb{Z}^3$ parity filters, we enumerated:
   - **CsCl** directly from simple cubic Bravais vectors $(2i, 2j, 2k)$ ($+1$, $(i,j,k)\ne 0$) and basis shift $(2i+1, 2j+1, 2k+1)$ ($-1$);
   - **ZnS** directly from primitive FCC Bravais basis $\mathbf{a}_1=(0,2,2), \mathbf{a}_2=(2,0,2), \mathbf{a}_3=(2,2,0)$ ($+1$ at $\sum u_m \mathbf{a}_m \ne 0$, $-1$ at $\sum u_m \mathbf{a}_m + (1,1,1)$, Cauchy-Schwarz bound $|u_m| \le \lceil(\sqrt{3N}+3)/4\rceil + 2$).
   - **Results:**
     - $N = 2000$: `cscl` (`668` nonzero shells, starting `(3,-8), (4,6), (8,12), (11,-24), (12,8)`), `0` differences vs `check_cert42.py` and `0` vs `torus.rs`; `zns` (`480` nonzero shells, starting `(3,-4), (8,12), (11,-12), (16,6), (19,-12)`), `0` differences vs `check_cert42.py` and `0` vs `torus.rs`.
     - $N = 20000$: `cscl` (`6,669` nonzero shells) and `zns` (`4,794` nonzero shells), `0` differences vs `check_cert42.py`, `torus.rs`, and `experiments/F32_dominance/E1/coef_{cscl,zns}.json`.

---

### 5. Arb Usage and Decision-Loop Rigor

**Verdict on Q5: Ball arithmetic in `evaluate` and the main loop decision (`ok`) are RIGOROUS (cannot return `certified=True` on a failing evaluated leaf), with three edge-case / hygiene defects (`F4b`, `F4c`, `F4d`).**

1. **Float midpoint leak into `phi` (`check_cert42.py:68-69`) — SAFE:**
   `math.atan2(float(im.mid()), float(re.mid()))` uses floats (`0.0` if both midpoints are `0.0`), then `.limit_denominator(10**12)` converts it to an exact Python `Fraction` $\phi \in \mathbb{Q}$, and `P = q(phi)` encloses that single exact real number $\phi \in \mathbb{Q}$ in an `arb` ball. Since $B_2(\phi)$ is mathematically valid for **every** $\phi \in \mathbb{R}$, `u_r, u_i = P.cos(), P.sin()` rigorously enclose $\cos\phi, \sin\phi$ for that fixed rational $\phi$. (If `re` or `im` were `nan`, `Fraction(float('nan'))` raises `ValueError`, failing closed.)

2. **`.abs_upper()` (`check_cert42.py:74, 114`) — SAFE (conservative direction):**
   In `python-flint`, `x.abs_upper()` returns an `arb` enclosing an upper bound $\ge \sup_{t \in x} |t|$. Both `wabs[i]` and `(u_r * dre[j] + u_i * dim[j]).abs_upper()` multiply non-negative half-width enclosures `khp`, `arb(hn[j]) * ipi` and are **subtracted** in `lb1` and `lb2` (`check_cert42.py:65, 75`), strictly decreasing `(lb1 - slack).lower()` and `(lb2 - slack).lower()`.

3. **`cos_pi` / `sin_pi` on exact dyadics (`check_cert42.py:60-61`) — SAFE:**
   `sum(k * cn[j] ...)` is an exact arbitrary-precision Python `int`; multiplying by `inv = arb(2) ** (-D)` produces a rigorous `arb` ball (exact radius `0` up to 96-bit mantissa, rigorous non-zero radius beyond depth `96`; verified at depth `120` in `verify_v2/q3_q4_q5_output.txt:45`). `cos_pi()` and `sin_pi()` reduce modulo `2` before multiplying by $\pi$.

4. **`(re * re + im * im).sqrt()` when `re, im` cross `0` (`check_cert42.py:65, 123`) — SAFE in main loop, DEFECTIVE in `C5`:**
   Because `re * re` calls binary `arb_mul` rather than squaring (`[-r, r] * [-r, r] = [-r^2, r^2]`), when both `re` and `im` contain `0`, `(re*re + im*im).lower() < 0` and `.sqrt()` returns `nan` (`verify_v2/q3_q4_q5_output.txt:39-42`).
   - **Main loop (`check_cert42.py:66, 127-132`) — SAFE:** `(nan - slack).lower() > 0` evaluates to `False`, so `evaluate` does not skip `lb2`; `lb2` does not call `.sqrt()`, and `lb.lower() > 0` is `False` whenever `lb` is `<= 0` or `nan`, immediately setting `ok = False; break`. Thus no evaluated leaf can fail while `ok` stays `True`.
   - **Control `C5` (`check_cert42.py:123`) — DEFECT F4c:** `(re * re + im * im).sqrt().upper() < best` evaluates `nan < best`, which is `False`, silently failing to count a soundness violation if a sampled point lands on a zero of $Z_S$! Fix: use `abs(re)**2 + abs(im)**2` (or `acb(re, im).__abs__()`).

5. **Empty leaf list & `worst_lower_endpoint` formatting (`check_cert42.py:88, 134, 137`):**
   - If `leaves == []`, `C1` records `FAIL` at line 87, but `G.require()` is not called until line 137 (`mode != "drop_leaf"`), so the loop does 0 iterations (`ok` stays `True`, `worst` stays `None`) and line 134 crashes with `TypeError` (`rc=1` instead of `NO VERDICT`, `rc=2`; `verify_v2/c1_exploit_output.txt:54-58`).
   - `float(worst.lower().mid())` with `:.6f` rounds to nearest rather than `floor` (violating **LL-16 D1**, `LL.md:114-119`): on `--plant`, exact `-0.14627624295...` prints as `-0.146276` (rounded UP); on baseline `[2.3975, 2.4025]`, exact `+1.425921246e-7` prints as `0.000000` (`verify_v2/q6_mutants_output.txt:7, 14`).

---

### 6. Controls (`C3`, `C4`, `C5`) and Mutant Testing on `cert_cscl_2.400.json` `[2.3975, 2.4025]`

1. **Assessment of `C3`, `C4`, `C5`:**
   - **`C3` (`--plant`, `check_cert42.py:90, 135`):** Meaningful as a coarse non-vacuity check (zeroing the dominant first shell $a(3) = -8$ makes $\min_{\mathbb{T}^6} |Z_S| = 0$, driving `worst_lower_endpoint` to `-0.146276`), **but** too coarse to detect small unsound omissions in `slack` (such as dropping $E \approx 0.00420$ or $T \approx 0.00101$).
   - **`C4` (`drop_leaf`, `check_cert42.py:84, 88`):** Verifies that deleting one leaf breaks `kraft == 1` (`65535/65536`, `rc=2`), **but** only tests Kraft-sum arithmetic—not geometric torus coverage (it passes on our 512-leaf single-box exploit certificate!).
   - **`C5` (`--sound`, `check_cert42.py:116-124`):** **INADEQUATE.** Unlike `torus.rs:55` (`selftest_o2`, which samples 300 points per box with 50% corner snapping), `C5` samples only **10 uniform interior points** (0 corners!) on 40 random leaves at `SM` only, and ignores `slack` completely. As proved below, `C5` fails to catch even the complete deletion of the Taylor remainder `- quad / 2` (violating **LL-31**).

2. **Five Mutants Executed on `cert_cscl_2.400.json` with Strip `2.3975 2.4025` (`verify_v2/q6_mutants.py`, `verify_v2/q6_mutants_output.txt`):**

| Mutant | Line Changed (`check_cert42.py`) | Direction | Normal Run (`mode=''`) | Controls (`--sound`, `--plant`, `drop_leaf`) | Caught? |
|---|---|---|---|---|---|
| **`M1a_flip_dre_sign`** | L73: `dre[j] - w[i]*k*sn` $\to$ `+` | Breaks stationary-point cancellation in `lin` | **FAILS** (`certified=False`, `worst=-0.001408`, `rc=2`, leaf #181) | `--sound` passes (`lb2` became smaller/more conservative) | **CAUGHT** (by `STRIP_CERTIFIED`) |
| **`M1b_flip_both_derivs`** | L73: both `dre` & `dim` `-` $\to$ `+` | Equivalent mutant (`\|-g_j\| == \|g_j\|` in L74) | Identical to baseline | `--sound` passes (`40/40` exact `mid`/`rad` equality) | **EQUIVALENT** (algebraic invariance under `.abs_upper()`) |
| **`M2a_drop_half_factor`** | L75: `- quad / 2` $\to$ `- quad` | Conservative (doubles quadratic penalty) | **FAILS** (`certified=False`, `worst=-0.079381`, `rc=2`, leaf #39) | `--sound` passes (`lb2` smaller) | **CAUGHT** (by `STRIP_CERTIFIED`) |
| **`M2b_drop_quad_term`** | L75: `- quad / 2` $\to$ removed | **UNSOUND** (deletes 2nd-order Taylor remainder!) | `certified=True` (`rc=0`) | **ALL PASS** (`C5` `violations: 0`, `C3` pass, `C4` `rc=2`) | **NOT CAUGHT (SURVIVES ALL CONTROLS!)** |
| **`M3_drop_strip_E`** | L112: `slack += ... * HW` $\to$ removed | **UNSOUND** (deletes strip MVT term $E$!) | `certified=True` (`slack=0.0572842`, `rc=0`) | **ALL PASS** (`C5` `violations: 0`, `C3` pass, `C4` `rc=2`) | **NOT CAUGHT (SURVIVES ALL CONTROLS!)** |

3. **Computational explanation of surviving unsound mutants (`verify_v2/explain_surviving_mutants_output.txt`):**
   - **`M2b_drop_quad_term`:** On `C5`'s exact 40 sampled leaves (`random.Random(42)`), `lb2_no_quad > lb1` on all `40/40` leaves, yet across `C5`'s 10 uniform interior draws in $[-1, 1]^6$, unused linear margin $\sum_j |g_j| h_j + g \cdot (x - c) > 0$ masks the missing quadratic remainder: $\min (|Z_S(x)| - \max(\text{lb1}, \text{lb2}_{\text{no\_quad}})) = +1.338253 \times 10^{-3} > 0$, giving `violations = 0`. Evaluating **1 single adversarial gradient corner** $x_j = c_j - \operatorname{sgn}(g_j) h_j$ on those **same 40 leaves** gives `0/40` violations on unmodified `check_cert42.py` and **`1/40` violations on `M2b`** (overshoot `+2.897726e-3`), catching `M2b` immediately.
   - **`M3_drop_strip_E`:** `C5` calls `evaluate(T, cn, hn, D, pi)` without `slack` and only builds `w` at `SM`; `C2` only checks `tail(2.2, N)`; and in `C3 (--plant)`, removing $E = 0.0042038$ only lowers `slack` from `0.0599105` to `0.0572842`, while leaf #0 still fails at `-0.143650 < 0`. Adding an assembly control comparing $|Z_S(s_1, \theta) - Z_S(s_m, \theta)| \le E$ and decomposing `slack == non_smooth + tail + E > non_smooth + tail` catches `M3`.

---

### 7. Independent Numeric Check (`numpy` + 50-Digit `mpmath`, Zero `python-flint`)

Executed in `verify_v2/q7_independent_numeric.py` (system `python3 -I` + `numpy 2.3.5`, no `python-flint` installed) and cross-verified in `verify_v2/q7_mpmath_check.py` (`mpmath 1.4.1` at `mp.dps = 50`, `assert "flint" not in sys.modules`), outputs in `verify_v2/q7_output.txt`:

1. **50-digit `mpmath` `slack` decomposition on `[2.3975, 2.4025]` (`cscl`, $M = 13, N = 20000$, `528` smooth shells, `6,141` non-smooth shells):**
   - Non-smooth remainder at $2.3975$: `0.05627833226986489354677253`
   - $\mathbb{Z}^3$ tail $T(2.3975, 20000)$: `0.001005891123207256725188122`
   - Strip MVT term $E$: `0.004203802239499553039394345`
   - **Total 50-digit `slack`:** `0.06148802563257170331135499` — strictly inside the checker's printed ball `[0.0614880 +/- 2.57e-8]` (`|slack_mp - 0.0614880| = 2.5632572e-8 <= 2.57e-8`).

2. **Point evaluations (200 random points $\times$ 20 leaves = 4,000 points per cohort, at $\sigma = 2.3975$, $2.4000$, and $2.4025$):**
   - **Cohort A (20 uniform random leaves across all 30,398 leaves, seed `20261220`):**
     - $\sigma = 2.3975$: $\min |Z_S| = 0.1450198292779155$ (leaf `#5348`, depth `22`), margin over printed slack $= +0.08353180$ (`|mpmath - numpy| = 3.409e-17`).
     - $\sigma = 2.4025$: $\min |Z_S| = 0.1459502314163808$ (leaf `#5348`, depth `22`), margin over printed slack $= +0.08446221$ (`|mpmath - numpy| = 1.264e-16`).
   - **Cohort B (adversarial stress test: 20 deepest leaves near torus minima, depth `23`):**
     - $\sigma = 2.3975$: $\min |Z_S| = 0.1316359762117182$ (leaf `#60`, depth `23`), margin over printed slack $= +0.07014795$ (`|mpmath - numpy| = 3.698e-16`).
     - $\sigma = 2.4025$: $\min |Z_S| = 0.1327706375909042$ (leaf `#60`, depth `23`), margin over printed slack $= +0.07128261$ (`|mpmath - numpy| = 3.085e-16`).
   - Every single one of the $8,000 \times 3 = 24,000$ point evaluations strictly exceeds the checker's printed `slack`.

---

## Complete List of Findings (`file:line`)

- **[CRITICAL / TCB Soundness] `experiments/F42_smooth_torus/E1/check_cert42.py:85-87` (and `experiments/F42_smooth_torus/E1/check_cert42.py:49-50`, `experiments/F42_smooth_torus/PREREG.md:12,22`, inherited from `experiments/F34_ionic_cert/E1/check_cert.py:43-45`):** `C1_complete_tree` checks only `kraft == 1 and prefix_free` on paths over $\{0, \dots, 2d-1\}$ and does not check `type(e) is int and 0 <= e < 2*d` or single-axis sibling branching. This fails to ensure disjointness or torus coverage: our 512-leaf single-box certificate (`verify_v2/exploit_depth9_512leaves.json`, covering $1/512$ of $[0, 2\pi]^6$) passes all controls and exits `0` with `STRIP_CERTIFIED: pass`. *(Fix: validate `type(e) is int and 0 <= e < 2*d` and recursively verify that every non-leaf prefix splits on a single axis `j` into non-empty `2*j` and `2*j+1` subtrees; see `true_recursive_partition_check` in `verify_v2/q3_q4_q5_audit.py:130-162`.)*
- **[MAJOR / Control Gap, LL-31 Violation] `experiments/F42_smooth_torus/E1/check_cert42.py:75,116-124`:** Deleting the second-order Taylor remainder `- quad / 2` (`M2b_drop_quad_term`) passes `C5_bounds_below_point_values` (`--sound`) with `0` violations and survives all controls (`C5` samples 10 interior points and 0 corners). *(Fix: include the adversarial gradient corner `x_j = cn[j] - (hn[j] if g[j].mid() >= 0 else -hn[j])` and random corners in `C5`, plus sample specifically among `second_order` leaves.)*
- **[MAJOR / Control Gap, Assembly] `experiments/F42_smooth_torus/E1/check_cert42.py:108-113,116-124`:** Deleting the strip-widening term $E$ (`M3_drop_strip_E`) survives all controls (`PI`, `C0`–`C5`) and certifies `True` (`rc=0`). *(Fix: add an assembly control checking $E > 0$ when $s_2 > s_1$ and verifying $|Z_S(s_1, \theta) - Z_S(s_m, \theta)| + \text{non\_smooth}(s_1) + T(s_1, N) \le \text{slack}$ at sampled points.)*
- **[MODERATE / Input Validation] `experiments/F42_smooth_torus/E1/check_cert42.py:91,112`:** Missing guard `Fraction(3, 2) < s1 <= s2`; reversed CLI arguments (`2.4025 2.3975`) make `HW < 0`, subtracting $|E|$ from `slack` and certifying `rc=0`.
- **[MINOR / CLI Flag Hygiene] `experiments/F42_smooth_torus/E1/check_cert42.py:79,84,90,116,135`:** Control mode flags mix `--plant`/`--sound` with bare `drop_leaf`, and unknown 5th arguments (e.g. `--drop_leaf`) are not rejected, silently running normal `STRIP_CERTIFIED` (`rc=0`).
- **[MINOR / Guard Ordering & Empty Tree Crash] `experiments/F42_smooth_torus/E1/check_cert42.py:88,134,137`:** `G.require()` is not called before the leaf loop (contrary to `repro/prereg_guard.py:4-6`); `leaves: []` crashes at line 134 with `TypeError` (`rc=1` instead of `NO VERDICT`, `rc=2`).
- **[MINOR / Arb `nan` in `C5`] `experiments/F42_smooth_torus/E1/check_cert42.py:65,123`:** `(re * re + im * im)` can have negative `.lower()` when `re` and `im` cross `0`, making `.sqrt()` return `nan`; safe in the main loop (`nan > 0` is `False`), but in `C5` line 123 `nan < best` is `False`, silently dropping a violation near a zero.
- **[MINOR / Printed Lower Bound Rounding, LL-16 D1] `experiments/F42_smooth_torus/E1/check_cert42.py:134` (and `experiments/F34_ionic_cert/E1/check_cert.py:83`):** `float(worst.lower().mid())` formatted with `:.6f` rounds to nearest instead of `floor` (e.g., `-0.14627624...` rounded up to `-0.146276`; `+1.4259e-7` printed as `0.000000`). Does not affect boolean `certified`.
- **[MINOR / Header Check] `experiments/F42_smooth_torus/E1/check_cert42.py:81-82`:** `C0_cert_header` does not check `cert.get("material") == mat` or `type(M) is int and type(N) is int` (LL-28 type strictness).
- **[MINOR / Documentation & Script Path] `experiments/F42_smooth_torus/PREREG.md:31` and `experiments/F42_smooth_torus/E1/run.sh:4`:** `PREREG.md:31` quotes `3 min 45 s` for *"checker and the four controls"* on `dry_run_output.txt`, whereas `3m45.528s` is `mode ''` alone (`4m39.702s` across all 4 runs: checker + 3 CLI controls / 7 controls total). `run.sh:4` hardcodes `cd $HOME/SocrateAI-Scientific-FrustratedOptimality` instead of a repo-relative path.

Verdict: reject
