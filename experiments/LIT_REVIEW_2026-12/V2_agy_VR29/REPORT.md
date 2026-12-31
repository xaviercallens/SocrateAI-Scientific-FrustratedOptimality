accept_with_notes

# VR-29 Independent Verification Report — Prior-Art Check on $\sigma^*$ Bounds

- **Target:** `experiments/LIT_REVIEW_2026-12/SIGMA_STAR_PRIOR_ART.md` (commit `b4e206c`, branch `agora/agy/vr29`)
- **Verifier:** Antigravity (`agy`, Gemini model family — independent from producer family Claude)
- **Date:** 2026-12-29
- **Tier status:** No tier promoted (human decision only, per `AGENTS.md`).

## Executive Summary

The main verdicts of `SIGMA_STAR_PRIOR_ART.md` §2 stand: (i) weak novelty of the $\sigma^*$ bounds for the three **charged** 3D lattice sums (NaCl, CsCl, ZnS) survived an independent refutation search; (ii) the twisted-series lower-bound method is classical; (iii) the high-level torus-box interval-arithmetic method for upper bounds is already in Platt–Trudgian (2016) and should be cited in Article 1; (iv) exact-$\sigma^*$ prime-sum tools do not apply to these non-Euler-product sums; and (v) one must not claim that zeros fill $[1.855, \sigma^*]$.

