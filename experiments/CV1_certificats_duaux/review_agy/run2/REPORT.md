ACCEPT_WITH_NOTES

# Independent Cross-Model Verification Report — CV1 (`4e3b700`)

- **Audited repository & commit:** `SocrateAI-Scientific-FrustratedOptimality`, detached `HEAD` at `4e3b700`
- **Verifier model family:** Gemini (independent cross-family verifier; producer ≠ verifier)
- **Audited files (and nothing else):**
  1. `program/CONVERGENCE_CERTIFICATS.md`
  2. `experiments/CV1_certificats_duaux/README.md`
  3. `experiments/CV1_certificats_duaux/check_certificats.py`
  4. `experiments/CV1_certificats_duaux/run_output.json`
  5. `experiments/CV1_certificats_duaux/lean/SeriesCriterion.lean`
  6. `experiments/CV1_certificats_duaux/lean/mutants/M1_sum_not_reciprocal.lean`
  7. `experiments/CV1_certificats_duaux/lean/mutants/M2_strict.lean`
  8. `experiments/CV1_certificats_duaux/lean/mutants/M3_one_bond.lean`
- **Output artifacts written to `<OUT>/`:**
  - `REPORT.md` (this report)
  - `rerun_output.json` (byte-for-byte replay of `check_certificats.py`)
  - `independent_verify.py` and `independent_output.json` (independent Clarabel 0.11.1 + grounded-Cholesky $R_{\text{eff}}$ + Burer–Monteiro + $S^1$-perturbation suite, seed `31415926`)
  - `lean/SeriesCriterion_axioms.lean` (`#print axioms` audit copy)
  - `lean/mutants/M4_parallel_conductance_sum.lean`, `lean/mutants/M5_off_by_one_closing_bond.lean`, `lean/mutants/M6_drop_weight_positivity.lean` (new verifier mutants)
  - `lean/RefuteAllMutants.lean` (machine-checked Lean 4 proofs of `¬ Stmt` for all 6 mutants `M1`–`M6`)
  - `lean_verification_output.txt` (raw Lean compiler logs and exit codes)

---

## Executive Summary of Verdict (`ACCEPT_WITH_NOTES`)

All core mathematical theorems, the byte-for-byte numerical replay, the independent solver recomputation (806 cycles of lengths $3\dots 10$ and 449 non-ER/non-$\pm J$/non-Gaussian graphs of sizes $n = 3\dots 9$), the Lean 4 proofs and axiom checks (`[propext, Classical.choice, Quot.sound]`), and every CV1 number quoted in `README.md` and `CONVERGENCE_CERTIFICATS.md` **pass verification**. No false theorem was found in the note or in `SeriesCriterion.lean`.

The verdict is **`ACCEPT_WITH_NOTES`** (rather than unqualified `ACCEPT`) because adversarial auditing uncovered five concrete technical notes that should be addressed before tier promotion or downstream formalization (§7):

1. **[Math / §4 two-line proof & §7 Lean target 5] Missing range condition $b \in \operatorname{Im}(L)$ in pseudoinverse equivalence:** Line 85 of `CONVERGENCE_CERTIFICATS.md` writes `w_e b bᵀ ⪯ L ⟺ w_e bᵀL⁺b ≤ 1`. For general $L \succeq 0$ and $w_e > 0$ (disconnected satisfied network), this equivalence is **false** without $b \in \operatorname{Im}(L)$ (counterexample: $L = 0_{2\times 2}$, $b = (1, -1)^T$, $w_e = 1 \implies w_e b^T L^+ b = 0 \le 1$ whereas $w_e b b^T \not\preceq 0$). The note leaves unstated the electrical convention $R_{\text{sat}}(e) = +\infty$ when $b_e \notin \operatorname{Im}(L_{\text{sat}})$ (which `check_certificats.py` explicitly patches in `r_eff` via `np.linalg.norm(L @ (Lp @ b) - b) > 1e-8`). At a *global discrete optimum* $x^*$, a cut-flipping argument (proved in §1.4 below) guarantees $b_e \in \operatorname{Im}(L_{\text{sat}}(x^*))$ automatically, so the theorem statements hold; however, formalizing §7 target 5 in Lean without `b ∈ range L` (or `EReal` $+\infty$) would fail.
2. **[Code vs. `README.md` wording] Tautological negative control in `check_cycles`:** `README.md` line 31 describes the negative control as *"Un critère faux (Σw au lieu de Σ1/w) est en désaccord sur 260 cas"* (identical wording to Lean mutant M1 on line 69). In fact, `check_certificats.py` line 133 computes `wrong = w[m] <= np.sum(np.delete(w, m))`, which both replaces `1/w` by `w` *and* flips `>=` to `<=`. Because `w[m] = min(w) > 0` and $L - 1 \ge 2$, this inequality is tautologically `True` on 100% of cycles, so `wrong_criterion_disagree` simply equals `inexact` (`260`). The literal M1 analogue `w[m] * sum_{j != m} w_j <= 1` disagrees on `115 / 359` cycles.
3. **[Numerical test design] Missing certificate-eigenvalue margin in `check_graphs`:** `check_cycles` sets aside instances with linear criterion margin $< 10^{-3}$ because the primal SDP gap vanishes *quadratically* near the exactness boundary ($\text{gap} \propto \lambda_{\min}(Z_x)^2$). `check_graphs` lacks an eigenvalue-margin guard and only sets aside `1e-8 < gap < 1e-6`. When $\lambda_{\min}(Z_x) \in (-10^{-4}, -10^{-8})$ (observed on 1 of 450 graphs in our independent run: `n = 8, trial = 18`, $\lambda_{\min}(Z_x) = -1.305 \times 10^{-6}$), the true relative SDP excess is $\sim 10^{-13}$ (certified strictly positive via cancellation-free $S^1$ rotation: $+1.252 \times 10^{-12}$), which falls *below* `TOL_VAL = 1e-8` and bypasses `[1e-8, 1e-6]`.
4. **[Literature] Published prior references for the §4 effective-resistance signed-Laplacian bounds & precision on Bandeira Lemma 2.2:**
   - The §4 bounds for signed-Laplacian PSDness $L_+ - L_- \succeq 0$ via effective resistances of the positive subgraph are published in control theory and combinatorial preconditioning: **Zelazo & Bürger (2014)**, *53rd IEEE CDC*, pp. 2895–2900 (`arXiv:1408.2187`, Theorem III.3 & III.4; see also *IEEE TCNS* 4(2):170–178, 2017, and **Chen et al. 2016**, *55th IEEE CDC*, `10.1109/CDC.2016.7798395`) for the single-edge exactness / per-edge necessary bound $w_e R_+(e) \le 1$, and **Spielman & Woo (2009)** (`arXiv:0903.2816`, Theorem 2.1: $\lambda_{\max}(L_H^\dagger L_G) \le \operatorname{Tr}(L_H^\dagger L_G) = \sum_e w_G(e) R_H(e)$, following **Boman & Hendrickson 2003**, *SIAM J. Matrix Anal. Appl.* 25(3):694–717) for the trace-stretch sufficient bound $\sum_e w_e R_{\text{sat}}(e) \le 1$. (The note makes no novelty claim in §4 or §8, so this is purely an enrichment of the bibliography.)
   - In §1, **Bandeira (2015, `arXiv:1504.03987`, Lemma 2.2)** states only sufficiency under the strict spectral gap $\lambda_2(Z_x) > 0$ (for *unique* SDP optimality); the full non-strict `iff` ($Z_x \succeq 0$) rests on the co-cited **Delorme–Poljak (1993)** (and **Hong–Lee–Wei 2021**, Theorem 1 / Section 5.1).
