# Independent Cross-Family Verification Report: `z6alt` Rust Code (Experiment F49)

- **Repository worktree:** `$REPO` (commit `a392f52`)
- **Diff audited:** `git diff c9b0a75 783a871 -- rust` (134 added lines: 114 in `rust/frustopt/src/bin/cert_check_g.rs`, 20 in `rust/frustopt/src/bin/torus_g.rs`)
- **Producer:** Claude (Fable 5.2)
- **Verifier:** Gemini (Carbon)

---

## Step 1 — Audit of the 134 Added Lines Against the Mathematics

### 1(a) `r6_jacobi`, accumulator safety, and sign rule (`cert_check_g.rs:738-775`) — **correct**

- **Divisor formula and roles of `d` and `e = n/d`:** `r6_jacobi(n_max)` loops `d` over `1..=n_max`, computes `d2 = (d as i128) * (d as i128)`, initializes `n = d` and `e = 1usize`, and steps `n += d; e += 1` while `n <= n_max`. This preserves the exact loop invariant `n == d * e` (i.e., `e = n / d`) across all divisor pairs `(d, e)` with `d * e <= n_max`, accumulating `(16 * chi(e) - 4 * chi(d)) * d2`, where `chi` implements $\chi_{-4}(m)$ (`1` for $m \equiv 1 \pmod 4$, `-1` for $m \equiv 3 \pmod 4$, `0` for $m$ even). This matches Jacobi's six-square identity
  $$r_6(n) = 16 \sum_{d \mid n} \chi_{-4}(n/d)\, d^2 - 4 \sum_{d \mid n} \chi_{-4}(d)\, d^2 \quad (n \ge 1),$$
  which holds for all $n \ge 1$ because $\dim M_3(\Gamma_0(4), \chi_{-4}) = 2$ with $S_3(\Gamma_0(4), \chi_{-4}) = \{0\}$ and the coefficients $16, -4$ match $r_6(1) = 12$, $r_6(2) = 60$.
- **Overflow and cast safety for $n \le 400{,}000$:** Intermediate partial sums in `acc[n]` can be negative before larger divisors $d \mid n$ are processed (for example, at $n = 2$, the $d = 1, e = 2$ pass writes `acc[2] = -4` before $d = 2, e = 1$ adds `+64`), so a signed accumulator (`i128`) is required and properly used. For every $n \le 400{,}000$, the sum of absolute values of all terms added to `acc[n]` satisfies
  $$\sum_{d \mid n} |16\chi(n/d) - 4\chi(d)|\, d^2 \le 20 \sum_{d \mid n} d^2 < \frac{10\pi^2}{3} n^2 < 33 n^2 \le 5.28 \times 10^{12} \ll 2^{127} - 1 \approx 1.70 \times 10^{38}.$$
  On 64-bit targets, `n += d` reaches at most `2 * n_max <= 800_000` (no `usize` overflow). Before casting `acc[n] as u128`, line 771 executes a release-enabled `assert!(acc[n] > 0, ...)` (mathematically guaranteed for all $n \ge 1$ since $r_6(n) \ge r_4(n) \ge 8 > 0$). Thus `acc[n] as u128` and the subsequent `r6[n] as i128` / `-(r6[n] as i128)` in `exact_coefs` cannot wrap or overflow. (Note: `out[0] == 0` while $r_6(0) = 1$, matching the codebase convention that `a[0] = 0` and indices start at $n = 1$.)
- **Sign rule $a(n) = (-1)^n r_6(n)$:** For every $v = (v_1, \dots, v_6) \in \mathbb{Z}^6$, $x_i \equiv x_i^2 \pmod 2$ implies $v_1 + \dots + v_6 \equiv |v|^2 = n \pmod 2$, so the checkerboard charge $(-1)^{v_1 + \dots + v_6}$ equals $(-1)^n$ on the entire shell $|v|^2 = n$. Grouping by $n \ge 1$ yields $a(n) = (-1)^n r_6(n)$ (`+r6[n]` for even $n$, `-r6[n]` for odd $n$), matching `cert_check_g.rs:741` and `torus_g.rs:40`.

### 1(b) Upper tail bound and outward interval arithmetic (`cert_check_g.rs:838-843`) — **gap** (minor elision in comment's divisor-sum proof for even $n$; mathematical bound and interval code are **correct**)

- **Proof of $r_6(n) \le \frac{5\pi^2}{2} n^2$ in the comment:**
  - For the first divisor sum, setting $e = n/d$ directly gives $\left|\sum_{d \mid n} \chi(n/d) d^2\right| = n^2 \left|\sum_{e \mid n} \chi(e) e^{-2}\right| < n^2 \sum_{e \text{ odd}} e^{-2} = n^2 \frac{3}{4} \frac{\pi^2}{6} = n^2 \frac{\pi^2}{8}$.
  - **Gap in comment (even $n$):** For the second sum $\sum_{d \mid n} \chi(d) d^2$, `cert_check_g.rs:839-840` (and `torus_g.rs:75-76`) states directly that $\sum_{d \mid n, d \text{ odd}} d^2 \le n^2 \sum_{e \text{ odd}} e^{-2}$. When $n$ is **even** and $d \mid n$ is odd, the complementary quotient $n/d$ is **even**, not odd, so substituting $e = n/d$ naively does not yield odd $e$. The missing step is to write $n = 2^a m$ with $a \ge 0$ and $m$ odd: every odd divisor $d \mid n$ divides $m$, and $f = m/d$ is odd, so
    $$\left|\sum_{d \mid n} \chi(d) d^2\right| \le \sum_{d \mid m} d^2 = m^2 \sum_{f \mid m} \frac{1}{f^2} < m^2 \sum_{f \text{ odd}} \frac{1}{f^2} = \frac{n^2}{4^a} \frac{\pi^2}{8} \le n^2 \frac{\pi^2}{8}.$$
    With this step supplied, $r_6(n) < (16 + 4) \frac{\pi^2}{8} n^2 = \frac{5\pi^2}{2} n^2$ holds strictly for every $n \ge 1$.
