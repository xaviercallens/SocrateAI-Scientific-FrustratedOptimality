# Cross-Model Independent Verification Report (`v2-t691-f41`)

- **Audited checkout:** `/mnt/data/xdev-cache/agora-wt/agy/SocrateAI-Scientific-FrustratedOptimality/v2-t691-f41`
- **Audited commit:** `0f21b88` (`0f21b88` on branch `agora/agy/v2-t691-f41`, `HEAD == main`)
- **Verifier model family:** Google Gemini Carbon (High) — distinct family from producer (Claude Sonnet 5.5)
- **Verification artifacts directory:** `verify_v2c/`
  - Scripts: `verify_v2c/verify_part_a.py`, `verify_v2c/verify_part_b.py`, `verify_v2c/verify_part_b_replay_and_mutants.py`
  - Raw outputs: `verify_v2c/part_a_output.txt`, `verify_v2c/part_a_results.json`, `verify_v2c/part_b_output.txt`, `verify_v2c/part_b_results.json`, `verify_v2c/part_b_replay_and_mutants_output.txt`
- **Resource & isolation compliance:** All computations executed under `taskset -c 4 nice -n 19` with `-I`; no Lean/Lake command, lockfile, or `run.sh` invoked; zero files outside `verify_v2c/` modified (`git status --short` shows `?? verify_v2c/` only).

---

## Part A — `experiments/T691_codes/` (`n = 24` Doubly Even Self-Dual Binary Codes)

**Audited files:** `experiments/T691_codes/README.md` (lines 1–6), `experiments/T691_codes/t691b_n24.py` (lines 1–225), `experiments/T691_codes/t691b_n24_output.txt` (lines 1–22).

### A.1 Mass Formula and Mean $A_4$

1. **Labelled count and mass formula (`experiments/T691_codes/README.md:5`, `experiments/T691_codes/t691b_n24.py:9-11,206-207,213`):**
   - **Correctly stated and applied at $n = 24$** (and at $n = 8, 16$).
   - *Derivation:* Doubly even self-dual (Type II) binary codes of length $n$ exist if and only if $8 \mid n$ ($n \ge 8$; Gleason 1970). Every such code contains $\mathbf{1} = (1,\dots,1)$. On the $(n-2)$-dimensional symplectic quotient $V_1 = \mathbf{1}^\perp / \langle \mathbf{1} \rangle$, the map $q(\bar v) = \operatorname{wt}(v)/2 \bmod 2$ is well-defined and is a non-degenerate quadratic form over $\mathbb{F}_2$ associated with the dot-product bilinear form $B(\bar u, \bar v) = u \cdot v \bmod 2$. When $8 \mid n$, $(V_1, q)$ has Arf invariant $0$ (hyperbolic type $O^+(2d, \mathbb{F}_2)$ with $d = n/2 - 1$). The number of maximal totally singular ($d$-dimensional) subspaces of $O^+(2d, \mathbb{F}_2)$ is
     $$N_n = \prod_{i=0}^{d-1} (2^i + 1) = \prod_{i=0}^{n/2 - 2} (2^i + 1)$$
     (note that at $i = 0$, $2^0 + 1 = 2$, matching the alternative form $2 \prod_{i=1}^{n/2-2}(2^i + 1)$ in Pless–Sloane 1975 and MacWilliams–Sloane 1977, Ch. 19).
   - Over $\mathbb{F}_2$, the only nonzero scalar is $1$, so the full linear Hamming-weight-preserving isometry group of $\mathbb{F}_2^n$ is the coordinate permutation group $S_n$. By Orbit–Stabiliser, each equivalence class $[C]$ has exact orbit size $n! / |\operatorname{Aut}(C)|$ in the set $\mathcal{X}_n$ of labelled Type II codes, giving
     $$\sum_{[C]} \frac{24!}{|\operatorname{Aut}(C)|} = \prod_{i=0}^{10} (2^i + 1) = 171\,634\,285\,407\,048\,750.$$
   - In `t691b_n24.py:206-207`, `range(0, n // 2 - 1)` for `n = 24` iterates `i = 0, ..., 10`, evaluating `171634285407048750` in exact integer/rational (`Fraction`) arithmetic.
   - *Minor scope note (`README.md:2`):* Line 2 states the general formula for "codes of length n" without mentioning the domain restriction $8 \mid n$ ($n \ge 8$).