5. **[Exposition & out-of-repo scope] §6 H2 mechanism at fixed $p = 0.3$, `README.md` line 63 wording, and §5 KCBS numbers:**
   - Calling Erdős–Rényi $\pm J$ with fixed $p = 0.3$ *"instances ±J creuses"* (§6) is only accurate at very small $n$: as $n$ grows, average satisfied degree is $\ge 0.15(n-1)$, so $R_{\text{sat}}(e) = \Theta(1/n) < 1$ on *every* edge for $n \gtrsim 30$ (the single-edge necessary bound of §4 becomes vacuous even when $L_{\text{viol}} \preceq L_{\text{sat}}$ fails collectively). Moreover, failing a *necessary* condition at a heuristic $x$ does not refute SDP exactness unless $x$ is already certified globally discrete-optimal, whereas passing $Z_x \succeq 0$ (or the *sufficient* bound) at any heuristic $x$ genuinely certifies both discrete optimality and SDP exactness without running an SDP.
   - `README.md` line 63 labels `cycle_certificate_psd_iff` *"C'est la **nécessité** pour toute longueur"*, whereas the Lean theorem is an `↔` establishing **both** necessity and sufficiency.
   - The KCBS pentagon counts in §5 (`231 / 429`, `0 / 3 969`, `f* = (4 - 2m)/(4 - m)`) come from out-of-repository documents (explicitly flagged as tier X / outside the repo in §5 and §8) and are **not covered** by this audit.

---

## Task 1 — Mathematical Audit & Literature Check

### 1(a) Max-Cut / Ising SDP Exactness at $x \in \{\pm 1\}^n$ iff $Z_x = \operatorname{Diag}(x \circ Jx) - J \succeq 0$

- **Mathematical validity:** **Verified (true)** for every symmetric matrix $J = J^T \in \mathbb{R}^{n \times n}$ and every $x \in \{\pm 1\}^n$ (whether or not $\operatorname{diag}(J) = 0$, since $x_i (J_{ii} x_i) - J_{ii} = 0$ cancels on the diagonal of $Z_x$).
  - *Sufficiency ($\Longleftarrow$):* If $Z_x \succeq 0$, then $y = x \circ Jx$ is dual feasible ($\operatorname{Diag}(y) - J = Z_x \succeq 0$) with dual objective $\sum_{i=1}^n y_i = \sum_{i=1}^n x_i (Jx)_i = x^T J x = \langle J, xx^T \rangle$. Since $X = xx^T \succeq 0$ with $\operatorname{diag}(X) = \mathbf{1}$ is primal feasible, weak duality implies $X = xx^T$ is primal optimal (and $x$ is simultaneously a global discrete maximizer).
  - *Necessity ($\implies$):* Both the primal ($X = I_n \succ 0$, $\operatorname{diag}(I_n) = \mathbf{1}$) and the dual ($y = (\|J\|_{\text{op}} + 1)\mathbf{1}$, $\operatorname{Diag}(y) - J \succ 0$) satisfy **Slater's strict feasibility condition**. Hence strong duality holds *and* the dual optimum is attained at some $y^* \in \mathbb{R}^n$ with $\operatorname{Diag}(y^*) - J \succeq 0$ and $\sum_i y_i^* = x^T J x$. Zero duality gap gives
    $$0 = \sum_{i=1}^n y_i^* - \langle J, xx^T \rangle = \langle \operatorname{Diag}(y^*) - J, xx^T \rangle = x^T (\operatorname{Diag}(y^*) - J) x.$$
    Because $\operatorname{Diag}(y^*) - J \succeq 0$ is symmetric PSD, $x^T (\operatorname{Diag}(y^*) - J) x = 0 \implies (\operatorname{Diag}(y^*) - J)x = 0 \implies y_i^* x_i = (Jx)_i \implies y_i^* = x_i (Jx)_i$ (using $x_i^2 = 1$). Thus $y^*$ is uniquely determined and $\operatorname{Diag}(x \circ Jx) - J = \operatorname{Diag}(y^*) - J \succeq 0$.
  - *Signed-Laplacian gauge ($x = \mathbf{1}$):* Conjugating $Z_x$ by $D_x = \operatorname{Diag}(x)$ preserves spectrum and PSDness, and gives $(D_x Z_x D_x)_{ij} = -x_i J_{ij} x_j$ ($i \ne j$) and $(D_x Z_x D_x)_{ii} = \sum_{j \ne i} J_{ij} x_i x_j$, which equals $L_{\text{sat}}(x) - L_{\text{viol}}(x)$ with edge weights $w_{ij} = |J_{ij}|$ (no missing factor of $2$).
- **Minor notes on §1:**
  1. Symmetry $J = J^T$ is implicit in §1 (explicit in `check_certificats.py` line 4) and Slater's condition (justifying dual attainment before complementary slackness) is omitted in the 3-line sketch.
  2. Citation precision: in Bandeira (`arXiv:1504.03987`, v2), Lemma 2.1 and Lemma 2.2 assume the strict spectral gap $\lambda_2(D - Y) > 0$ to conclude *unique* primal optimality of $X = xx^T$ (one direction only). The full `iff` with non-strict $Z_x \succeq 0$ is covered by Delorme–Poljak (1993) and Hong–Lee–Wei (`arXiv:2109.02238`, Theorem 1 & Section 5.1).

### 1(b) CHSH as the Goemans–Williamson / Vector Relaxation of a Signed 4-Cycle