However, **four substantive corrections/gaps** require notes before any text is written or frozen:
1. **Missing prior art on uncharged ternary Epstein zeta functions (F1 — Major):** N. V. Proskurin (*Zap. Nauchn. Sem. POMI* 392, 2011, p. 160; *Algebra i Analiz* 27:2, 2015) computed 6,388 zeros of the uncharged ternary Epstein zeta function $\zeta_3(s) = \sum r_3(n)n^{-s}$ in $\operatorname{Re} s > 3/2$ ($0 \le t \le 160{,}000$) and reported an uncertified numerical lower bound $\sigma^*(\zeta_3) \ge \operatorname{Re}\rho_{43829} = 1.80122487\dots$. Combined with Strömbergsson–Södergren (2018, Prop. 1) for generic irrational 3D lattices, any novelty claim must remain strictly scoped to **charged** 3D lattice sums (and/or **certified** bounds for rational 3D sums), never to ternary Epstein zeta functions in general.
2. **Misattribution of $\sigma^* = 2.3822861089\dots$ and Kershner's convex curves (F2 — Major):** That exact value was computed by Bombieri–Ghosh (2011, Th. 7 & §6, *UMN* p. 41) via a prime sum of $\arctan(p^{-\sigma})$ using a ratio of **two** Euler products — **not** by Righetti via Kershner's convex curves. Righetti (`1506.05716` pp. 4–5; thesis p. 66, Th. 4.1.3) uses Kershner's convex curves to prove *density* (absence of gaps) in $[1, \sigma^*]$.
3. **False deduction from Righetti Theorem 1.3 (F3 — Major):** Righetti `1506.05716` Theorem 1.3 (p. 2) explicitly permits an **isolated vertical line** containing zeros; it does **not** guarantee that real parts of zeros of $Z_{\text{NaCl}}$ are dense near $1.855$ (and its finiteness of zero-free strips applies on $\alpha < \alpha_1 \le \sigma \le \sigma^*$, not all of $(\alpha, \sigma^*]$). Density near $1.855$ follows instead from transversality ($\det J \ne 0$) of the PB2 Krawczyk certificate + Implicit Function Theorem + Bohr equivalence.
4. **Platt–Trudgian §2 vs. Article 1 Lemmas 7–8 (F4 — Medium, Task 1):** Platt–Trudgian (2016, §2, pp. 2–4) covers **only the reduced Bohr-torus box-subdivision + interval-arithmetic idea** (close to Article 1's earlier NaCl variant), **not** Lemma 8's second-order rotated Taylor bound $B_2$, nor Lemma 7's infinite-series $M$-smooth truncation + 3D tail $\tau(\sigma_1, N)$ + midpoint-$\sigma_m$ MVT slack $E$, nor the untrusted-search / trusted-checker certificate split. Thus the falsification arm (*bras faux*) of §3 P-A does **not** trigger for Lemma 8 ($B_2$). Also, P-A's draft citation wording wrongly implies $\zeta_N(s)$ has an Euler product.

---

## 1. Sources Read

### Primary sources read in full or target sections (PDF / Markdown)

1. **D. J. Platt & T. S. Trudgian**, *Zeroes of partial sums of the zeta-function*, `arXiv:1507.01340v2` (15 Dec 2015; published *LMS J. Comput. Math.* 19(1), 2016, 37–41). **Read in full (pp. 1–5)**, especially §1 (pp. 1–2) and §2.1–2.3 (pp. 2–4).
2. **Article 1 (X. Callens)**, *Zero-free half-planes of charged lattice sums and beat-aligned zeros of rock salt*, `https://www.alphaxiv.org/abs/2612.charged-lattice-sums-zero-free` (version 24 Dec 2026; both `.md` and `.pdf` fetched). **Read in full (pp. 1–13)**, especially §1–2 (pp. 1–5), §3 Lemmas 5–8 (pp. 6–7), §5 Related work (pp. 10–11), References (pp. 12–13).
3. **E. Bombieri & A. Ghosh**, *Вокруг функции Дэвенпорта–Хейльбронна* (*Around the Davenport–Heilbronn function*), *Uspekhi Mat. Nauk* **66**:2 (2011), 15–66 (Russian original open-access PDF via Math-Net.Ru, `rm9410`; English transl. *Russian Math. Surveys* **66**:2 (2011), 221–270). **Read §§1–6, §7.1, §§9–10 and References** (*UMN* pp. 15–44, 62–66), including **Theorem 7** (§5.1, pp. 36–37) and **§6** (pp. 40–42).
4. **M. Righetti**, *On the density of zeros of linear combinations of Euler products for $\sigma > 1$*, `arXiv:1506.05716v2` (20 Jan 2016; published *Algebra & Number Theory* 11(9), 2017, 2131–2163). **Read §§1–3, §6, and References** (pp. 1–10, 19–24).
5. **M. Righetti**, *On Bohr's equivalence theorem*, `arXiv:1601.05212v3` (30 Nov 2016; *J. Math. Anal. Appl.* 2016). **Read in full (pp. 1–5)** — contains **Theorem B (Bohr)** on p. 2.
6. **M. Righetti**, *Zeros of combinations of Euler products for $\sigma > 1$*, `arXiv:1412.6331v2` (19 May 2015; *Monatsh. Math.* 180, 2016, 337–356). **Read §1–2** (pp. 1–6).
7. **J. M. Sepulcre & T. Vidal**, *On the real projections of zeros of almost periodic functions*, `arXiv:1805.02041v1` (5 May 2018; *Carpathian J. Math.* 2022). **Read in full (pp. 1–13)**, especially §§1–4 (Theorems 4–6, Prop. 7, Thm. 12, Cor. 13).
8. **A. Strömbergsson & A. Södergren**, *On the location of the zero-free half-plane of a random Epstein zeta function*, `arXiv:1305.1333v3` (16 Sep 2017; *Math. Ann.* 371, 2018, 1191–1227). **Read §§1–4** (pp. 1–10), especially §1 (pp. 2–3), §2 Lemma 1, Lemma 2, Prop. 1, Remarks 1–3 (pp. 6–8).
9. **R. C. McPhedran**, *Zeros of Lattice Sums: 1. Zeros off the Critical Line*, `arXiv:1601.01724v1` (7 Jan 2016). **Read in full (pp. 1–16)**.
10. **N. V. Proskurin**, *О нулях дзета-функции одной тернарной квадратичной формы* (*On the zeros of the zeta function of one ternary quadratic form*), *Zap. Nauchn. Sem. POMI* **392** (2011), 159–162 (Russian PDF via Math-Net.Ru, `znsl4583`; English transl. *J. Math. Sci.* **184**:6, 2012, 753–754). **Read in full (pp. 159–162, via page images)**.
11. **N. V. Proskurin**, *О нулях дзета-функции квадратичной формы $x^2+y^2+z^2$* (*On the zeros of the zeta-function of the quadratic form $x^2+y^2+z^2$*), *Algebra i Analiz* **27**:2 (2015), 1–19 (Russian PDF via Math-Net.Ru, `aa1423`; English transl. *St. Petersburg Math. J.* **27**:2, 2016, 177–189). **Read in full (pp. 1–19, including Figs. 1–2 via page images)**.
12. **Y. Lee**, *On the zeros of Epstein zeta functions*, `arXiv:1204.6297v1` (published *Forum Math.* 26(6), 2014, 1807–1836). **Read §1–2 (pp. 1–6) and §4 + References (pp. 20–25)**.
13. **J. Steuding**, *On the value-distribution of Epstein zeta-functions*, *Publ. Mat.* (2007), 221–244 (open-access PDF). **Read §§1–3 (pp. 221–230)**.
14. **I. Travěnec & L. Šamaj**, *Generation of off-critical zeros for hypercubic Epstein zeta-functions*, `arXiv:1909.07112v2` (*Appl. Math. Comput.* 413, 2022). **Read §§1–2.2 (pp. 1–8)**.
15. **A. Robles-Navarro & P. Schwerdtfeger**, *Bessel-Function Expansions and Terras decomposition of the Inhomogeneous Epstein Zeta Function with Applications to Lattice Theory*, `arXiv:2612.10574v1` (7 Dec 2026). **Read §I (pp. 1–5)**.
16. **A. Burrows, S. Cooper & P. Schwerdtfeger**, *The Madelung Constant in N Dimensions*, `arXiv:2202.01392v1` (*Proc. R. Soc. A*, 2022). **Read §I–II (pp. 1–3)**.
17. **A. A. Buchheit, J. K. Busse & R. Gutendorf**, *Computation and properties of the Epstein zeta function with applications to quantum systems*, `arXiv:2412.16317v2` (2026). **Read §1–2.1 (pp. 1–3)**.
18. **S. Gonek & Y. Lee**, *Zero-density estimates for Epstein zeta functions*, `arXiv:1511.06824v2` (*Q. J. Math.* 68, 2017). **Read §1 (pp. 1–3)**.
19. **Y. Lamzouri**, *Zeros of the Epstein zeta function to the right of the critical line*, `arXiv:1907.06387v2` (2019). **Read §1 (pp. 1–3)**.
20. **P. Ribeiro & S. Yakubovich**, *On the Epstein zeta function and the zeros of a class of Dirichlet series*, `arXiv:2112.10561v2` (*JMAA* 530, 2024). **Read §1 (pp. 1–5)**.
21. **A. Laurinčikas & R. Macaitienė**, *A New Joint Limit Theorem of Bohr–Jessen Type for Epstein Zeta-Functions*, *Symmetry* 17 (2025), 814. **Read §1 (pp. 1–4)**.
22. **Repository files read (read-only context):** `AGENTS.md`, `VERIFICATION_REQUESTS.md`, `experiments/LIT_REVIEW_2026-12/SIGMA_STAR_PRIOR_ART.md`, `experiments/LIT_REVIEW_2026-12/EPSTEIN_ZEROS.md`, headers/§1 of `experiments/PINCE/RESULT_PB2_B.md`, `RESULT_PB_B.md`, `RESULT_PB_ZNS.md`.

### Secondary / metadata-only sources consulted (not read in full text)
- **E. Bombieri & J. Mueller**, *On the zeros of certain Epstein zeta functions*, *Forum Math.* 20(2) (2008), 359–385 (DOI `10.1515/FORUM.2008.018`, Zbl `1155.11036`, MR `2395359`): verified via OpenAlex publisher abstract, Lee (`1204.6297` §1 p. 3), Bombieri–Ghosh (2011, *UMN* pp. 24, 35, 40), Strömbergsson–Södergren (`1305.1333` p. 3), and Righetti (`1506.05716` p. 1; `1601.05212` p. 2).
- **M. Righetti**, Ph.D. thesis, Univ. of Genoa (Feb. 2016): verified via Righetti's own citations in `1506.05716v2` (pp. 4–5).
- **R. Spira** (1966, 1968), **P. Borwein–G. Fee–R. Ferguson–A. van der Waall** (2007), **A. Terras** (1979), **Borwein et al.** (*Lattice Sums Then and Now*, 2013), **McPhedran** (`1602.06330`, `1610.07932`): verified via OpenAlex metadata, web summaries, and citations in Platt–Trudgian / Ribeiro–Yakubovich / Travěnec–Šamaj.

---

## 2. Task 1 — Detailed Comparison: Platt–Trudgian §2 vs. Article 1 (Lemmas 7–8, Bounds $B_1, B_2$)

**Question:** Does Platt–Trudgian's method (`arXiv:1507.01340v2`, §2, pp. 2–4) already cover Article 1's Lemma 8 (bounds $B_1, B_2$), or only the box idea?

**Answer:** **Only the box idea (plus torus dimension reduction by term majorization). Platt–Trudgian §2 does NOT cover Lemma 8 (in particular bound $B_2$), nor Lemma 7's infinite-series smooth-truncation reduction.**

| Aspect | Platt–Trudgian (`1507.01340v2`, §2, pp. 2–4) | Article 1 (`2612.charged-lattice-sums-zero-free`, §3, pp. 6–7) |
|---|---|---|
| **Object** | Finite Dirichlet polynomials $\zeta_N(s) = \sum_{n=1}^N n^{-s}$, $N \le 28$ (no tail). | Infinite series $Z_X(s) = \sum_{n\ge 1} a(n)n^{-s}$ with $|a(n)| \le r_3(n)$ ($\sigma > 3/2$). |
| **Right-end cutoff** | Borwein–Fee–Ferguson–van der Waall (2007, Th. 3.1): $\sigma \le 1.73$. | First-shell dominance (Lemma 6): $\sigma \ge 2.29, 2.363, 2.2065$. |
| **Bohr torus & dimension reduction** | $\theta_p = t\log p$; removes singly-occurring primes ($17,19,23$ for $N=28$) by triangle inequality AND removes $\{p,2p\}$ pairs ($11,22; 13,26$) via exact cosine rule $\sqrt{a^2+b^2+2ab\cos\theta_2}$ (giving a $\theta_2$-dependent slack $f(\sigma,\theta_2)$ on $\mathbb{T}^4$). | $\theta_p = t\log p$; keeps $M$-smooth $n \le N$ ($M=13, d=6$ for CsCl/ZnS; $n \le M=30, d=10$ for NaCl), drops **all** non-$M$-smooth terms $\le N$ into constant `slack`, plus 3D integral tail $\tau(\sigma_1, N)$ (Lemma 5). No $\theta$-dependent cosine-rule slack. |
| **Treatment of $\sigma \in [\sigma_1, \sigma_2]$** | Interval $\sigma$ directly inside box evaluation (16 subintervals covering $[1, 2-2^{-16}]$). | NaCl: interval $n^{-\sigma}$ (like PT). CsCl/ZnS (Lemma 7): midpoint $\sigma_m$ + MVT slack $E = \frac{\sigma_2-\sigma_1}{2}\sum_{n\in S}|a(n)|n^{-\sigma_1}\log n$. |
| **Lower bound on a box** | **Direct interval arithmetic** evaluation of $|\zeta''_{28}|$ over the box (SSE double-precision intervals + CRMLIB, §2.1–2.3), compared against interval $f(\sigma,\theta_2)$. | **Lemma 8:** $\max(B_1, B_2)$ where $B_1 = |F(c)| - \sum_{n\in S} |w_n|\langle K_n, h\rangle$ (1st-order centered Lipschitz) and $B_2 = \operatorname{Re}(e^{-i\phi}F(c)) - \sum_j |\operatorname{Re}(e^{-i\phi}\partial_j F(c))| h_j - \frac{1}{2}\sum_{n\in S}|w_n|\langle K_n, h\rangle^2$ (**2nd-order rotated Taylor bound**). |
| **Subdivision & verification** | Monolithic C++ stack subdividing all 4 $\theta_p$ simultaneously ($16$-way split); online verification. | Untrusted Rust binary-tree search (1 coordinate per split, proposing rational $\phi \approx \arg F(c)$) + independent python-flint/Arb checker verifying exact partition and $\max(B_1, B_2) > \text{slack}$ on every leaf. |

**Key technical point on Lemma 8 ($B_1$ vs. $B_2$):**
- Direct interval evaluation of $|\zeta''_{28}|$ in Platt–Trudgian has $O(h)$ overestimation with no inter-term derivative cancellation, qualitatively comparable to $B_1$ (though $B_1$ is explicitly centered at $c$ via $|e^{-ia}-e^{-ib}| \le |a-b|$). Thus for **NaCl** (which uses $B_1$ only and interval $\sigma$, Article 1 p. 7), the box bound is close in strength to Platt–Trudgian §2, extended to an infinite series with tail $\tau(\sigma_1, N)$.
- **Bound $B_2$ is NOT in Platt–Trudgian.** By projecting $F$ onto direction $e^{-i\phi}$ and evaluating the **summed** partial derivatives $\partial_j F(c)$ before taking absolute values, $B_2$ captures cancellation among terms $n \in S$ in the first derivative and reduces the remaining overestimation to $O(h^2)$ — which is standard in rigorous interval global optimization (centered / second-order Taylor enclosures), and was specifically required for CsCl and ZnS (Article 1, p. 7, "Smoothing").
- Consequently, **the falsification arm (*bras faux*) of §3 P-A does NOT trigger for Lemma 8 ($B_2$)**. However, Platt–Trudgian (2016) clearly established the overarching method of certifying zero-free half-planes of Dirichlet series via interval-arithmetic box coverings of a reduced Bohr torus, and **Article 1 §5 should cite Platt–Trudgian (2016)**.

---

## 3. Findings Ranked by Severity

### Major Findings

- **F1 (Major — Missing prior art on ternary Epstein zeta functions; scopes the weak-novelty claim).**
  `SIGMA_STAR_PRIOR_ART.md` (and Article 1 §5) completely missed **N. V. Proskurin (2011, 2015)** on the uncharged ternary Epstein zeta function $\zeta_3(s) = \sum_{n=1}^\infty r_3(n) n^{-s}$ of $x^2 + y^2 + z^2$ (the unsigned partner of $Z_{\text{NaCl}}$):
  - In *Zap. Nauchn. Sem. POMI* **392** (2011), **p. 160** (*J. Math. Sci.* **184**:6, 2012, 753–754), Proskurin reports 6,388 zeros of $\zeta_3(s)$ with $\operatorname{Re}\rho_n > 3/2$ in $0 \le \operatorname{Im} s \le 160{,}000$ ($N(3/2,T)/T \approx 0.04$) and explicitly states the largest real part found: **$\operatorname{Re}\rho_{43829} = 1.80122487\dots$** (an uncertified numerical lower bound $\sigma^*(\zeta_3) \ge 1.80122487\dots$).
  - In *Algebra i Analiz* **27**:2 (2015), pp. 1–19 (*St. Petersburg Math. J.* **27**:2, 2016, 177–189), Proskurin extends this to $0 \le \operatorname{Im} s \le 800{,}000$ and $3{,}900{,}000 \le \operatorname{Im} s \le 4{,}000{,}000$ (Figs. 1–2, pp. 8–9, showing zeros out to $\operatorname{Re} s \approx 1.8$) and notes (§1, p. 3) the absence of an Euler-product / $L$-function decomposition for ternary forms.
  - Additionally, **Strömbergsson–Södergren (`1305.1333v3`, Prop. 1, p. 2 & pp. 7–8)** give an exact equation for $\sigma_L$ for almost every (irrational) $n$-dimensional lattice $L \in X_n$ for all $n \ge 2$ (including $n = 3$).
  - **Impact:** Proskurin (2011) gives an uncertified lower bound (no certification, no upper bound) for an *uncharged* ternary Epstein zeta function. Thus the §2 table claim for **charged** 3D lattice sums (*"somme de réseau chargée en dimension 3"*) is **not refuted**, **but** the falsification arm of §3 P-B (*"une borne de $\sigma^*$ pour une fonction d'Epstein ternaire"*) is **already triggered** by Proskurin (2011). Future texts must cite Proskurin (2011, 2015) and never claim "first bound on $\sigma^*$ for a ternary Epstein zeta function"; the weak-novelty claim is specifically for **charged 3D lattice sums** (and for **certified** lower and upper bounds on $\sigma^*$ for rational 3D lattice sums).

- **F2 (Major — Factual misattribution of $\sigma^* = 2.3822861089\dots$ and Kershner's convex curves, §1.1 & §2 Row 6).**
  `SIGMA_STAR_PRIOR_ART.md` §1 item 1 writes of Righetti (`1506.05716`): *"Il donne une valeur exacte : $\sigma^* = 2,3822861089\dots$ pour une fonction de type Davenport–Heilbronn (thèse, p. 66). La méthode passe par les courbes convexes de Kershner et suppose des produits eulériens."* And §2 Row 6 writes: *"Bombieri–Mueller et Righetti le calculent pour des combinaisons de produits eulériens."*
  - **Correction against primary sources:**
    1. The exact value **$\sigma(\tau_-, 1) = 2.3822861089\dots$** was already proved and computed by **Bombieri–Ghosh (2011)** via **Theorem 7** (*UMN* **66**:2, §5.1, pp. 36–37) and **§6** (*UMN* pp. 40–42, specifically **p. 41**; *RMS* pp. 240–246), by solving $\sum_{p\equiv 2,3\pmod 5} \arctan(p^{-\sigma}) = \frac{\pi}{2} - |\theta|$ (using no convex-curve theory at all).
    2. What Righetti cites his thesis [31, p. 66] for in `1506.05716v2` (p. 4) is that the real parts of the zeros of $f(s,\tau_-)$ are **dense** in $[1, \sigma^*]$ up to $\sigma^* = 2.3822861089\dots$. In **Theorem 1.6** (p. 5, proof referencing thesis Th. 4.1.3), Righetti continues Bombieri–Ghosh Theorem 7 using **Kershner (1936, Theorems II–III)** on the inner border of sums of convex curves to prove **absence of zero-free gaps** in $[1, \sigma^*]$, not to compute $\sigma^*$.
    3. Moreover, Bombieri–Ghosh (*UMN* §5.1 p. 36 and §10 pp. 64–65) explicitly stress that their exact $\sigma^*$ method requires a linear combination of **exactly two** Euler products (so $c_1 L_1 + c_2 L_2 = 0$ reduces via $\log(L_1/L_2)$ to a prime sum where Kronecker's theorem applies). Row 6 of §2 should credit **Bombieri–Mueller (2008)** and **Bombieri–Ghosh (2011, Th. 7 & §6)** for exact $\sigma^*$ (for two-Euler-product combinations), not Righetti.

- **F3 (Major — Invalid deduction from Righetti Theorem 1.3 in §2 bottom + omitted clauses in §1.1).**
  `SIGMA_STAR_PRIOR_ART.md` §2 bottom states: *"D'après le Th. 1.3 de Righetti (Jessen–Tornehave), les parties réelles des zéros sont denses près de 1,855, mais rien ne garantit qu'elles le soient dans tout $[1,855 ; \sigma^*]$."* And §1 item 1 summarizes Theorem 1.3 as *"dans $\alpha < \sigma \le \sigma^*$, il n'y a qu'un nombre fini de bandes verticales sans zéro."*
  - **Correction against `1506.05716v2` §1, p. 2:**
    1. Theorem 1.3 applies to **any closed sub-strip $\alpha < \alpha_1 \le \sigma \le \sigma^*(L)$** (bounded away from $\alpha$ by $\alpha_1 > \alpha$), not necessarily the entire half-open interval $(\alpha, \sigma^*]$.
    2. Theorem 1.3 explicitly states there are finitely many zero-free vertical strips **and finitely many isolated vertical lines containing zeros**, and its second sentence reads: *"either $\sigma = \beta_0$ is an isolated vertical line as above or there exist $\sigma_1 \le \beta_0 \le \sigma_2$, with $\sigma_1 < \sigma_2$, such that the set $\{\beta \in [\sigma_1,\sigma_2] \mid \exists \gamma \in \mathbb{R}\text{ s.t. } L(\beta+i\gamma)=0\}$ is dense in $[\sigma_1,\sigma_2]$."*
    3. Because $Z_{\text{NaCl}}$ has no Euler product, Righetti's Theorems 1.4–1.5 (which exclude isolated vertical lines for orthogonal Euler products) do **not** apply. Therefore, **Theorem 1.3 alone does NOT prove density of zero real parts near $1.855$** (it allows an isolated line at $\sigma = 1.855$, as in Righetti's counterexample $(1/4 - 2^{-s})\zeta(s)$ on p. 4).
    4. Density in a neighborhood of $1.855$ is nevertheless true for NaCl, **not** by Theorem 1.3, but because PB2 certifies a **transverse** zero ($\det J \ne 0$ on the box at $\sigma = 1.855$, `RESULT_PB2_B.md` §1): by the Implicit Function Theorem, varying $\sigma$ in $(1.855-\delta, 1.855+\delta)$ produces a continuous family of zeros of Bohr-equivalent series, whence Bohr equivalence yields zeros of $Z_{\text{NaCl}}$ with real parts dense in $(1.855-\delta, 1.855+\delta)$.
    5. The overarching caution of the paragraph (*do not claim zeros fill $[1.855, \sigma^*]$*) is **correct**.

### Medium Findings

- **F4 (Medium — Overstatement of Platt–Trudgian similarity in §1.3 & §2 Row 4, plus inaccurate draft wording in §3 P-A).**
  1. Saying *"La méthode est la nôtre pour les bornes hautes ... et termes isolés retirés puis majorés"* (§1.3) and *"avec la même idée de retirer les termes isolés"* (§2 Row 4) blurs two genuine differences documented in Section 2 above: (a) Platt–Trudgian (`1507.01340v2` p. 3) deal with finite sums (no tail) and eliminate singly-occurring primes + $\{p,2p\}$ pairs via a $\theta_2$-dependent cosine-rule slack, whereas Article 1 Lemma 7 drops all non-$M$-smooth terms $\le N$ + 3D integral tail $\tau(\sigma_1, N)$ + midpoint-$\sigma_m$ MVT slack $E$; (b) Platt–Trudgian use direct interval evaluation, whereas Article 1 Lemma 8 adds the second-order rotated Taylor bound $B_2$ (crucial for CsCl and ZnS) and separates search from verification.
  2. In §3 P-A, the proposed sentence *"Torus boxes checked in interval arithmetic were used by Platt and Trudgian to certify zero-free half-planes of partial sums of $\zeta$; our Theorem 1 applies the same idea to series without Euler product"* is misleading: **partial sums $\zeta_N(s)$ do not have an Euler product either**. It should contrast *"finite partial sums of $\zeta$"* with *"infinite Dirichlet series (with an explicit tail bound and a second-order box bound)"*.

### Minor Findings (Citation & Precision Fixes)

- **F5 (Minor — "Righetti Th. B" citation gap, §0 & §2 Row 3).**
  `SIGMA_STAR_PRIOR_ART.md` cites "Righetti Th. B" in §0 and §2 Row 3, while §1 only lists `arXiv:1506.05716`. Theorem B does **not** appear in `1506.05716`; it appears in **Righetti, `arXiv:1601.05212v3` (p. 2)** (*On Bohr's equivalence theorem*), where Righetti himself labels it **"Theorem B (Bohr)"** and attributes it to Bohr (1918, *Math. Ann.* 79, Satz 3–4).
- **F6 (Minor — Source precision in §1.1, §1.2, §1.3, §2 Row 2 & Row 3).**
  - §1.1: Titchmarsh §9.41 cited by Righetti (`1506.05716` p. 1, [37]) is *The theory of functions* (1975), not *The theory of the Riemann zeta-function* ([38]).
  - §1.2: Strömbergsson–Södergren Lemma 1 (`1305.1333v3` p. 6) requires $\mathbb{Q}$-linear independence of the *differences* $\lambda_j - \lambda_1$ ($j \ge 2$) applied to the primitive-vector series $\sum_{v\in L_b}|v|^{-2s}$ (with positive unit coefficients), not to the raw exponents of $E_n(L,s)$.
  - §1.3: The bounds $1.85$ (Spira 1966, Thm. 1) and $1.73$ (Borwein–Fee–Ferguson–van der Waall 2007, Thm. 3.1) apply specifically to partial sums $\zeta_N(s)$ (as stated in Platt–Trudgian p. 2 §2.2). Also, in §2 Row 3, Spira (1968, *Duke Math. J.* 35, Thm. 3, cited via Platt–Trudgian p. 2) is specifically the step "one zero $\Rightarrow$ infinitely many zeros"; the classical source for "zero of a twisted series $\Rightarrow$ zeros of the original series" is Bohr (1918) + Davenport–Heilbronn (1936).
  - §2 Row 2: Article 1 Theorem 1 states closed zero-free half-planes $\operatorname{Re} s \ge 2.24, 2.310, 2.200$ (hence $\sigma^* \le 2.24$, and strictly $< 2.24$ by the strictly positive torus margins in Table 1).
  - §1 "Non lus": Bombieri–Ghosh (2011), Sepulcre–Vidal (`1805.02041`), and Lee (`1204.6297` / *Forum Math.* 26, 2014) have now been read in this verification; none treats 3D/ternary or charged lattice sums. (Sepulcre–Vidal `1805.02041` §3 Thm. 5 p. 5 confirms §2 Row 3; its §4 requires $\mathbb{Q}$-linearly independent exponents.)

---

## 4. Statement-by-Statement Audit of Sections 1–2

| Location in `SIGMA_STAR_PRIOR_ART.md` | Claim | Status against sources | Reference (page / section) |
|---|---|---|---|
| §1.1 (Righetti `1506.05716`) | Defines $\sigma^*$, finite by Titchmarsh §9.41 | **Confirmed** (Titchmarsh *Theory of Functions*) | `1506.05716v2` §1 p. 1, ref. [37] |
| §1.1 (Righetti Th. 1.3) | Finitely many zero-free strips in $\alpha < \sigma \le \sigma^*$ | **Imprecise (F3):** requires $\alpha < \alpha_1 \le \sigma \le \sigma^*$ and also allows finitely many isolated zero lines | `1506.05716v2` §1 p. 2, Thm. 1.3 |
| §1.1 (Righetti Th. 1.1–1.2) | Linear combinations with zero-free strips below $\sigma^*$; not always dense in $[1,\sigma^*]$ | **Confirmed** | `1506.05716v2` §1 pp. 1–2, Thms. 1.1–1.2; §6 pp. 20–22 |
| §1.1 (Righetti exact $\sigma^*$) | Gives exact $\sigma^* = 2.3822861089\dots$ (thesis p. 66) via Kershner's convex curves | **Incorrect attribution (F2):** value is from Bombieri–Ghosh (2011, Th. 7 & §6); Righetti uses Kershner for *density* in $[1,\sigma^*]$ | BG2011 *UMN* §5.1 pp. 36–37, §6 p. 41; `1506.05716v2` §1 pp. 4–5, Thm. 1.6 |
| §1.2 (Strömbergsson–Södergren) | $\mathbb{Q}$-indep. exponents $\Rightarrow$ dominance root (Lemma 1); fails for rational $L$ (Rem. 3); "not an easy task"; cites Bombieri–Mueller for rational binary forms | **Confirmed** (minor note F6: differences $\lambda_j - \lambda_1$ on primitive vectors) | `1305.1333v3` §1 pp. 2–3; §2 Lemma 1 p. 6, Rem. 1 p. 6, Rem. 3 p. 8 |
| §1.3 (Platt–Trudgian) | $\zeta_N(s) \ne 0$ for $\sigma > 1$, $N \in \{10,\dots,18,20,21,28\}$ | **Confirmed** | `1507.01340v2` §1 p. 2 eq. (1), Thm. 1.1 |
| §1.3 (Platt–Trudgian method) | "La méthode est la nôtre ... termes isolés retirés puis majorés" | **Overstated (F4):** box/torus idea matches, but Lemma 8 ($B_2$), infinite tail, $M$-smooth truncation & checker split are not in PT | `1507.01340v2` §2.1–2.3 pp. 2–4 vs. Article 1 §3 pp. 6–7 |
| §1.3 (Spira & Borwein et al.) | Spira (1966, 1968): 1 zero $\Rightarrow \infty$ zeros; $\operatorname{Re} s < 1.85$; Borwein et al. (2007): $1.73$ | **Confirmed** (as cited in PT for $\zeta_N$) | `1507.01340v2` §1 p. 2, §2.2 p. 2 |
| §1.4 (McPhedran `1601.01724`) | 2D rectangular Potter–Titchmarsh zeros; no 3D, no charged, no $\sigma^*$ outside critical strip | **Confirmed** (also checked sequels `1602.06330`, `1610.07932`) | `1601.01724v1` §§I–IV pp. 1–16 |
| §1.5 (Article 1 §5) | No certified half-plane beyond dominance found; does not cite PT, Spira, or Righetti `1506.05716` | **Confirmed** (also misses Proskurin 2011, 2015) | Article 1 §5 pp. 10–11, Refs. pp. 12–13 |
| §2 Row 1 (lower bounds $\sigma^*$) | New in weak sense for charged 3D lattice sums | **Confirmed with qualification (F1):** uncharged ternary $\zeta_3$ has uncertified $\sigma^*(\zeta_3) \ge 1.80122487\dots$ in Proskurin (2011) | Proskurin (2011, p. 160); §0 values checked against `RESULT_PB2_B.md`, `RESULT_PB_B.md`, `RESULT_PB_ZNS.md` |
| §2 Row 2 (upper bounds $\sigma^*$) | New in weak sense for these sums | **Confirmed** (no earlier upper bound beyond dominance found even for $\zeta_3$) | Article 1 Thm. 1 p. 3, Table 1 p. 3 |
| §2 Row 3 (lower method) | Classical (Bohr 1918; Spira 1968 Th. 3; Righetti Th. B; Sepulcre–Vidal) | **Confirmed** (citation notes F5–F6: Righetti Th. B is in `1601.05212` p. 2; Sepulcre–Vidal `1805.02041` Thm. 5 p. 5) | `1601.05212v3` p. 2; `1805.02041v1` p. 5; BG2011 §1.2 pp. 17–18 |
| §2 Row 4 (upper method) | Classical (Platt–Trudgian 2016); Article 1 should cite PT | **Confirmed on citation, corrected on scope (F4):** PT covers box idea only, not Lemma 8 ($B_2$) or Lemma 7 tail | `1507.01340v2` §2 pp. 2–4; Article 1 Lemmas 7–8 pp. 6–7 |
| §2 Row 5 (Krawczyk 2D) | Standard tool; combination on twisted Dirichlet series possibly new (weak sense) | **Confirmed (weak sense)** | arXiv & OpenAlex searches (Section 5) |
| §2 Row 6 (exact $\sigma^*$) | Computed by BM & Righetti for combinations of Euler products; out of reach here | **Attribution fixed (F2), obstruction confirmed:** BM (2008) & BG (2011 Th. 7), specifically for **two** Euler products | BG2011 *UMN* §5.1 p. 36, §10 pp. 64–65; Lee `1204.6297` p. 3 |
| §2 Bottom paragraph | Density near $1.855$ by Righetti Th. 1.3; no guarantee on all of $[1.855, \sigma^*]$ | **Warning confirmed, intermediate citation wrong (F3):** Th. 1.3 allows an isolated line; density near $1.855$ comes from PB2 transversality ($\det J \ne 0$) | `1506.05716v2` Thm. 1.3 p. 2, Rem. p. 4; `RESULT_PB2_B.md` §1 |

---

## 5. Task 4 — Attempt to Refute Weak Novelty of the Values

To try to refute the claim that the $\sigma^*$ bounds for NaCl ($[1.855, 2.24]$), CsCl ($[2.10, 2.310]$), and ZnS ($[1.93, 2.200]$) are new in the weak sense, we performed systematic searches across:
- **arXiv API** (`export.arxiv.org`): queries combining `"Epstein zeta"`, `"zero-free"`, `"ternary"`, `"Madelung"`, `"charged lattice"`, `"zeros"`, `"Krawczyk"`, `"Dirichlet"`, `"McPhedran"`, `"Sepulcre"`.
- **OpenAlex REST API** (`api.openalex.org`): direct searches for ternary Epstein zeros, alternating/inhomogeneous Epstein zeros, Madelung zeta zeros, charged lattice zeros, Fomenko, Proskurin, Krawczyk + Dirichlet series, torus + interval arithmetic + Dirichlet series; plus full citation-network traversal of Bombieri–Mueller (2008, 14 citing works), Strömbergsson–Södergren (2018, 6 citing works), Righetti (2017, 4 citing works), Platt–Trudgian (2016, 6 citing works), and Proskurin (2011/2015).
- **Web searches** (including `zbmath.org`-targeted queries and Russian-literature queries on `mathnet.ru`): Bombieri–Mueller (2008), Bombieri–Ghosh (2011), Proskurin (2011–2016), McPhedran (*Zeros of Lattice Sums* 1–3), Travěnec–Šamaj (2022), Robles-Navarro–Schwerdtfeger (2026), Burrows–Cooper–Schwerdtfeger (2022), Buchheit–Busse–Gutendorf (2026), Steuding (2007), Terras (1979), Gonek–Lee (2017), Lamzouri (2019), Ribeiro–Yakubovich (2024), *Lattice Sums Then and Now* (2013).

**Outcome of refutation attempt:**
- **For *uncharged* ternary Epstein zeta functions:** **Refuted** for uncertified lower bounds — Proskurin (2011, p. 160) already published $\sigma^*(\zeta_3) \ge 1.80122487\dots$ (and Strömbergsson–Södergren 2018 Prop. 1 solved generic irrational 3D lattices).
- **For *charged* 3D lattice sums / Madelung-type series (NaCl, CsCl, ZnS):** **Not refuted.** Every paper we located on Madelung / alternating 3D lattice sums (Crandall 1999; Borwein–Borwein–Shail–Zucker 1998; *Lattice Sums Then and Now* 2013; Burrows–Cooper–Schwerdtfeger 2022; Buchheit–Busse–Gutendorf 2026; Robles-Navarro–Schwerdtfeger 2026) studies convergence, analytic continuation, special values, or trivial zeros, not zeros in $\operatorname{Re} s > 3/2$ or bounds on $\sigma^*$. Every paper we located on non-trivial zeros of Epstein zeta functions in $\operatorname{Re} s > n/2$ (Davenport–Heilbronn 1936; Bombieri–Mueller 2008; Lee 2014; Gonek–Lee 2017; Lamzouri 2019) treats binary forms ($n=2$), except Strömbergsson–Södergren (2018, random/irrational $L$) and Proskurin (2011/2015, uncharged $\zeta_3$, uncertified lower bound only).
- **Verdict on Task 4:** The weak-novelty claim for the numerical bounds on $\sigma^*(\text{NaCl})$, $\sigma^*(\text{CsCl})$, and $\sigma^*(\text{ZnS})$ **survives** our refutation attempt, provided it is explicitly restricted to **charged 3D lattice sums** (and Proskurin 2011/2015 is acknowledged for uncharged $\zeta_3$).

---

## 6. What I Did Not Verify

1. **Bombieri–Mueller (2008), *Forum Math.* 20(2), 359–385** — full PDF is behind De Gruyter's paywall (no open-access copy found). Its scope ($n=2$, binary quadratic forms of class number $2$, $D=-20$, $Q_1 = m^2+5n^2$ and $Q_2 = 2m^2+2mn+3n^2$) was verified from its publisher abstract and four citing primary papers (Bombieri–Ghosh 2011, Lee 2014, Strömbergsson–Södergren 2018, Righetti 2016/2017), but exact numerical values of $\sigma(Q_1), \sigma(Q_2)$ and internal page/theorem numbers in the 2008 paper were not read directly.
2. **M. Righetti's Ph.D. thesis** (Università di Genova, Feb. 2016, chap. 4 / p. 66) — full PDF not publicly retrievable via IRIS UniGe; verified only via Righetti's citations to it in `arXiv:1506.05716v2` (pp. 4–5).
3. **zbMATH and MathSciNet direct database queries** — `zbmath.org` returned HTTP 403 to automated requests, and MathSciNet requires a subscription. Database coverage was approximated via OpenAlex, arXiv API, Math-Net.Ru, and web search; therefore novelty remains **weak sense only** (cannot rule out unindexed journal-only or older non-digitized papers).
4. **English translation page numbers of Russian papers** — Bombieri–Ghosh (2011) and Proskurin (2011, 2015) were read in their **Russian originals** on Math-Net.Ru (*UMN* 66:2, *Zap. Nauchn. Sem. POMI* 392, *Algebra i Analiz* 27:2); the English journal PDFs (*RMS* 66:2, *J. Math. Sci.* 184:6, *St. Petersburg Math. J.* 27:2) were paywalled or returned HTTP 403.
5. **Full texts of older / paywalled background papers** — Spira (*Math. Comp.* 1966, *Duke Math. J.* 1968, *Math. Comp.* 1968), Borwein–Fee–Ferguson–van der Waall (*Exp. Math.* 2007), Terras (*Illinois J. Math.* 1979), Fomenko (*Zap. Nauchn. Sem. POMI* 286, 371), and the monograph *Lattice Sums Then and Now* (2013) were blocked by HTTP 403 / JS gates / paywalls and checked only via OpenAlex metadata, web summaries, and citing papers.
6. **Numerical computations** — per the VR-29 brief ("reading and web search only, no heavy computation"), none of the numerical bounds in §0 or Article 1 were recomputed here (covered by separate VRs, e.g. VR-09, VR-23–VR-28).