2. **Mean number of weight-4 words (`experiments/T691_codes/README.md:2,5`, `experiments/T691_codes/t691b_n24.py:12,219-221`):**
   - **Correct.** Any fixed weight-4 word $w \in \mathbb{F}_2^n$ ($8 \mid n, n \ge 8$) projects to a nonzero singular vector $\bar w \in V_1$; the Type II codes containing $w$ correspond bijectively to maximal singular subspaces of $\bar w^\perp / \langle \bar w \rangle \cong O^+(2(d-1), \mathbb{F}_2)$, of which there are $\prod_{i=0}^{n/2-3}(2^i + 1)$. Double-counting pairs $(w, C)$ with $\operatorname{wt}(w) = 4$ and $w \in C$ yields
     $$\mathbb{E}[A_4] = \frac{\binom{n}{4} \prod_{i=0}^{n/2-3}(2^i+1)}{\prod_{i=0}^{n/2-2}(2^i+1)} = \frac{\binom{n}{4}}{2^{n/2-2} + 1}.$$
   - For $n = 24$: $\binom{24}{4} = 10\,626$ and $2^{10} + 1 = 1025$ ($\gcd(10626, 1025) = 1$), so $\mathbb{E}[A_4] = \frac{10626}{1025}$ exactly. (Our independent script also verified the analogous weight-8 moment $\mathbb{E}[A_8] = \binom{24}{8}/1025 = \frac{735471}{1025}$ across the 9 classes.)

### A.2 Exactness of the Stabiliser-Chain Automorphism Search

We audited `aut_order(words)` (`experiments/T691_codes/t691b_n24.py:129-191`) line by line for any mechanism that could over-count or under-count $|\operatorname{Aut}(C)|$:

- **Cannot over-count (zero false positives in `extend`):**
  - At step `b` (`0 <= b < 24`, lines 183–190), `fixed` is `{0: 0, ..., b-1: b-1}`, and line 186 skips `j in fixed.values()` (`0 <= j < b`). Thus `trial` maps `{0, ..., b}` injectively to `{0, ..., b-1, j}`.
  - In `rec(k, dommask, imgmask)` (lines 164–179), `order` is a permutation of `{0, ..., 23}` and line 174 enforces `not (imgmask >> j & 1)`, so at leaf `k == n` (line 165), `img` is guaranteed to be a bijection $\pi \in S_{24}$ extending `trial`.
  - Lines 166–171 check $\pi(b_{\text{vec}}) \in S$ for all 12 linearly independent rows of `basis` (constructed by GF(2) echelon reduction at lines 134–138). Since $\pi$ is a bijection on coordinates, the induced $\mathbb{F}_2$-linear map is invertible on $\mathbb{F}_2^{24}$, so $\pi(\text{basis}) \subseteq C \iff \pi(C) = C \iff \pi \in \operatorname{Aut}(C)$.
  - Hence `extend(trial) is not None` implies $j \in \operatorname{Orb}_{G^{(b)}}(b)$ where $G^{(b)} = \operatorname{Stab}_{\operatorname{Aut}(C)}(0, \dots, b-1)$.

- **Cannot under-count (zero false negatives in pruning or orbit loop):**
  - For $j < b$, any $\pi \in G^{(b)}$ fixes $j$ and is injective, so $\pi(b) \neq j$; skipping `j in fixed.values()` at line 186 drops no orbit points. For $j = b$, $\operatorname{id} \in G^{(b)}$ witnesses `orbit >= 1`.
  - **Pruning 1 (`deg[c] == deg[j]`, lines 160, 174):** Every $\pi \in \operatorname{Aut}(C)$ permutes the minimum-weight codeword set `mins` bijectively, so the minimum-weight incidence degree of coordinate $c$ equals that of $\pi(c)$. Strictly necessary.
  - **Pruning 2 (`consistent(img, dommask, imgmask)`, lines 142–153):** If $\pi \in \operatorname{Aut}(C)$ extends the partial bijection `img` on domain $D$ with image $I = \pi(D)$, then for every $w \in \text{mins}$, $m = \pi(w) \in \text{mins}$, and by bijectivity of $\pi$, $\pi(\operatorname{supp}(w) \cap D) = \pi(\operatorname{supp}(w)) \cap \pi(D) = \operatorname{supp}(m) \cap I$. Bitwise (`low = part & -part; i = low.bit_length() - 1`), `im` equals `m & imgmask` for $m = \pi(w) \in \text{mins}$, so `im in keys` MUST hold. Also `dommask | 1 << c` and `imgmask | 1 << j` are passed by value, and `consistent` only reads `img[i]` for bits set in `dommask_arg`, so backtracking state is never corrupted. Strictly necessary.
  - By Orbit–Stabiliser on the pointwise stabiliser chain $\operatorname{Aut}(C) = G^{(0)} \ge G^{(1)} \ge \dots \ge G^{(24)} = \{1\}$, $\prod_{b=0}^{23} [G^{(b)} : G^{(b+1)}] = |\operatorname{Aut}(C)|$ is **exact**.

- *Defensive-coding note (`t691b_n24.py:95-101,155-161`):* Not triggered in `main()`, where `words = span(basis)` guarantees subspace closure and `aut_order` passes injective `trial` dicts: standalone `check_code(words)` checks cardinality `4096`, uniqueness, and weights $\equiv 0 \pmod 4$ without explicitly checking XOR closure (a 4096-element doubly-even linear subspace is automatically self-dual, since $4 \mid \operatorname{wt}(u \oplus v) \implies 2 \mid \operatorname{wt}(u \wedge v)$), and standalone `extend(fixed)` does not guard against a caller passing a non-injective `fixed` dict.

### A.3 Independent Construction, Independent $|\operatorname{Aut}|$ Computation, and Literature Comparison

