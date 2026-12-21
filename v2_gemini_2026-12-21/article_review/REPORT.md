# Independent Referee Report

- **Manuscript:** *Zero-free half-planes and beat-aligned zeros of charged lattice sums* (`paper/article_charged_lattice_zeros.tex`, 398 lines)
- **Repository commit audited:** `45858fd`
- **Referee scripts and raw outputs:** `review_article/independent_checks.py`, `review_article/independent_checks_output.txt`
- **Verdict:** **major revision**

---

## Overall Assessment

The core mathematical claims of the manuscript—certified zero-free half-planes beyond first-shell dominance for rock salt, caesium chloride, and zinc blende (Theorem 1), three Rouché-certified zeros to the right of the abscissa of absolute convergence $\sigma = 3/2$ (Theorem 2), seven beat-aligned zeros of $Z_{\mathrm{NaCl}}$ in a finite vertical rectangle up to $t \approx 145.94$ (Theorem 3), and Lean 4 formalizations of classical Bohr almost-periodicity and Jensen zero-counting consequences (Theorem 5)—are **substantively true and reproducible**. None of the four theorems was refuted by our line-by-line mathematical audit or by our independent high-precision `mpmath` recomputations (Ewald incomplete-gamma series cross-checked against direct Jacobi-theta Mellin quadrature to $< 10^{-27}$).

However, judged by the standards of *Experimental Mathematics* or *Mathematics of Computation*, the paper is not publishable in its current form and requires a **major revision**. Specifically:
1. **Table 2 makes two false factual claims** in its caption (`\sigma > 1.52` and `\abs{Z} < 10^{-13}`): the underlying Rust scan (`scan_nacl.txt`) only searched $\sigma \in [1.55, 2.30]$, omitting **at least three genuine zeros of $Z_{\mathrm{NaCl}}(s)$ with $1.52 < \sigma < 1.55$ and $0 < t \le 200$** (confirmed to $|Z| < 10^{-51}$ in 165-digit `mpmath`), and at the uncertified scan points $|Z_{\mathrm{NaCl}}|$ is $\sim 10^{-6}$ rather than $< 10^{-13}$ (Finding 1).
2. **Theorem 3 states $T_2 = 2\pi/\log 2$, whereas the proof scripts hardcode the 10-decimal rational $\widetilde{T}_2 = 9.0647202836$**, leaving a thin strip $(16.1\widetilde{T}_2, 16.1 T_2]$ of height $8.76 \times 10^{-10}$ inside $R$ uncertified and shifting every band edge $(k \pm 0.1)T_2$ by up to $8.76 \times 10^{-10}$ without a collar bound (Finding 2).
3. **Section 3 omits the analytic-continuation formulas $\Lambda_X(s)$ and explicit Mellin tail bounds** on which Theorems 2 and 3 rely, misstates rock salt's theta representation as $\theta_3^3$, and retains draft disclaimers (*"No human has checked the proofs"*, *"to be re-read before submission"*) incompatible with journal submission (Finding 3).
4. Several **code-versus-paper conflations** (F33 NaCl checker versus F42 smooth checker; F32 `+1e-8` float coefficients versus "exact integer coefficients"; F37 500-bit / $T=120$ versus F40 1000-bit / $T=240$; first-failing-leaf `break` values reported as "least/true margins"; cross-family replay overclaimed for Theorem 2 NaCl), **classical literature inaccuracies** (Bohr torus continuity stated without $\sigma > \sigma_a$; undefined Dirichlet polynomial $P(s)$ in Saias–Weingartner; missing "integral" in Davenport–Heilbronn; Theorem 5(c) omitted from the "classical in substance" disclaimer), and **missing lemma hypotheses** ($|u|=1$ and $0 < \rho < R_0$ in Lemma 10; $\sigma_1 > 3/2$ in Lemma 8) must be corrected.

---

## Summary by Audit Task (Tasks 1–6 & Independent Recomputations)

