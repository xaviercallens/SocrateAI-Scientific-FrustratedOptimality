# Independent Verification Report — VR-26 (`HECKE.md`, commit `b0de565`)

## Verdict

accept_with_notes

## Scope & Metadata
- **Commit audited**: `b0de565`
- **Target under review**: `experiments/PINCE/PB/HECKE.md` (and associated control `experiments/PINCE/PB/hecke_proof_check.py` / `hecke_proof_check_output.txt`)
- **Verifier**: Independent model family (Gemini Carbon; adversarial role per `AGENTS.md` Rule 2)
- **Date**: 2026-12-28
- **Epistemic tier**: None promoted (`AGENTS.md` Rule 3)
- **Verifier scripts & outputs**:
  - `experiments/PINCE/PB/V2_agy_H/verify_hecke_independent.py`
  - `experiments/PINCE/PB/V2_agy_H/verify_hecke_independent_output.txt`
  - `experiments/PINCE/PB/V2_agy_H/audit_producer_check.py`
  - `experiments/PINCE/PB/V2_agy_H/audit_producer_check_output.txt`

## Step Log
- [x] Step 0: Read `AGENTS.md`, `LL.md`, and `experiments/PINCE/PB/HECKE.md`; initialized `REPORT.md`.
- [x] Step 1: Verified textbook facts from Koblitz Ch. IV (§1 Prop. 4, p. 184; §3 Prop. 13, p. 207) and Shimura 1973 (*Ann. of Math.* 97, Thm. 1.7, p. 450), plus independent first-principles proofs of $\dim M_{3/2}(\widetilde{\Gamma}_0(4)) = 1$ and the $n = 0$ coset constant-term eigenvalue derivation.
- [x] Step 2: Read Hirschhorn & Sellers, *Discrete Math.* 199 (1999) 85–101 (full 20-page author PDF) and Berkovich `arXiv:0907.1725` (full LaTeX source `threesquares.tex`); checked attribution and identified multiple earlier/independent published proofs (Pall 1930; Gauss 1801 / Dirichlet 1840 / Hurwitz 1885 / Bateman 1951 / Grosswald 1985 class-number proof; Cohen 1973/1975; Zagier 1975; Cooper 2002; Cooper & Hirschhorn 2004, 2007).
- [x] Step 3: Verified Section 3 — passage from $r_3$ to the crystal weights of NaCl, CsCl, ZnS, and the 2-twisted ZnS weight $b' = \chi_2 b_{\text{ZnS}}$, cross-checked against lattice definitions and `pb_stageB.py` / `pb_stageB2.py`.
- [x] Step 4: Executed independent float-free exact integer verification (`p^2 n <= 1,000,000`, `2,000,000`, `2,500,000` across all 248 odd primes `p <= 1579`, plus targeted high-$p^4$ exact checks up to `p^2 n = 78,074,896` across all 14 odd primes `p <= 47`) on all 5 weights (`r3`, `nacl`, `cscl`, `zns`, `zns_chi2`), validated 5 verifier-designed false arms (`FA1..FA5`), and audited `HECKE.md` §4 and `hecke_proof_check.py`.

---

## 1. Textbook Facts & Constant-Term Eigenvalue Argument (`HECKE.md` §2)

### What could and could not be read directly
- **Read directly**:
  1. **M. D. Hirschhorn & J. A. Sellers (1999)**, *"On representations of a number as a sum of three squares"*, *Discrete Math.* **199**, 85–101 — author's full 20-page AMS-TeX PDF (`paper63.pdf`), including §7 (pp. 19–20) citing Koblitz (1984, 1st ed.; identical Ch. IV pagination to 2nd ed. 1993) p. 184 and Prop. 13, p. 207.
  2. **A. Berkovich (`arXiv:0907.1725v3`)**, *"On representation of an integer by $X^2+Y^2+Z^2$ and the modular equations of degree 3 and 5"* — full LaTeX source (`threesquares.tex`).
  3. **S. Cooper & M. D. Hirschhorn (2004)**, *"Results of Hurwitz type for three squares"*, *Discrete Math.* **274**, 9–24 (full 17-page PDF), and **S. Cooper & M. D. Hirschhorn (2007)**, *"On the number of primitive representations of integers as sums of squares"*, *Ramanujan J.* **13**, 7–25 (published 19-page Springer PDF).
  4. **Three independent open academic transcriptions quoting Koblitz (1993, 2nd ed., GTM 97) Ch. IV and Shimura (*Ann. of Math.* 97 (1973), 440–481, Theorem 1.7, p. 450) verbatim**:
     - Takeuchi (Kyoto Univ. thesis supervised by A. Yukie), Ch. 4: Prop. 4.9 (`[5, Koblitz, p. 184, Proposition 4]`) and Prop. 4.18 (`[5, Koblitz, p. 207, Proposition 13], [10, Shimura, p. 450, Theorem 1.7]`, with explicit coset decomposition eq. (4.17)).
     - H. Hida, *"On $\Lambda$-adic forms of half integral weight for $SL(2)/\mathbb{Q}$"*, *Number Theory, Paris 1992–93*, p. 149, eq. (4.1) (`[Sh1] Theorem 1.7`).
     - K. Buzzard, *"Notes on modular forms of half-integral weight"* (Imperial College, 2013), §5, p. 4 (Shimura *Annals* 97, 1973, pp. 440–481).