- **Mathematical validity:** **Verified (true).**
  - With vertices $(A_0, A_1, B_0, B_1)$ and $J_{a,b} = J_{b,a} = s_{ab}/2$ where $s = (+1, +1, +1, -1)$ on $(A_0 B_0, A_0 B_1, A_1 B_0, A_1 B_1)$, the quadratic form is $x^T J x = A_0(B_0 + B_1) + A_1(B_0 - B_1)$.
  - Over $x \in \{\pm 1\}^4$: $|B_0 + B_1| + |B_0 - B_1| = 2$, so the discrete maximum is **$2$**.
  - Over unit vectors ($\operatorname{diag} X = \mathbf{1}, X \succeq 0$): $\max_{\|u_i\|=1} (u_{A_0}\cdot(u_{B_0}+u_{B_1}) + u_{A_1}\cdot(u_{B_0}-u_{B_1})) = \max_\theta (\sqrt{2 + 2\cos\theta} + \sqrt{2 - 2\cos\theta}) = \mathbf{2\sqrt{2}}$ at $\theta = \pi/2$, matching the dual feasible solution $y = \frac{\sqrt{2}}{2}\mathbf{1}_4$ ($\lambda_{\max}(J) = \frac{\sqrt{2}}{2}$, $\sum_i y_i = 2\sqrt{2}$) and Tsirelson's quantum bound (by Tsirelson's theorem for bipartite XOR correlation inequalities).
  - Exact spectrum of $Z_x$ at any optimal $x$ in the script's $w_e = 1/2$ normalization (derived analytically):
    $$\operatorname{spec}(Z_x) = \left\{\frac{1 - \sqrt{5}}{2},\; 0,\; 1,\; \frac{1 + \sqrt{5}}{2}\right\}, \qquad \lambda_{\min}(Z_x) = -\frac{\sqrt{5}-1}{2} \approx -0.6180339887498948,$$
    matching `run_output.json` (`-0.6180339887498948`) and §2 (`-0,618`) to 16 digits.
- **Minor terminology note:** Throughout the note, "Max-Cut" and "relaxation de Goemans–Williamson" refer to the homogeneous Ising/correlation objective $\max x^T J x$ (with $J_{ij} = \pm 1/2$) rather than the $\{0,1\}$ cut objective $\frac{1}{2}\sum w_e(1 - x_i x_j)$ (which differs by the constant shift $\frac{1}{2}\sum w_e = 1$, giving $2$ and $1+\sqrt{2}$). Exactness is invariant under affine shifts, and `check_certificats.py` line 183 documents the $1/2$ convention explicitly.

### 1(c) Frustrated Cycle Criterion (Both Directions) & Accuracy of `arXiv:2109.02238` Theorem 2

- **Mathematical validity:** **Verified (true in both directions for all cycle lengths).**
  - Any sign vector $x \in \{\pm 1\}^N$ on a frustrated cycle (odd number of negative bonds) violates an odd number $\ge 1$ of bonds, so the discrete maximum $2(\sum_e w_e - 2 w_{\min})$ is achieved by violating a single bond of minimum weight $a = w_{\min}$.
  - In that gauge, $Z_x = L_{\text{sat}} - L_{\text{viol}}$ has quadratic form $Q(\varphi) = \sum_{j=0}^{n-1} w_j (\varphi_{j+1} - \varphi_j)^2 - a(\varphi_n - \varphi_0)^2$.
  - $(\implies)$ Evaluating $Q \ge 0$ on potentials with differences $d_j = 1/w_j$ yields $S - a S^2 \ge 0$ where $S = \sum_{j < n} 1/w_j > 0$, hence $a \sum_{j < n} 1/w_j \le 1$.
  - $(\Longleftarrow)$ By Cauchy–Schwarz / Sedrakyan's inequality, $(\sum_{j < n} d_j)^2 \le (\sum_{j < n} w_j d_j^2)(\sum_{j < n} 1/w_j)$, so $a \sum_{j < n} 1/w_j \le 1$ implies $Q(\varphi) \ge 0$ for all $\varphi$.
- **Citation check against Hong, Lee, and Wei (`arXiv:2109.02238`, Theorem 2):** **Accurate.**
  - Theorem 2 of `arXiv:2109.02238` proves that a weighted cycle $C_N$ admits a rank-1 optimal primal Max-Cut SDP solution (which is equivalent to SDP exactness, since any rank-1 $X = uu^T$ with $\operatorname{diag}(X) = \mathbf{1}$ has $u \in \{\pm 1\}^N$) **if and only if** either (1) there are an even number of positively weighted Max-Cut edges (in their antiferromagnetic Max-Cut sign convention $w_e > 0 \leftrightarrow J_e < 0$, i.e., an *unfrustrated* cycle), or (2) there exists an edge $m$ such that $\frac{1}{|w_m|} \ge \sum_{i \ne m} \frac{1}{|w_i|}$ (which for nonzero weights forces $|w_m| = w_{\min}$).

### 1(d) Effective-Resistance Bounds, Counterexample Search (Disconnected $G_{\text{sat}}$ & Multiple Optimal $x$), and Literature

- **Counterexample search result:** **No counterexample exists to either bound** when $R_{\text{sat}}(e)$ is defined as the physical effective resistance in $G_{\text{sat}}(x)$ (with $R_{\text{sat}}(e) = +\infty$ whenever the endpoints of $e$ lie in distinct connected components of $G_{\text{sat}}(x)$).
  - *Unified spectral proof:* When $b_e \in \operatorname{Im}(L_{\text{sat}})$ for all $e \in E_{\text{viol}}$ (i.e., $\ker(L_{\text{sat}}) \subseteq \ker(L_{\text{viol}})$), let $K = W_{\text{viol}}^{1/2} B_{\text{viol}}^T L_{\text{sat}}^+ B_{\text{viol}} W_{\text{viol}}^{1/2} \succeq 0$ be the $|E_{\text{viol}}| \times |E_{\text{viol}}|$ transfer-resistance Gram matrix. Then $L_{\text{viol}} \preceq L_{\text{sat}} \iff \lambda_{\max}(K) \le 1$. Since $K \succeq 0$ has diagonal entries $K_{e,e} = w_e R_{\text{sat}}(e)$, the elementary eigenvalue inequalities
    $$\max_{e \in E_{\text{viol}}} w_e R_{\text{sat}}(e) = \max_e K_{e,e} \;\le\; \lambda_{\max}(K) \;\le\; \operatorname{Tr}(K) = \sum_{e \in E_{\text{viol}}} w_e R_{\text{sat}}(e)$$
    immediately yield both necessity ($\lambda_{\max}(K) \le 1 \implies \max_e w_e R_{\text{sat}}(e) \le 1$) and sufficiency ($\sum_e w_e R_{\text{sat}}(e) \le 1 \implies \lambda_{\max}(K) \le 1$).