In `verify_v2c/verify_part_a.py` (raw output `verify_v2c/part_a_output.txt`, structured data `verify_v2c/part_a_results.json`), we verified all nine classes **without sharing any code or algorithm with `t691b_n24.py`**:

1. **Explicit algebraic / glue construction (zero random sampling):** We built all 9 doubly even self-dual $[24, 12]$ codes directly from their Pless–Sloane (1975) / Conway–Pless (1980) generator matrices (extended cyclic $QR_{23}$ divisor $g(x) = x^{11}+x^9+x^7+x^6+x^5+x+1$ for Golay $g_{24}$; $\mathbb{F}_4$-hexacode glue on $d_4^6$; $\mathbb{F}_4$-glue on $d_6^4$; glue generators on $d_8^3$, $d_{10} \oplus e_7^2$, $d_{12}^2$, $e_8 \oplus d_{16}^+$, $e_8^3$, and $d_{24}^+$) and verified $\operatorname{rank}_{\mathbb{F}_2}(G) = 12$, $G G^T = 0 \pmod 2$, and doubly-even weights directly.
2. **Independent $|\operatorname{Aut}(C)|$ algorithm (1-WL Bipartite Partition Refinement + McKay Reference Leaf + Incremental Schreier–Sims BSGS):** We represented each code as the bipartite incidence graph between the 24 coordinates and a minimal rank-12 union of weight shells ($W_8$ for $g_{24}$; $W_4$ for $e_8^3$; $W_4 \cup W_{12}$ for $d_{24}^+$, since $\dim\langle W_4 \cup W_8\rangle = 11$ for $d_{24}^+$; $W_4 \cup W_8$ for the remaining six codes), refined equitable colorings via 1-Weisfeiler–Leman, and built a full Schreier–Sims strong generating set with verified permutation generators and Schreier-generator closure (~20.1 s total across all 9 codes, vs 19 min in `t691b_n24.py`).
3. **Literature comparison — Pless & Sloane (1975, *J. Combin. Theory Ser. A* 18, 313–335, Table VI) and Conway & Pless (1980, *J. Combin. Theory Ser. A* 28, 26–53):** **9/9 matched identically**, together with the exact mass sum and weighted mean $A_4$:

| Pless–Sloane (1975) | Conway–Pless / Glue Name | $A_4$ | $A_8$ | $W_4$ Comp. | Literature $|\operatorname{Aut}(C)|$ Formula | Literature / Our WL+BSGS $|\operatorname{Aut}(C)|$ | `t691b_n24_output.txt` | Orbit Mass $24!/|\operatorname{Aut}(C)|$ |
|---|---|---:|---:|---|---|---:|---|---:|
| $G_{24}$ | $g_{24}$ (extended Golay) | 0 | 759 | $1^{24}$ | $|M_{24}| = 24\cdot 23\cdot 22\cdot 21\cdot 20\cdot 48$ | `244823040` | matched (line 10) | `2534272925184000` |
| $F_{24}$ | $(d_4^6)^+$ (hexacode glue) | 6 | 735 | $4^6$ | $4^6 \cdot (3 \cdot 6!)$ | `8847360` | matched (line 11) | `70128083601576000` |
| $E_{24}$ | $(d_6^4)^+$ | 12 | 711 | $6^4$ | $(2^2 \cdot 3!)^4 \cdot 4! = 24^5$ | `7962624` | matched (line 12) | `77920092890640000` |
| $D_{24}$ | $(d_8^3)^+$ | 18 | 687 | $8^3$ | $(2^3 \cdot 4!)^3 \cdot 3!$ | `42467328` | matched (line 13) | `14610017416995000` |
| $C_{24}$ | $(d_{10} e_7^2)^+$ | 24 | 663 | $7,7,10$ | $(2^5 \cdot 5!) \cdot 168^2$ | `108380160` | matched (line 14) | `5724741518496000` |
| $B_{24}$ | $(d_{12}^2)^+$ | 30 | 639 | $12^2$ | $(2^5 \cdot 6!)^2 \cdot 2$ | `1061683200` | matched (line 15) | `584400696679800` |
| $E_8 \oplus B_{16}$ | $e_8 \oplus d_{16}^+$ | 42 | 591 | $8,16$ | $(2^7 \cdot 8!) \cdot 1344$ | `6936330240` | matched (line 16) | `89449086226500` |
| $E_8^3$ | $e_8^3$ | 42 | 591 | $8^3$ | $1344^3 \cdot 3!$ | `14566293504` | matched (line 17) | `42594802965000` |
| $A_{24}$ | $d_{24}^+$ | 66 | 495 | $24$ | $2^{11} \cdot 12!$ | `980995276800` | matched (line 18) | `632468286450` |