- **Not read directly as physical/scanned publisher pages**:
  - Physical/scanned book pages of Koblitz GTM 97 (1993) pp. 184, 207 and the JSTOR/Annals PDF of Shimura (1973) p. 450 (publisher-gated). Both statements were cross-checked word-for-word across the three independent transcriptions above and re-derived from first principles below.

### Verification of the two textbook facts
1. **$\dim M_{3/2}(\widetilde{\Gamma}_0(4)) = 1$ (`HECKE.md:24`)**:
   - **Source check**: Koblitz, Ch. IV (*Modular Forms of Half Integer Weight*), §1 (*Definitions and examples*), **Proposition 4, p. 184** (the section and proposition numbers cited from memory in `HECKE.md:24,34` are **correct**). Proposition 4 proves that for odd $k < 0$, $M_{k/2}(\widetilde{\Gamma}_0(4)) = \{0\}$, and for odd $k > 0$, $\{\theta^{k-4j} F^j \mid 0 \le j \le \lfloor k/4 \rfloor\}$ (where $F(z) = \sum_{n>0\text{ odd}} \sigma_1(n) q^n \in M_2(\Gamma_0(4))$) is a basis of $M_{k/2}(\widetilde{\Gamma}_0(4))$, so $\dim M_{k/2}(\widetilde{\Gamma}_0(4)) = \max(0, 1 + \lfloor k/4 \rfloor)$. At $k = 3$, $\dim M_{3/2}(\widetilde{\Gamma}_0(4)) = 1$, spanned by $\theta^3$. *(See minor note **F4(b)** regarding $k > 0$.)*
   - **First-principles proof**: $[\mathrm{SL}_2(\mathbb{Z}) : \Gamma_0(4)] = 6$, so any nonzero form in $M_2(\Gamma_0(4))$ has total vanishing degree $\frac{2}{12}\cdot 6 = 1$ on $X_0(4)$. Because $\theta^4 \in M_2(\Gamma_0(4))$ vanishes at the cusp $1/2$, $\theta$ vanishes *only* at cusp $1/2$ (order $1/4$ in the width-$1$ parameter) and is nonvanishing on $\mathbb{H}$ and at cusps $\infty, 0$. At cusp $1/2$, the stabilizer generator $\begin{pmatrix} -1 & 1 \\ -4 & 3 \end{pmatrix} \in \Gamma_0(4)$ has theta multiplier $i$, hence multiplier $i^3 = -i$ on any $f \in M_{3/2}(\widetilde{\Gamma}_0(4))$, forcing $\operatorname{ord}_{1/2}(f) \in \frac{3}{4} + \mathbb{Z}_{\ge 0}$, so $\operatorname{ord}_{1/2}(f) \ge \frac{3}{4} = 3\operatorname{ord}_{1/2}(\theta)$. Thus $f/\theta^3 \in M_0(\Gamma_0(4)) = \mathbb{C}$, i.e., $M_{3/2}(\widetilde{\Gamma}_0(4)) = \mathbb{C}\theta^3$.