- **Analysis of disconnected satisfied networks (proof bug in §4 line 85):**
  - *At a non-optimal $x \in \{\pm 1\}^n$:* Take $n = 2$, $J_{01} = -1$, $x = (1, 1)$, so $G_{\text{sat}}(x)$ has no edges ($L_{\text{sat}} = 0_{2\times 2}$) and $e = (0,1)$ is violated ($w_e = 1$, $b = (1, -1)^T$). Then $L_{\text{sat}}^+ = 0$, so $w_e b^T L_{\text{sat}}^+ b = 0 \le 1$, **refuting** the unqualified equivalence `w_e b bᵀ ⪯ L ⟺ w_e bᵀL⁺b ≤ 1` written in `CONVERGENCE_CERTIFICATS.md` §4 line 85 (confirmed numerically in `adversarial_probes.disconnected_pinv_vs_physical` of `independent_output.json`). By the generalized Schur complement theorem, the true equivalence is
    $$w_e b b^T \preceq L \iff b \in \operatorname{Im}(L) \;\text{ and }\; w_e b^T L^+ b \le 1.$$
  - *At any global discrete optimum $x^* \in \arg\max_{x \in \{\pm 1\}^n} x^T J x$:* Let $C$ be any connected component of $G_{\text{sat}}(x^*)$. By definition, $E_{\text{sat}}(x^*) \cap \delta(C) = \emptyset$. If any violated edge crossed $\delta(C)$, flipping the signs of all vertices in $C$ would keep all internal edges unchanged and turn every violated edge in $\delta(C)$ into a satisfied edge, strictly increasing $x^T J x$ by $+4 \sum_{e \in \delta(C)} w_e > 0$ — contradiction. Hence **at every global discrete optimum $x^*$, no violated edge ever crosses between connected components of $G_{\text{sat}}(x^*)$**, so $b_e \in \operatorname{Im}(L_{\text{sat}}(x^*))$ and $R_{\text{sat}}(e) < \infty$ hold automatically (even when $G$ and $G_{\text{sat}}(x^*)$ are disconnected, as verified on `disconnected_two_exact_triangles` in `independent_output.json`).
- **Analysis of multiple optimal $x$ ($x^{(1)} \ne \pm x^{(2)}$):**
  - *Certificate invariance theorem:* Suppose $x^{(1)}, x^{(2)} \in \{\pm 1\}^n$ both achieve the discrete maximum $v^*$ and $Z_{x^{(1)}} \succeq 0$. Then
    $$(x^{(2)})^T Z_{x^{(1)}} x^{(2)} = \sum_{i=1}^n (x^{(2)}_i)^2 x^{(1)}_i (J x^{(1)})_i - (x^{(2)})^T J x^{(2)} = v^* - v^* = 0.$$
    Since $Z_{x^{(1)}} \succeq 0$, this forces $Z_{x^{(1)}} x^{(2)} = 0 \implies x^{(1)} \circ (J x^{(1)}) = x^{(2)} \circ (J x^{(2)}) \implies \mathbf{Z_{x^{(1)}} = Z_{x^{(2)}}}$ identically as matrices! Confirmed numerically to `< 1e-15` across all 11 multi-optimum exact graphs in `independent_output.json`.
  - *Consequence for the bounds across multiple optima:* Even though $Z_{x^{(1)}} = Z_{x^{(2)}}$, the splittings $L_{\text{sat}}(x^{(k)}) - L_{\text{viol}}(x^{(k)})$ can be non-isomorphic! Our 6-vertex adversarial probe (`multi_opt_n6_W4.0`..`W6.0` in `independent_output.json`: two weight-$W$ triangles joined by a weight-$+2$ matching and weight-$-1$ non-matching) has two non-equivalent global optima: $x^{(1)}$ has 6 violated edges (`max w_e R_sat = 0.237`, `sum w_e R_sat = 1.424` at $W=6$), while $x^{(2)}$ has 3 violated edges (`max w_e R_sat = 0.474`, `sum w_e R_sat = 1.421` at $W=6$). However:
    1. Whenever the SDP is exact, $Z_{x} \succeq 0$ holds at **every** global discrete optimum $x$, so the necessary bound $\max_{e \in E_{\text{viol}}(x)} w_e R_{\text{sat}}^{(x)}(e) \le 1$ holds at **every** global discrete optimum $x$ (not merely at some $x$).
    2. By Rayleigh's monotonicity law across the cut $\delta(S_+)$ separating any two non-trivial global optima ($S_\pm = \{i : x^{(1)}_i = \pm x^{(2)}_i\}$), if $C = \sum_{e \in E_{\text{sat}} \cap \delta(S_+)} w_e = \sum_{e \in E_{\text{viol}} \cap \delta(S_+)} w_e > 0$ on a simple graph, then every $e \in E_{\text{viol}} \cap \delta(S_+)$ has $R_{\text{sat}}(e) > 1/C$ (strictly on simple graphs with $n \ge 3$), so $\sum_e w_e R_{\text{sat}}(e) > 1$ for *both* $x^{(1)}$ and $x^{(2)}$; if $C = 0$ (disconnected components), $\sum_e w_e R_{\text{sat}}(e)$ is identical for $x^{(1)}$ and $x^{(2)}$. Thus on simple graphs, the sufficient bound $\sum_e w_e R_{\text{sat}}(e) \le 1$ forces uniqueness of the optimum on each connected component (`sufficient_holds_all_x_equals_any_x = true` on all 449 graphs).