1. **Task 1 — Mathematics of Section 3 and code correspondence:**
   - **Lemma 6 (`tail`, lines 210–218):** True as stated; constants, exponents, spherical-coordinate factor $4\pi/(2\sigma-3)$, and inequality directions are all exact (note $R = \sqrt{N} > \sqrt{3}/2$ is redundant given $N \ge 1$). Implemented identically in `dom_arb.py:9-10`, `check_cert.py:19-21`, and `check_cert42.py:43-45`.
   - **Lemma 7 (`dominance`, lines 220–229):** True as stated (finiteness of the RHS at $\sigma_0$ implies absolute convergence for $\Re s \ge \sigma_0$, and each $(n_1/n)^\sigma$ strictly decreases for $n > n_1 \ge 1$). **Code gap:** `dom_coef.py:7` stores `float(|a(n)|) + 1e-8` rather than exact integers, unsoundly inflating the leading coefficient $|a(n_1)|$ by $+10^{-8}$, and `dom_arb.py:16-21` evaluates at binary64 floats `k * 0.0005` rather than exact rationals $k/2000$ (Finding 5). Independent exact-rational checks confirm the grid thresholds `2.29`, `2.363`, `2.2065` are unaffected because the minimum margin ($+7.55 \times 10^{-5}$ for CsCl at $2.363$) exceeds $10^{-8}$ by four orders of magnitude.
   - **Lemma 8 (`slack`, lines 235–248) & Lemma 9 (`box bounds`, lines 252–260):** Mathematically true once $3/2 < \sigma_1 \le \sigma \le \sigma_2$ (Lemma 8, needed for $\tau(\sigma_1, N)$) and $h_j \ge 0$ (Lemma 9) are stated explicitly (Finding 10). All partial-derivative signs (`dre`, `dim` both negative) and projections onto $e^{-i\varphi}$ for rational $\varphi$ in `check_cert42.py:55-77` match Lemma 9 exactly. **Code gap:** Section 3 describes only the F42 checker (`check_cert42.py`, used for CsCl and ZnS, $N=20000$), whereas NaCl in Theorem 1 was certified by `F33_torus_cert/E1/check_cert.py` ($N=4000$), which does **not** use $M$-smooth numbers up to $N$ (it truncates at $n \le M = 30$), does **not** use midpoint weights + MVT term $E$ (it uses an interval ball $[\sigma_1, \sigma_2]$), does **not** verify `is_partition` inside the checker (it checks only Kraft sum + prefix-freeness, though the archived NaCl JSON files pass `repro/torus_partition_check.py` externally), and checks $\tau(2.2, N)$ only against $N < n \le 2N$ (Finding 4).
   - **Lemma 10 (`pieces`, lines 276–287):** Mathematically true **provided** $|u| = 1$, $0 < \rho < R_0$, and $Z$ analytic on $|s - c| \le R_0$ are added to the lemma's statement (Finding 9). With $r < |m|/2$, the sector half-angle is $\arcsin(r/|m|) < \pi/6$, so the continuous argument variation of $P$ lies in $(-\pi/3, \pi/3)$ and equals the principal value $\mathrm{Arg}(P(b)/P(a))$; with $\varepsilon/L < 1/4$, $|Z/P - 1| \le \varepsilon/L < 1/4$ prevents $Z$ from vanishing anywhere on the segment and bounds endpoint argument differences by $2\arcsin(\varepsilon/L) \le 4\varepsilon/L$ (since $\arcsin x \le \frac{\pi}{2}x \le 2x$ on $[0,1]$). In `f37c.py:54-65` and `f40.py:54-65`, Arb coefficient balls are soundly absorbed into `pb`, `a`, and `b`. **Code gaps:** (i) `f37c.py:77` and `f40.py:77` replace $T_2 = 2\pi/\log 2$ by `Fr("9.0647202836")` (Finding 2); (ii) the in-sample window $0 \le t \le 11.1\widetilde{T}_2$ (`f37c.py:8-9`) uses $T = 120$ and $500$ bits, not $T = 240$ and $1000$ bits as stated globally on lines 273 and 288 (Finding 6).
   - **Lemma 11 (`one zero`, lines 294–305):** True as stated. Both Cauchy estimates $|Z'(c) - D| \le \frac{e^2 \mathcal{M}}{R(R^2-e^2)} < \frac{e^2 \mathcal{M}}{(R-e)^3} = \delta$ and $|Z(s) - Z(c) - Z'(c)(s-c)| \le \frac{\mathcal{M} r^2}{R(R-r)}$ hold; the hypothesis implies $|D| > \delta$ (so $Z'(c) \ne 0$) and conservatively counts $r\delta$ on both sides, yielding $|Z(s) - Z'(c)(s-c)| < |Z'(c)(s-c)|$ on $|s-c| = r$. **Code note:** For ZnS and CsCl, `f22c_e1.py:108-122` certifies a $10^{-8}$ disc centered at a 300-bit dyadic Newton iterate rather than the 15-digit rounded decimal printed in Theorem 2 (shifted by $\le 3.8 \times 10^{-14}$); our independent check confirms Lemma 11 also holds directly at the exact 15-digit decimal centres printed in Theorem 2 (Finding 13).

2. **Task 2 — Line-by-line comparison of all numbers against repository outputs:**
   - Checked every number in the Abstract, Theorems 1–3, Remark 4, Tables 1–3, Figure 1, and Sections 3–7. Found: Table 2 missing 3 zeros in $(1.52, 1.55)$ and misstating $|Z| < 10^{-13}$ (Finding 1); `T2` rational truncation in `f37c.py`/`f40.py` (Finding 2); `check_cert42.py:180` early `break` misreported as "least/true margins" `-2e-5` to `-1e-4` for failed ZnS strips in Table 1 and Section 6 (Finding 7); cross-family verification overclaimed for Theorem 2 NaCl in Abstract and Table 3 (Finding 8); rounding mismatch at $k=20$ in Table 2 and Figure 1 (`+0.003` / `20.003` instead of `+0.004` / `20.004`, Finding 14); omitted NaCl margin `0.106` (`---`) in Table 1 despite `F33/E1/run2_output.txt:5` (Finding 15); ZnS Rouché RHS $7.8 \cdot 10^{-9}$ vs $6.6 \cdot 10^{-8}$ on line 306 (Finding 16); and stale version `3.9.0` in `.zenodo.json` / `CITATION.cff` vs `3.15.0` on line 375 (Finding 19).

3. **Task 3 — Crystal definitions and coefficients:**
   - Definitions of NaCl, CsCl (doubled coordinates), and ZnS (doubled relative to $D_3^+$, i.e. $\times 4$ of the conventional cubic unit cell) in Section 1 (lines 51–64) match `rust/frustopt/src/bin/torus.rs:14-18`, `check_cert42.py:29-34`, `f22c_e1.py:72-84`, and `zetascan/src/main.rs:41-52` identically.
   - First nonzero coefficients $a_{\mathrm{NaCl}}(1) = -6, a_{\mathrm{NaCl}}(2) = +12$; $a_{\mathrm{CsCl}}(3) = -8, a_{\mathrm{CsCl}}(4) = +6$; $a_{\mathrm{ZnS}}(3) = -4, a_{\mathrm{ZnS}}(8) = +12$ are exact.
   - $a(1) = 0$ (and $a(2) = 0$) is true for both CsCl and ZnS in these coordinates because $|x|^2 \in \{1, 2\}$ requires mixed-parity coordinates in $\Z^3$.
   - $|a_X(n)| \le r_3(n)$ is true for all $n \ge 1$ since $q(x) \in \{-1, 0, +1\} \implies |q(x)| \le 1$.
   - **Defect found:** Line 62 claims *"At $s=1/2$ it gives, after analytic continuation, the Madelung constants of the crystals \cite{BGMWZ13}"*, omitting both the minus sign and the nearest-neighbour distance factor $\sqrt{3}$ required for CsCl and ZnS in doubled coordinates ($M_{\mathrm{CsCl}} = -\sqrt{3}\,Z_{\mathrm{CsCl}}(1/2) \approx 1.762675$, $M_{\mathrm{ZnS}} = -\sqrt{3}\,Z_{\mathrm{ZnS}}(1/2) \approx 1.638055$; Finding 11). Also "no Euler product" is never justified (a 2-line proof via $\tilde{a}_{\mathrm{NaCl}}(2)\tilde{a}_{\mathrm{NaCl}}(3) = -8/3 \ne -4 = \tilde{a}_{\mathrm{NaCl}}(6)$ suffices; Finding 17).

4. **Task 4 — Theorem 5 vs Lean 4 (`lean/Harmonic/*.lean`):**
   - Read `InfiniteZeros.lean`, `RelativeDensity.lean`, `ZeroCountTwoSided.lean`, `R3Summable.lean`, `CrystalDensity.lean`, `ZeroCount.lean`, `ZeroUpperBound.lean`, and `LeechM4.lean`.
   - Hypotheses & under-statement: Theorem 5 imposes $\Re z_0 - \varepsilon > 3/2$ globally on (a)–(c). In Lean, `crystal_infinitely_many_zeros_r3` and `crystal_zeros_relatively_dense_r3` require only `0 < ε`, whereas `crystal_zeros_two_sided_r3` requires `3 / 2 < z0.re - ε`. Imposing $\Re z_0 - \varepsilon > 3/2$ on all three parts is a sound **under-statement** that usefully keeps the entire strip inside the half-plane of absolute convergence (where Mathlib's `LSeries f s` agrees with the convergent series $\sum_{n \ge 1} f(n)n^{-s}$).
   - Exactness nuances (Finding 12): (i) Status line 194 omits `Harmonic.CrystalDensity` (which actually proves the $r_3$-specialized part (b); `RelativeDensity` proves only the generic `LSeriesSummable` version) as well as `ZeroCount` and `ZeroUpperBound`; (ii) Lean's `crystal_zeros_two_sided_r3` (`ZeroCountTwoSided.lean:291-299`) does not define a function $N(T)$, nor state `c1 ≤ c2` as an explicit conjunct—it asserts `∃ S : Finset ℂ` of zeros in $|\Re s - \Re z_0| < \varepsilon, 0 \le \Im s \le T$ with `c1 * T ≤ S.card` and `∀ S : Finset ℂ` of such zeros, `S.card ≤ c2 * T` for `T ≥ T0` with `1 ≤ T0`. Finiteness of the distinct-zero set, $c_1 T \le N(T) \le c_2 T$ (counted without multiplicity, i.e. "distinct zeros", with $0 \le \Im s \le T$), and $c_1 \le c_2$ (evaluating at $T = T_0 \ge 1$) follow immediately; (iii) Lean's `f : ℕ → ℂ` includes $0 \in \mathbb{N}$ in `∀ n, ‖f n‖ ≤ r3 n` (`r3 0 = 1`), while `LSeries` ignores `f 0`.

5. **Task 5 — Novelty claims and literature:**
   - Four mathematical/historical defects in the literature discussion (Finding 11 & Finding 12/18):
     (i) Line 70–71 states that *"On a vertical line, $Z(\sigma+it)$ is the restriction... of a continuous function $F_\sigma$ on an infinite-dimensional torus"* without requiring $\sigma$ to lie **above the abscissa of absolute convergence** ($\sigma > \sigma_a$), and attributes the prime-phase torus and almost periodicity of Dirichlet series to Bohr–Jessen \cite{BJ30} rather than H. Bohr (1919/1925);
     (ii) Line 69 cites Saias–Weingartner \cite[Th.~4]{SW09} with exception $P(s)L(s,\chi)$ without defining **$P(s)$ as a Dirichlet polynomial** (under the default reading "polynomial in $s$", $(1-2^{1-s})\zeta(s)$ would contradict the stated theorem);
     (iii) Line 68 omits **"integral"** (or rational) before "positive binary quadratic form of class number greater than one" in Davenport–Heilbronn \cite{DH36}, and omits $0 < a \le 1$ on Hurwitz $\zeta(s,a)$;
     (iv) Line 203 states only that *"Parts (a) and (b) ... are classical in substance"*, implying by omission that part (c) ($c_1 T \le N(T) \le c_2 T$) is new, whereas part (c) is also classical (Jessen–Tornehave 1945).
   - Missing verified references with exact bibliographic data are provided in Finding 18 (Bohr 1919, Cassels 1961, Langer 1931, Glasser–Zucker 1980, Bombieri–Mueller 2008, Bétermin–Šamaj–Travěnec `arXiv:2307.06002`, plus missing volume/pages `371 (2018) 1191--1227` on `[SS13]` and missing `$^\dagger$` on unread `[BG11]`).

6. **Task 6 — Exposition:**
   - Concrete referee requirements are detailed in Findings 3, 4, 6, 9, 10, 17, 18, 19: supply the explicit $\Theta_X(t)$ / $\Lambda_X(s)$ Mellin formulas and remainder bounds in Section 3; separate NaCl's F33 checker from CsCl/ZnS's F42 checker; remove unreviewed-proof and unread-reference draft disclaimers after human verification; define undefined/overloaded notation ($u$, $P(s)$, $\mathbb{N}$ vs $\Z_{\ge 1}$, $\zeta_{\Z^3}$, overloaded $R$, $D$, $k$/$K_n$, principal $\mathrm{Arg}$ vs continuous $\Delta\arg$).

---

## Numbered Findings

### Finding 1 — Table 2 caption makes false completeness ($\sigma > 1.52$) and residual ($|Z| < 10^{-13}$) claims, omitting at least three genuine zeros of $Z_{\mathrm{NaCl}}$

- **Severity:** **blocking**
- **Location:** Section 2, Table 2 caption, line 162 (and Figure 1, lines 167–181).
- **Evidence:**
  1. Line 162 reads: *"Zeros of $Z_{\mathrm{NaCl}}$ with $\sigma>1.52$, $0<t\le200$, located by a floating-point scan with Newton refinement ($\abs Z<10^{-13}$)."*
  2. The 10 listed rows come from `experiments/F22c_crystals_why/scan_nacl.txt:1-10`, which was produced on **`1.55 <= \sigma <= 2.30`** (`experiments/F22c_crystals_why/RESULT.md:27`), not $\sigma > 1.52$. Moreover, `rust/zetascan/src/main.rs:153-161` only emits strict interior grid minima (`i > 0` with step `ds = 0.025`, i.e. $\sigma_{\mathrm{cand}} \ge 1.575$).
  3. Another experiment in the same repository (`experiments/F29_harmonic_holdout/pilot_nacl.json:1` and `hold_nacl.json:1`) recorded three candidate zeros in $1.52 < \sigma < 1.55$, $0 < t \le 200$. Polishing them with 165-digit incomplete-gamma analytic continuation (`review_article/independent_checks.py`, output `review_article/independent_checks_output.txt:63-67`) proves all three are **genuine zeros of $Z_{\mathrm{NaCl}}(s)$**:
     - $k = 9$: $s = 1.539746170800285 + 81.26235817742105\,i$ ($t/T_2 - 9 = -0.035$, $|Z_{\mathrm{NaCl}}(s)| = 3.34 \times 10^{-53}$),
     - $k = 16$: $s = 1.535784947955386 + 145.0871431796926\,i$ ($t/T_2 - 16 = +0.006$, $|Z_{\mathrm{NaCl}}(s)| = 2.60 \times 10^{-52}$),
     - $k = 19$: $s = 1.539113964453353 + 172.1293819506953\,i$ ($t/T_2 - 19 = -0.011$, $|Z_{\mathrm{NaCl}}(s)| = 8.74 \times 10^{-52}$).
  4. Furthermore, `rust/zetascan/src/main.rs:76-81` evaluates a **truncated** Dirichlet sum $\sum_{n \le N} a(n)n^{-s}$ with no analytic continuation or remainder. At the `scan_nacl.txt` points (`|Z_trunc| < 1e-13`), the true analytic function has $|Z_{\mathrm{NaCl}}(1.6498411415 + 126.8904437554i)| = 1.54 \times 10^{-6}$ ($k=14$) and $|Z_{\mathrm{NaCl}}(1.7502653595 + 181.3262791857i)| = 4.38 \times 10^{-7}$ ($k=20$) (`review_article/independent_checks_output.txt:59-61`).
- **Proposed fix:** Change $\sigma > 1.52$ in Table 2's caption (line 162) to $\sigma \ge 1.55$ (matching $R$'s left boundary $\sigma = 1.55$ and the actual scan window $[1.55, 2.30]$)—or re-scan $\sigma > 1.52$ via the Mellin/Ewald analytic continuation and add the zeros in $(1.52, 1.55)$. Replace `(\abs Z < 10^{-13})` by `(truncated series residual < 10^{-13} at N = 60000; 4-decimal places confirmed by analytic continuation)` or polish all listed rows with the Mellin/Ewald evaluator so that true $|Z_{\mathrm{NaCl}}(s)| < 10^{-13}$ holds.

---

### Finding 2 — Theorem 3 states exact $T_2 = 2\pi/\log 2$, whereas the certifying scripts hardcode the truncated rational $\widetilde{T}_2 = 9.0647202836$

- **Severity:** **blocking**
- **Location:** Abstract, line 40; Section 2, Theorem 3, lines 132–136; Section 3, line 290.
- **Evidence:**
  1. Theorem 3 defines $T_2 = 2\pi/\log 2 = 9.064720283654387619\dots$ and $R = \{1.55 \le \sigma \le 2.30,\ 0 \le t \le 16.1\,T_2\}$, with bands $|t - kT_2| \le 0.1\,T_2$.
  2. Both certifying scripts (`experiments/F37_harmonic_localisation/E1/f37c.py:77` and `experiments/F40_beat_outofsample/E1/f40.py:77`) hardcode `T2 = Fr("9.0647202836")`.
  3. As computed in `review_article/independent_checks_output.txt:2-5`, $T_2 - \widetilde{T}_2 = +5.43876192554 \times 10^{-11} > 0$, and $16.1(T_2 - \widetilde{T}_2) = 8.75640670011 \times 10^{-10}$. Thus `f37c.py` and `f40.py` leave the horizontal strip $[1.55, 2.30] \times (16.1\widetilde{T}_2,\ 16.1 T_2] \subset R$ uncertified and shift every band boundary $(k \pm 0.1)T_2$ by $(k \pm 0.1)(T_2 - \widetilde{T}_2) \le 8.76 \times 10^{-10}$.
  4. Our independent check (`review_article/independent_checks_output.txt:69-70`) shows $\min_{\sigma \in [1.55,2.30]} |Z_{\mathrm{NaCl}}(\sigma + i\,16.1\widetilde{T}_2)| \approx 2.1455$, whereas Cauchy's derivative bound on the $R_0 = 0.04$ discs bounds the variation of $Z_{\mathrm{NaCl}}$ across $\Delta t \le 8.76 \times 10^{-10}$ by $\le 1.39 \times 10^{-5}$, so Theorem 3 remains mathematically true.
- **Proposed fix:** Either (a) add a short rigorous collar check to the proof/checker verifying that on every horizontal segment `H_i` (at $t = (k \pm 0.1)\widetilde{T}_2$), each Taylor piece satisfies $L - \varepsilon > \frac{\mathcal{M}}{(R_0 - \rho)^2} \cdot 16.1|T_2 - \widetilde{T}_2|$ (proving $Z_{\mathrm{NaCl}} \ne 0$ throughout the strip between $(k \pm 0.1)\widetilde{T}_2$ and $(k \pm 0.1)T_2$, so winding numbers are identical for $T_2$ and $\widetilde{T}_2$), or (b) state explicitly in Theorem 3 / Section 3 that the rectangle and band edges are defined with the rational approximation $\widetilde{T}_2 = 9.0647202836$ (noting $|T_2 - \widetilde{T}_2| < 5.5 \times 10^{-11}$).

---

### Finding 3 — Missing Mellin–theta formulas and remainder bounds for Theorems 2–3, erroneous $\theta_3^3$ attribution for rock salt, and unreviewed-submission disclaimers

- **Severity:** **blocking**
- **Location:** Title/Author block line 26; Abstract line 46; Section 2 line 98; Section 3 lines 272–274 and 292–293; Section 4 line 327; Section 6 line 362; Section 7 line 383; Bibliography line 397.
- **Evidence:**
  1. Line 272–273 states: *"For rock salt, $Z(s)=\pi^{s}\Gamma(s)^{-1}\Lambda(s)$, where $\Lambda$ is given by the Mellin integral of the theta function $\theta_3^3$ (and $\theta_2^3$, $\theta_4^3$). The integral is computed over $[1,240]$, and the remainder is bounded explicitly."*
     In `experiments/F40_beat_outofsample/E1/f40.py:21` and `experiments/F22b_crystal_zeros/E1/f22_e1b.py:31`, $\Lambda_{\mathrm{NaCl}}(s) = -\frac{1}{s} + \int_1^\infty \big[t^{s-1}(\theta_4(it)^3 - 1) + t^{1/2-s}\theta_2(it)^3\big]\,dt$ does **not** involve $\theta_3^3$ at all ($\theta_3^3$ enters only the uncharged majorant $\zeta_{\Z^3}$).
  2. Neither the nome convention for $\theta_2, \theta_3, \theta_4$, nor the Mellin formulas $\Lambda_{\mathrm{NaCl}}, \Lambda_{\mathrm{CsCl}}, \Lambda_{\mathrm{ZnS}}, \Lambda_{\Z^3}$, nor the explicit $t \ge T$ remainder bounds (`16 * exp(-pi*T/2)` at $T=80$ in `f22_e1b.py:21`; `100 * T^3 * exp(-3*pi*T/16)` at $T=200$ in `f22c_e1.py:25`; `4^j * 32 * exp(-0.7*pi*T)` at $T=120, 240$ in `f37c.py:30`, `f40.py:30`) appear anywhere in the paper, making the computer-assisted proofs of Theorems 2 and 3 non-self-contained (note that an earlier ZnS tail bound was actually false and had to be retracted in `RETRACTIONS.md` R1).
  3. Lines 46, 98, 362, and 397 state *"No human has checked the proofs"* and *"Cited from bibliographic data; to be re-read before submission"*, while line 383 states *"The author is responsible for the content"*. A peer-reviewed journal submission cannot shift baseline verification of its own 6-page text and 9-entry bibliography onto the referees.
- **Proposed fix:**
  1. Add a short lemma or displayed block in Section 3 defining $\theta_2(it), \theta_3(it), \theta_4(it)$ at nome $q = e^{-\pi t}$, giving the exact Mellin integrals for $\Lambda_{\mathrm{NaCl}}$, $\Lambda_{\mathrm{CsCl}}$, $\Lambda_{\mathrm{ZnS}}$, and $\Lambda_{\Z^3}$, and proving the three exponential tail bounds beyond $T$. Fix line 273 so $\theta_4^3$ and $\theta_2^3$ are attributed to rock salt and $\theta_3^3$ to $\zeta_{\Z^3}$.
  2. Before journal submission, the author must personally audit every proof and read all nine cited works, removing the `$^\dagger$` footnote (line 397), the *"No human has checked the proofs"* disclaimers, and undefined internal repository jargon (*"no tier is set yet: the results are proposed"*, lines 327, 362, 383), while keeping the transparent AI-assistance and cross-model verification disclosure in Section 7.

---

### Finding 4 — Section 3 misdescribes the NaCl Bohr-torus checker (`F33`), which uses non-smooth truncation, interval $\sigma$, and Kraft-only tree checking

- **Severity:** **important**
- **Location:** Section 3, lines 207–208, 231–239, and 262–268; Table 1 caption, lines 115–116.
- **Evidence:**
  1. Section 3 states globally that $N = 20000$ (line 208), $S$ is the set of $M$-smooth $n \le N$ with $a(n) \ne 0$ (line 231), weights are evaluated at the midpoint $\sigma_m$ with strip error $E$ (lines 232–238), and *"The checker, written in python-flint... verifies three things: (i) the leaves form an exact partition of $\T^d$, checked by recursive splitting, not by a Kraft sum; (ii) $\max(B_1,B_2)>\mathrm{slack}$...; (iii) a lower bound of the true tail stays below $\tau$"* (lines 262–267).
  2. All four statements hold for `experiments/F42_smooth_torus/E1/check_cert42.py` (CsCl and ZnS), **but fail for `experiments/F33_torus_cert/E1/check_cert.py` (NaCl in Theorem 1)**:
     - `check_cert.py:53` sets `ns = [n for n in range(1, M + 1) if a[n] != 0]` ($n \le M = 30$, **not** $30$-smooth $n \le N = 4000$);
     - `check_cert.py:41,59-60` evaluates `w` on the interval ball `S = [s1, s2]` with **no** midpoint $\sigma_m$ and **no** strip term $E$;
     - `check_cert.py:35-37` checks **only** `kraft == 1 and prefix_free` and **never calls** `is_partition` (although running `repro/torus_partition_check.py` externally on `experiments/F33_torus_cert/E1/certs/cert_nacl_*.json` confirms `exact_partition=True` on all 5 strips);
     - `check_cert.py:43-52` checks $\tau(2.2, N)$ only against $\sum_{N < n \le 2N} r_3(n)n^{-2.2}$ (not at $\sigma_1$, and without the integral beyond $2N$).
- **Proposed fix:** Either update/re-verify the 5 NaCl certificates with a unified checker calling `is_partition` and `lower_tail`, or explicitly distinguish the NaCl (`F33`: $n \le M=30$, $N=4000$, interval $\sigma \in [\sigma_1,\sigma_2]$, external `torus_partition_check.py` verification) and CsCl/ZnS (`F42`: $13$-smooth $n \le 20000$, midpoint $\sigma_m$ + MVT $E$, $B_1/B_2$, in-checker `is_partition`) implementations in Section 3.

---

### Finding 5 — Dominance scripts (`F32`) do not use exact integer coefficients or exact rational grid points, contrary to lines 208 and 228–229

- **Severity:** **important**
- **Location:** Section 3, lines 207–208 and 228–229.
- **Evidence:**
  1. Line 207–208 claims *"with exact integer coefficients $a(n)$ for $n \le N = 20000$"*, and lines 228–229 claim *"The thresholds $2.29$ (NaCl), $2.363$ (CsCl) and $2.2065$ (ZnS) are the least points of the grid $\frac1{2000}\Z$ where this inequality is certified, with exact coefficients for $n\le N$"*.
  2. `experiments/F32_dominance/E1/dom_coef.py:7` writes `[[int(n), float(abs(a[n])) + 1e-8] ...]`, and `dom_arb.py:11-13` computes `arb(a1) * arb(n1) ** (-s) - rest`, which **adds** $+10^{-8}$ to the dominant shell $|a(n_1)|$ (unsound sign) and converts binary64 floats `mid * 0.0005` (`dom_arb.py:15-20`) rather than exact rationals `arb(mid) / arb(2000)`.
  3. While Table 3 line 336 alludes obliquely to *"confirmed (one margin sign noted)"*, Section 3 still asserts exact integer coefficients and exact rational grid evaluation for the primary script. (Our independent 50-digit rational-grid calculation in `review_article/independent_checks_output.txt:30-38` confirms the true margins at $2.2900$, $2.3630$, $2.2065$ are $+4.62 \times 10^{-3}$, $+7.55 \times 10^{-5}$, $+3.39 \times 10^{-4}$, and negative one step lower.)
- **Proposed fix:** Replace `dom_coef.py` / `dom_arb.py` by a self-contained exact-integer / exact-rational `Fraction(k, 2000)` Arb dominance check (or state candidly in Section 3 that `F32` had a $+10^{-8}$ float perturbation and float grid step that were superseded by the pure-Arb exact-rational recomputation).

---

### Finding 6 — In-sample alignment window ($0 \le t \le 11.1\,T_2$) used $T=120$ and 500-bit precision, not $[1,240]$ and 1000 bits, and Protocol overstates mutant/leaf gates across rounds

- **Severity:** **important**
- **Location:** Section 3, lines 273, 288, and 310–315.
- **Evidence:**
  1. Line 273 says *"The integral is computed over $[1,240]$"* and line 288 says *"We take $J=16$ and work at 1000 bits."* Those parameters apply **only** to `experiments/F40_beat_outofsample/E1/f40.py:8-9` ($11.1\widetilde{T}_2 \le t \le 16.1\widetilde{T}_2$, 1 zero). The in-sample window $0 \le t \le 11.1\widetilde{T}_2$ (6 of the 7 zeros in Theorem 3) was certified by `experiments/F37_harmonic_localisation/E1/f37c.py:8-9`, which uses **`ctx.prec = 500` and `T = 120`**.
  2. Lines 310–315 claim: *"Each round has positive and negative controls: a planted zero that must be detected; a deleted leaf that must be rejected; a gate of deliberately unsound mutants of each checker, all of which must be caught."* In fact, a pre-run checker mutant gate exists **only** in `F42` (`experiments/F42_smooth_torus/E1/mutants.py` and `run.sh`), deleted-leaf controls exist only in the torus rounds (`F33`, `F42`), and `F32` has neither a planted zero nor a mutant gate.
- **Proposed fix:** State both parameter sets in Section 3 (`[1, 120]` at 500 bits for $t \le 11.1\,T_2$; `[1, 240]` at 1000 bits for $11.1\,T_2 \le t \le 16.1\,T_2$), and reword lines 310–315 to attribute each control type to the specific rounds that actually implement it ("where applicable; in the smooth-torus round, a pre-run gate of nine unsound checker mutants").

---

### Finding 7 — Failed ZnS strip numbers (`-2e-5` to `-1e-4`) are first-failing-leaf abort values, not minimum ("least" / "true") margins over the tree

- **Severity:** **important**
- **Location:** Section 2, Table 1 (`ZnS (failed)` row and caption), lines 112 and 115; Section 6, item 2, lines 363–364.
- **Evidence:**
  1. Table 1 lists `least margin` $= -2\cdot 10^{-5}\text{ to }-1\cdot 10^{-4}$ for `ZnS (failed)` with caption *"The margin is $\min_{\text{leaves}}\max(B_1,B_2)-\mathrm{slack}$"*, and Section 6 line 364 states *"and the true margins were $-2\cdot 10^{-5}$ to $-10^{-4}$"*.
  2. In `experiments/F42_smooth_torus/E1/check_cert42.py:176-180`, as soon as the **very first leaf** fails `lb.lower() > 0`, the loop executes `ok = False; worst = lb; break`!
  3. Indeed, `experiments/F42_smooth_torus/E1/verdicts/zns_2.170_2.175.txt:7` prints `leaves=465738 first_order=27 second_order=22 certified=False worst_lower_bound=[-2.0095054e-5 +/- 2.65e-13]`—meaning only **50 out of 465,738 leaves ($0.01\%$)** were evaluated before aborting (similarly 47 to 645 leaves on the other five failed strips). Moreover, on failing leaves `lb` is `B_2 - slack`, not `max(B_1, B_2) - slack` (and on passing leaves with `B_1 > slack`, `lb2` is skipped so `worst` records `B_1 - slack`, a valid lower bound on $\max(B_1, B_2) - \mathrm{slack}$).
- **Proposed fix:** In Table 1 and Section 6 item 2, describe $-2\cdot 10^{-5}$ to $-1\cdot 10^{-4}$ accurately as the margin on the *first failing leaf encountered* (at which the checker halts), not as the minimum margin across all leaves; and clarify in Table 1's caption that on certified leaves `check_cert42.py` short-circuits $B_2$ whenever $B_1 > \mathrm{slack}$, so the reported positive number is a lower bound on $\min_{\text{leaves}}\max(B_1,B_2)-\mathrm{slack}$.

---

### Finding 8 — Cross-family verification is overstated for the NaCl zero of Theorem 2

- **Severity:** **important**
- **Location:** Abstract, lines 45–46; Section 4, Table 3, lines 337 and 343.
- **Evidence:**
  1. Abstract lines 45–46 state: *"All computations were preregistered and replayed by an independent AI verifier of a second model family."* Table 3 (captioned *"Cross-family verification (reports `v2_gemini_2026-12-20/` and `v2_gemini_2026-12-21/`)"*, line 343) lists on line 337: `Thm 2 | ZnS, CsCl: Arb at 300 bits and mpmath; NaCl: earlier round | confirmed`.
  2. Searching `v2_gemini_2026-12-20/` and `v2_gemini_2026-12-21/` confirms that `experiments/F22b_crystal_zeros/E1/f22_e1b.py` (the $10^{-8}$ Rouché certificate for the NaCl zero in Theorem 2) was **never replayed** in either Gemini report (`check_F38.py` in `PB_F38_F32_blind.log:49` merely inspected the JSON coordinates). The "earlier round" verification (`experiments/F22b_crystal_zeros/VERIFY.md:3`) explicitly states: *"Verifier: Claude (Fable 5.2)... Same model family as the producer, so independence is by method and by code, not by model."* (Note that Section 2 line 128–129 correctly says *"The verifier replayed the ZnS and CsCl certificates"*, contradicting Abstract line 45 and Table 3 line 337.)
- **Proposed fix:** Qualification in Abstract line 45 (*"All main computations were preregistered and independently replayed (by a second AI model family for all results except the rock-salt Rouché disc of Theorem 2, which was checked in an earlier same-family round—and is now also confirmed in `mpmath` by this referee report)"*) and label `NaCl: earlier same-family round` explicitly in Table 3 line 337.

---

### Finding 9 — Lemma 10 (`pieces`) omits mandatory hypotheses $|u| = 1$ and $0 < \rho < R_0$

- **Severity:** **important**
- **Location:** Section 3, Lemma 10, lines 276–281.
- **Evidence:**
  1. Lemma 10 writes: *"Let $P$ be the Taylor polynomial of degree $J$ of $Z$ at $c$. Let $R_0=0.04$, $q=\rho/R_0$, and let $\mathcal M\ge\sup_{\abs{s-c}\le R_0}\abs{Z(s)}$. Put $\varepsilon=\mathcal Mq^{J+1}/(1-q)$. Let $D$ be a disc that contains $P(c+u\tau)$ for all $\abs\tau\le\rho$..."*
  2. The direction vector $u$ is never defined or constrained in Lemma 10 or the preceding paragraph: if $|u| > 1$, $\{c + u\tau : |\tau| \le \rho\}$ need not lie in $\{|s - c| \le \rho\}$ or even $\{|s - c| \le R_0\}$, making Cauchy's bound $|Z - P| \le \varepsilon$ false. Likewise, $0 < \rho < R_0$ (so $0 < q < 1$ and $1 - q > 0$) and analyticity of $Z$ on $|s - c| \le R_0$ are required inside the lemma statement (`f40.py:67-71` uses $u \in \{\pm 1, \pm i\}$, so $|u| = 1$, and $\rho \le 0.01 < R_0 = 0.04$).
- **Proposed fix:** State explicitly in Lemma 10: *"Let $Z$ be analytic on $|s - c| \le R_0 = 0.04$, let $u \in \C$ with $|u| = 1$ and $0 < \rho < R_0$, and consider the oriented segment $\gamma(\tau) = c + u\tau$ ($\tau \in [-\rho, \rho]$) from $a = c - u\rho$ to $b = c + u\rho$."* Also write $\mathrm{Arg}(P(b)/P(a)) \in (-\pi, \pi]$ for the principal argument to distinguish it from the continuous argument variation along $\gamma$.

---

### Finding 10 — Lemma 8 (`slack`) omits $\sigma_1 > 3/2$ (and $N \ge 1$) and Lemma 9 (`box bounds`) leaves $h_j \ge 0$ implicit

- **Severity:** **minor** (mathematically easy to supply from context, important for self-contained lemma statements)
- **Location:** Section 3, Lemma 8 (lines 235–239) and lines 249–256 (Lemma 9).
- **Evidence:**
  1. Lemma 8 uses $\tau(\sigma_1, N)$ from Lemma 6, which is positive and valid only when $\sigma_1 > 3/2$ (and $N \ge 1$); Lemma 8 states only *"For $\sigma \in [\sigma_1, \sigma_2]$ and $t \in \R$"* (`check_cert42.py:90` explicitly guards `Fraction(3, 2) < s1 < s2`).
  2. Line 249 defines $B = c + \prod_j [-h_j, h_j]$ without stating $h_j \ge 0$, which is used in $|\langle K_n, \theta - c\rangle| \le \langle K_n, h\rangle$ and $|\theta_j - c_j| \le h_j$ in Lemma 9.
- **Proposed fix:** Write *"For $3/2 < \sigma_1 \le \sigma \le \sigma_2$, $N \ge 1$ and $t \in \R$"* in Lemma 8, and *"with half-widths $h_j \ge 0$"* on line 249.

---

### Finding 11 — Inaccurate classical descriptions: Madelung scaling at $s = 1/2$, Bohr-torus continuity without $\sigma > \sigma_a$, undefined $P(s)$ in Saias–Weingartner, and missing "integral" in Davenport–Heilbronn

- **Severity:** **important**
- **Location:** Section 1, lines 62–63 and 67–72.
- **Evidence:**
  1. **Madelung scaling (lines 62–63):** *"At $s=1/2$ it gives, after analytic continuation, the Madelung constants of the crystals \cite{BGMWZ13}."* In the doubled coordinates of Section 1, CsCl and ZnS have nearest-neighbour distance $\sqrt{3}$ rather than $1$. As verified in `f22c_e1.py:64` and `review_article/independent_checks_output.txt:44-46`, $Z_{\mathrm{NaCl}}(1/2) = -1.7475645946\dots = -M_{\mathrm{NaCl}}$, whereas $Z_{\mathrm{CsCl}}(1/2) = -1.0176807547\dots = -M_{\mathrm{CsCl}}/\sqrt{3}$ and $Z_{\mathrm{ZnS}}(1/2) = -0.9457315260\dots = -M_{\mathrm{ZnS}}/\sqrt{3}$.
  2. **Bohr torus continuity (lines 70–71):** *"On a vertical line, $Z(\sigma+it)$ is the restriction, to the line $\theta_p=t\log p$, of a continuous function $F_\sigma$ on an infinite-dimensional torus."* This is **false** unless $\sigma$ lies in the half-plane of absolute convergence $\sigma > \sigma_a$ (for $\sigma \le \sigma_a$, $F_\sigma$ does not define a continuous function on the compact torus $\T^\infty$, or $Z(\sigma+it)$ would be bounded on $\R$). Also, the prime-phase torus and almost periodicity of Dirichlet series for $\sigma > \sigma_a$ are due to H. Bohr (1919/1925), whereas Bohr–Jessen \cite{BJ30} concerns the asymptotic value-distribution measure of $\log\zeta$.
  3. **Saias–Weingartner (lines 68–69):** *"...unless it is of the form $P(s)L(s,\chi)$."* Neither $P(s)$ nor $\chi$ is defined. Here $P(s)$ **must** be defined as a *Dirichlet polynomial* $\sum_{n \le K} b_n n^{-s}$ (including $P \equiv 0$) and $\chi$ as a Dirichlet character (`zbl 1205.11101`, `experiments/LIT_REVIEW_2026-12/raw/I3I5_zb_reviews.log:55-61`); if $P(s)$ were read as an ordinary polynomial in $s$, $(1 - 2^{1-s})\zeta(s)$ would be an immediate counterexample.
  4. **Davenport–Heilbronn (lines 67–68):** *"...Hurwitz zeta function $\zeta(s,a)$ (for rational $a\ne\frac12,1$, and for transcendental $a$) and the Epstein zeta function of a positive binary quadratic form of class number greater than one..."* "Class number" requires an **integral** (or rational) positive definite binary quadratic form, and Hurwitz $\zeta(s,a)$ requires $0 < a \le 1$.
- **Proposed fix:**
  - Line 62–63: *"At $s=1/2$, $-Z_{\mathrm{NaCl}}(1/2)$ and $-\sqrt{3}\,Z_X(1/2)$ ($X \in \{\mathrm{CsCl}, \mathrm{ZnS}\}$, whose nearest-neighbour distance in doubled coordinates is $\sqrt{3}$) give, after analytic continuation, the standard Madelung constants \cite{BGMWZ13}."*
  - Lines 67–72: Add $0 < a \le 1$ and *"integral"* in Davenport–Heilbronn; specify *"where $P(s)$ is a Dirichlet polynomial and $\chi$ a Dirichlet character"* for Saias–Weingartner; cite Bohr (1919) for the prime-phase torus and restrict *"On a vertical line"* to *"On any vertical line inside the half-plane of absolute convergence"*.

---

### Finding 12 — Theorem 5 (`thm:lean`) omits `Harmonic.CrystalDensity` (and `ZeroCount`, `ZeroUpperBound`) from its module list, leaves `Finset` formulation of $N(T)$ implicit, and implies by omission on line 203 that part (c) is not classical

- **Severity:** **important**
- **Location:** Section 2, Theorem 5 and post-theorem bullets, lines 183–204.
- **Evidence:**
  1. **Classicality of part (c) (line 203):** Line 203 says *"Parts (a) and (b) follow from Bohr's almost periodicity and are classical in substance; the contribution is the formal proof."* Omitting part (c) implies the linear count $c_1 T \le N(T) \le c_2 T$ is mathematically new; in fact, two-sided linear zero counts in strips inside the half-plane of absolute convergence via almost periodicity and Jensen's formula are equally classical (see Jessen–Tornehave \cite{JT45}).
  2. **Module list (line 194):** `RelativeDensity.lean` proves only `zeros_relatively_dense_generic` (assuming `LSeriesSummable`); the theorem discharging $|f(n)| \le r_3(n)$ for part (b) is `Harmonic.CrystalDensity.crystal_zeros_relatively_dense_r3` in `lean/Harmonic/CrystalDensity.lean:19-28` (not listed on line 194), and part (c) in `ZeroCountTwoSided.lean` depends critically on `Harmonic.ZeroCount` and `Harmonic.ZeroUpperBound`.
  3. **Exact Lean statement comparison:**
     - Parts (a) (`R3Summable.lean:143-148`) and (b) (`CrystalDensity.lean:19-24`) in Lean do **not** require $\Re z_0 - \varepsilon > 3/2$ (only `0 < ε`); imposing $\Re z_0 - \varepsilon > 3/2$ globally in Theorem 5 is a valid under-statement that keeps the strip inside $\Re s > 3/2$ where Mathlib's `LSeries f s` coincides with the convergent series $\sum_{n \ge 1} f(n)n^{-s}$.
     - Part (c) (`ZeroCountTwoSided.lean:291-299`) does not define a function $N(T)$ or state `c1 ≤ c2` directly; it proves `∃ c1 c2 T0 : ℝ, 0 < c1 ∧ 0 ≤ c2 ∧ 1 ≤ T0` such that for `T ≥ T0`, there exists a `Finset ℂ` of zeros in the box of size $\ge c_1 T$ and every `Finset ℂ` of zeros in the box has size $\le c_2 T$ (from which finiteness of the set of distinct zeros, $c_1 T \le N(T) \le c_2 T$ without multiplicity, and $c_1 \le c_2$ at $T = T_0 \ge 1$ follow immediately).
     - Also note on lines 199–200 that Theorem 2 certifies a unique zero $z_0$ *inside the $10^{-8}$ disc* around the printed point $c_X$ (not at $c_X$ itself, so $|\Re s - \Re c_X| < \varepsilon + 10^{-8}$), and that a non-vanishing point $w$ with $\Re w > 3/2$ follows already from elementary dominance (Lemma 7, e.g. $w = 3$) without needing Theorem 1.
- **Proposed fix:** Change line 203 to *"Parts (a), (b) and (c) are classical in substance; the contribution is the formal proof in Lean 4."* Add `CrystalDensity`, `ZeroCount`, and `ZeroUpperBound` to line 194, write $\sum_{n \ge 1} f(n)n^{-s}$ explicitly (or clarify $\mathbb{N}$ at $n=0$ since `hfg` in Lean includes `‖f 0‖ ≤ r3 0 = 1`), and note in Section 6 item 4 that $f(1) \ne 0$ is only a limitation of the current Lean lemma `ZeroCountTwoSided.dominance` (generalizing `f 1 ≠ 0` to the first nonzero coefficient $f(n_1) \ne 0$ would cover CsCl and ZnS with $n_1 = 3$).

---

### Finding 13 — Theorem 2 prints 15-digit rounded decimal centres for ZnS and CsCl while `f22c_e1.py` certified discs centered at 300-bit dyadic Newton iterates

- **Severity:** **minor**
- **Location:** Section 2, Theorem 2, lines 119–127.
- **Evidence:**
  1. In `experiments/F22c_crystals_why/E1/f22c_e1.py:115-122` and `e1_results2.json:80-83,98-101`, Lemma 11 is evaluated at the 300-bit dyadic output `c` of three Newton steps (`1.7617316131617681290... + 12.304439467375193626...i` for ZnS; `1.8548841407490118574... + 45.309711963844337548...i` for CsCl).
  2. Theorem 2 states that the open disc of radius $10^{-8}$ around the **15-digit rounded decimals** $c_{\mathrm{printed}}$ (`1.76173161316177 + 12.3044394673752 i` and `1.85488414074901 + 45.3097119638443 i`, shifted by $6.6 \times 10^{-15}$ and $3.8 \times 10^{-14}$) contains exactly one zero. Geometrically, $D(c_{\mathrm{printed}}, 10^{-8}) \not\subset D(c_{\mathrm{dyadic}}, 10^{-8})$.
  3. In `review_article/independent_checks_output.txt:48-56`, we evaluated Lemma 11 directly at the exact 15-digit decimal centres $c_{\mathrm{printed}}$ printed in Theorem 2: all three satisfy Lemma 11 directly (`2.69e-13 < 7.80e-9` for ZnS; `1.50e-13 < 1.03e-8` for CsCl).
- **Proposed fix:** In `f22c_e1.py` (or a small companion verification check), evaluate `certify()` directly at the exact 15-digit decimal strings printed in Theorem 2 without further Newton steps (exactly as `f22_e1b.py:88` already does for NaCl).

---

### Finding 14 — Rounding error in Table 2 and Figure 1 at $k = 20$ (`+0.003` / `20.003` instead of `+0.004` / `20.004`)

- **Severity:** **minor**
- **Location:** Section 2, Table 2 (line 158) and Figure 1 TikZ coordinates (line 177).
- **Evidence:**
  At $k = 20$, both `experiments/F22c_crystals_why/scan_nacl.txt:10` (`t = 181.3262791857`) and the polished 165-digit true zero (`t = 181.326279181151003`, `review_article/independent_checks_output.txt:19,60`) give
  $$t / T_2 - 20 = +0.003516215\dots,$$
  which rounds to **`+0.004`** (and $t/T_2 = 20.003516\dots$ rounds to **`20.004`**), whereas Table 2 line 158 prints `+0.003` and Figure 1 line 177 plots `20.003/1.7503`. (Even using the 4-decimal rounded table entry $181.3263 / T_2 - 20 = +0.0035185\dots$ gives `+0.004`.)
- **Proposed fix:** Change `+0.003` to `+0.004` on line 158 and `20.003/1.7503` to `20.004/1.7503` on line 177.

---

### Finding 15 — Table 1 omits NaCl's certified least margin (`0.106`), which is present in `F33/E1/run2_output.txt`

- **Severity:** **minor**
- **Location:** Section 2, Table 1, line 109.
- **Evidence:**
  Table 1 puts `---` in the `least margin` column for NaCl (`[2.24, 2.29]`), whereas `experiments/F33_torus_cert/E1/run2_output.txt:5,11,17,23,29` and `RESULT.md:6` record the exact lower endpoints across all five certified strips: `0.106191`, `0.115632`, `0.115137`, `0.117754`, `0.121318` (least margin $0.106$, or $1.1 \cdot 10^{-1}$).
- **Proposed fix:** Report `$0.106$` (with a note that NaCl uses interval-$\sigma$ $B_1$) instead of `---` in Table 1 line 109.

---

### Finding 16 — Slight overstatement of Rouché RHS order of magnitude for ZnS on line 306

- **Severity:** **minor**
- **Location:** Section 3, line 306.
- **Evidence:**
  Line 306 states: *"For rock salt the certified inequality reads $3.4\cdot10^{-13}<6.6\cdot10^{-8}$. The two other zeros have margins of the same order."* In `experiments/F22c_crystals_why/E1/e1_results2.json:88-89,106-107`, CsCl has $2\cdot 10^{-13} < 1.03\cdot 10^{-8}$ and ZnS has $2.64\cdot 10^{-13} < 7.80\cdot 10^{-9}$ (an RHS nearly an order of magnitude smaller than $6.6\cdot 10^{-8}$, though the ratio $\mathrm{RHS}/\mathrm{LHS}$ is still $> 2.9 \times 10^4$).
- **Proposed fix:** State the two other certified inequalities explicitly (`2.6e-13 < 7.8e-9` for ZnS and `2.0e-13 < 1.0e-8` for CsCl), which takes the same space as *"have margins of the same order"* and is exact.

---

### Finding 17 — "No Euler product" is asserted three times without justification, and several symbols ($R$, $D$, $k$/$K_n$, $\mathbb{N}$) are overloaded or undefined

- **Severity:** **minor**
- **Location:** Abstract line 34; Section 1 lines 66, 73; Section 2 lines 132, 184; Section 3 lines 211, 232, 250, 278, 288, 294–296.
- **Evidence:**
  1. The absence of an Euler product for $Z_X$ is asserted on lines 34 and 73 without proof. Yet two lines suffice: for NaCl, the normalized coefficients $\tilde{a}(n) = a(n)/a(1) = (-1)^{n-1}r_3(n)/6$ fail multiplicativity at $\gcd(2,3)=1$ since $\tilde{a}(2)\tilde{a}(3) = (-2)(4/3) = -8/3 \ne -4 = \tilde{a}(6)$ (`review_article/independent_checks_output.txt:29`); for CsCl and ZnS in doubled coordinates, $a(1)=0$, and even after factoring out $3^{-s}$, $(4/3)^{-s}$ and $(8/3)^{-s}$ are not ordinary Dirichlet series (or equivalently, the set of ratios $n/n_1$ is not closed under multiplication).
  2. Overloaded/ambiguous notation across a 6-page paper:
     - $R$ denotes a rectangle in $\C$ (Theorem 3, line 132), the lattice radius $\sqrt{N}$ (Lemma 6, line 211), and the Cauchy disc radius $0.2$ (Lemma 11, line 295).
     - $D$ denotes a value-enclosing disc (Lemma 10, line 278) and a central-difference derivative approximation (Lemma 11, line 296).
     - Prime-exponent vectors are written $k(n) \in \mathbb{N}^d$ on line 232 (colliding with beat index $k$ in Theorem 3 and requiring $0 \in \mathbb{N}$) and renamed $K_n = (k_j(n))_j$ on line 250, while Theorem 5 writes $f : \mathbb{N} \to \C$ and $\sum f(n)n^{-z_0}$ without lower summation index $n \ge 1$.
     - $\zeta_{\Z^3}$ is used on lines 288 and 295 before being defined cleanly in Section 1.
     - Remark 4 shares the `theorem` counter (`\newtheorem{remark}[theorem]{Remark}`, line 19), causing the four theorems of the paper to be numbered **Theorem 1, Theorem 2, Theorem 3, Theorem 5**.
- **Proposed fix:** Add the 2-line proof of non-multiplicativity in Section 1; define $\zeta_{\Z^3}(s) = \sum_{n \ge 1} r_3(n)n^{-s}$ in Section 1; write $\Z_{\ge 0}^d$ and $\sum_{n \ge 1}$; use $K(n)$ consistently for exponent vectors, $\mathcal{R}$ for the rectangle in Theorem 3, $R_1 = 0.2$ in Lemma 11, and $\Delta$ or $D_e$ for the central difference; and optionally give `remark` an independent counter so theorems are numbered 1–4.

---

### Finding 18 — Incomplete bibliographic data and missing directly relevant standard references

- **Severity:** **important**
- **Location:** Section 1 lines 66–74; Section 5 lines 346–358; Bibliography lines 386–397.
- **Evidence:**
  1. `\bibitem{SS13}` (line 394) omits volume and page numbers (`Math. Ann. (2018)`). Exact data: *Math. Ann.* **371** (2018) 1191–1227.
  2. `\bibitem{BG11}` (line 388) lacks the `$^\dagger$` unread marker even though `experiments/LIT_REVIEW_2026-12/REPORT.md:221` records `[BG11] ... Not read` (and as noted in Finding 3, all cited references should be read and `$^\dagger$` removed before journal submission).
  3. Several standard references directly tied to the paper's tools and phenomena—some already identified in `experiments/LIT_REVIEW_2026-12/`—are missing from the manuscript:
     - **Prime-phase torus and Bohr equivalence for Dirichlet series ($\sigma > \sigma_a$):** H. Bohr, *Zur Theorie der allgemeinen Dirichletschen Reihen*, Math. Ann. **79** (1919) 136–156.
     - **Completion of Davenport–Heilbronn for algebraic irrational $a$:** J. W. S. Cassels, *Footnote to a note of Davenport and Heilbronn*, J. London Math. Soc. **36** (1961) 177–184.
     - **Zeros of exponential polynomials / two-term beat spacing:** R. E. Langer, *On the zeros of exponential sums and integrals*, Bull. Amer. Math. Soc. **37** (1931) 213–239.
     - **Classical lattice-sum survey (Madelung sums and Mellin/theta reductions):** M. L. Glasser, I. J. Zucker, *Lattice sums*, in *Theoretical Chemistry: Advances and Perspectives*, Vol. 5, Academic Press, New York, 1980, pp. 67–139.
     - **Rightmost zeros / zero-free half-planes of Epstein zeta functions:** E. Bombieri, J. Mueller, *On the zeros of certain Epstein zeta functions*, Forum Math. **20** (2008) 359–385.
     - **Off-critical zeros with quasi-periodic / equally spaced ordinates in two-scale lattice energies:** L. Bétermin, L. Šamaj, I. Travěnec, *On off-critical zeros of lattice energies in the neighborhood of the Riemann zeta function*, preprint, `arXiv:2307.06002` (2023) (discussed in the repository's own `experiments/LIT_REVIEW_2026-12/HARMONIC.md`, yet omitted from Section 5).
- **Proposed fix:** Complete `\bibitem{SS13}` with volume 371 and pp. 1191–1227, read the cited primary sources before submission, and incorporate the relevant references above (especially Bohr 1919, Bombieri–Mueller 2008, Langer 1931, and Bétermin–Šamaj–Travěnec 2023) to situate Theorems 1 and 3 accurately in the existing literature.

---

### Finding 19 — Repository metadata files (`.zenodo.json`, `CITATION.cff`) disagree with version `3.15.0` stated in Section 7

- **Severity:** **minor**
- **Location:** Section 7, line 375.
- **Evidence:**
  Line 375 cites repository *"version 3.15.0 (Zenodo concept DOI `10.5281/zenodo.25205382`)"*, which matches git tag `v3.15.0` and `README.md:3`, whereas `.zenodo.json:25` and `CITATION.cff:4` at commit `45858fd` still declare `"version": "3.9.0"` (`2026-12-18`) and describe only the earlier Leech-lattice release.
- **Proposed fix:** Synchronize `.zenodo.json` and `CITATION.cff` with the release version and contents cited in Section 7 before archiving the submission package.