2. **Action of $T_{p^2}$ on weight $k/2$ coefficients (`HECKE.md:25-28`)**:
   - **Source check**: Koblitz, Ch. IV, §3 (*Hecke operators on forms of half integer weight*), **Proposition 13, p. 207**, and Shimura, *Ann. of Math.* **97** (1973), **Theorem 1.7, p. 450** (both numbers in `HECKE.md:28` are **correct**). For $4 \mid N$, character $\chi \bmod N$, odd $k = 2\lambda + 1$ ($\lambda = (k-1)/2$), $f(z) = \sum_{n=0}^\infty a(n) q^n \in M_{k/2}(\widetilde{\Gamma}_0(N), \chi)$, and prime $p \nmid N$, $T_{p^2} f(z) = \sum_{n=0}^\infty b(n) q^n \in M_{k/2}(\widetilde{\Gamma}_0(N), \chi)$ has for **all $n \ge 0$**:
     $$b(n) = a(p^2 n) + \chi(p)\left(\frac{(-1)^\lambda n}{p}\right) p^{\lambda - 1} a(n) + \chi(p^2) p^{k-2} a(n/p^2)$$
     (written equivalently in Shimura as $\chi_1(p)(n/p) p^{\lambda-1} a(n)$ with $\chi_1(p) = \chi(p)(-1/p)^\lambda$; for any odd prime $p$, $(-1/p)^\lambda (n/p) = ((-1)^\lambda n / p)$ by multiplicativity of the Legendre symbol).
   - **Sign $(-1)^\lambda$ and power $p^{\lambda-1}$ at $k = 3$**:
     - $(-1)^\lambda$ is **inside** the Legendre symbol: $\left(\frac{(-1)^\lambda n}{p}\right) = (-1)^{\lambda(p-1)/2}\left(\frac{n}{p}\right)$, **not** $(-1)^\lambda\left(\frac{n}{p}\right)$ outside (which fails on every prime $p \equiv 1 \pmod 4$; see verifier false arm `FA1` in §4).
     - For $k = 3$ ($\lambda = 1$), $N = 4$, $p \nmid 4$ (any odd prime $p$), and $\chi = 1$: Legendre term $= \left(\frac{-n}{p}\right)$, middle power $= p^{1-1} = 1$, third power $= p^{3-2} = p$ (also $p^{2\lambda-1} = p$), giving $b(n) = a(p^2 n) + (-n/p) a(n) + p\,a(n/p^2)$, matching `HECKE.md:28` exactly.

3. **Constant-term eigenvalue argument (`HECKE.md:29-30`)**:
   - **Completely valid.** Both Koblitz Prop. 13 and Shimura Thm. 1.7 include $n = 0$. Checking directly on the $p^2 + p$ single cosets of $\widetilde{\Gamma}_0(4)\widetilde{\mathrm{diag}}(1, p^2)\widetilde{\Gamma}_0(4)$:
     - the $p^2$ cosets $\begin{pmatrix} 1 & b \\ 0 & p^2 \end{pmatrix}$ ($0 \le b < p^2$) contribute $p^{k/2-2}\cdot p^{-k/2}\cdot p^2 a(0) = a(0)$ to $q^0$;
     - the $p - 1$ cosets $\begin{pmatrix} p & h \\ 0 & p \end{pmatrix}$ ($1 \le h < p$) carry the Gauss-sum factor $(h/p)$, contributing $\propto \sum_{h=1}^{p-1}(h/p) = 0$ to $q^0$ (matching $(0/p) = 0$);
     - the single coset $\begin{pmatrix} p^2 & 0 \\ 0 & 1 \end{pmatrix}$ contributes $p^{k-2} f(p^2 z)$, whose $q^0$ coefficient is $p^{k-2} a(0)$ (matching $0/p^2 = 0 \in \mathbb{Z}$, so $a(0/p^2) = a(0)$).
   - Thus $b(0) = (1 + p^{k-2}) a(0)$. For $\theta^3$ ($k = 3, a(0) = r_3(0) = 1 \ne 0$), $T_{p^2}\theta^3 = c_p\theta^3$ yields $c_p = 1 + p = p + 1$ non-circularly.

---

## 2. Attribution & Other Published Proofs (`HECKE.md` §1)