- **Literature search for the bounds in 1(d):**
  The bounds are **already published** in the signed-Laplacian / preconditioning literature (though we did not find them phrased as Max-Cut SDP exactness tests in `arXiv:2109.02238` or `arXiv:2505.05200`):
  1. **D. Zelazo, M. Bürger**, *"On the Definiteness of the Weighted Laplacian and its Connection to Effective Resistance"*, Proc. 53rd IEEE CDC (2014), pp. 2895–2900, `arXiv:1408.2187` (Theorem III.3 proves $L_+ - w_e L_e \succeq 0 \iff w_e R_+(e) \le 1$ for a connected positive subgraph, giving the per-edge necessary bound by monotonicity; Theorem III.4 extends to edge-disjoint negative support paths; see also *IEEE Trans. Control Netw. Syst.* 4(2):170–178, 2017).
  2. **W. Chen, J. Liu, Y. Chen, S. Z. Khong, D. Wang, T. Başar, L. Qiu, K. H. Johansson**, *"Characterizing the Positive Semidefiniteness of Signed Laplacians via Effective Resistances"*, Proc. 55th IEEE CDC (2016), pp. 3845–3850 (`10.1109/CDC.2016.7798395`), and **Y. Song, D. J. Hill, T. Liu** (`arXiv:1609.07257`, *IEEE TCAS-I*, 2017): exact multi-port effective-resistance matrix criterion for $L_+ - L_- \succeq 0$.
  3. **D. A. Spielman, J. Woo**, *"A Note on Preconditioning by Low-Stretch Spanning Trees"*, `arXiv:0903.2816` (2009), Theorem 2.1 (building on **E. G. Boman, B. Hendrickson**, *Support Theory for Preconditioning*, SIAM J. Matrix Anal. Appl. 25(3):694–717, 2003): $\lambda_{\max}(L_H^\dagger L_G) \le \operatorname{Tr}(L_H^\dagger L_G) = \sum_{e \in E(G)} w_G(e) R_H(e)$, which applied to $(L_G, L_H) = (L_{\text{viol}}, L_{\text{sat}})$ gives the sufficient condition $\sum_e w_e R_{\text{sat}}(e) \le 1 \implies L_{\text{viol}} \preceq L_{\text{sat}}$.

### 1(e) The $\pm J$ Corollary (§4) and the H2 Caution Paragraph (§6)