- **Mass sum:** $\sum_{k=1}^9 24!/|\operatorname{Aut}(C_k)| = 171\,634\,285\,407\,048\,750 = \prod_{i=0}^{10}(2^i+1)$ (**exact**).
- **Weighted mean $A_4$:** $\frac{1823785916735300017500}{171634285407048750} = \frac{10626}{1025} = \frac{\binom{24}{4}}{2^{10}+1}$ (**exact**).
- **Disclosed deficit check (`README.md:6`):** $\text{mass}(E_8 \oplus B_{16}) + \text{mass}(A_{24}) = 89\,449\,086\,226\,500 + 632\,468\,286\,450 = 90\,081\,554\,512\,950$, matching the producer's disclosed deficit in `README.md:6` to the last digit (Draw 0 hit $E_8^3$, so before adding hypergraph component sizes, $E_8 \oplus B_{16}$ merged into $E_8^3$ while $A_{24}$ went unsampled under uniform growth).
- **Sampling replay & explicit $S_{24}$ isomorphism:** Replaying `t691b_n24.py` with `seed = 1, draws = 1500` reproduced lines 1–9 of `t691b_n24_output.txt` verbatim, and our 1-WL solver constructed an explicit coordinate permutation $\pi \in S_{24}$ mapping each of the 9 sampled representatives onto the corresponding Pless–Sloane code above.
  - *Reproducibility note (`t691b_n24.py:196`, `t691b_n24_output.txt:8-9`, `README.md:5`):* `t691b_n24.py:196` defaults to `draws = 3000` (where the second-half tetrad phase starts at `draw 3000`, printing `draw 3002` and `draw 3007`), whereas `t691b_n24_output.txt` was produced with `python3 -I t691b_n24.py 1 1500` (tetrad phase starting at `draw 1500`, printing `draw 1501 (p_tetrad=0.6)` and `draw 1510 (p_tetrad=0.9)`). Neither `README.md` nor `t691b_n24_output.txt` records the `1 1500` arguments (both parameter choices converge to the same 9 classes and pass).

### A.4 Invariant Collisions, Class Splitting, and Detection by the Mass Identity

1. **Could one isomorphism class be split?**
   - **No.** `invariant(words)` (`t691b_n24.py:104-126`) computes `(tuple(wd), tuple(prof), tuple(sorted(comp.values())))`: the Hamming weight enumerator, sorted coordinate-degree multisets of weight-4 and weight-8 words, and sorted connected-component sizes of the weight-4 hypergraph. Every component is strictly invariant under coordinate permutations $\pi \in S_n$ (and the union-find at lines 116–125 always queries `find(i)` for every $i$ at the end and sorts component sizes, so codeword iteration order has zero effect). Thus isomorphic codes always receive identical keys and a class can **never** be split.
2. **Could two non-isomorphic codes share the script's invariant?**
   - **In general (at larger lengths $n$): Yes.** `invariant` is not a universal complete invariant of Type II codes. For example, at $n = 32$, the non-isomorphic extremal Type II $[32, 16, 8]$ codes $RM(2,5)$ and $QR_{32}$ (Conway–Pless 1980) both have $A_4 = 0$, identical Gleason weight enumerators ($A_8 = 620$), empty weight-4 hypergraphs ($1^{32}$), and — because both have transitive automorphism groups — identical uniform weight-8 coordinate degrees ($620 \times 8 / 32 = 155$). Even at $n = 24$, without the third tuple element (`comp`), $E_8^3$ and $E_8 \oplus D_{16}^+$ both have $A_4 = 42$, $A_8 = 591$, uniform weight-4 degree $7$, and uniform weight-8 degree $197$.
   - **At $n = 24$ with `comp` included: No.** The 9 isomorphism classes take 9 distinct values of `invariant` (in particular, $E_8^3$ has `comp = (8, 8, 8)` while $E_8 \oplus D_{16}^+$ has `comp = (8, 16)`).
3. **Would the mass identity detect it?**
   - **Merging or missing classes: Yes, unconditionally.** Because `invariant` cannot split any class, each entry in `reps` stores one genuine Type II code representing a *distinct* true isomorphism class $[C_t]$, and `aut_order` computes its exact true orbit mass $m_t = n! / |\operatorname{Aut}(C_t)| > 0$. Therefore $\text{mass} = \sum_{B \in \text{reps}} m_{t(B)} \le N_n$, with equality $\text{mass} = N_n$ **if and only if** every true isomorphism class is present and unmerged. Any collision of two non-isomorphic codes under `invariant` omits at least one positive orbit mass $m_t$, causing a strict deficit $\text{mass} < N_n$.
   - *(Hypothetical buggy non-$S_n$-invariant splitting):* If an invariant had an implementation bug breaking $S_n$-invariance so that a class were split (counted multiple times), a pure split with no missing class would give $\text{mass} > N_n$ (detected), whereas a simultaneous split + omission could theoretically cancel only if a duplicated mass equalled a sum of omitted masses. (Even on that hypothetical point, `verify_part_a.py` tested all $2^9 = 512$ subset sums of the 9 true orbit masses at $n = 24$ and found **0** subset-sum collisions, though a $k$-way split with $k \ge 3$ is excluded a priori by $S_{24}$-invariance rather than subset sums.)

---

## Part B — `experiments/F41_diamond_dominance/` (Diamond Zeta Dominance Half-Plane)