- **Tail sum inequality $\sum_{n > N} n^{2-\sigma} \le \frac{N^{3-\sigma}}{\sigma - 3}$ for $\sigma > 3$:** Since $2 - \sigma < -1 < 0$, $x \mapsto x^{2-\sigma}$ is positive and strictly decreasing on $(0, \infty)$, so $n^{2-\sigma} < \int_{n-1}^n x^{2-\sigma}\,dx$ for each integer $n \ge N + 1$. Summing over $n \ge N + 1$ gives $\sum_{n > N} n^{2-\sigma} < \int_N^\infty x^{2-\sigma}\,dx = N^{3-\sigma}/(\sigma - 3)$. **Correct.**
- **Outward interval operations and behavior when `sig - 3` is a small interval:**
  - `Iv::point(n_max as f64)` is exact for $N \le 2^{53}$; `Iv::point(3.0)` and `.scale(2.5)` use exact binary floats; `pi = [PI, PI.next_up()]` encloses $\pi$.
  - `exp_arg = Iv::point(3.0) - sig = [dn(3.0 - sig.hi), up(3.0 - sig.lo)]` is negative when `sig.lo > 3.0`. In `iv_pow`, multiplying `ln_point(N) >= 0` by `exp_arg < 0` places the upper end at `up(ln(N).lo * exp_arg.hi)` (evaluated at `sig.lo`) and the lower end at `dn(ln(N).hi * exp_arg.lo)` (evaluated at `sig.hi`); `.exp()` maps `[lo, hi]` outward via `[exp_fast(lo).lo, exp_fast(hi).hi]`.
  - Numerator `num = (pi * pi).scale(2.5) * pwr` has `num.lo >= 0` and outward `num.hi`. Denominator `den = sig - Iv::point(3.0) = [dn(sig.lo - 3.0), up(sig.hi - 3.0)]`. When `den.lo > 0.0`, `Iv::div` yields `tu.hi = up(num.hi / den.lo)` (used in `slack.hi`, and leaf certification checks `(lb - slack).lo = dn(lb.lo - slack.hi) > 0.0`) and `tu.lo = dn(num.lo / den.hi)` (used in C2 `tu.lo > tl.hi`).
  - When `sig - 3` is a small interval: (i) for narrow `sig` in $(3, 6]$ with `den.lo > 0`, Sterbenz's lemma guarantees `sig.lo - 3.0` and `sig.hi - 3.0` are exact before the 1-ulp `dn`/`up` outward rounding; (ii) if `sig` approaches $3^+$ closely enough that `den.lo <= 0.0` ($0 \in \text{den}$), `Iv::div` returns `Iv::ENTIRE = [-inf, +inf]`, which safely fails C2 (`tu.lo = -inf`) and makes `slack.hi = +inf` (preventing any leaf from certifying); if `num.hi / den.lo` overflows to `+inf`, `tu.hi = +inf` likewise prevents certification.

### 1(c) Lower bound $r_6(n) \ge 8 n^2$ and C2 lower tail (`cert_check_g.rs:1017-1023`) — **wrong** on the comment's intermediate constant `13.4` (bound $r_6(n) \ge 8 n^2$ and code are **correct**)

- **Term-by-term check of the comment's arithmetic:**
  1. Writing $16 \sum_{d \mid n} \chi(n/d) d^2 = 16 n^2 \sum_{e \mid n} \chi(e)/e^2$, keeping $e = 1$ (which divides every $n$), dropping all $e > 1$ with $e \equiv 1 \pmod 4$ (where $\chi(e) = +1 > 0$), and subtracting $1/e^2$ for *every* positive integer $e \equiv 3 \pmod 4$ gives $\sum_{e \mid n} \chi(e)/e^2 \ge 1 - \frac{1}{9} - \frac{1}{49} - \frac{1}{121} - \sum_{k=3}^\infty \frac{1}{(4k+3)^2}$.
  2. **Integral bound `1/44` (correct):** For each $e \in \{15, 19, 23, \dots\}$, $e^{-2} < \frac{1}{4} \int_{e-4}^e t^{-2}\,dt$; summing over $e \ge 15, e \equiv 3 \pmod 4$ tiles $[11, \infty)$ and yields $\frac{1}{4} \int_{11}^\infty t^{-2}\,dt = \frac{1}{44}$.
  3. **Constant `13.4` (WRONG):** Exact rational arithmetic gives
     $$16\left(1 - \frac{1}{9} - \frac{1}{49} - \frac{1}{121} - \frac{1}{44}\right) = 16 \cdot \frac{178757}{213444} = \frac{715028}{53361} = 13.399823841382283\ldots < 13.4 = \frac{67}{5}.$$
     The stated inequality `16 (1 - 1/9 - 1/49 - 1/121 - 1/44) > 13.4` in `cert_check_g.rs:1018` is false by $\frac{47}{266805} \approx 1.7616 \times 10^{-4}$ (rounded to 3 significant digits instead of rounded down, or conflated with the true infinite sum $16(1 - (\pi^2/8 - G)/2) \approx 13.45812$).
  4. **Constant `4.94` (correct, modulo the 1(b) even-$n$ step):** $4\left|\sum_{d \mid n} \chi(d) d^2\right| \le 4 n^2 \frac{\pi^2}{8} = \frac{\pi^2}{2} n^2 = 4.934802200544679\ldots n^2 < 4.94 n^2$.
  5. **Validity of $r_6(n) \ge 8 n^2$ (correct):** Replacing the false `13.4` by the true fraction $\frac{715028}{53361} > 13.3998$ still gives $r_6(n)/n^2 > 13.3998 - 4.94 = 8.4598 > 8$, so the constant `8.0` used in code is sound.
- **Lower tail inequality $\sum_{n > 2N} n^{2-\sigma} \ge \frac{(2N+1)^{3-\sigma}}{\sigma - 3}$:** For $\sigma > 3$, $x \mapsto x^{2-\sigma}$ is decreasing, so $n^{2-\sigma} > \int_n^{n+1} x^{2-\sigma}\,dx$ for each integer $n \ge 2N + 1$. Summing over $n \ge 2N + 1$ gives $\int_{2N+1}^\infty x^{2-\sigma}\,dx = (2N+1)^{3-\sigma}/(\sigma - 3)$. Moreover, C2 tests `t_s1.lo > l_s1.hi` (`cert_check_g.rs:2012`), comparing the lower end of `tail_upper` against the upper end of `lower_bound`, which is outward-safe for C2. **Correct.**

### 1(d) Abscissa values (`3` and `3.5`) and inventory of all `Material` `match` sites — **correct** (minor CLI usage/doc omissions noted)