- **$\pm J$ Corollary (`CONVERGENCE_CERTIFICATS.md` lines 103–108):** **No sentence is stronger than proved.**
  - If all edge weights equal $1$, any violated edge $e = (u,v)$ that closes only a single simple satisfied path of length $k \ge 2$ in $G_{\text{sat}}(x)$ has every edge of that path acting as a bridge between $u$ and $v$ in $G_{\text{sat}}(x)$ (otherwise a cycle along that path would yield a second simple $u$–$v$ path), so $R_{\text{sat}}(e) = k \ge 2 > 1$, hence $Z_x \not\succeq 0$.
  - In fact, the final sentence (*"Si cet optimum est le seul (au signe près), la relaxation est inexacte"*) is **strictly weaker (more cautious)** than what is true: by the certificate invariance theorem $Z_{x^{(1)}} = Z_{x^{(2)}}$ proved in §1(d) above, if $Z_x \not\succeq 0$ at *any* global discrete optimum $x$, then $Z_{x'} \not\succeq 0$ at *every* global discrete optimum $x'$, so the SDP relaxation is inexact **even without assuming uniqueness of the discrete optimum**!
- **H2 Caution Paragraph (`CONVERGENCE_CERTIFICATS.md` lines 124–133):**
  - The caution rightly states that `equal_weights_not_psd` does *not* prove H2 because parallel satisfied paths lower $R_{\text{sat}}(e)$ and allow the §4 necessary bound to hold.
  - Two minor overstatements / caveats in wording should be noted:
    1. Line 125 writes *"sur tout cycle frustré"* without repeating §3's *"d'au moins trois liaisons"* (true for all simple cycles; fails only for a 2-bond multigraph digon $N = 2$).
    2. Lines 126–131 pair *"instances ±J creuses"* with `(Erdős–Rényi ±J, p = 0,3)` and say *"Le §4 en donne le mécanisme et un test nécessaire bon marché."* For fixed $p = 0.3$, average degree grows linearly as $0.3(n-1)$ (dense for $n \gg 1$), so at any discrete optimum average satisfied degree is $\ge 0.15(n-1)$ and $R_{\text{sat}}(e) = \Theta(1/n) < 1$ on every edge once $n \gtrsim 30$: the *per-edge* necessary test $\max_e w_e R_{\text{sat}}(e) \le 1$ loses discriminative power at moderate $n$ (inexactness is driven by the collective spectral norm $\lambda_{\max}(K) > 1$ of $\Theta(n^2)$ violated edges, not a single violated edge), and evaluating a *necessary* test requires knowing a global discrete optimum $x$ beforehand (NP-hard without the SDP), whereas $Z_x \succeq 0$ or the *sufficient* bound at a heuristic $x$ certifies exactness directly.

---

## Task 2 — Byte-for-Byte Replay of `check_certificats.py`

### Command Executed
```bash
taskset -c 3 nice -n 19 $HOME/xdev/SocrateAI-Scientific-Kepa/python/.venv/bin/python -I \
  <checkout>/experiments/CV1_certificats_duaux/check_certificats.py \
  > <OUT>/rerun_output.json
cmp -s <checkout>/experiments/CV1_certificats_duaux/run_output.json \
       <OUT>/rerun_output.json && echo "BYTE_IDENTICAL: YES"
```

### Result & Environment
- **Exit code:** `0`
- **Comparison:** **`BYTE_IDENTICAL: YES`** (`0` bytes difference)
- **SHA-256 of both `run_output.json` and `rerun_output.json`:**
  `3694663d36fbe4dfef03c5a71b1793622fd3603d3ab16b22bd505e441c18a2bb`
- **Environment versions:** `numpy 2.6.0`, `scipy 1.18.1`, `scs 3.4.0` (matching `README.md` line 18), `clarabel 0.11.1`.

---

## Task 3 — Independent Recomputation (Own Code, Clarabel 0.11.1, Grounded-Cholesky $R_{\text{eff}}$, Burer–Monteiro, Seed `31415926`)

### Command Executed
```bash
taskset -c 3 nice -n 19 $HOME/xdev/SocrateAI-Scientific-Kepa/python/.venv/bin/python -I \
  <OUT>/independent_verify.py \
  > <OUT>/independent_output.json
```
- **Exit code:** `0` (`"all_independent_checks_pass": true`, runtime `61.50 s` on CPU core 3).
- **Methodological independence & pre-registration hygiene:**
  - **Solver:** Clarabel `0.11.1` interior-point solver (`PSDTriangleConeT`, upper-triangle `svec`), extracting both primal $X^*$ and dual $y^*$ and asserting primal-dual KKT feasibility on every instance, cross-checked against a solver-free multi-start projected-gradient Burer–Monteiro unit-vector routine (`bm_vs_clarabel_max_diff = 8.18e-3` across all cycles) and an exact cancellation-free $S^1$ perturbation test.
  - **Effective resistance:** Implemented independently via BFS connected-component extraction + grounded-Laplacian Cholesky solve (`scipy.linalg.solve(..., assume_a="pos")`), without `np.linalg.pinv`.
  - **Strict avoidance of WP5 pre-registered families:** Zero $\pm J$ Erdős–Rényi graphs and zero Gaussian-$J$ graphs were sampled. Random graphs ($n = 3\dots 9$) used four non-ER structural families (spanning-tree + fixed chords, 2D geometric proximity graphs, wheel/necklace chorded cycles, and chorded complete bipartite graphs) with uniform $[0.25, 4.5]$ or non-unit integer $\{1\dots 5\}$ magnitudes.

### Agreement Counts (`independent_output.json`)

| Suite | Family & Sizes | Tested | Set Aside | Exact | Inexact | Disagreements |
|---|---|---:|---:|---:|---:|---:|
| Frustrated weighted cycles | $L = 3\dots 10$ (80 draws/length) | **638** | 2 | 136 | 502 | **0** (3-way: SDP = $Z_x \succeq 0$ = series criterion) |
| Unfrustrated weighted cycles | $L = 3\dots 10$ (20 draws/length) | **160** | 0 | 160 | 0 | **0** (all 160 exact & $Z_x \succeq 0$) |
| Exact-boundary cycles ($a\sum 1/w_j = 1$) | $L = 3\dots 10$ (1/length) | **8** | 0 | 8 | 0 | **0** (all exact, $\lambda_1 = \lambda_2 = 0 < \lambda_3$) |
| Equal-weight frustrated cycles | $L = 3\dots 10$ ($w_e = 1/2$, $L=4$ is CHSH) | **8** | 0 | 0 | 8 | **0** ($\max |\text{SDP} - L\cos(\pi/L)| = 3.85\times 10^{-11}$) |
| Random non-ER / non-$\pm J$ / non-Gaussian graphs | $n = 3\dots 9$ (450 draws) | **449** | 1 | 183 | 266 | **0** (SDP exact $\iff L_{\text{viol}} \preceq L_{\text{sat}}$) |

- **Per-$n$ graph breakdown ($449$ tested, $0$ disagreements):**
  - $n=3$: $30$ tested ($22$ exact, $8$ inexact, $0$ disagree)
  - $n=4$: $70$ tested ($48$ exact, $22$ inexact, $0$ disagree)
  - $n=5$: $70$ tested ($29$ exact, $41$ inexact, $0$ disagree)
  - $n=6$: $69$ tested, $1$ set aside ($29$ exact, $40$ inexact, $0$ disagree)
  - $n=7$: $70$ tested ($21$ exact, $49$ inexact, $0$ disagree)
  - $n=8$: $70$ tested ($18$ exact, $52$ inexact, $0$ disagree; includes $1$ quadratic-boundary instance `trial=18` with $\lambda_{\min}(Z_x) = -1.305\times 10^{-6}$ certified strictly inexact by $S^1$ excess $+1.252\times 10^{-12}$)
  - $n=9$: $70$ tested ($16$ exact, $54$ inexact, $0$ disagree)
- **Effective-resistance bounds on the $449$ graphs:**
  - Necessary bound ($\max_{e \in E_{\text{viol}}} w_e R_{\text{sat}}(e) \le 1$) violated on exact instances: **`0 / 183`** (both for *any* optimal $x$ and for *all* optimal $x$).
  - Sufficient bound ($\sum_{e \in E_{\text{viol}}} w_e R_{\text{sat}}(e) \le 1$) holds on **`153`** instances, of which **`153 / 153` are exact** (`0` false positives; `suff_any == suff_all` on all 449 instances).
  - Multi-optimum exact instances (`11` found): `max |Z_{x^(1)} - Z_{x^(2)}| <= 1e-10` across all global optima on **`11 / 11`** instances.
- **Clarabel vs. SCS cross-check on original `SEED = 20261229` instances:**
  - Across all 360 cycles: $\max |\text{SDP}_{\text{Clarabel}} - \text{SDP}_{\text{SCS}}| = 3.87 \times 10^{-9}$.
  - Across all 216 graphs: $\max |\text{SDP}_{\text{Clarabel}} - \text{SDP}_{\text{SCS}}| = 1.79 \times 10^{-8}$.

---

## Task 4 — Lean 4 Compilation, Axioms, Statement Adequacy, and Mutant Analysis

### Commands & Compilation Summary
Executed sequentially on core 3 inside `<lean-project>` (leaving that project completely unmodified) under `Lean (version 4.34.0-rc2, commit 6a10ac8c22be, Release)`; full compiler output archived in `<OUT>/lean_verification_output.txt`:

```bash
taskset -c 3 nice -n 19 bash -c '
  cd <lean-project>
  lake env lean <checkout>/experiments/CV1_certificats_duaux/lean/SeriesCriterion.lean
  lake env lean <OUT>/lean/SeriesCriterion_axioms.lean
  # + 3 existing mutants (M1..M3), 3 new verifier mutants (M4..M6), and RefuteAllMutants.lean
'
```

| File | Expected Exit | Actual Exit | Outcome |
|---|---:|---:|---|
| `SeriesCriterion.lean` (original) | `0` | **`0`** | Clean compile, zero warnings, zero `sorry` |
| `SeriesCriterion_axioms.lean` (`#print axioms`) | `0` | **`0`** | Standard axioms only (`propext`, `Classical.choice`, `Quot.sound`) |
| `M1_sum_not_reciprocal.lean` (existing mutant) | $\ne 0$ | **`1`** | Rejected; formally refuted by `refute_M1` |
| `M2_strict.lean` (existing mutant) | $\ne 0$ | **`1`** | Rejected; formally refuted by `refute_M2` |
| `M3_one_bond.lean` (existing mutant) | $\ne 0$ | **`1`** | Rejected; formally refuted by `refute_M3` |
| `M4_parallel_conductance_sum.lean` (new mutant) | $\ne 0$ | **`1`** | Rejected; formally refuted by `refute_M4` |
| `M5_off_by_one_closing_bond.lean` (new mutant) | $\ne 0$ | **`1`** | Rejected; formally refuted by `refute_M5` |
| `M6_drop_weight_positivity.lean` (new mutant) | $\ne 0$ | **`1`** | Rejected; formally refuted by `refute_M6` |
| `RefuteAllMutants.lean` (formal `¬ Stmt` proofs) | `0` | **`0`** | Machine-proves all 6 mutants are false (`[propext, Classical.choice, Quot.sound]`) |

### `#print axioms` Output
```text
'Convergence.series_criterion' depends on axioms: [propext, Classical.choice, Quot.sound]
'Convergence.cycle_certificate_psd_iff' depends on axioms: [propext, Classical.choice, Quot.sound]
'Convergence.equal_weights_not_psd' depends on axioms: [propext, Classical.choice, Quot.sound]
```

### Statement Adequacy Assessment
1. **Scope vs. §7 table:** `SeriesCriterion.lean` formalizes the exact PSDness of the scalar potential quadratic form `cycleForm n w a φ = ∑ j ∈ range n, w j * (φ (j + 1) - φ j)^2 - a * (φ n - φ 0)^2` on $n + 1$ vertices ($n$ satisfied bonds + $1$ closing violated bond, i.e., cycle length $N = n + 1$). Quantifying over `φ : ℕ → ℝ` is equivalent to `Fin (n + 1) → ℝ` since indices $> n$ do not appear. The note (§3, §7) accurately states that matrix-level `Matrix.PosSemidef` and weak SDP duality are not yet formalized in this file.
2. **Gauge & minimum-weight choice:** The note works in the gauge where only the weakest bond ($a = w_{\min}$) is violated, whereas Lean does not assume `∀ j < n, a ≤ w j`. This is *stronger* and completely sound: whenever $a > w_{j_0}$ for some $j_0 < n$, $a \sum_{j < n} 1/w_j \ge a / w_{j_0} > 1$, so `cycle_certificate_psd_iff` automatically proves that violating a non-minimal single bond can never yield a PSD certificate. Gauge reduction from arbitrary odd-minus-sign cycles to 1 violated bond is treated in prose, not in Lean.
3. **Sign conventions:** Positive parameters $w_j > 0$ and $a \ge 0$ represent bond magnitudes, and frustration is encoded by the minus sign on $-a(\varphi_n - \varphi_0)^2$, matching $\varphi^T(L_{\text{sat}} - L_{\text{viol}})\varphi$. Writing `a * ∑ (1 / w j) ≤ 1` instead of `1 / a ≥ ∑ (1 / w j)` avoids division by zero at `a = 0`.
4. **`n = 0` and `n = 1` edge cases:** Because total cycle length is $N = n + 1$:
   - At `n = 0` (a 1-vertex self-loop $(0,0)$ with 0 satisfied bonds), `cycleForm 0 w a φ = 0 - a * (φ 0 - φ 0)^2 = 0` and `a * 0 = 0 ≤ 1`, so both theorems hold degenerately (`True ↔ True`).
   - At `n = 1` (a 2-bond multigraph digon), equal weights give `c * (1/c) = 1 ≤ 1` (`cycleForm = 0 ≥ 0`), which is why `equal_weights_not_psd` rightly requires `hn : 2 ≤ n` ($\iff N = n + 1 \ge 3$ bonds, covering all simple-graph cycles).
5. **`ha : 0 ≤ a` hypothesis:** Adequate for all frustrated cycles ($a > 0$) and degenerate open paths ($a = 0$). Interestingly, `series_criterion` and `cycle_certificate_psd_iff` remain true *even for $a < 0$* (without `ha : 0 ≤ a`!), where $a < 0$ corresponds to a *satisfied* closing bond of weight $-a > 0$ (an unfrustrated cycle: LHS is a sum of nonnegative squares, RHS has $a \sum 1/w_j \le 0 \le 1$). Thus `ha : 0 ≤ a` is needed only by the proof line `mul_le_mul_of_nonneg_left hT ha`, not by the truth of the equivalence.
6. **Strict positivity `hw : ∀ j < n, 0 < w j`:** Essential in Lean because `1 / (0 : ℝ) = 0` by total division; relaxing `0 < w j` to `0 ≤ w j` makes the statement false (tested in Mutant `M6`).

### Verification of Existing Mutants (`M1`–`M3`) and New Verifier Mutants (`M4`–`M6`)

All six mutants are **genuinely false mathematical statements** (both rejected by `lake env lean` with exit code `1` *and* formally negated in `RefuteAllMutants.lean` with exit code `0`):

- **Existing `M1_sum_not_reciprocal.lean`** (`a * ∑ w j ≤ 1` instead of `a * ∑ (1 / w j) ≤ 1` in `series_criterion`):
  - *Numeric counterexample:* $n = 2$, $w_0 = w_1 = \tfrac{1}{2}$, $a = 1$. Mutant RHS is $1 \cdot (\tfrac{1}{2} + \tfrac{1}{2}) = 1 \le 1$ (True), but at $d_0 = d_1 = 1$, LHS requires $1 \cdot (1 + 1)^2 = 4 \le \tfrac{1}{2} + \tfrac{1}{2} = 1$ (False).
- **Existing `M2_strict.lean`** (`< 1` instead of `≤ 1` in `cycle_certificate_psd_iff`):
  - *Numeric counterexample:* $n = 2$, $w_0 = w_1 = 2$, $a = 1$. For all $\varphi$, `cycleForm` $= 2(\varphi_1 - \varphi_0)^2 + 2(\varphi_2 - \varphi_1)^2 - (\varphi_2 - \varphi_0)^2 = ((\varphi_1 - \varphi_0) - (\varphi_2 - \varphi_1))^2 \ge 0$ (LHS True), whereas mutant RHS is $1 \cdot (\tfrac{1}{2} + \tfrac{1}{2}) = 1 < 1$ (False).
- **Existing `M3_one_bond.lean`** (`1 ≤ n` instead of `2 ≤ n` in `equal_weights_not_psd`):
  - *Numeric counterexample:* $n = 1$, $c = 1$. For all $\varphi$, `cycleForm 1 (fun _ => 1) 1 φ` $= (\varphi_1 - \varphi_0)^2 - (\varphi_1 - \varphi_0)^2 = 0 \ge 0$, so `∀ φ, 0 ≤ cycleForm ...` is True and its negation is False.
- **New `M4_parallel_conductance_sum.lean`** (`(∀ φ, 0 ≤ cycleForm n w a φ) ↔ a ≤ ∑ j ∈ range n, w j`, confusing series resistance with inverse parallel conductance):
  - *Numeric counterexample:* $n = 2$, $w_0 = w_1 = 1$, $a = 1$. RHS is $1 \le 1 + 1 = 2$ (True), but at $\varphi = (0, 1, 2)$, `cycleForm` $= 1 + 1 - 4 = -2 < 0$ (LHS False).
- **New `M5_off_by_one_closing_bond.lean`** (off-by-one closing bond `a * (φ (n - 1) - φ 0)^2` in `cycleForm`, testing definition-to-theorem assembly):
  - *Numeric counterexample:* $n = 2$, $w_0 = w_1 = 1$, $a = 1$. Mutated `cycleForm` $= (\varphi_1 - \varphi_0)^2 + (\varphi_2 - \varphi_1)^2 - (\varphi_1 - \varphi_0)^2 = (\varphi_2 - \varphi_1)^2 \ge 0$ for all $\varphi$ (LHS True), whereas RHS is $1 \cdot (1 + 1) = 2 \le 1$ (False).
- **New `M6_drop_weight_positivity.lean`** (relaxing `0 < w j` to `0 ≤ w j`, testing necessity of strict positivity against Lean's `1 / 0 = 0`):
  - *Numeric counterexample:* $n = 1$, $w_0 = 0$, $a = 1$. In Lean, RHS is $1 \cdot (1 / 0) = 0 \le 1$ (True), whereas at $\varphi = (0, 1)$, `cycleForm` $= 0 - 1 = -1 < 0$ (LHS False).

---

## Task 5 — Line-by-Line Audit of Every Quoted Number Against `run_output.json`

### A. `program/CONVERGENCE_CERTIFICATS.md`

| Line | Quoted Value / Claim | Reference in `run_output.json` / Code | Status |
|---:|---|---|---|
| 45 | `4-cycle`, `+1` on 3 bonds, `−1` on 1 bond | `check_certificats.py:182` (`s/2.0`) | Exact match |
| 48 | CHSH discrete maximum `2` | `chsh.discrete = 2.0` | Exact match |
| 50, 53 | Tsirelson `2√2`; `SDP = 2,8284271246` | `chsh.sdp = 2.8284271245700476` (rounds to `.8284271246`) | Exact match |
| 57 | Equal-weight CHSH criterion `1 ≥ 3` (false) | $1/c \ge 3/c \iff 1 \ge 3$ | Exact match |
| 58 | Negative eigenvalue `−0,618` | `chsh.certificate_lam_min_at_best_x = -0.6180339887498948` | Exact match |
| 74 | At least `trois` bonds; `Trois` mutants fail | `hn : 2 ≤ n` ($2+1=3$ bonds); `M1..M3` exit `1` | Exact match |
| 91 | `216` small graphs | `graphs.instances = 216` (`set_aside = 0`) | Exact match |
| 92 | `L_viol ⪯ L_sat ⟺ SDP exact : 0 désaccord` | `graphs.disagree_loewner = 0` | Exact match |
| 93 | Necessary bound never violated on exact case | `graphs.necessary_violated_on_exact = 0` (on `106` exact) | Exact match |
| 94 | Sufficient bound true on `82` cases, all exact | `graphs.sufficient_true = 82`, `sufficient_true_but_inexact = 0` | Exact match |
| 118–120 | Pentagon Tour 1 `231 / 429`, Tour 2 `0 / 3 969`, `f* = (4−2m)/(4−m)` | Out-of-repo Drive study (explicitly disclosed in §5 & §8) | **Not in `run_output.json` (unverified, as disclosed)** |
| 130 | WP5 H2 parameter `p = 0,3` | External WP5 pre-registration reference | Out-of-scope of `run_output.json` |
| 136 | Tolerance `1e-5` too coarse | Verified by Run 1 reconstruction on `SEED = 20261229` | Confirmed |

### B. `experiments/CV1_certificats_duaux/README.md`

| Line | Quoted Value / Claim | Reference in `run_output.json` / Replay | Status |
|---:|---|---|---|
| 10 | `graine 20261229` | `seed = 20261229` | Exact match |
| 11 | `environ 5 s sur un cœur` | Single-core replay completed in `< 10 s` | Match |
| 12 | `Lean 4 v4.34.0-rc2` | `Lean (version 4.34.0-rc2, ...)` | Exact match |
| 13, 68 | `trois énoncés faux`, exit code `1` | `M1`, `M2`, `M3` all exit with code `1` | Exact match |
| 18 | `SCS 3.4.0`, precision `1e-10` | `scs.__version__ == "3.4.0"`, `eps_abs=eps_rel=1e-10` | Exact match |
| 20 | Cycles lengths `3 à 8`, `359` instances, `99` exact, `260` inexact | `range(3,9)`, `instances=359`, `exact=99`, `inexact=260` | Exact match |
| 21–22 | `1` set aside, `0 désaccord` | `cycles.set_aside = 1`, `cycles.disagree = 0` | Exact match |
| 24–25 | Graphs `n = 4 à 8`, `216` instances, `106` exact, `110` inexact | `range(4,9)`, `instances=216`, `exact=106`, `inexact=110` | Exact match |
| 26 | `SDP exact ⟺ L_viol ⪯ L_sat : 0 désaccord` | `graphs.disagree_loewner = 0` | Exact match |
| 27 | Necessary bound holds on all exact instances | `graphs.necessary_violated_on_exact = 0` | Exact match |
| 28 | Sufficient bound true on `82` instances, all exact | `sufficient_true = 82`, `sufficient_true_but_inexact = 0` | Exact match |
| 29 | CHSH discrete `2`, SDP `2,8284271246`, `2√2 = 2,8284271247` | `2.0`, `2.8284271245700476`, `2.8284271247461903` | Exact match (all 10 decimals) |
| 30 | CHSH min eigenvalue `−0,618`, `1 ≥ 3` false | `-0.6180339887498948` | Exact match |
| 31 | Wrong criterion `(Σw au lieu de Σ1/w)` disagrees on `260` cases | `wrong_criterion_disagree = 260` | **Count matches, description inaccurate** (code tests `w[m] <= sum(w)`, always `True`; literal `w[m]*sum(w) <= 1` gives `115`) |
| 32 | Mutated certificate (`0,9`) fails on `99` cases where true passes | `mutated_cert_fails_where_true_passes = 99` | Exact match |
| 35 | Log-uniform `[0,2 ; 5]`, `n ≤ 8` | `np.log(0.2), np.log(5.0)`, `n in range(4,9)` | Exact match |
| 46–51 | Journal Run 1 (`1e-5`): `2` cycle & `1` graph disagreements; gaps `5,6e-6`, `7,1e-6` at margins `−0,008`, `−0,013`; exact gap `≤ 1,3e-10`; Run 2 `[1e-8, 1e-6]` | Reconstructed on `SEED = 20261229`: cycles `(5.61e-6, -0.00800)` & `(7.13e-6, -0.01347)` (+1 set aside at `-0.00085`), 1 graph (`6.68e-6`), max exact gap `1.24e-10` | **All historical diagnostics verified** |
| 55–57 | `#print axioms` output for 3 theorems | Matches `SeriesCriterion_axioms.lean` output verbatim | Exact match |