**Audited files:** `experiments/F41_diamond_dominance/PREREG.md` (lines 1–9), `experiments/F41_diamond_dominance/RESULT.md` (lines 1–6), `experiments/F41_diamond_dominance/E1/dom_diamond.py` (lines 1–57), `experiments/F41_diamond_dominance/E1/run_output.txt` (lines 1–8), `experiments/F41_diamond_dominance/E1/dom_diamond_results.json` (line 1).

### B.1 Independent Coefficient Enumeration and Dominance Abscissa Verification

In `verify_v2c/verify_part_b.py` (output `verify_v2c/part_b_output.txt`, JSON `verify_v2c/part_b_results.json`), executed under `/mnt/data/xdev-cache/venv-arb/bin/python3 -I`, we verified the mathematical core by two independent routes:

1. **Shell coefficients $a_4(n_4)$ ($n_4 = 4|v|^2 \le 20000$):**
   - **Route 1 (direct crystallographic enumeration):** Enumerated $v \in D_3 \cup (D_3 + (\frac12, \frac12, \frac12))$ directly over integer triples $(x,y,z) \in \mathbb{Z}^3$ with $x + y + z$ even (Site 1: $n_4 = 4(x^2+y^2+z^2) \equiv 0 \pmod 8$; Site 2: $n_4 = (2x+1)^2+(2y+1)^2+(2z+1)^2 \equiv 3 \pmod 8$).
   - **Route 2 (exact polynomial theta identity in $\mathbb{Z}[q]$ via `flint.fmpz_poly`):** Expanded $\Theta_{\text{diamond}}(q^4) = \frac12(\theta_3(q^4)^3 + \theta_4(q^4)^3 + \theta_2(q^4)^3) \pmod{q^{20001}}$.
   - **Result:** Exact match across all **4,794** non-zero shells up to $n_4 = 20000$. First 10 shells $(n_4, a_4(n_4))$:
     $$(3, 4),\ (8, 12),\ (11, 12),\ (16, 6),\ (19, 12),\ (24, 24),\ (27, 16),\ (32, 12),\ (35, 24),\ (40, 24),$$
     confirming nearest-neighbour shell $(n_1 = 3/4, a_1 = 4)$ and next shells $(2, 12)$, $(11/4, 12)$. All 4,794 shells also match $|a_{\text{ZnS}}(n_4)|$ in `experiments/F32_dominance/E1/coef_zns.json` identically (because $D_3$ occupies $n_4 \equiv 0 \pmod 8$ and $D_3 + (\frac12,\frac12,\frac12)$ occupies $n_4 \equiv 3 \pmod 8$, which are disjoint, so zinc blende's $\pm 1$ sublattice signs never cancel within a shell; `RESULT.md:3` is mathematically sound).

2. **Tail bound and dominance half-plane $\sigma_{\text{dom}}(\text{diamond}) = 2.2065$:**
   - **Unit-cube tail derivation:** In doubled coordinates $w = 2v \in \mathbb{Z}^3$, diamond is a subset of $\mathbb{Z}^3$ with $|v|^{-2\sigma} = 4^\sigma |w|^{-2\sigma}$. Disjoint unit cubes $Q_w = w + [-\frac12,\frac12]^3$ for $|w| > R = \sqrt{N}$ lie inside $\{|x| > R - H\}$ ($H = \sqrt{3}/2$) and satisfy $|x|/|w| \le 1 + H/R < R/(R-H)$, giving $\sum_{n_4 > N} a_4(n_4)(n_4/4)^{-\sigma} < 4^\sigma (R/(R-H))^{2\sigma} \cdot 4\pi (R-H)^{3-2\sigma}/(2\sigma - 3)$ for $\sigma > 3/2$. Since every term $(n_4/3)^{-\sigma}$ with $n_4 \ge 8 > 3$ in the true ratio $\sum_{n_4 > 3} (a_4(n_4)/4)(n_4/3)^{-\sigma}$ is strictly decreasing in $\sigma$, certifying the upper bound $< 1$ at $\sigma_0$ proves $Z_{\text{diamond}}(\sigma + it) \neq 0$ for all $\sigma \ge \sigma_0$, $t \in \mathbb{R}$.
   - **Exact rational Arb check (200-bit & 256-bit):**
     - At exact $s = \frac{4413}{2000} = 2.2065$: $\text{margin}(4413/2000) = [0.0072315348639905802361 \pm 1.73\times 10^{-23}] > 0$.
     - At exact $s = \frac{4412}{2000} = 2.2060$: $\text{margin}(4412/2000) = [-0.00099030246266620014874 \pm 3.53\times 10^{-24}] < 0$.
     - Continuous root of the $N = 20000$ + unit-cube-tail surrogate: $2.206060182770903306786226 \pm 3.43\times 10^{-26}$, so `2.2065` is the exact `0.0005`-grid ceiling.
   - **Independent Mellin–Jacobi-Theta Arb verification (300/400-bit, free of lattice truncation):** Evaluating $Z_{\text{diamond}}(s)$ via $\Lambda(s) = -1/s - 1/(3/2-s) + \int_1^\infty (t^{s-1}+t^{1/2-s})(\Theta(t)-1)\,dt$ enclosed the **true infinite-crystal dominance threshold** (solving $8 \cdot (3/4)^{-\sigma} - Z_{\text{diamond}}(\sigma) = 0$) to 30+ digits:
     $$\sigma_{\text{dom}}^{\text{true}}(\text{diamond}) = 2.19553254307456632769978076395 \pm 3.66\times 10^{-30} < 2.2065,$$
     confirming a conservative safety margin of $+0.01096745693$ above the true threshold.

### B.2 Line-by-Line Audit of Quoted Numbers and Claims (Refutations & Defects)

Every raw output line of `E1/dom_diamond.py` at `HEAD` was replayed byte-identically (`verify_v2c/part_b_replay_and_mutants_output.txt`), confirming the numerical strings quoted in `RESULT.md` (`2.2065`, `13.6909866462`, `13.6909866585`, `13.69098664761`, `32.73` rounded from `32.72753907`, `4, 12, 12`, `1.7368, 1.7753`, `w = 2.3065`). **However, auditing the claims, git history, and control harness uncovered five defects — including one false mathematical theorem-coverage claim in `RESULT.md:4` and an undisclosed post-tag modification of the frozen script `dom_diamond.py`:**

1. **Defect B-F1 — False downstream Lean coverage claim for `Harmonic.ZeroCountTwoSided` (`experiments/F41_diamond_dominance/RESULT.md:4` vs `lean/Harmonic/ZeroCountTwoSided.lean:36,139,238,274,290`):**
   - `RESULT.md:4` claims: *"With `Harmonic.CrystalDensity` (relative density near the certified real parts) and `Harmonic.ZeroCountTwoSided` (linear count) the diamond zeta is now covered in the same conditional way as the four crystals of F38."*
   - While `Harmonic.CrystalDensity.crystal_zeros_relatively_dense_r3` (`lean/Harmonic/CrystalDensity.lean:18-24`) **does** apply to $4^{-s} Z_{\text{diamond}}(s) = \operatorname{LSeries}(a_4, s)$ (requiring only `‖f n‖ ≤ r3 n`, `z0`, and `w`), **every theorem in `Harmonic.ZeroCountTwoSided` explicitly requires `(hf1 : f 1 ≠ 0)`**: `dominance` (`line 36`), `zeros_in_unit_rectangle_le` (`line 139`), `zeros_card_le_linear` (`line 238`), `zeros_two_sided` (`line 274`), and `crystal_zeros_two_sided_r3` (`line 290`).
   - For diamond in doubled integer coordinates, $4^{-s} Z_{\text{diamond}}(s) = \sum_{n \ge 1} a_4(n) n^{-s}$ has $a_4(1) = 0, a_4(2) = 0, a_4(3) = 4$, so **`f 1 = 0`**. Nor can $Z_{\text{diamond}}(s)$ be rescaled to an integer `LSeries` with `f 1 ≠ 0`: normalizing the leading shell $(3/4)^{-s}$ to $1^{-s}$ produces non-integer bases $(8/3)^{-s}, (11/3)^{-s} \notin \mathbb{N}^{-s}$. Thus, at commit `0f21b88`, `Harmonic.ZeroCountTwoSided` does **not** cover diamond (unlike `NaCl` and `pent2`, which live on $\mathbb{Z}^3$ with $n_1 = 1$). *(Note: `experiments/F38_infinite_zeros/RESULT.md:13` Addendum 3 does not mention `ZeroCountTwoSided` and is unaffected.)*

2. **Defect B-F2 — Undisclosed post-tag modification of frozen preregistered script (`experiments/F41_diamond_dominance/PREREG.md:1`, `experiments/F41_diamond_dominance/RESULT.md:1`, `experiments/F41_diamond_dominance/E1/dom_diamond.py:6,10-26`):**
   - `PREREG.md:1` and `RESULT.md:1` cite frozen tag `prereg/F41` (`682988e`, `2026-12-20 07:39:05 +0100`) with no addendum.
   - At `prereg/F41`, `E1/dom_diamond.py:6` contained `import numpy as np` and vectorized `np.meshgrid`/`np.unique` loops (`lines 11-24`). Running the `prereg/F41` script in `/mnt/data/xdev-cache/venv-arb/bin/python3 -I` fails immediately (`rc = 1`, `ModuleNotFoundError: No module named 'numpy'`).
   - In commit `3e8e319` (`result/F41`, `07:40:45 +0100`), `E1/dom_diamond.py:10-26` was edited after the freeze to pure-Python nested loops without recording the failed first execution or disclosing the edit in an addendum (`AGENTS.md` rule 5, `LL.md` LL-18 / LL-20). Our audit verified under system Python (`numpy`) that `counts_prereg` and `counts_head` return identical dictionaries for both `"diamond"` and `"wrong"`.

3. **Defect B-F3 — `Guard.require()` called after printing and writing JSON verdict (`experiments/F41_diamond_dominance/E1/dom_diamond.py:54-57` vs `repro/prereg_guard.py:5-6`):**
   - `repro/prereg_guard.py:5-6` specifies: *"A script must call it [`require()`] before it prints or stores a verdict, so that 'any control failure: no verdict' is enforced by the code"*.
   - `E1/dom_diamond.py` prints `diamond sigma_dom = 2.2065` (`line 54`) and writes `dom_diamond_results.json` (`line 56`) **before** calling `G.require()` (`line 57`). Our Mutant M4 (forcing `C3` to fail) confirmed that `dom_diamond.py` prints the verdict and writes `{"diamond_sigma_dom": 2.2065}` to disk before exiting with `rc = 2`.

4. **Defect B-F4 — Two unsound tail mutants survive all controls (`experiments/F41_diamond_dominance/E1/dom_diamond.py:45-47`, cf. `LL.md` LL-34):**
   - Because controls `C1` and `C2` test `tail3` and `tail_d` separately rather than testing the assembly of `margin(s)` (`lines 45-47`), **Mutant M1** (deleting `+ tail_d(s)` in `margin(s)`) and **Mutant M3** (forgetting the `4^s` coordinate-scaling factor in `margin(s)`, writing `+ tail3(s)` instead of `+ tail_d(s)`) both pass **all 6 controls** (`rc = 0`) and write **unsound** results `2.194` and `2.195`, both strictly below the true infinite-crystal dominance threshold $\sigma_{\text{dom}}^{\text{true}} = 2.19553254307\dots$ (where dominance actually fails!).

5. **Defect B-F5 — Misattribution of F22b's theta value as F22b's direct lattice sum, loose C2 predicate, lower-bound upward rounding, and binary64 grid inputs (`experiments/F41_diamond_dominance/PREREG.md:7`, `experiments/F41_diamond_dominance/RESULT.md:2`, `experiments/F41_diamond_dominance/E1/dom_diamond.py:40-41,48-54`):**
   - In `F22b_crystal_zeros/E1/e1b_output.txt:2` (and `F22b/RESULT.md:20`), `13.69098664761` (`[13.6909866476137 +/- 4.93e-14]`, confirmed to 35 digits here as `13.690986647613650757489500071397650`) is F22b's **Jacobi-theta Mellin integral value** of $Z_{\text{diamond}}(4)$, whereas F22b's **direct lattice sum** on the cube $|x_i| \le 40$ (the value carrying the `3e-7` tail bound) was `13.690986636815941` (`13.69098663682`, which lies strictly below F41's lower bound `13.690986646192...`). `PREREG.md:7`, `RESULT.md:2`, and `dom_diamond.py:41` (`C2_Z4_matches_F22b_direct_sum`) mislabel `13.69098664761` as F22b's direct lattice sum.
   - `dom_diamond.py:41` checks `lo.lower() <= ref + 3e-7 and hi.upper() >= ref - 3e-7` (interval overlap within `±3e-7`), not true bracketing `lo.upper() <= ref <= hi.lower()` as worded in `RESULT.md:2` (true bracketing of $Z_{\text{diamond}}(4)$ *does* hold numerically: `13.69098664619202... < 13.69098664761365... < 13.69098665851128...`). Also `RESULT.md:2` quotes the rounded ball midpoint `13.6909866462` as the lower bracket endpoint, rounding `13.690986646192...` *upward* by $8\times 10^{-12}$ (cf. `LL.md` LL-16 D1).
   - `dom_diamond.py:48-54` passes IEEE-754 binary64 `mid * 0.0005` (`4413 * 0.0005 = 2.2065 + 1.27898e-16`) into `arb(s)` instead of exact rational `arb(mid) / 2000` (so `dom_diamond.py` technically certified $\operatorname{Re} s \ge 2.2065 + 1.28\times 10^{-16}$, though our exact rational check confirms `margin(arb(4413)/2000) > 0`).

---

## Summary of Findings (`file:line`)

### Part A Findings
- `experiments/T691_codes/t691b_n24.py:196`, `experiments/T691_codes/t691b_n24_output.txt:8-9`, `experiments/T691_codes/README.md:5` — **Minor reproducibility note (A-N1):** `t691b_n24_output.txt` was generated with `python3 -I t691b_n24.py 1 1500` (`draw 1501`, `draw 1510`), whereas `t691b_n24.py:196` defaults to `draws = 3000` (`draw 3002`, `draw 3007`) and `README.md:5` omits the CLI arguments `1 1500`. Final 9 classes, `|Aut|`, mass sum, and mean $A_4$ are identical.
- `experiments/T691_codes/README.md:2` — **Minor exposition note (A-N2):** States mean $A_4 = \binom{n}{4}/(2^{n/2-2}+1)$ "over all codes of length n" without stating $8 \mid n$ ($n \ge 8$).
- `experiments/T691_codes/t691b_n24.py:5-6` vs `experiments/T691_codes/t691b_n24.py:115-126` — **Minor docstring drift (A-N3):** Module docstring omits the third component of `invariant(words)` (weight-4 hypergraph component sizes), which is present in the code and documented in `README.md:5-6`.
- `experiments/T691_codes/t691b_n24.py:95-101` and `experiments/T691_codes/t691b_n24.py:155-161` — **Minor defensive-coding note (A-N4):** `check_code` assumes `words` came from `span(basis)` rather than testing XOR closure directly, and `extend(fixed)` assumes its caller supplies an injective `fixed` dict (always satisfied at `lines 182-190`).

### Part B Findings
- `experiments/F41_diamond_dominance/RESULT.md:4` (vs `lean/Harmonic/ZeroCountTwoSided.lean:36,139,238,274,290`) — **Major claim error (B-F1):** Falsely claims `Harmonic.ZeroCountTwoSided` covers the diamond zeta in the same conditional way as F38; every theorem in `ZeroCountTwoSided` requires `(hf1 : f 1 ≠ 0)`, whereas diamond's integer Dirichlet series $4^{-s} Z_{\text{diamond}}(s)$ has $a_4(1) = a_4(2) = 0$ ($a_4(3) = 4$), and rescaling $(3/4)^{-s} \mapsto 1^{-s}$ yields non-integer bases $(8/3)^{-s}, (11/3)^{-s}$ outside `LSeries`. (`Harmonic.CrystalDensity` at `lean/Harmonic/CrystalDensity.lean:18-24` has no `f 1 ≠ 0` hypothesis and *does* apply.)
- `experiments/F41_diamond_dominance/PREREG.md:1`, `experiments/F41_diamond_dominance/RESULT.md:1`, `experiments/F41_diamond_dominance/E1/dom_diamond.py:6,10-26` — **Protocol defect (B-F2):** The frozen script at tag `prereg/F41` (`682988e`) imports `numpy` and crashes in `venv-arb` (`rc = 1`, `ModuleNotFoundError`); it was rewritten to pure Python in `result/F41` (`3e8e319`) without logging the failed run or adding an addendum (`AGENTS.md` rule 5, `LL.md` LL-18). Numerical shell counts are unaffected.
- `experiments/F41_diamond_dominance/E1/dom_diamond.py:54-57` (vs `repro/prereg_guard.py:5-6`) — **Harness defect (B-F3):** Verdict is printed (`line 54`) and written to `dom_diamond_results.json` (`line 56`) *before* `G.require()` (`line 57`), writing a valid-looking JSON artifact even when a control fails (`rc = 2`).
- `experiments/F41_diamond_dominance/E1/dom_diamond.py:45-47` — **Control coverage defect (B-F4):** Mutants dropping `+ tail_d(s)` (M1) or omitting `4^s` in `margin(s)` (`+ tail3(s)`, M3) pass all controls (`rc = 0`) and emit unsound thresholds `2.194` and `2.195` strictly below $\sigma_{\text{dom}}^{\text{true}} = 2.19553254307\dots$ (`LL.md` LL-34).
- `experiments/F41_diamond_dominance/PREREG.md:7`, `experiments/F41_diamond_dominance/RESULT.md:2`, `experiments/F41_diamond_dominance/E1/dom_diamond.py:40-41,48-54` — **Minor attribution & precision defects (B-F5):** Misattributes F22b's theta-integral value `13.69098664761` (`experiments/F22b_crystal_zeros/E1/e1b_output.txt:2`) as F22b's direct cube sum (`13.69098663682`); tests `±3e-7` overlap at `dom_diamond.py:41` rather than true bracketing; rounds lower bound `13.690986646192...` upward to `13.6909866462` in `RESULT.md:2`; and evaluates `arb(mid * 0.0005)` at binary64 float `2.2065 + 1.28e-16` instead of exact rational `arb(4413)/2000` (`lines 48-54`).

---

## Verdicts

- **Part A (`experiments/T691_codes/`, `n = 24`):** **`accept_with_notes`**
  *(All 9 automorphism group orders, the mass formula $\sum 24!/|\operatorname{Aut}| = \prod_{i=0}^{10}(2^i+1) = 171\,634\,285\,407\,048\,750$, the weighted mean $A_4 = 10626/1025$, the exactness of the stabiliser-chain search, and the 9/9 match with Pless–Sloane 1975 / Conway–Pless 1980 are independently confirmed; 4 minor documentation/CLI-argument notes A-N1..A-N4.)*

- **Part B (`experiments/F41_diamond_dominance/`):** **`reject`** *(at commit `0f21b88`, pending fixes to B-F1..B-F5; **the numerical bound $\sigma_{\text{dom}}(\text{diamond}) = 2.2065$ itself, all 4,794 shell coefficients, and `Harmonic.CrystalDensity` coverage are mathematically sound and independently confirmed** above $\sigma_{\text{dom}}^{\text{true}} = 2.19553254307\dots$, so no numerical retraction is needed, but `RESULT.md:4`'s false `Harmonic.ZeroCountTwoSided` claim (`f 1 = 0`), the undisclosed post-`prereg/F41` script edit, `G.require()` running after `json.dump`, exact rational grid evaluation, and a tail-mutant gate must be addressed before Tier-B promotion).*