- **Abscissa values:** Since $8 n^2 \le |a(n)| = r_6(n) \le \frac{5\pi^2}{2} n^2$ for all $n \ge 1$, $\sum_{n \ge 1} |a(n)| n^{-\sigma}$ converges iff $\sum_{n \ge 1} n^{2-\sigma}$ converges, i.e. $\sigma > 3$; hence `s_min = 3/1` (`cert_check_g.rs:541`) is exact. The C2 reference point `s_ref = (7/2, "3.5")` (`cert_check_g.rs:552`) satisfies $3.5 > s_{\min} = 3$ and matches the $s_{\min} + 0.5$ convention of `Cb2D` and `E8`.
- **Complete inventory of `match` sites on `Material` in `cert_check_g.rs` (no other file in `rust/frustopt` defines or matches `Material`):**
  1. `Material::parse(&str)` (`cert_check_g.rs:475`): explicit `"z6alt" => Some(Material::Z6Alt)` arm (`_ => None` for unrecognized names).
  2. `Material::name(self)` (`cert_check_g.rs:496`): exhaustive, explicit `Material::Z6Alt => "z6alt"`.
  3. `Material::q_max(self)` (`cert_check_g.rs:517`): **falls into wildcard `_ => 1.0`**. Safe: `q_max()` is only called inside the 3D cubic arm of `tail_upper` (`cert_check_g.rs:804`), never for `Z6Alt` (and $\max |q| = 1$ for `Z6Alt` anyway).
  4. `Material::perov_offset(self)` (`cert_check_g.rs:526`): **falls into wildcard `_ => unreachable!()`**. Safe: only called in the `PerovA | PerovB | PerovO` arm of `z3_site_charge` (`cert_check_g.rs:595`).
  5. `Material::s_min(self)` (`cert_check_g.rs:536`): exhaustive, explicit `Material::Z6Alt => Rat { num: 3, den: 1 }`.
  6. `Material::s_ref(self)` (`cert_check_g.rs:547`): exhaustive, explicit `Material::Z6Alt => (Rat { num: 7, den: 2 }, "3.5")`.
  7. `z3_site_charge(mat, x, y, z)` (`cert_check_g.rs:579`): **falls into wildcard `_ => unreachable!()`** (`line 643`). Safe: only called inside the 10-material $\mathbb{Z}^3$ arms of `exact_coefs` (`line 673`) and `TailC2Data::build` (`line 868`).
  8. `exact_coefs(mat, n_max)` (`cert_check_g.rs:655`): exhaustive, explicit `Material::Z6Alt` arm (`lines 738-743`).
  9. `tail_upper(mat, ...)` (`cert_check_g.rs:796`): exhaustive, explicit `Material::Z6Alt` arm (`lines 838-843`).
  10. `TailC2Data::build(mat, n_max)` (`cert_check_g.rs:863`): exhaustive, explicit `Material::Z6Alt` arm (`lines 966-971`).
  11. `TailC2Data::lower_bound(&self, ...)` (`cert_check_g.rs:982`): exhaustive, explicit `Material::Z6Alt` arm (`lines 1017-1023`).
- **String dispatch in `torus_g.rs`:** `coefs(kind, n_max)` has an explicit `if kind == "z6alt"` block (`lines 29-42`) that returns before the 3D `match kind` loop; `tail(kind, sig, n)` (`line 71`) has an explicit `"z6alt"` arm (`line 78`) before `_ => tail_z3(sig, n)`.
- **Minor wording omissions:** `cert_check_g.rs:652` still reads `all 14 materials` (now 15), and `cert_check_g.rs:1839` CLI usage string omits `|z6alt`.

### 1(e) `torus_g.rs` `f64` convolution, Jacobi check, and constant `24.67402` (`torus_g.rs:29-42, 75-78`) — **correct**

- **Exactness of `f64` convolution:** The 2D loop includes `(x, y) = (0, 0)`, setting `r2[0] = 1.0`, so `r4 = conv(&r2, &r2)` and `r6 = conv(&r4, &r2)` compute exact Cauchy products of $\sum_{n \ge 0} r_2(n) q^n$. Every operand, product `u[i] * v[j]`, and partial sum `w[i + j]` is a non-negative integer bounded by $r_6(n) < 24.68 n^2$. On the F49 range $N = 20{,}000$, $r_6(n) < 9.88 \times 10^9 \ll 2^{53} = 9{,}007{,}199{,}254{,}740{,}992$ (exactness holds up to $n \approx 1.91 \times 10^7$).
- **Startup comparison with Jacobi's formula (`1..=n_max.min(3000)`):** For $n \le 3000$, each summand `(16.0 * chi(n / d) - 4.0 * chi(d)) * (d * d) as f64` has integer magnitude $\le 1.8 \times 10^8$ and partial sums stay below $3 \times 10^8 \ll 2^{53}$, so `r6[n] == jac` compares two rounding-free integer representations in `f64`. (Note: `assert!(r6[1] == 12.0 && ... && r6[4] == 252.0)` requires `n_max >= 4`, always satisfied in torus runs.)
- **Tail constant `24.67402`:** Since $\frac{5\pi^2}{2} = 24.6740110027233965\ldots$ and IEEE-754 `24.67402_f64 = 24.6740199999999987\ldots`, the constant rounds $\frac{5\pi^2}{2}$ strictly upward by $+8.997 \times 10^{-6}$.

---

## Step 2 — Independent Recomputation in Python (`scripts/step2_recompute.py`)

Raw output archived at `$OUT/outputs/step2_recompute.txt` (executed with `taskset -c 2,3 $PY -I`).