1. **Does Hirschhorn & Sellers, *Discrete Math.* 199 (1999) 85–101, prove (H) for all odd $p$?**
   - **Yes** (verified directly in the 20-page paper): eq. (4) on p. 3 states $s(p^2 n) = ((p+1) - (-n/p)) s(n) - p s(n/p^2)$ for all odd primes $p$ and $n \ge 1$; §§4–5 (pp. 7–15, including eq. (7) on p. 12 for $9 \mid n$) prove $p = 3$ elementarily by Jacobi's triple product; §7 (pp. 19–20) proves (4) for all odd primes $p$ via modular forms of weight $3/2$. Berkovich (`arXiv:0907.1725`, §1, eq. (1.1)) reports this accurately.
   - **Attribution nuance (`F4(a)`)**: On p. 3 of Hirschhorn & Sellers (1999), the authors state that they had originally conjectured only the $p^2 \nmid n$ case (eq. (2)), and explicitly credit **the anonymous referee** of an earlier version of their paper for both the full relation (4) = (H) and its §7 proof (which uses the exact same Koblitz p. 184 + Prop. 13 p. 207 citation as `HECKE.md` §2).

2. **Other published proofs (including modular-form-free proofs)**:
   - **G. Pall (1930)**, *"On the number of representations of a square, or a constant times a square, as the sum of an odd number of squares"*, *J. London Math. Soc.* **5** (1930), 102–105 — explicitly cited by **S. Cooper & M. D. Hirschhorn**, *Ramanujan J.* **13** (2007), 7–25, §3 Lemma 4 eq. (3.1) & Remark (p. 20): gives the closed multiplicative formula over prime powers $p^{\lambda_p}$ in terms of the squarefree part $m$ of $n$, which is algebraically equivalent to (H) via $(p+1)u_k - p u_{k-1} = u_{k+1}$ for $u_k = \frac{p^{k+1}-1}{p-1} - \left(\frac{-m}{p}\right)\frac{p^k-1}{p-1}$.
   - **Classical Gauss–Dirichlet–Hurwitz class-number proof (no modular forms)**:
     - By Gauss (*Disquisitiones Arithmeticae*, 1801, Art. 291–292) and Hurwitz (*Math. Ann.* **25** (1885), 157–196; see **P. T. Bateman**, *Trans. Amer. Math. Soc.* **71** (1951), 70–101, and **E. Grosswald**, *Representations of Integers as Sums of Squares*, Springer, 1985, Ch. 4), for every integer $n \ge 1$:
       $$r_3(n) = 12\big(H(4n) - 2 H(n)\big)$$
       (cross-checked directly against exact $r_3(n)$ for $1 \le n \le 2\,000$ in `verify_hecke_independent.py`).
     - Writing $-N = D f^2$ ($D < 0$ fundamental discriminant, conductor $f = p^k f_0$ with $p \nmid f_0$, $p$ odd prime), Dirichlet's class-number formula for non-maximal orders $H(N) = \frac{2 h(D)}{w(D)} \sum_{d \mid f} d \prod_{q \mid d}\left(1 - \left(\frac{D}{q}\right)q^{-1}\right)$ has $p$-local factor $v_k = \frac{p^{k+1}-1}{p-1} - \left(\frac{D}{p}\right)\frac{p^k-1}{p-1}$, satisfying $v_1 = (p + 1 - (-N/p))v_0$ ($k = 0$) and $v_{k+1} = (p + 1)v_k - p v_{k-1}$ ($k \ge 1$, where $p^2 \mid N \implies (-N/p) = 0$). Hence $H(p^2 N) = (p + 1 - (-N/p))H(N) - p H(N/p^2)$ for all $N \ge 1$; since $(-4n/p) = (-n/p)$ for odd $p$, (H) follows immediately for $r_3(n) = 12(H(4n) - 2H(n))$.
   - **H. Cohen (1973/1975) & D. Zagier (1975)**: H. Cohen, *C. R. Acad. Sci. Paris* **277** (1973), 827–830 and *Math. Ann.* **217** (1975), 271–285 (Cohen's Eisenstein series $H_1$, Koblitz Ch. IV §2 Prop. 6 p. 193); D. Zagier, *C. R. Acad. Sci. Paris* **281** (1975), 883–886 ($T_{p^2}\mathcal{H} = (p+1)\mathcal{H}$).
   - **S. Cooper & M. D. Hirschhorn (2004)**, *Discrete Math.* **274**, 9–24, §5 eqs. (5.1)–(5.2) (elementary $q$-series proof for $p = 5$, predating Berkovich 2009); **S. Cooper (2002)**, *Ramanujan J.* **6**, 469–490 (Shimura $T_{p^2}$ proof for $r_5, r_7, r_9$).

---

## 3. Passage to Crystal Weights (`HECKE.md` §3)

- **Lattice definitions vs. evaluator formulas (`pb_stageB.py:67-71`, `pb_stageB2.py:2-3`)**: Verified exact for all $n \ge 1$:
  - **NaCl**: $b_{\text{NaCl}}(n) = (-1)^n r_3(n)$ since $(-1)^{x_1+x_2+x_3} = (-1)^{|x|^2}$.
  - **CsCl** (doubled coordinates): $b_{\text{CsCl}}(n) = [4 \mid n] r_3(n/4) - [n \equiv 3 \pmod 8] r_3(n)$ since $x_1^2+x_2^2+x_3^2 \equiv 3 \pmod 8 \iff x_1,x_2,x_3$ are all odd.
  - **ZnS** (doubled coordinates $2D_3$ at $+1$, $2D_3+(1,1,1)$ at $-1$): $|2y|^2 = n$ with $y_1+y_2+y_3$ even $\iff 8 \mid n$, while on $(2\mathbb{Z}+1)^3$ ($|X|^2 = n \equiv 3 \pmod 8$) the fixed-point-free involution $X \mapsto -X$ flips $X_1 X_2 X_3 \bmod 4$ between $+1$ ($2D_3+(1,1,1)$) and $-1$, proving $2 \mid r_3(n)$ and $b_{\text{ZnS}}(n) = [8 \mid n] r_3(n/4) - \frac{1}{2}[n \equiv 3 \pmod 8] r_3(n) \in \mathbb{Z}$.
- **Transfer of (H) for odd prime $p$ and $n \ge 1$**:
  - Since $n \ge 1$, $n/p^2 > 0$ never evaluates the $n = 0$ constant term.
  - Since $p$ is odd, $p^2 \equiv 1 \pmod 8$ and $\gcd(p^2, 8) = 1$:
    - $(-1)^{p^2 m} = (-1)^m$ and $[p^2 m \equiv 3 \pmod 8] = [m \equiv 3 \pmod 8]$ for all $m \ge 1$, so $(-1)^n r_3(n)$ and $[n \equiv 3 \pmod 8] r_3(n)$ satisfy (H) with symbol $(-n/p)$.
    - For $f_c(n) = [c \mid n] r_3(n/4)$ ($c \in \{4, 8\}$), $c \mid p^2 n \iff c \mid n$ (and when $p^2 \mid n$, $\iff c \mid (n/p^2)$). When $c \nmid n$, all three terms vanish; when $c \mid n$, writing $n = 4k$ ($k \ge 1$) gives $p^2 \mid n \iff p^2 \mid k$, $f_c(n/p^2) = r_3(k/p^2)$, and $\left(\frac{-k}{p}\right) = \left(\frac{4}{p}\right)\left(\frac{-(n/4)}{p}\right) = \left(\frac{-n}{p}\right)$ because $4 = 2^2$ and $p \ne 2$. (False arm `FA5` in §4 shows this fails immediately if $4 = 2^2$ is replaced by an undoubled scaling $2$.)
  - By linearity with identical coefficients $(p + 1 - (-n/p))$ and $-p$, $b_{\text{NaCl}}, b_{\text{CsCl}}, b_{\text{ZnS}}$ satisfy (H).
  - For **2-twisted ZnS** $b'(n) = \chi_2(n) b_{\text{ZnS}}(n)$ ($\chi_2(n) = (-1)^{v_2(n)}$), oddness of $p$ implies $v_2(p^2 m) = v_2(m)$ ($\chi_2(p^2 m) = \chi_2(m)$) for all $m \ge 1$, so multiplying (H) for $b_{\text{ZnS}}$ by $\chi_2(n)$ preserves (H) for all odd primes $p$ and all $n \ge 1$.

---

## 4. Independent Exact Check & False-Arm Audit (`verify_hecke_independent.py`)

### 4.1 Float-Free Exact Integer Verification (`p^2 n <= 10^6`, `2.5 * 10^6`, and targeted `7.8 * 10^7`)
`verify_hecke_independent.py` computes $r_3(n)$ for $0 \le n \le 2\,500\,000$ by **two completely independent float-free exact integer algorithms** — FLINT multiprecision polynomial cubing `fmpz_poly` in $\mathbb{Z}[q]$ and direct `numpy.int64` two-square + one-square convolution — achieving bit-for-bit identical little-endian `int64` SHA-256 digests (`7e6aa4be9fddb4b8...`) across all `2,500,001` entries, plus an exact match against $12(H(4n) - 2H(n))$ for $1 \le n \le 2\,000$:
- **$p^2 n \le 1\,000\,000$**: **167 odd primes** ($3 \le p \le 997$), **202,048** $(p, n)$ pairs $\times$ **5 weights** (`r3`, `nacl`, `cscl`, `zns`, `zns_chi2`) = **1,010,240 exact checks → 0 failures** (`nonzero b(n/p^2)` hits: `12,082` on `r3`/`nacl`, `4,835` on `cscl`, `3,476` on `zns`/`zns_chi2`).
- **$p^2 n \le 2\,000\,000$**: **222 odd primes** ($3 \le p \le 1409$), **404,216** $(p, n)$ pairs $\times$ **5 weights** = **2,021,080 exact checks → 0 failures**.
- **$p^2 n \le 2\,500\,000$**: **248 odd primes** ($3 \le p \le 1579$), **505,317** $(p, n)$ pairs $\times$ **5 weights** = **2,526,585 exact checks → 0 failures**.
- **Targeted high-$p^4$ exact `int64` checks ($n = m p^2, p^2 n = m p^4, m \in \{1,2,3,4,8,16\}$ up to $p^2 n = 78\,074\,896$)**: **406 checks → 0 failures**, explicitly activating `b(n/p^2) != 0` (and catching `+p` vs `-p`) on **all 14/14 odd primes $p \le 47$** for every weight including `cscl`, `zns`, and `zns_chi2`.

### 4.2 Verifier's Own False Arms (`FA1..FA5`, `p <= 47`, `p^2 n <= 2,000,000`)

| False Arm | Mathematical Error Modeled | Failures (`r3` / `nacl` / `cscl` / `zns` / `zns_chi2`) | Primes Caught ($p \le 47$) |
|---|---|---|---|
| **`FA1_sign_outside`** | Placing $(-1)^\lambda$ *outside* Legendre symbol: $-(n/p)$ instead of $(-n/p)$ | `71,943` / `71,943` / `28,787` / `20,693` / `20,693` | **6/6** primes $p \equiv 1 \pmod 4$: `[5, 13, 17, 29, 37, 41]` *(exact complement of `HECKE.md` BF1)* |
| **`FA2_p_power_mid`** | Wrong middle exponent $p^\lambda = p$ instead of $p^{\lambda-1} = 1$: $(p + 1 - p(-n/p))b(n) - p b(n/p^2)$ | `247,787` / `247,787` / `99,139` / `71,259` / `71,259` | **14/14** odd primes (`3..47`) |
| **`FA3_no_legendre`** | Omitting middle Gauss-sum term: $(p + 1)b(n) - p b(n/p^2)$ | `247,787` / `247,787` / `99,139` / `71,259` / `71,259` | **14/14** odd primes (`3..47`) |
| **`FA4_unit_sub`** | Wrong 3rd-term power $p^{\lambda-1} = 1$ instead of $p^{k-2} = p$: $(p + 1 - (-n/p))b(n) - b(n/p^2)$ | `24,159` / `24,159` / `9,664` / `6,945` / `6,945` | `11/14` (`r3`/`nacl`), `8/14` (`cscl`/`zns`/`zns_chi2`) at $M=2\cdot 10^6$; **14/14** in targeted Step `[3]` |
| **`FA5_undoubled_2n`** | Undoubled sublattice weight $[2 \mid n]r_3(n/2) - [n \equiv 3 \bmod 8]r_3(n)$ (violating $4 = 2^2$ in §3) | `103,396` failures | **8/8** primes $p \equiv \pm 3 \pmod 8$: `[3, 5, 11, 13, 19, 29, 37, 43]` (where $(2/p) = -1$) |

### 4.3 Are the False Arms in `HECKE.md` Section 4 Discriminating?
- **Where non-equivalent to (H), yes**: every `(weight, p, n)` point where a §4 mutant predicts a value different from (H) fails (`0` false holds), and **Bras faux 3** (`p - 1` for `p + 1`) discriminates on **all 14/14 primes** (`3..47`) across all weights.
- **However, Bras faux 1 and Bras faux 2 have significant prime-level blind spots on `[3..47]` (see Finding `F2`)**:
  1. **Bras faux 1** (`(n/p)` for `(-n/p)`) is **completely blind on all 6 primes $p \equiv 1 \pmod 4$** (`[5, 13, 17, 29, 37, 41]`, which includes Stage-B certificate primes $p = 5, 17, 29$ in `B1_nacl_3_5_11_17_29.json` and `Z2_zns_2_3_17.json`), because $(-1/p) = +1 \implies (n/p) \equiv (-n/p)$. Pairing it with `FA1` (`-(n/p)`) or `FA2`/`FA3` is needed to test the Legendre term on $p \equiv 1 \pmod 4$.
  2. **Bras faux 2** (`+p` for `-p`) at $M = 2\cdot 10^6$ is **blind on 3/14 primes** (`[41, 43, 47]`) for `r3`/`nacl` and **blind on 6/14 primes** (`[29, 31, 37, 41, 43, 47]`, including $p = 29$) for `cscl` and `zns` because $b(n/p^2)$ is identically zero on $p^2 n \le 2\cdot 10^6$ for those primes; moreover, `hecke_proof_check.py:42` only gates on `len(live) >= 3`.

---

## Findings (Severity, `file:line`, Evidence)

- **[F1 — MINOR | Harness Defect (`LL-19` #3)]** `experiments/PINCE/PB/hecke_proof_check.py:5,7,13,31-49`
  - **Evidence**: `experiments/PINCE/PB/V2_agy_H/audit_producer_check.py`, `audit_producer_check_output.txt` (`[2]`, `[3]`).
  - Line `49` prints `"ALL AS PREDICTED" if ok else "SOMETHING FAILED"` **without `sys.exit(0 if ok else 1)` or `assert ok`**. When a relation failure is injected (`r3[9] += 1` after line `13`), `hecke_proof_check.py` prints `"SOMETHING FAILED"` and **exits with return code `0`**, violating `LL-19` rule 3. Additionally, line `5` documents `Usage: python -I hecke_proof_check.py [M]`, but passing any `M < 20000` (e.g. `M = 10000`) crashes on line `13` with `ValueError: operands could not be broadcast together with shapes (20001,) (10001,)` because `20001` is not clamped to `M + 1`.

- **[F2 — MINOR | False-Arm Blind Spots & Misstated Threshold]** `experiments/PINCE/PB/HECKE.md:55-58,62-64` and `experiments/PINCE/PB/hecke_proof_check.py:27-43`
  - **Evidence**: `experiments/PINCE/PB/V2_agy_H/verify_hecke_independent_output.txt` (`[3]`, `[4]`, `[5]`), `experiments/PINCE/PB/hecke_proof_check_output.txt:2-16`.
  - **(a)** Bras faux 1 (`(n/p)` for `(-n/p)`) is identically equivalent to (H) on all 6 primes $p \equiv 1 \pmod 4$ (`[5, 13, 17, 29, 37, 41]`, including Stage-B primes $5, 17, 29$), and Bras faux 2 (`+p` for `-p`) at $M = 2\cdot 10^6$ is silent on `[41, 43, 47]` for `r3`/`nacl` and on `[29, 31, 37, 41, 43, 47]` (6/14 primes) for `cscl`/`zns`, while `hecke_proof_check.py:42` requires only `len(live) >= 3`.
  - **(b)** `HECKE.md:62-63` states that Bras faux 2 is equivalent on the tested domain when `p⁴ > M` (*"et p⁴ > M pour le bras 2"*). For `cscl` and `zns`, $b(1) = b(2) = 0$ and the first nonzero coefficient is at $m = 3$, so the true silence condition is **$3 p^4 > M$** (explaining why $p \in \{29, 31, 37\}$ are absent from `live` in `hecke_proof_check_output.txt:11,15` despite $p^4 \le 37^4 = 1\,874\,161 < 2\cdot 10^6$).

- **[F3 — MINOR | Exact-Arithmetic Overstatement (`LL-45`) & Coverage Omission]** `experiments/PINCE/PB/HECKE.md:47-48,52` and `experiments/PINCE/PB/hecke_proof_check.py:1,11-18`
  - **Evidence**: `experiments/PINCE/PB/hecke_proof_check.py:11-18`, `experiments/PINCE/PB/V2_agy_H/verify_hecke_independent_output.txt` (`[1]`, `[2]`).
  - **(a)** `HECKE.md:52` (*"Le contrôle est en entiers exacts : r₃ par FFT, recoupé par convolution directe sur n ≤ 20 000"*) and `hecke_proof_check.py:1` (*"Exact (integer) check"*) call a `float64` complex FFT (`np.fft.rfft(r1.astype(float), L) ** 3` rounded via `np.rint`, line `11`) an exact integer check on $20\,000 < n \le 2\,000\,000$ ($99\%$ of the domain), contrary to `LL-45`. Our float-free FLINT `fmpz_poly` and direct `int64` computation confirms `max |fft_float - exact_int| = 1.455e-11` (`max r_3 = 36,480`), so `rint` happens to match exact integers across $0 \le n \le 2\,000\,000$.
  - **(b)** `hecke_proof_check.py:16-18` omits the 2-twisted ZnS weight $b' = \chi_2 b_{\text{ZnS}}$ claimed in `HECKE.md:47-48` (and required in `HECKE.md:68` for `Z2_zns_2_3_17.json`), and scales `W["zns"]` by $2$ (`line 18`) without checking that $r_3(n)$ is even on $n \equiv 3 \pmod 8$ (`pb_stageB.py:70` uses `r3[n] // 2`). Both are confirmed in exact integers in `verify_hecke_independent.py`.

- **[F4 — NOTE | Attribution Context & Domain Condition $k > 0$]** `experiments/PINCE/PB/HECKE.md:13-17,24`
  - **Evidence**: M. D. Hirschhorn & J. A. Sellers, *Discrete Math.* 199 (1999), p. 3 & §7 (pp. 19–20); G. Pall, *J. London Math. Soc.* 5 (1930), 102–105; S. Cooper & M. D. Hirschhorn, *Ramanujan J.* 13 (2007), p. 20; N. Koblitz (1993), Ch. IV, §1, Prop. 4, p. 184.
  - **(a)** Direct reading of Hirschhorn & Sellers (1999) confirms `HECKE.md:13-15`, while showing that Hirschhorn & Sellers (p. 3) credit **the anonymous referee** for both (H) and its §7 Koblitz proof, and that (H) was already published in multiplicative form by **Pall (1930)** and follows without modular forms from **Gauss–Dirichlet–Hurwitz class numbers** $r_3(n) = 12(H(4n) - 2H(n))$.
  - **(b)** `HECKE.md:24` writes `dim M_{k/2}(Γ̃₀(4)) = 1 + ⌊k/4⌋, k impair` without restricting to $k > 0$ (or $k \ge 1$); Koblitz Prop. 4 gives $M_{k/2}(\widetilde{\Gamma}_0(4)) = \{0\}$ for $k < 0$ (whereas $1 + \lfloor k/4 \rfloor < 0$ for odd $k \le -5$). Harmless at $k = 3$.

---

## Commands Run

```bash
timeout 240 taskset -c 2,3 nice -n 19 bash -o pipefail -c 'python3 -I -u experiments/PINCE/PB/V2_agy_H/verify_hecke_independent.py | tee experiments/PINCE/PB/V2_agy_H/verify_hecke_independent_output.txt'
timeout 240 taskset -c 2,3 nice -n 19 bash -o pipefail -c 'python3 -I -u experiments/PINCE/PB/V2_agy_H/audit_producer_check.py | tee experiments/PINCE/PB/V2_agy_H/audit_producer_check_output.txt'
```

---

## Not verified
- Physical/scanned publisher pages of Koblitz GTM 97 (1993) pp. 184, 207 and JSTOR/Annals PDF of Shimura (1973) p. 450 (verified via three independent verbatim academic transcriptions and re-derived from first principles, plus an independent modular-form-free Gauss–Dirichlet–Hurwitz class-number proof).
- Physical publisher PDF of G. Pall, *J. London Math. Soc.* 5 (1930), 102–105 (verified via the verbatim equation and attribution in S. Cooper & M. D. Hirschhorn, *Ramanujan J.* 13 (2007), §3 Lemma 4 & Remark, p. 20, which was read directly).
- Formal Lean 4 verification of half-integral weight modular forms / Shimura Hecke operators $T_{p^2}$ or Gauss's three-square class-number identity (explicitly noted as unformalized in `HECKE.md:38-39`).
- Re-verification of Righetti (`arXiv:1601.05212`, Theorem B) and the Arb Stage-B / Stage-B2 certificates giving $\sigma^*(\text{NaCl}) \ge 1.79$, $\sigma^*(\text{CsCl}) \ge 2.10$, $\sigma^*(\text{ZnS}) \ge 1.93$ mentioned in `HECKE.md` §5 (covered by VR-23, VR-24, and VR-25; outside VR-26 scope).