1. **Independent $r_6(n)$ for $n \le 5000$ (extended to $n \le 20{,}000$):**
   - **Method I (1D $\theta_3(q)^6$ via exact big-integer Kronecker substitution):** Packed $\theta_3(q) = 1 + 2\sum_{1 \le k \le \lfloor\sqrt{N}\rfloor} q^{k^2}$ into base $B = 2^{64}$ (since $\max_{n \le 20000} r_6(n) < 10^{10} < 2^{34} \ll 2^{64}$, zero inter-limb carry is possible) and computed $(\theta_3(q)^3)^2 \bmod q^{20001}$. Uses neither Jacobi's divisor formula nor 2D $r_2$ convolution.
   - **Method II (direct 6D sorted-tuple combinatorial enumeration for $n \le 500$):** Enumerated all sorted non-negative 6-tuples $0 \le x_1 \le \dots \le x_6$ with $\sum x_i^2 \le 500$, weighted by $2^{\#\{i: x_i > 0\}} \cdot 6! / \prod m_v!$.
   - **Comparison:** **0 mismatches** between Method I and Method II on `0..=500`; **0 mismatches** between Method I and Jacobi's divisor formula on `1..=5000` and on `1..=20000`. First values $r_6(1..=8) = [12, 60, 160, 252, 312, 544, 960, 1020]$ match `cert_check_g.rs:2562` and `torus_g.rs:39`.

2. **Extreme values of $r_6(n)/n^2$ for $1 \le n \le 20{,}000$ (exact `fractions.Fraction`):**
   - **Minimum:** $\min_{1 \le n \le 20000} \frac{r_6(n)}{n^2} = \frac{22118400}{2140369} = 10.333919057882076\ldots$ at **$n = 4389 = 3 \cdot 7 \cdot 11 \cdot 19$** ($r_6(4389) = 199{,}065{,}600$), strictly above the C2 lower bound $8$. (On `1..=400000`, the minimum remains at $n = 4389$; theoretically $\inf_{n \ge 1} r_6(n)/n^2 = 12 \prod_{q \equiv 3 \pmod 4} (1 - q^{-2}) \approx 10.17 > 8$.)
   - **Maximum:** $\max_{1 \le n \le 20000} \frac{r_6(n)}{n^2} = \frac{61621056}{2941445} = 20.949246373806073\ldots$ at **$n = 19175 = 5^2 \cdot 13 \cdot 59$** ($r_6(19175) = 7{,}702{,}632{,}000$), strictly below $\frac{5\pi^2}{2} = 24.674011002723397\ldots$. (On `1..=400000`, the maximum is $21.023604493967426\ldots$ at $n = 392275$.)
   - **Mean:** Empirical mean of $r_6(n)/n^2$ over `1..=20000` is $15.50315283\ldots$, matching $\pi^3/2 = 15.5031383401499\ldots$ (`15.50` in the test comment).

3. **Direct sum over `2001..=400000` at $\sigma = 3.6$ (`flint.arb`, 256-bit precision) vs. quoted test numbers (`cert_check_g.rs:2547-2550`):**
   - **Direct sum $\sum_{n=2001}^{400000} r_6(n) n^{-3.6}$:** `[0.258873775053915 +/- 2.77e-16]` $\longrightarrow$ rounds to **`0.2589`** (matches `0.2589` in comment).
   - **Unseen $2\pi^2$ mutant bound $2\pi^2 \cdot 2000^{-0.6} / 0.6$:** `[0.344001624340265 +/- 3.96e-16]` $\longrightarrow$ rounds to **`0.3440`** (matches `0.3440` in comment; indeed $> 0.258874$, confirming the documented blind spot).
   - **Checker upper tail bound $\frac{5\pi^2}{2} \cdot 2000^{-0.6} / 0.6$:** `[0.430002030425331 +/- 2.45e-16]` (strictly $> 0.258874$).
   - **True infinite tail $\sum_{n=2001}^\infty r_6(n) n^{-3.6}$:** Enclosed in `[0.2646774, 0.2767738]` (asymptotic ratio $(5\pi^2/2)/(\pi^3/2) = 5/\pi = 1.591549\ldots$, finite ratio enclosed in `[1.5536, 1.6246]`, matching `factor about 1.59` in the comment).
   - **Three caught mutants in test:** `'halved'` $= 0.2150010\ldots < 0.2588738$; `'quarter'` $= 0.1075005\ldots < 0.2588738$; `'exponent'` $= 0.000215001\ldots < 0.2588738$.

---

## Step 3 — Clean, Measured `cargo test` Run

Raw output archived at `$OUT/outputs/step3_cargo_test.txt`.

- **Command executed (from `rust/frustopt` after deleting `$CARGO_TARGET_DIR`):**
  ```bash
  export CARGO_TARGET_DIR=$OUT/target CARGO_BUILD_JOBS=2
  taskset -c 2,3 cargo test --offline --release --bin cert_check_g -- --test-threads 1
  ```
- **Toolchain version:**
  - `rustc 1.97.1 (8bab26f4f 2026-07-14)`
  - `cargo 1.97.1 (c980f4866 2026-06-30)`
- **Test summary (as printed):**
  `test result: ok. 13 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 3.50s`
- **Measured timing:** `14.50s` release compile + `3.50s` single-threaded test run (`real 18.05s`, `user 25.47s`, `sys 0.90s`).
- **Occurrences of `unsafe` in `rust/frustopt/src/bin/cert_check_g.rs` and `rust/frustopt/src/bin/torus_g.rs`:** **0** (verified via `grep -n "unsafe"`, zero matches even in comments or strings).

---

## Step 4 — Negative Controls on an Isolated Crate Copy (`scripts/step4_mutants.py`)

Crate copied to `$OUT/mutants/frustopt` (worktree verified untouched via `git status --porcelain`: empty). Raw output archived at `$OUT/outputs/step4_mutants.txt`. None of the 7 mutants below is among those already named in `z6alt_coefficients_and_tail` (`"halved"`, `"exponent"`, `"quarter"`, `"2 pi^2"`).

| Mutant | Line(s) in `cert_check_g.rs` | Mutation of added code | `cargo test` result | Interpretation |
|---|---|---|---|---|
| **M1** `swap_chi_e_and_chi_d` | `764` | `(16 * chi(d) - 4 * chi(e)) * d2` (swap $\chi(n/d)$ and $\chi(d)$) | **CAUGHT** (`exit=101`, 2 failed) | Panics at `line 771`: `"r6(2) must be positive"` (mutated `acc[2] = 16 - 16 = 0`). |
| **M2** `invert_sign_rule` | `741` | `if n % 2 != 0 { r6[n] } else { -r6[n] }` ($a(n) = (-1)^{n+1} r_6(n)$) | **CAUGHT** (`exit=101`, 1 failed) | Caught by `z6alt_coefficients_and_tail` (`line 2564`). (`tails_exceed_direct_sums...` misses it because it takes `unsigned_abs()`.) |
| **M3** `plus_second_divisor_sum` | `764` | `(16 * chi(e) + 4 * chi(d)) * d2` (`+4` instead of `-4`) | **CAUGHT** (`exit=101`, 1 failed) | Caught by `z6alt_coefficients_and_tail` (`line 2561`): mutated $r_6(1) = 20 \ne 12$. |
| **M4** `c2_lower_const_8_to_14` | `1022` | `.scale(14.0)` instead of `.scale(8.0)` in `TailC2Data::lower_bound` | **SURVIVED** (`13 passed; 0 failed`) | **Real hole in unit tests (not equivalent):** $r_6(n) \ge 14 n^2$ is false ($r_6(1)/1^2 = 12$, $r_6(4389)/4389^2 = 10.3339$). See computation below. |
| **M5** `upper_tail_N_plus_1` | `841` | `(n_max + 1) as f64` instead of `n_max as f64` ($(N+1)^{3-\sigma}$ in `tail_upper`) | **SURVIVED** (`13 passed; 0 failed`) | **Real hole in unit tests (unsound program, not equivalent):** Underestimates the true tail at small valid $N$ (e.g. by $31.49\%$ at $M=2, N=2, \sigma=8$). See computation below. |
| **M6** `c2_guard_zeroed` | `967-970, 1022` | Empty `counts` in `TailC2Data::build` and `.scale(0.0)` in `lower_bound` | **SURVIVED** (`13 passed; 0 failed`) | **Real hole in unit tests (not equivalent):** Disables C2 completely (`tl = 0`); unlike `wurtzite` (`line 2628`), no test asserts `tl > 0` or `tu.scale(0.5).hi < tl.lo` for `Z6Alt`. |
| **M7** `s_min_3_to_2` | `541` | `Material::Z6Alt => Rat { num: 2, den: 1 }` in `Material::s_min` | **SURVIVED** (`13 passed; 0 failed`) | **Real hole in unit tests (not equivalent):** `s_min()`, `s_ref()`, and `Material::parse("z6alt")` are only called in `main()`, never in `mod tests`. |

### Computational Explanations of the Four Surviving Mutants

1. **M4 (`8.0` $\to$ `14.0` in C2 lower bound):**
   - The only unit test exercising `TailC2Data::lower_bound` for `Z6Alt` is `tails_exceed_direct_sums_and_c2_lower_bounds` at $(N = 2000, \sigma = 3.6)$, which checks **only** `tu.lo > tl.hi` (and never checks `tl` from above against a direct sum).
   - At $(N = 2000, \sigma = 3.6)$: exact sum `s_exact(2001..=4000)` $= 0.091887667880$, `beyond(8)` $= 0.091968182893 \implies \text{tl}(8) = 0.183855850773$, whereas `beyond(14)` $= 0.160944320063 \implies \text{tl}(14) = 0.252831987943$, still well below `tu` $= 0.430002030425$. In fact, **any** constant $c < 29.411421$ satisfies `tl(c) < tu` at $(N = 2000, \sigma = 3.6)$ — even $c = 29.0$, for which $\text{tl}(29) = 0.42527 > 0.27677 \ge \text{true tail}$ (an invalid lower bound exceeding the true tail!). Thus M4 is not an equivalent program (it alters `lower_bound` output and C2 rejection threshold) and survives due to a missing upper-side / tightness check on `TailC2Data::lower_bound`.

2. **M5 ($N^{3-\sigma} \to (N+1)^{3-\sigma}$ in `tail_upper`):**
   - Mathematically, $\sum_{n = N+1}^\infty n^{2-\sigma} > \int_{N+1}^\infty x^{2-\sigma}\,dx = \frac{(N+1)^{3-\sigma}}{\sigma - 3}$ is a **lower** bound on $\sum_{n > N} n^{2-\sigma}$, not an upper bound.
   - At the unit-test point $(N = 2000, \sigma = 3.6)$, $(2001/2000)^{-0.6} = 0.9997001199$ reduces `tu` by only $0.03\%$ (from `0.430002030425` to `0.429873081394`), which is hidden by the $5/\pi \approx 1.592\times$ factor between $5\pi^2/2$ and the mean $\pi^3/2$.
   - **Refutation of equivalence (unsoundness counterexample):** `C0_cert_header` (`cert_check_g.rs:1966`) accepts any certificate with $M \ge 2$ and $N \ge M$. At valid parameters $(M = 2, N = 2, \sigma = 8)$:
     $$\text{tu}_{\text{M5}}(2, 8) = \frac{5\pi^2}{2} \cdot \frac{3^{3-8}}{8 - 3} = 0.020307827986 < r_6(3)\cdot 3^{-8} = \frac{160}{6561} = 0.024386526444 < \sum_{n=3}^{500} r_6(n) n^{-8} = 0.029643339249.$$
     Thus M5 underestimates even the single first omitted term $n = 3$ (and underestimates the true tail by **$31.49\%$**)! It is genuinely unsound as a `tail_upper` function; unit tests miss it because they test `Z6Alt` only at $N = 2000, \sigma = 3.6$.

3. **M6 (C2 lower bound identically zero) and M7 (`s_min` lowered from `3` to `2`):**
   - M6 returns `Iv::ZERO` from `TailC2Data::lower_bound`, completely disabling the C2 safety guard for `Z6Alt`; it survives because `0.430002 > 0.0` is the only unit-test assertion on `tl`.
   - M7 changes `Material::Z6Alt.s_min()` from `3/1` to `2/1` (below the abscissa of absolute convergence $\sigma = 3$); it survives because `s_min()`, `s_ref()`, and `Material::parse("z6alt")` have zero unit-test coverage.

---

## Step 5 — Claim Ledger (`RESULT.md`, `PREREG.md`, `ADDENDUM_1.md`, `LOG.md`, and Code Comments)

*(Note: `find experiments/F49_z6_temoin -iname "*addend*"` confirms only one addendum file, `ADDENDUM_1.md`, exists; claims from both `PREREG.md` and `ADDENDUM_1.md`, plus `RESULT.md`, `LOG.md`, `LL.md`, and all added code comments in `cert_check_g.rs` and `torus_g.rs`, are audited below. Measurements from `scripts/step2_recompute.py`, `scripts/step3_cargo_test.txt`, `scripts/step4_mutants.py`, and `scripts/step5_verify_claims.py`.)*

| # | Claim (number or guarantee about the `z6alt` Rust code) | Where written | What we measured | Status |
|---|---|---|---|---|
| 1 | `a(n) = (-1)^n r6(n), abscissa 3` | `cert_check_g.rs:468`, `torus_g.rs:5-6` | Parity identity $\sum v_i \equiv \sum v_i^2 \pmod 2$; $8n^2 \le r_6(n) \le \frac{5\pi^2}{2}n^2 \implies \sigma_{\text{abs}} = 3$; `s_min = 3/1`. | **agree** |
| 2 | `r6(n) = 16 sum_{d\|n} chi(n/d) d^2 - 4 sum_{d\|n} chi(d) d^2, chi = chi_{-4}` | `cert_check_g.rs:748`, `torus_g.rs:36` | Exact match against 1D $\theta_3(q)^6$ Kronecker polynomial for $1 \le n \le 20{,}000$ and 6D direct sorted-tuple count for $0 \le n \le 500$ (0 mismatches). | **agree** |
| 3 | `all values exact in f64: below 2^53` (convolution of `r2` and Jacobi check up to `3000` in `torus_g.rs`) | `torus_g.rs:36` | For $N = 20{,}000$, all operands, products, and partial sums are integers $\le r_6(n) < 9.88 \times 10^9 \ll 2^{53} \approx 9.01 \times 10^{15}$; Jacobi check partial sums for $n \le 3000$ have magnitude $< 3 \times 10^8 \ll 2^{53}$. | **agree** |
| 4 | `r6[1..=8] = [12, 60, 160, 252, 312, 544, 960, 1020]` and `co[1..=6] = [-12, 60, -160, 252, -312, 544]` | `cert_check_g.rs:2562,2564`, `torus_g.rs:39` | Independently computed $[12, 60, 160, 252, 312, 544, 960, 1020]$ and alternating signs. | **agree** |
| 5 | `r6(n) <= (16 + 4) n^2 sum_{e odd} e^-2 = (5 pi^2 / 2) n^2: in Jacobi's formula each of the two divisor sums is at most n^2 sum_{e odd} e^-2 = n^2 pi^2 / 8` | `cert_check_g.rs:839-840`, `torus_g.rs:75-76`, `PREREG.md:36` | Bound is true for all $n \ge 1$ (on `1..=400000`, $\max r_6(n)/n^2 = 21.0236 < 24.674011$), **but** the comment omits the $n = 2^a m$ ($m$ odd) factorization step needed for the second sum when $n$ is even (Finding F2). | **agree** *(with proof gap in comment)* |
| 6 | `sum_{n > N} n^(2-sig) <= N^(3-sig)/(sig-3)` for `sig > 3` | `cert_check_g.rs:840`, `torus_g.rs:77` | Strict integral comparison $\sum_{n \ge N+1} n^{2-\sigma} < \int_N^\infty x^{2-\sigma}\,dx = N^{3-\sigma}/(\sigma-3)$ for $\sigma > 3$. | **agree** |
| 7 | `5 pi^2 / 2 = 24.674011... rounded up` to `24.67402` | `torus_g.rs:77-78` | $5\pi^2/2 = 24.674011002723397\ldots < \text{fl}(24.67402) = 24.674019999999999\ldots$ ($+8.997 \times 10^{-6}$ upward margin). | **agree** |
| 8 | `16 sum_{e\|n} chi(e)/e^2 >= 16 (1 - 1/9 - 1/49 - 1/121 - 1/44) > 13.4 (the last term bounds the e = 3 mod 4, e >= 15, by an integral)` | `cert_check_g.rs:1018-1019` | Integral bound $\frac{1}{4}\int_{11}^\infty t^{-2}\,dt = \frac{1}{44}$ is right, **but** $16(1 - \frac{1}{9} - \frac{1}{49} - \frac{1}{121} - \frac{1}{44}) = \frac{715028}{53361} = 13.39982384\ldots < 13.4$ (Finding F1). | **disagree** *(on `> 13.4`; downstream `>= 8` holds)* |
| 9 | `4 \|sum_{d\|n} chi(d) d^2\| <= 4 n^2 pi^2/8 < 4.94 n^2`, `r6(n) >= 8 n^2`, and `sum_{n > 2N} n^(2-sig) >= (2N+1)^(3-sig)/(sig-3)` | `cert_check_g.rs:1018-1020` | $4\pi^2/8 = 4.9348022\ldots < 4.94$; $\frac{715028}{53361} - \frac{\pi^2}{2} = 8.46502\ldots > 8$ (on `1..=400000`, $\min r_6(n)/n^2 = 10.333919$ at $n=4389$); integral lower bound on $[2N+1, \infty)$ is strict. | **agree** |
| 10 | `r6(n)/n^2 has mean value pi^3/2 = 15.50, so the bound exceeds the true tail by a factor about 1.59` | `cert_check_g.rs:2547-2548`, `PREREG.md:88-89` | $\pi^3/2 = 15.503138\ldots$ (empirical mean on `1..=20000`: $15.503153$); $(5\pi^2/2)/(\pi^3/2) = 5/\pi = 1.591549\ldots$; at $N=2000, \sigma=3.6$, `bound / true_tail` $\in [1.5536, 1.6246]$. | **agree** |
| 11 | `constant 2 pi^2 = 19.74 ... measured here as 0.3440 against a direct sum of 0.2589 over 2001..400000` (and three mutants caught at `n_cut = 2000`) | `cert_check_g.rs:2545-2550`, `PREREG.md:87-91` | $2\pi^2 = 19.739209\ldots$; $2\pi^2 \cdot 2000^{-0.6}/0.6 = 0.3440016\ldots$; direct sum `2001..=400000` $= 0.2588738\ldots$; checker bound $= 0.4300020\ldots$; 3 named mutants give `0.2150`, `0.1075`, `0.000215 < 0.2589`. | **agree** |
| 12 | `Checker unit tests: 13/13 pass with the new material.` | `PREREG.md:52`, `LOG.md:13` | Clean `--offline --release` `cargo test` printed `13 passed; 0 failed; 0 ignored` in `3.50s` (`rustc 1.97.1`). | **agree** |
| 13 | `Strip term E (sum \|a\| n^{-s1} ln n * 0.0025, n <= 20000): 0.046 to 0.077 on the ladder`; `at 3.90 ... the strip term there is 0.046`; `at 3.60 ... the strip term needs at most 0.08` | `PREREG.md:52`, `ADDENDUM_1.md:31,35`, `RESULT.md:44` | `cert_check_g.rs:2051-2056` sums `E` only over **13-smooth** $1 < n \le 20000$, giving `0.0389` to `0.0586` on `3.90..3.70` (`0.0734` at `3.60`). `0.046` to `0.077` is the all-$n$ sum on `3.90..3.70` (which is `0.1043 > 0.08` at `3.60`). Also at `3.90`, `pad 0.20` is **not** almost used up (`search_slack - checker_slack = +0.1541`; Finding F4). | **disagree** *(prose formula/explanation mismatch; code is right)* |
| 14 | Dry-run f64 search without `smooth o2` (`M=13, N=20000, pad 0`): `certified at 3.90 (1 167 nodes)` and at `3.70` `slack 3.620` | `PREREG.md:47-49`, `ADDENDUM_1.md:11-14` | Re-ran `torus_g z6alt 13 20000 3.90 3.90 0.1 2000000 0`: `CERT_NO_ZERO(f64) nodes=1167 centre=4.2459 slack=1.6716`; Arb non-smooth slack at `3.70, pad 0` $= 3.61980 \approx 3.620$. (`3.80` `59467` nodes and `M=19,31` dry runs not re-run.) | **agree** *(on `3.90` nodes & `3.70` slack)* |
| 15 | Source SHA-256 prefixes `109a50c3190a4dad` (`torus_g.rs`) and `52581fd49036451d` (`cert_check_g.rs`) | `torus_output_run1.txt:1`, `torus_output_run2.txt:1`, `ADDENDUM_1.md:44` | `sha256sum` gives `109a50c3190a4dad...` and `52581fd49036451d...`. | **agree** |
| 16 | C4 regression (`e8` strip `[4.5975, 4.6025]`, `pad 0.25`): `nodes 106543`, `terms 733`, `leaves 53272`, `slack 1.819757`, `worst lower bound 0.0023981738`, `exit 0` | `PREREG.md:93-95`, `ADDENDUM_1.md:41`, `RESULT.md:29,129` | Full replay reproduced `nodes=106543`, exact `cert_e8_4.6000.json` SHA-256 (`a8ae97fb...`), `terms=733`, `leaves=53272`, `slack=[1.819757 +/- 2.15e-12]`, `worst_lower_bound=[0.0023981738 +/- 3.97e-12]`, `rc=0`. | **agree** |
| 17 | Registered ladder rungs `3.90, 3.85, 3.80, 3.75, 3.70` (`M=13, N=20000, smooth+o2, pad 0.20`): nodes (`1919, 3751, 11447, 34551, 94023`), centres (`4.5189..2.8286`), search slacks (`0.8534..1.8008`), checker leaves (`960..47012`), `terms=985`, checker slacks (`0.6993..1.6785`), worst lower bounds (`9.74e-4..1.29e-4`), `rc=0`, and certificate SHA-256s | `ADDENDUM_1.md:16-22, 31`, `RESULT.md:36-40, 130-134`, `certs2_sha256.txt` | Re-ran all 5 rungs end-to-end (`torus_g` + `cert_check_g`): 5/5 certificates match `certs2_sha256.txt` byte-for-byte, and every printed node count, centre, slack, C2 interval, leaf count, and worst lower bound matches `torus_output_run2.txt` identically (plus `--sound` C5/C6 passed `rc=0` on all 5). | **agree** |
| 18 | Rung `3.65` (`M=13, N=20000, smooth+o2, pad 0.20`): `nodes 1444947`, `centre 2.2931`, `search slack 2.2385`, checker `certified`, `leaves 722474`, `checker slack 2.129225`, `worst lower bound 9.1937967e-5`, `rc=0`, `tail_s1=0.062529227`, `lower_s1=0.027148818` | `RESULT.md:23, 38-40, 135`, `torus_output_run2.txt:68-75` | Verified `terms=985`, `search_slack=2.23851`, `checker_slack=2.1292248`, `tail_3.5=0.34894321`, `lower_3.5=0.14421254`, `tail_s1=0.062529227`, `lower_s1=0.027148818` in 256-bit Arb. Full 1.44M-node search and 722k-leaf check not re-run (>3 min cap). | **not checked** *(end-to-end tree; slacks & C2 verified)* |
| 19 | Loss formula `sigma_c = 3.65`, `sigma* = 3.47141`, `loss sigma_c - sigma* = 0.1786 on a grid of step 0.05` (`[0.178, 0.229]` for `{3.65, 3.70}`) | `ADDENDUM_1.md:52`, `RESULT.md:38` | Arithmetic $3.65 - 3.47141 = 0.17859 \approx 0.1786 \in [0.178, 0.229]$ is right; depends on rung `3.65` (Item 18) and `sigma*` from `PROPOSITION.md` / `E1` (outside Rust brief). | **not checked** *(arithmetic verified; `3.65` tree & `sigma*` proof outside scope)* |
| 20 | C3 checker mutants (`--plant` -> `certified=False, exit 0`; `drop_leaf` -> `C1 FAIL, exit 2`) on ladder certificates | `PREREG.md:92`, `RESULT.md:28, 144` | Verified on all 5 regenerated certificates `3.90..3.70` (10/10 refused with `rc=0, certified=False` for `--plant` and `rc=2` for `drop_leaf`); `3.65` certificate not regenerated. | **agree** *(on `3.90..3.70`; `3.65` not re-run)* |
| 21 | P5(b): `cert_check_g` refuses ladder certificates on `[3.4690, 3.4740]`, `[3.3852, 3.3902]`, `[3.3124, 3.3174]` (`STRIP_CERTIFIED: FAIL`, `exit 1`) | `PREREG.md:75-77`, `RESULT.md:27, 145` | Verified on all 5 regenerated certificates `3.90..3.70` (15/15 exited with `rc=1`, `STRIP_CERTIFIED: FAIL`); `3.65` certificate not regenerated. | **agree** *(on `3.90..3.70`; `3.65` not re-run)* |
| 22 | P5(a) & floor probes (`cap 200000, pad 0.20, smooth+o2`) at `3.4714, 3.65, 3.60, 3.55, 3.50`: `UNDECIDED`, slacks `5.4885, 2.2385, 2.8205, 3.6061, 4.6862` and centres `4.7082, 2.2931, 2.8184, 3.6036, 4.6853` | `ADDENDUM_1.md:27-28, 55-60`, `RESULT.md:26, 41-43, 136-140` | Verified all 5 search slacks (`5.48851, 2.23851, 2.82046, 3.60610, 4.68622`) in Arb; 200k-node `torus_g` searches for centre values not re-run. | **not checked** *(slacks verified; 200k-node centre values not re-run)* |

---

## Consolidated Findings (Structured Audit Format)

### Finding F1 — Arithmetic error (`> 13.4`) in C2 lower-bound derivation comment
- **(a) Location:** `rust/frustopt/src/bin/cert_check_g.rs:1018` (Step 1c).
- **(b) Sentence or formula:** `16 sum_{e|n} chi(e)/e^2 >= 16 (1 - 1/9 - 1/49 - 1/121 - 1/44) > 13.4`
- **(c) Why it is wrong or unproved:** Exact rational arithmetic yields $\frac{715028}{53361} = 13.399823841382283\ldots < 13.4$. The code's constant `8.0` on line 1022 remains valid because $\frac{715028}{53361} - \frac{\pi^2}{2} = 8.46502164\ldots > 8$.
- **(d) Verification command:**
  `python3 -c 'from fractions import Fraction as F; v = 16*(1-F(1,9)-F(1,49)-F(1,121)-F(1,44)); print(v, float(v))'` $\longrightarrow$ `715028/53361 13.399823841382283`
- **(e) Severity:** `wording`

### Finding F2 — Omitted even-$n$ step for the second divisor sum in tail-bound comments
- **(a) Location:** `rust/frustopt/src/bin/cert_check_g.rs:839-840, 1019` and `rust/frustopt/src/bin/torus_g.rs:75-76` (Step 1b, 1c).
- **(b) Sentence or formula:** `in Jacobi's formula each of the two divisor sums is at most n^2 sum_{e odd} e^-2 = n^2 pi^2 / 8 in absolute value`
- **(c) Why it is wrong or unproved:** In the second sum $\sum_{d \mid n} \chi(d) d^2$, $d$ is odd, so when $n$ is even the quotient $n/d$ is even, not odd. To bound $\sum_{d \mid n, d\text{ odd}} d^2$ by $n^2 \pi^2 / 8$ rather than $n^2 \pi^2 / 6$, one must factor $n = 2^a m$ ($m$ odd) so that odd $d \mid n$ satisfy $d \mid m$ with $f = m/d$ odd.
- **(d) Short derivation:** For $n = 2^a m$ ($2 \nmid m$), $\left|\sum_{d \mid n} \chi(d) d^2\right| \le \sum_{d \mid m} d^2 = m^2 \sum_{f \mid m} f^{-2} < m^2 \frac{\pi^2}{8} = 4^{-a} n^2 \frac{\pi^2}{8} \le n^2 \frac{\pi^2}{8}$.
- **(e) Severity:** `gap in the proof`

### Finding F3 — Four non-equivalent mutants of the added `Z6Alt` lines survive `cargo test`
- **(a) Location:** `rust/frustopt/src/bin/cert_check_g.rs:541, 841, 966-971, 1022, 2515, 2552-2593` (Step 4).
- **(b) Sentence or formula:** Unit tests `tails_exceed_direct_sums_and_c2_lower_bounds` and `z6alt_coefficients_and_tail` against `tail_upper`, `TailC2Data`, and `Material::s_min`.
- **(c) Why it is wrong or unproved:** (1) Replacing $N^{3-\sigma}$ by $(N+1)^{3-\sigma}$ in `tail_upper` (**M5**) produces an unsound bound (at valid C0 parameters $M=2, N=2, \sigma=8$, `tu_M5 = 0.020308 < r6(3)*3^-8 = 0.024387`, underestimating the true tail `0.029643` by $31.49\%$) yet survives `cargo test` because `Z6Alt` is only tested at $N = 2000, \sigma = 3.6$ where $(2001/2000)^{-0.6} = 0.99970$ is hidden by the $5/\pi \approx 1.592\times$ constant margin. (2) Replacing `.scale(8.0)` by `.scale(14.0)` (**M4**, false lower bound on $r_6(n)/n^2$) or zeroing out `TailC2Data` completely (**M6**, `tl = 0`) both survive because no test bounds `tl` from above against a direct sum or from below against `tu.scale(0.5)` (unlike `wurtzite` at `line 2628`). (3) Lowering `Material::Z6Alt.s_min()` from `3/1` to `2/1` (**M7**) survives because `s_min()`, `s_ref()`, and `Material::parse("z6alt")` are never invoked in `mod tests`.
- **(d) Verification command:**
  `taskset -c 2,3 $PY -I $OUT/scripts/step4_mutants.py`
- **(e) Severity:** `note`

### Finding F4 — Strip term $E$ formula and pad-consumption explanation in prose do not match `cert_check_g.rs`
- **(a) Location:** `experiments/F49_z6_temoin/PREREG.md:52`, `ADDENDUM_1.md:30-31, 35`, `RESULT.md:44` (Step 5).
- **(b) Sentence or formula:** `Strip term E (Σ |a| n^{−s₁} ln n · 0.0025, n ≤ 20000): 0.046 to 0.077 on the ladder`; `So the pad of 0.20 is almost used up at the first rung (the strip term there is 0.046)`; `at 3.60 a smaller pad could change the answer (the strip term needs at most 0.08).`
- **(c) Why it is wrong or unproved:** `cert_check_g.rs:2051-2056` sums `e_term` only over **$M$-smooth** $1 < n \le N$ (`0.03893` at `3.90` to `0.05856` at `3.70`, `0.07345` at `3.60`), whereas `0.046` to `0.077` sums over *all* $n \le 20000$ (which reaches `0.1043 > 0.08` at `3.60`). Furthermore, at `3.90`, `pad = 0.20` still has `+0.1541` unused margin (`search_slack = 0.8534` vs `checker_slack = 0.6993`); `worst_lower_bound = 9.74e-4` arises only because `cert_check_g:1601` short-circuits on first-order `lb1 > slack` for a leaf closed by second-order `o2` in `torus_g`. And at `3.60`, `checker_slack(3.5975) - search_slack_nopad(3.60) = 0.1073` (exceeding `0.08` due to the $+0.0338$ shift of `ns_sum + tail` from `3.60` to `3.5975`).
- **(d) Verification command:**
  `taskset -c 2,3 $PY -I $OUT/scripts/step5_verify_claims.py`
- **(e) Severity:** `wording`

### Finding F5 — Stale material count and omitted `z6alt` in `cert_check_g.rs` CLI usage string
- **(a) Location:** `rust/frustopt/src/bin/cert_check_g.rs:652, 1839` (Step 1d).
- **(b) Sentence or formula:** `/// Independent exact integer coefficient enumerator for all 14 materials.` and `usage: cert_check_g <nacl|cscl|zns|cb2d|cb2dshift|e8|cs|fcc|bcc|cuprite|perovA|perovB|perovO|wurtzite> ...`
- **(c) Why it is wrong or unproved:** `enum Material` now has `15` variants and `Material::parse` accepts `"z6alt"`, which is omitted from the usage text.
- **(d) Verification command:**
  `grep -n "14 materials\|usage: cert_check_g" rust/frustopt/src/bin/cert_check_g.rs`
- **(e) Severity:** `wording`

---

VERDICT: accept_with_notes
NOT CHECKED: Hand proof in PROPOSITION.md (Steps 1-4, Kronecker + Rouche, Bombieri-Mueller / Righetti literature) and Python Arb scripts E1/majorant.py, E2/zeros.py, z6lib.py (outside the Rust scope of this brief); full 1,444,947-node search and 722,474-leaf checker replay at rung sigma = 3.65 (exceeds the 3-minute per-command cap; its C2 bounds, terms=985, search slack 2.2385, and checker slack 2.129225 were verified in 256-bit Arb, and rungs 3.90, 3.85, 3.80, 3.75, 3.70 plus e8 C4 were replayed end-to-end with exact SHA-256 certificate matches); 200,001-node search centre values in P5(a) and the M=13 floor probes (their search slacks were verified in Arb).
