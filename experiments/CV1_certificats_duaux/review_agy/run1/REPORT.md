ACCEPT_WITH_NOTES

# Independent Cross-Model Verification Report — CV1 (`4e3b700`)

- **Repository / Commit audited:** `SocrateAI-Scientific-FrustratedOptimality` @ `4e3b700` (detached worktree `<checkout>`)
- **Files reviewed (and nothing else in the repository):**
  1. `program/CONVERGENCE_CERTIFICATS.md`
  2. `experiments/CV1_certificats_duaux/README.md`
  3. `experiments/CV1_certificats_duaux/check_certificats.py`
  4. `experiments/CV1_certificats_duaux/run_output.json`
  5. `experiments/CV1_certificats_duaux/lean/SeriesCriterion.lean`
  6. `experiments/CV1_certificats_duaux/lean/mutants/M1_sum_not_reciprocal.lean`, `M2_strict.lean`, `M3_one_bond.lean`
- **Verifier environment:** Independent model family (Gemini Carbon), single-core low-priority execution (`taskset -c 3 nice -n 19`), zero edits to repository or external Lean project.
- **Artifacts produced in `<OUT>/`:**
  - `REPORT.md` (this report)
  - `rerun_output.json` (Task 2 exact replay output)
  - `independent_verify_carbon.py` and `independent_verify_output.json` (Task 3 Clarabel + Burer–Monteiro recomputation & adversarial suite)
  - `lean_check/SeriesCriterion_axioms.lean`, `lean_check/M4_weakest_bond_sufficient.lean`, `lean_check/M5_nonneg_weights_div_zero.lean`, `lean_check/M6_off_by_one_closing_vertex.lean`, `lean_check/Counterexamples_verified.lean`, `lean_check/compile_results.txt`, `lean_check/m5_and_refutations.txt`, `lean_check/counterexamples_axioms.txt` (Task 4 Lean checks)
  - `audit_numbers.py` and `audit_numbers_output.json` (Task 5 line-by-line numerical & Run-1 journal audit)

---

## Executive Summary of Verdict (`ACCEPT_WITH_NOTES`)

Every core mathematical theorem, numerical check, and Lean 4 proof under review withstands refutation:
- `check_certificats.py` replays **byte-for-byte identically** against `run_output.json` (`SHA-256: 3694663d36fbe4dfef03c5a71b1793622fd3603d3ab16b22bd505e441c18a2bb`, exit code `0`).
- Independent recomputation using **Clarabel 0.11.1** (solving the **primal** Goemans–Williamson SDP to `1e-13`) cross-checked against multi-start **Burer–Monteiro** block-coordinate ascent on a fresh seed (`987654321`) across **960 weighted cycles** ($L = 3..10$) and **480 non-Erdős–Rényi, non-$\pm J$, non-Gaussian random graphs** ($n = 4..9$), plus 5 adversarial edge-case constructions, found **0 disagreements**.
- `SeriesCriterion.lean` compiles cleanly under `leanprover/lean4:v4.34.0-rc2` using only `[propext, Classical.choice, Quot.sound]`. All 3 existing mutants (`M1`–`M3`) and 3 new verifier mutants (`M4`–`M6`) fail compilation (`EXIT_CODE=1`) and have machine-checked negations (`¬ Statement`) proved in `Counterexamples_verified.lean` (`EXIT_CODE=0`).
- Every number quoted in `README.md` (including the Run-1 journal diagnostic numbers) and `CONVERGENCE_CERTIFICATS.md` matches `run_output.json` and seed `20261229`.

The verdict is **`ACCEPT_WITH_NOTES`** (rather than unconditional `ACCEPT`) due to five non-fatal mathematical, citation, and formalization notes that should be recorded before downstream Lean formalization (§7) or tier promotion:
1. **Inline proof in §4 omits the range condition $b \in \operatorname{im}(L)$:** As written, $w_e b b^\top \preceq L \iff w_e b^\top L^+ b \le 1$ is false when $G_{\text{sat}}$ is disconnected across $e$ (e.g. $L = 0 \implies L^+ = 0 \implies w_e b^\top L^+ b = 0 \le 1$, while $w_e b b^\top \not\preceq 0$). The bounds themselves remain true when $R_{\text{sat}}(e) := +\infty$ for $b_e \notin \operatorname{im}(L_{\text{sat}})$ (as `check_certificats.py` implements), and at any discrete optimum $x^*$ a cut-flip argument guarantees $b_e \in \operatorname{im}(L_{\text{sat}}(x^*))$ automatically; however, the planned §7 Lean target must include $b_e \in \operatorname{im}(L_{\text{sat}})$ or `ENNReal`-valued resistance.
2. **Published literature for the §4 bounds:** The signed-Laplacian PSD problem $L_+ - L_- \succeq 0$ via effective resistances is published in control/spectral-graph literature — specifically **Zelazo & Bürger (2014, `arXiv:1408.2187`, Thms. III.3–III.4)**, **Chen et al. (CDC 2016; IEEE TAC 2021, `arXiv:2009.03581`, Thm. 3)**, and **Wei et al. (2018, `arXiv:1803.05640`, Thm. 3)**, which establish $L_+ - L_- \succeq 0 \iff (\forall e \in E_-, b_e \in \operatorname{im}(L_+)) \wedge \|W_-^{1/2} B_-^\top L_+^\dagger B_- W_-^{1/2}\|_2 \le 1$ (whose diagonal and trace bounds are immediately $\max_e w_e R_+(e) \le 1$ and $\sum_e w_e R_+(e) \le 1$), alongside **Spielman & Woo (2009, `arXiv:0903.2816`)** / **Boman & Hendrickson (2003)** for $\operatorname{tr}(B^+ A) = \sum_e w_A(e) R_B(e)$. (The note explicitly disclaims novelty in §4 and §8, so no false novelty claim was made.)
3. **Citation precision in §1 (`Bandeira 2015, lemme 2.2`):** Bandeira (`arXiv:1504.03987`, Lemma 2.2, p. 6) proves only the *sufficient* strict condition $\lambda_2(\operatorname{Diag}(x \circ Yx) - Y) > 0$ for *uniqueness* of the rank-1 SDP optimum. At exactness boundaries, $\lambda_2(Z_x) = 0$ occurs while the SDP remains exact. The `iff` characterization ($Z_x \succeq 0$) belongs to Delorme–Poljak (1993) / Laurent–Poljak (1995) and appears explicitly in Hong–Lee–Wei (`arXiv:2109.02238`, §5.1 & Lemma 1).
4. **Multiple discrete optima in §4 ($\pm J$ corollary) & operational scope in §6 (H2 caution):** The uniqueness hypothesis at the end of the §4 $\pm J$ corollary (*"Si cet optimum est le seul (au signe près)"*) is unnecessary (logically weaker than proved, hence valid): whenever the SDP is exact, *every* discrete optimum $x^*$ satisfies $Z_{x^*} \succeq 0$ (with the identical matrix $Z_{x^*} = S^*$). In §6, calling $\max_e w_e R_{\text{sat}}(e) \le 1$ *"un test nécessaire bon marché"* leaves implicit that refuting global SDP exactness (unlike certifying exactness via $Z_x \succeq 0$) requires already knowing a true global discrete optimum $x^*$; also $G(n, p=0.3)$ is dense ($\Theta(n^2)$ edges), despite the preceding bullet saying *"instances ±J creuses"*.
5. **Minor `README.md` / negative-control details:** In `check_certificats.py` line 129, `wrong = w[m] <= np.sum(np.delete(w, m))` is tautologically `True` for all positive weights on $L \ge 3$ (since $w_m = \min_j w_j$), rather than replacing $\sum 1/w_j$ by $\sum w_j$ as `README.md` line 34 phrases it (`a * ∑ w_j ≤ 1`), explaining why `wrong_criterion_disagree == inexact == 260`. In `README.md` line 69, describing `cycle_certificate_psd_iff` as *"C'est la nécessité pour toute longueur"* blurs that `cycle_certificate_psd_iff` proves `↔` for `cycleForm ≥ 0`.

---

## Task 1 — Mathematical Audit & Literature Search

### 1(a) Exactness at $x \in \{\pm 1\}^n \iff Z_x = \operatorname{Diag}(x \circ Jx) - J \succeq 0$
- **Implicit assumption:** $J \in \mathbb{R}^{n \times n}$ must be symmetric ($J = J^\top$), stated in `check_certificats.py` line 3 (`J symmetric, zero diagonal`) though left implicit in §1 of the note. (A non-zero diagonal on symmetric $J$ cancels out in $Z_x = \operatorname{Diag}(x \circ Jx) - J$ because $x_i^2 = 1$.)
- **Strong duality and attainment:** Both the primal GW SDP $\max\{\langle J, X \rangle : X \succeq 0, \operatorname{diag}(X) = \mathbf{1}\}$ and its dual $\min\{\mathbf{1}^\top y : \operatorname{Diag}(y) - J \succeq 0\}$ are strictly feasible ($X = I_n \succ 0$ and $y = (\lambda_{\max}(J) + 1)\mathbf{1}$). By Slater's condition on both sides, strong duality holds and both primal and dual optima are **attained**.
- **Both directions:**
  - ($\Leftarrow$) If $Z_x \succeq 0$, then $y = x \circ Jx$ is dual feasible with objective $\sum_i x_i (Jx)_i = x^\top J x = \langle J, xx^\top \rangle$, so by weak duality $X = xx^\top$ is primal optimal (and $x$ is simultaneously certified to be a global discrete optimum in $\{\pm 1\}^n$).
  - ($\Rightarrow$) If $X = xx^\top$ is primal optimal, let $y^*$ be an attained dual optimum with $S^* = \operatorname{Diag}(y^*) - J \succeq 0$ and $\mathbf{1}^\top y^* = x^\top J x$. Then $x^\top S^* x = \sum_i y_i^* x_i^2 - x^\top J x = 0$. Since $S^* \succeq 0$, $\|(S^*)^{1/2} x\|_2^2 = 0 \implies S^* x = 0 \implies y_i^* x_i = (Jx)_i \implies y_i^* = x_i(Jx)_i$. Thus $y^*$ is uniquely forced to equal $x \circ Jx$, and $Z_x = S^* \succeq 0$.
- **Gauge transformation:** Conjugating $Z_x$ by the orthogonal involution $\operatorname{Diag}(x)$ yields, for $i \neq j$, $(\operatorname{Diag}(x) Z_x \operatorname{Diag}(x))_{ij} = -x_i J_{ij} x_j$ (which equals $-|J_{ij}|$ on satisfied bonds $J_{ij} x_i x_j > 0$ and $+|J_{ij}|$ on violated bonds $J_{ij} x_i x_j < 0$), and row sums $(\operatorname{Diag}(x) Z_x \operatorname{Diag}(x)) \mathbf{1} = \operatorname{Diag}(x) Z_x x = 0$. Hence $\operatorname{Diag}(x) Z_x \operatorname{Diag}(x) = L_{\text{sat}}(x) - L_{\text{viol}}(x)$, and $Z_x \succeq 0 \iff L_{\text{viol}}(x) \preceq L_{\text{sat}}(x)$.
- **Citation check (Note 3):** In `arXiv:1504.03987` (p. 6), Bandeira's Lemma 2.2 states: *"Let $D = D[\operatorname{diag}(x)Y\operatorname{diag}(x)]$. As long as $\lambda_2(D - Y) > 0$, $X = xx^\top$ is the unique optimal solution of (3)."* Thus Bandeira Lemma 2.2 gives strict sufficiency for uniqueness, whereas the exactness `iff` ($Z_x \succeq 0$, allowing $\lambda_2(Z_x) = 0$) is due to Delorme–Poljak (1993) / Laurent–Poljak (1995) and Hong–Lee–Wei (`arXiv:2109.02238`, §5.1 & Lemma 1).

### 1(b) CHSH as Goemans–Williamson Relaxation of a Signed 4-Cycle
- With vertex ordering $(A_0, A_1, B_0, B_1) = (0, 1, 2, 3)$ and $J_{02} = J_{03} = J_{12} = +1/2$, $J_{13} = -1/2$ (factor $1/2$ because $x^\top J x = 2 \sum_{u<v} J_{uv} x_u x_v$), $x^\top J x = A_0 B_0 + A_0 B_1 + A_1 B_0 - A_1 B_1$.
- **Discrete value = 2:** Since $\prod_{e \in C_4} \operatorname{sgn}(J_e) = -1$, any $x \in \{\pm 1\}^4$ satisfies an odd number of violated bonds (1 or 3), giving $x^\top J x \in \{3 - 1, 1 - 3\} = \{2, -2\}$, maximum $2$.
- **GW SDP value = $2\sqrt{2}$ (Tsirelson):** Because $C_4$ is bipartite between $\{A_0, A_1\}$ and $\{B_0, B_1\}$ ($J_{01} = J_{23} = 0$), the full elliptope relaxation $\max_{X \succeq 0, \operatorname{diag}(X)=1} \langle J, X \rangle$ imposes no constraint between $u_{A_0}, u_{A_1}$ or between $u_{B_0}, u_{B_1}$ and therefore coincides identically with Tsirelson's bipartite XOR-game vector value. Analytically:
  - Primal witness: $u_{A_0} = (1,0), u_{A_1} = (0,1), u_{B_0} = (\frac{1}{\sqrt{2}}, \frac{1}{\sqrt{2}}), u_{B_1} = (\frac{1}{\sqrt{2}}, -\frac{1}{\sqrt{2}})$ achieves $4 \cdot \frac{1}{\sqrt{2}} = 2\sqrt{2}$.
  - Dual witness: $y = \frac{1}{\sqrt{2}} \mathbf{1}_4$ gives $\operatorname{Diag}(y) - J = \begin{pmatrix} \frac{1}{\sqrt{2}} I_2 & -\frac{1}{2} H \\ -\frac{1}{2} H^\top & \frac{1}{\sqrt{2}} I_2 \end{pmatrix}$ with $H = \begin{pmatrix} 1 & 1 \\ 1 & -1 \end{pmatrix}$, whose Schur complement is $\frac{1}{\sqrt{2}} I_2 - \frac{\sqrt{2}}{4} H H^\top = 0 \succeq 0$, certifying $\operatorname{val}(\text{SDP}) = \mathbf{1}^\top y = 2\sqrt{2}$.
- **Certificate spectrum:** At $x^* = (1,1,1,1)^\top$, in path order $(A_1, B_0, A_0, B_1)$, $2 Z_{x^*} = \begin{pmatrix} 0 & -1 & 0 & 1 \\ -1 & 2 & -1 & 0 \\ 0 & -1 & 2 & -1 \\ 1 & 0 & -1 & 0 \end{pmatrix}$, whose exact eigenvalues are $\{1 - \sqrt{5}, 0, 2, 1 + \sqrt{5}\}$, so $\lambda_{\min}(Z_{x^*}) = \frac{1 - \sqrt{5}}{2} = -0.6180339887498948\dots$
- *Terminology note:* Throughout §1–§2, the note uses "le Max-Cut" for the homogeneous Ising quadratic maximization $\max_{x \in \{\pm 1\}^n} x^\top J x$, which differs from the combinatorial cut value $\frac{1}{2}\sum_e w_e(1 - x_i x_j)$ by the constant offset $\frac{1}{2}\sum_e w_e$ under $w_e = -2 J_e$.

### 1(c) Weighted Cycle Criterion (Both Directions) & Accuracy of `arXiv:2109.02238` Citation
- **Accuracy of citation:** We inspected the primary text of D. Hong, H. Lee, and A. Wei, *"Optimal solutions and ranks in the max-cut SDP"*, `arXiv:2109.02238v1` (p. 7, Theorem 2, and pp. 11–13, §5.2). In their Max-Cut convention ($\max \frac{1}{4} L(G, w^{\text{HLW}}) \bullet X$, so $w_e^{\text{HLW}} = -2 J_e$), Theorem 2 states that $C_n$ admits a rank-1 optimal primal SDP solution (which by their Definition 1 on p. 5 is SDP exactness) **if and only if** either:
  1. *There are an even number of positively weighted edges in $C_n$* (under $w_e^{\text{HLW}} = -2 J_e$, an even number of antiferromagnetic $J_e < 0$, i.e. an **unfrustrated** cycle, always exact); or
  2. *There exists an index $m$ such that $\frac{1}{|w_m|} \ge \sum_{i \neq m} \frac{1}{|w_i|}$*.
- **Both directions & ties:** On a frustrated cycle ($N \ge 3$, $w_i = |J_i| > 0$, $\prod_i \operatorname{sgn}(J_i) = -1$), every spin vector $x \in \{\pm 1\}^N$ violates an odd number $k \ge 1$ of bonds, and any odd-sized subset of bonds is realizable; hence $x^\top J x = 2\sum_i w_i - 4\sum_{i \in V_{\text{viol}}(x)} w_i$ is maximized iff $x$ violates a single bond $m$ attaining $w_m = \min_i w_i = w_{\min}$.
  - If $w_{\min}$ is unique, $Z_{x^*} \succeq 0 \iff w_{\min} \sum_{j \neq m} \frac{1}{w_j} \le 1 \iff \frac{1}{w_{\min}} \ge \sum_{j \neq m} \frac{1}{w_j}$.
  - If $w_{\min}$ is **not** unique ($w_{m_1} = w_{m_2} = a > 0$ with $N \ge 3$), then at every discrete optimum $x^*$ (violating either $m_1$ or $m_2$), $a \sum_{j \neq m_1} \frac{1}{w_j} = 1 + a \sum_{j \notin \{m_1, m_2\}} \frac{1}{w_j} > 1$, so $Z_{x^*} \not\succeq 0$ for every discrete optimum $x^*$, the SDP is strictly inexact, and $\frac{1}{w_{\min}} \ge \sum_{j \neq \min} \frac{1}{w_j}$ is also false. Thus both directions hold unconditionally, and the citation to `arXiv:2109.02238`, Theorem 2 is completely accurate.

### 1(d) Effective-Resistance Bounds, Edge Cases, Counterexample Search, and Literature
- **Counterexample search (disconnected $G_{\text{sat}}$ and multiple optimal $x$):**
  1. **Disconnected $G_{\text{sat}}$ at arbitrary $x$ (Note 1):** For a positive semidefinite Laplacian $L \succeq 0$ and $w_e > 0$, the generalized Schur complement (Albert 1969; see also Bhardwaj et al. `arXiv:2505.05200` §4.2.2b) gives
     $$w_e b_e b_e^\top \preceq L \iff b_e \in \operatorname{im}(L) \;\text{ and }\; w_e b_e^\top L^+ b_e \le 1.$$
     The inline proof in `CONVERGENCE_CERTIFICATS.md` §4 (`w_e b b^T <= L <=> w_e b^T L^+ b <= 1`) omits $b \in \operatorname{im}(L)$. Without it, taking $n=2$, $L_{\text{sat}} = 0$, $b_e = (1,-1)^\top$, $w_e = 1$ gives $w_e b_e^\top L_{\text{sat}}^+ b_e = 0 \le 1$ even though $w_e b_e b_e^\top \not\preceq 0$ (verified numerically in `adversarial_edge_cases.nonoptimal_x_disconnected_sat`). With the electrical definition $R_{\text{sat}}(e) = +\infty$ when $b_e \notin \operatorname{im}(L_{\text{sat}})$ (implemented in `check_certificats.py` lines 95–97), both the necessary bound ($w_e R_{\text{sat}}(e) \le 1 \implies R_{\text{sat}}(e) < \infty$) and the sufficient bound ($\sum_e w_e R_{\text{sat}}(e) \le 1 \implies \forall e, R_{\text{sat}}(e) < \infty \implies L_e \preceq R_{\text{sat}}(e) L_{\text{sat}}$) hold for **all** $x \in \{\pm 1\}^n$ without exception.
  2. **Disconnected $G_{\text{sat}}$ at a discrete optimum $x^*$:** Even better, at any discrete optimum $x^* \in \arg\max_{x \in \{\pm 1\}^n} x^\top J x$, **no violated edge $e = (u,v)$ ($w_e > 0$) can ever connect two distinct connected components of $G_{\text{sat}}(x^*)$**. *Proof:* If $C_u$ is the connected component of $u$ in $G_{\text{sat}}(x^*)$ and $v \notin C_u$, then $\delta_G(C_u) \cap E_{\text{sat}}(x^*) = \emptyset$, so every edge of $G$ crossing $\delta_G(C_u)$ is violated at $x^*$ (including $e$). Flipping $x_i^* \mapsto -x_i^*$ for $i \in C_u$ turns all edges of $\delta_G(C_u)$ from violated to satisfied and leaves all other edges unchanged, increasing $x^\top J x$ by $4 \sum_{f \in \delta_G(C_u)} w_f \ge 4 w_e > 0$, contradiction. In particular, **if $G$ is connected (with non-zero edge weights), $G_{\text{sat}}(x^*)$ is always connected** (confirmed across 463/463 connected graphs in Task 3), and if $G$ is disconnected, every violated edge lies inside one connected component of $G_{\text{sat}}(x^*)$ so $b_e \in \operatorname{im}(L_{\text{sat}}(x^*))$ still holds automatically.
  3. **Several optimal $x$:** Suppose $\arg\max_{x \in \{\pm 1\}^n} x^\top J x$ contains multiple sign vectors $x^{(1)}, \dots, x^{(k)}$ (not $\pm$ of each other).
     - If the SDP is **exact**, then every $x^{(r)}$ attains $\operatorname{val}(\text{SDP})$, so $X_r = x^{(r)}(x^{(r)})^\top$ is primal SDP optimal for *every* $r$. By complementary slackness with any dual optimum $y^*$, $y^* = x^{(r)} \circ (J x^{(r)})$ for all $r$: hence $Z_{x^{(1)}} = \dots = Z_{x^{(k)}} = S^* \succeq 0$ identically! In the gauge-rotated matrices $L_{\text{sat}}(x^{(r)}) - L_{\text{viol}}(x^{(r)}) = \operatorname{Diag}(x^{(r)}) S^* \operatorname{Diag}(x^{(r)}) \succeq 0$, the sets of satisfied and violated edges *can* differ across $r$ (our adversarial Case 3 on $n=6$ exhibits two optima with $\max_e w_e R_{\text{sat}}(e)$ equal to `0.6154` vs `0.3099`), yet $L_{\text{viol}}(x^{(r)}) \preceq L_{\text{sat}}(x^{(r)})$ and $\max_e w_e R_{\text{sat}}^{(r)}(e) \le 1$ hold at **every** discrete optimum $x^{(r)}$.
     - If the sufficient bound $\sum_e w_e R_{\text{sat}}(e) \le 1$ holds at *any* $x \in \{\pm 1\}^n$, then $Z_x \succeq 0$, which certifies both that $x$ is a discrete optimum and that the SDP is exact.
  - **Result of counterexample search:** **No counterexample exists** to either bound under $R_{\text{sat}}(e) \in [0, +\infty]$.
- **Literature search for the bounds in 1(d) (Note 2):**
  The exact signed-Laplacian PSD problem $L_+ - L_- \succeq 0$ and the effective-resistance domination bounds are **already published** in the networked-control and support-graph preconditioning literature (though usually motivated by consensus/microgrids/preconditioning rather than Max-Cut SDP certificates):
  1. **D. Zelazo and M. Bürger**, *"On the Definiteness of the Weighted Laplacian and its Connection to Effective Resistance"*, Proc. 53rd IEEE Conference on Decision and Control (CDC), pp. 2895–2900, 2014 (`arXiv:1408.2187`): Theorem III.3 proves $L_+ - w_e L_e \succeq 0 \iff w_e R_+(e) \le 1$ for one negative edge; Theorem III.4 proves $L_+ - L_- \succeq 0 \iff \max_{e \in E_-} w_e R_+(e) \le 1$ when negative edges belong to edge-disjoint biconnected path sets of $G_+$.
  2. **W. Chen, J. Liu, Y. Chen, S. Z. Khong, D. Wang, T. Başar, L. Qiu, and K. H. Johansson**, *"Characterizing the Positive Semidefiniteness of Signed Laplacians via Effective Resistances"*, Proc. 55th IEEE CDC, pp. 985–990, 2016, and journal version *"On Spectral Properties of Signed Laplacians with Connections to Eventual Positivity"*, *IEEE Trans. Automat. Control* 66(5):2173–2188, 2021 (`arXiv:2009.03581`, Theorem 3); and **J. Wei, A. Johansson, H. Sandberg, K. H. Johansson, and J. Chen**, *"Optimal Weight Allocation of Dynamic Distribution Networks and Positive Semi-definiteness of Signed Laplacians"*, `arXiv:1803.05640v2`, May 2018 (**Theorem 3, p. 5**): prove for arbitrary graphs (including disconnected $G_+$) that
     $$L_+ - L_- \succeq 0 \iff (\forall e \in E_-, \, b_e \in \operatorname{im}(L_+)) \;\wedge\; \| W_-^{1/2} B_-^\top L_+^\dagger B_- W_-^{1/2} \|_2 \le 1.$$
     Since $K := W_-^{1/2} B_-^\top L_+^\dagger B_- W_-^{1/2} \succeq 0$ has diagonal entries $K_{ee} = w_e R_+(e)$, the necessary and sufficient bounds of §4 are immediately $\max_e K_{ee} \le \|K\|_2 \le \operatorname{tr}(K) = \sum_e w_e R_+(e)$.
  3. **D. A. Spielman and J. Woo**, *"A Note on Preconditioning by Low-Stretch Spanning Trees"*, `arXiv:0903.2816`, 2009 (building on **E. G. Boman and B. Hendrickson**, *Support theory for preconditioning*, *SIAM J. Matrix Anal. Appl.* 25(3):694–717, 2003): explicitly uses $\operatorname{tr}(B^+ A) = \sum_{e \in E(A)} w_A(e) R_B(e)$ to bound $\lambda_{\max}(B^+ A) \le \sum_e w_A(e) R_B(e)$, i.e. $A \preceq (\sum_e w_A(e) R_B(e)) B$.

### 1(e) Audit of the $\pm J$ Corollary (§4) and the H2 Caution Paragraph (§6)
- **$\pm J$ Corollary (§4, lines 97–102):** Every sentence holds. In particular, if at a discrete optimum $x$ a violated unit-weight bond $e=(u,v)$ closes *only one* simple satisfied path $P$ of length $k \ge 2$ in $G_{\text{sat}}(x)$, then every edge of $P$ is a bridge separating $u$ and $v$ in $G_{\text{sat}}(x)$ (any cycle sharing an edge or two vertices with $P$ would yield a second simple path from $u$ to $v$), so $R_{\text{sat}}(u,v) = k \ge 2 > 1$ and $Z_x \not\succeq 0$. Moreover, the final qualification (*"Si cet optimum est le seul (au signe près), la relaxation est inexacte"*) is **not stronger than proved** — it is actually *weaker* than what holds, because as shown in 1(d), $Z_x \not\succeq 0$ at *any* single discrete optimum $x$ already implies the SDP relaxation is inexact even when other discrete optima exist!
- **H2 Caution Paragraph (§6, lines 118–126):** No sentence claims more than is proved (`equal_weights_not_psd` applies to every simple-graph frustrated cycle since simple cycles have $N \ge 3$ bonds; the text explicitly states *"Le théorème du cycle ne prouve pas H2"*). Two operational nuances (Note 4):
  1. Calling the §4 bound *"un test nécessaire bon marché"* for H2 requires already having a true global discrete optimum $x^*$ (finding/certifying $x^*$ on large frustrated $\pm J$ graphs when the SDP is inexact is NP-hard; at a suboptimal heuristic $x$, $w_e R_{\text{sat}}(e) > 1$ or $Z_x \not\succeq 0$ only refutes exactness *at $x$*). By contrast, the *sufficient* test ($Z_x \succeq 0$ or $\sum_e w_e R_{\text{sat}}(e) \le 1$) certifies global optimality and SDP exactness from any heuristic $x$.
  2. Line 120 refers to *"instances ±J creuses"* whereas line 124 specifies `Erdős–Rényi ±J, p = 0,3` (dense: average degree $0.3(n-1)$, $\approx 0.09(n-2)$ triangles per edge). On $G(n, 0.3)$ for $n \gtrsim 40$, parallel satisfied 2-paths drive single-edge $R_{\text{sat}}(e) = O(1/n) \le 1$ so the single-edge necessary bound holds even when $L_{\text{viol}} \preceq L_{\text{sat}}$ fails collectively across $\Theta(n^2)$ violated edges (which is completely consistent with the caution's warning *"des chemins satisfaits en parallèle font baisser $R_{\text{sat}}$, et la borne nécessaire du §4 peut alors tenir"*).

---

## Task 2 — Exact Replay of `check_certificats.py`

### Command Executed
```bash
taskset -c 3 nice -n 19 bash -c '
VENV_PY="$HOME/xdev/SocrateAI-Scientific-Kepa/python/.venv/bin/python"
"$VENV_PY" -I -c "import sys, numpy, scipy, scs; print(\"python:\", sys.version.split()[0], \"numpy:\", numpy.__version__, \"scipy:\", scipy.__version__, \"scs:\", scs.__version__)"
"$VENV_PY" -I <checkout>/experiments/CV1_certificats_duaux/check_certificats.py > <OUT>/rerun_output.json
echo "exit_code=$?"
sha256sum <checkout>/experiments/CV1_certificats_duaux/run_output.json <OUT>/rerun_output.json
cmp -s <checkout>/experiments/CV1_certificats_duaux/run_output.json <OUT>/rerun_output.json && echo "BYTE_FOR_BYTE_IDENTICAL"
'
```

### Verbatim Output
```text
python: 3.12.13 numpy: 2.6.0 scipy: 1.18.1 scs: 3.4.0
exit_code=0
3694663d36fbe4dfef03c5a71b1793622fd3603d3ab16b22bd505e441c18a2bb  <checkout>/experiments/CV1_certificats_duaux/run_output.json
3694663d36fbe4dfef03c5a71b1793622fd3603d3ab16b22bd505e441c18a2bb  <OUT>/rerun_output.json
BYTE_FOR_BYTE_IDENTICAL
```

---

## Task 3 — Independent Recomputation (Clarabel Primal SDP + Burer–Monteiro, Fresh Seed)

### Design & Compliance with Pre-Registration Guardrail
- **Script:** `<OUT>/independent_verify_carbon.py` (output saved to `independent_verify_output.json`).
- **Solvers:**
  1. **Clarabel 0.11.1** interior-point conic solver (`tol_gap_abs = tol_gap_rel = tol_feas = 1e-13`) solving the **primal** GW SDP ($\max \langle J, X \rangle$ subject to $\operatorname{diag}(X) = \mathbf{1}, X \in \mathbb{S}^n_+$) — distinct solver *and* primal rather than dual formulation compared to `check_certificats.py`'s dual SCS ADMM solver.
  2. Independent solver-free multi-start **Burer–Monteiro** block-coordinate ascent over unit vectors $v_i \in S^{n-1}$.
- **Seed & Distributions (strictly outside WP5 pre-registered families — zero $\pm J$ Erdős–Rényi graphs and zero Gaussian-$J$ graphs sampled):**
  - `SEED = 987654321`.
  - **Cycles ($L = 3..10$):** 100 frustrated + 20 unfrustrated cycles per length $L \in \{3,\dots,10\}$ (**960 cycles total**), edge magnitudes $\sim \operatorname{Uniform}(0.25, 4.0)$.
  - **Graphs ($n = 4..9$):** 80 fixed-edge-count uniform random graphs $G(n, m)$ per $n \in \{4,\dots,9\}$ (**480 graphs total**, including 17 disconnected graphs), with $m \sim \operatorname{Uniform}(\{n, \dots, \binom{n}{2}\})$, magnitudes $\sim \operatorname{Uniform}(0.25, 4.0)$, signs $\sim \operatorname{Uniform}(\{-1, +1\})$.

### Command Executed
```bash
taskset -c 3 nice -n 19 $HOME/xdev/SocrateAI-Scientific-Kepa/python/.venv/bin/python -I \
  <OUT>/independent_verify_carbon.py \
  > <OUT>/independent_verify_output.json
```

### Agreement Counts & Summary Results (`exit_code=0`, runtime `1m37s` on 1 core)
- **CHSH:** Discrete $= 2.0$; Clarabel primal SDP $= 2.8284271247461747$ ($|v_{\text{SDP}} - 2\sqrt{2}| = 1.55 \times 10^{-14}$); $\lambda_{\min}(Z_{x^*}) = -0.6180339887498948$.
- **Cycles ($L = 3..10$, 960 drawn):**
  - Frustrated tested: **798** (2 set aside within `MARGIN = 1e-3`), **142 exact**, **656 inexact**:
    - Per length `(exact / inexact / set_aside)`: $L=3$: `57/43/0`; $L=4$: `37/63/0`; $L=5$: `19/81/0`; $L=6$: `15/84/1`; $L=7$: `10/89/1`; $L=8$: `1/99/0`; $L=9$: `2/98/0`; $L=10$: `1/99/0`.
    - Four-way agreement (`SDP exact` $\iff$ `Z_x ⪰ 0 for some optimal x` $\iff$ `Z_x ⪰ 0 for ALL optimal x` $\iff$ `1/w_min ≥ Σ_{j≠min} 1/w_j`): **798 / 798 (0 disagreements)**.
  - Unfrustrated tested: **160 / 160 exact** and $Z_x \succeq 0$ (**0 disagreements**).
- **Random Graphs ($n = 4..9$, 480 drawn, 0 set aside):**
  - **183 exact**, **297 inexact** (per $n$ exact/inexact: $n=4$: `53/27`; $n=5$: `41/39`; $n=6$: `27/53`; $n=7$: `29/51`; $n=8$: `12/68`; $n=9$: `21/59`).
  - `SDP exact` $\iff$ `Z_x ⪰ 0` (`any` optimal $x$): **480 / 480 (0 disagreements)**.
  - `SDP exact` $\iff$ `Z_x ⪰ 0` (`all` optimal $x$): **480 / 480 (0 disagreements)**.
  - `SDP exact` $\iff$ `L_viol ⪯ L_sat`: **480 / 480 (0 disagreements)**.
  - `SDP exact` $\iff$ exact Chen–Wei Schur resistance matrix criterion ($\|W_{\text{viol}}^{1/2} B_{\text{viol}}^\top L_{\text{sat}}^+ B_{\text{viol}} W_{\text{viol}}^{1/2}\|_2 \le 1$): **480 / 480 (0 disagreements)**.
  - Necessary bound $\max_e w_e R_{\text{sat}}(e) \le 1$ on exact instances (`any` and `all` optimal $x$): **183 / 183 hold (0 violations)**.
  - Sufficient bound $\sum_e w_e R_{\text{sat}}(e) \le 1$: true on **144 instances**, **144 / 144 exact (0 false positives)**.
  - Connected graphs with disconnected $G_{\text{sat}}(x^*)$ at a discrete optimum: **0 / 463**.
  - Max gap between Clarabel primal SDP and Burer–Monteiro coordinate ascent: `1.01e-5` on graphs, `1.03e-4` on cycles.
- **Adversarial deterministic suite (`adversarial_edge_cases` in `independent_verify_output.json`):**
  1. `nonoptimal_x_disconnected_sat`: confirms raw $b^\top L_{\text{sat}}^+ b = 0 \le 1$ gives a false positive when $b \notin \operatorname{im}(L_{\text{sat}})$, whereas range-checked $R_{\text{sat}}(e) = +\infty$ is sound.
  2. `disconnected_exact_graph_multiple_optima` ($n=7$, 2 frustrated exact triangles + 1 isolated vertex, 4 discrete optima mod sign): all 4 optima give the **identical** PSD matrix $Z_x$.
  3. `connected_exact_multiple_optima_asymmetric_sufficient_bound` ($n=6$, connected exact graph with 2 discrete optima mod sign): $Z_{x^{(1)}} = Z_{x^{(2)}} = S^* \succeq 0$, while $\max_e w_e R_{\text{sat}}(e)$ differs across the two optima (`0.6154` vs `0.3099`, both $\le 1$).
  4. `connected_inexact_multiple_optima_tied_cycle` ($C_3$ with $w = (2.0, 0.4, 0.4)$, 2 discrete optima mod sign): $Z_{x^{(1)}} \neq Z_{x^{(2)}}$, both fail PSD ($\lambda_{\min} = -0.1166$), SDP $= 4.08 > 4.0$.
  5. `boundary_exact_zero_lambda2` ($C_3$ with $w=(1,1,0.5)$ and Bhardwaj et al. `arXiv:2505.05200` Example 2 on $K_4$ with $m=(5,3,4,4)$): $\lambda_2(Z_{x^*}) = 0$ (Bandeira's strict $\lambda_2 > 0$ fails), yet SDP is exact and Clarabel's interior-point primal solution on Bhardwaj Example 2 has rank `3` despite a unique optimal cut.

---

## Task 4 — Lean 4 Verification, Statement Adequacy, and Mutant Testing

### Compilation & `#print axioms`
Toolchain in `<lean-project>/lean-toolchain`: `leanprover/lean4:v4.34.0-rc2` (unmodified).

```bash
taskset -c 3 nice -n 19 bash -c '
cd <lean-project> && \
lake env lean <checkout>/experiments/CV1_certificats_duaux/lean/SeriesCriterion.lean && \
lake env lean <OUT>/lean_check/SeriesCriterion_axioms.lean
'
```
Output (`EXIT_CODE=0` for both):
```text
'Convergence.series_criterion' depends on axioms: [propext, Classical.choice, Quot.sound]
'Convergence.cycle_certificate_psd_iff' depends on axioms: [propext, Classical.choice, Quot.sound]
'Convergence.equal_weights_not_psd' depends on axioms: [propext, Classical.choice, Quot.sound]
```

### Statement Adequacy Audit (`SeriesCriterion.lean` vs `CONVERGENCE_CERTIFICATS.md`)
1. **Gauge & pre-reduction:** `cycleForm n w a φ := ∑ j ∈ range n, w j * (φ (j + 1) - φ j)^2 - a * (φ n - φ 0)^2` models the exact quadratic form $v^\top (L_{\text{sat}} - L_{\text{viol}}) v$ on $N = n + 1$ vertices (`0..n`) in the already gauge-transformed state $x = \mathbf{1}$ where $n$ bonds `(j, j+1)` are satisfied ($w_j > 0$) and 1 closing bond `(n, 0)` is violated (weight $a$). It does **not** formalize spin configurations $x \in \{\pm 1\}^N$, frustration $\prod \operatorname{sgn}(J_e) = -1$, discrete optimality ($a = w_{\min}$), `Matrix.PosSemidef`, or SDP weak duality — which `CONVERGENCE_CERTIFICATS.md` §7 transparently marks as *"à faire"*. (Note: whenever $a \sum_{j<n} 1/w_j \le 1$ holds with $n \ge 1, a > 0, w_j > 0$, each term satisfies $a/w_k \le 1 \implies a \le w_k$, so `a` is automatically $w_{\min}$.)
2. **Sign conventions:** For a weighted Laplacian $L$, $v^\top L v = \sum_{e=(u,v)} w_e (v_u - v_v)^2$ with no factor of $1/2$ or $2$. Hence $v^\top (L_{\text{sat}} - L_{\text{viol}}) v$ matches `cycleForm` identically, and $a \sum_{j<n} (1/w_j) \le 1 \iff 1/a \ge \sum_{j<n} (1/w_j)$ for $a > 0$.
3. **$n = 0$ and $n = 1$ degenerate cases:**
   - At $n = 0$ ($N = 1$ vertex), `(n, 0) = (0, 0)` is a self-loop, `cycleForm 0 w a φ = 0 - a(φ 0 - φ 0)^2 = 0`, and `range 0 = ∅` gives `0 ≤ 0 ↔ 0 ≤ 1` (both sides vacuously `True`, matching a $1 \times 1$ GW self-loop where $X_{00}=1=x_0^2$ has zero gap, though electrically an open 0-bond path between *distinct* terminals would have $R = +\infty$).
   - At $n = 1$ ($N = 2$ vertices, a 2-bond digon/multigraph), `cycleForm 1 w a φ = (w 0 - a)(φ 1 - φ 0)^2 ≥ 0 ↔ a / w 0 ≤ 1` (`True` at equal weights $w_0 = a = c$).
   - Simple-graph cycles have $N = n + 1 \ge 3$ bonds ($n \ge 2$), which is accurately captured by `hn : 2 ≤ n` in `equal_weights_not_psd`.
4. **Hypothesis `ha : 0 ≤ a`:** Adequate for all frustrated cycles ($a > 0$) and broken cycles/paths ($a = 0$). (Curiously, `series_criterion` and `cycle_certificate_psd_iff` remain mathematically true even for $a < 0$ — an unfrustrated closing bond — since both sides are then unconditionally `True`; `ha : 0 ≤ a` is only used at `mul_le_mul_of_nonneg_left hT ha`.)

### Existing Mutants (`M1`–`M3`) & New Verifier Mutants (`M4`–`M6`)
All six mutants fail compilation with **`EXIT_CODE=1`** (full compiler errors in `lean_check/compile_results.txt` and `lean_check/m5_and_refutations.txt`), and all six negated statements (`¬ Statement`) compile cleanly with **`EXIT_CODE=0`** and standard axioms `[propext, Classical.choice, Quot.sound]` in `lean_check/Counterexamples_verified.lean`:

| Mutant | Mutation | Compile RC | Explicit Numeric Counterexample (machine-checked in `Counterexamples_verified.lean`) |
|---|---|---|---|
| **M1** (`M1_sum_not_reciprocal.lean`) | `a * ∑ w j ≤ 1` instead of `a * ∑ (1 / w j) ≤ 1` | `1` | $n = 2, w = (\frac{1}{2}, \frac{1}{2}), a = 1$: mutated RHS $= 1 \cdot (\frac{1}{2}+\frac{1}{2}) = 1 \le 1$ (True), but at $d = (1,1)$, $a(\sum d)^2 = 4 > 1 = \sum w_j d_j^2$ (LHS False). |
| **M2** (`M2_strict.lean`) | `< 1` instead of `≤ 1` in `cycle_certificate_psd_iff` | `1` | $n = 1, w_0 = 1, a = 1$ (or $n=2, w=(2,2), a=1$): `cycleForm ≥ 0` for all $\varphi$ (LHS True), while $a \sum 1/w_j = 1 < 1$ is False. |
| **M3** (`M3_one_bond.lean`) | `1 ≤ n` instead of `2 ≤ n` in `equal_weights_not_psd` | `1` | $n = 1, c = 1$: `cycleForm 1 (fun _ => 1) 1 φ = 0 ≥ 0` for all $\varphi$, so `¬ ∀ φ, 0 ≤ cycleForm ...` is False. |
| **New M4** (`M4_weakest_bond_sufficient.lean`) | Replaces `a * ∑ (1 / w j) ≤ 1` by weakest-bond condition `∀ j < n, a ≤ w j` | `1` | $n = 3, w = (1,1,1), a = 1$ (CHSH): `∀ j < 3, 1 ≤ 1` holds (RHS True), but at $\varphi(k) = k$, `cycleForm` $= 3 - 9 = -6 < 0$ (LHS False). |
| **New M5** (`M5_nonneg_weights_div_zero.lean`) | Weakens `0 < w j` to `0 ≤ w j` in `series_criterion` | `1` | Tests Lean's `1 / (0 : ℝ) = 0` division-by-zero trap: at $n = 1, w_0 = 0, a = 1$, RHS $= 1 \cdot (1/0) = 0 \le 1$ (True in Lean!), while at $d_0 = 1$, LHS gives $1 \le 0$ (False). |
| **New M6** (`M6_off_by_one_closing_vertex.lean`) | Off-by-one closing vertex `φ (n - 1) - φ 0` instead of `φ n - φ 0` in `cycleForm` | `1` | $n = 2, w = (1,1), a = 1$: mutated `cycleForm` $= (\varphi_2 - \varphi_1)^2 \ge 0$ for all $\varphi$ (LHS True), while $a(1/w_0 + 1/w_1) = 2 \le 1$ is False. |

Verbatim output of `lake env lean <OUT>/lean_check/Counterexamples_verified.lean` (`EXIT_CODE=0`):
```text
'ConvergenceAudit.M1_is_false' depends on axioms: [propext, Classical.choice, Quot.sound]
'ConvergenceAudit.M2_is_false' depends on axioms: [propext, Classical.choice, Quot.sound]
'ConvergenceAudit.M3_is_false' depends on axioms: [propext, Classical.choice, Quot.sound]
'ConvergenceAudit.M4_is_false' depends on axioms: [propext, Classical.choice, Quot.sound]
'ConvergenceAudit.M5_is_false' depends on axioms: [propext, Classical.choice, Quot.sound]
'ConvergenceAudit.M6_is_false' depends on axioms: [propext, Classical.choice, Quot.sound]
REFUTATIONS_EXIT=0
```

---

## Task 5 — Line-by-Line Audit of Numbers in `README.md` and `CONVERGENCE_CERTIFICATS.md`

Verified programmatically by `<OUT>/audit_numbers.py` (`AUDIT_EXIT=0`, output in `audit_numbers_output.json`):

| Location | Quoted Text / Number | `run_output.json` / `check_certificats.py` Value | Match |
|---|---|---|---|
| `README.md:10` | `graine 20261229` | `"seed": 20261229` (`SEED = 20261229`) | Exact |
| `README.md:19` | `SCS 3.4.0, à une précision de 1e-10` | `scs.__version__ == "3.4.0"`, `eps_abs=1e-10, eps_rel=1e-10` | Exact |
| `README.md:21` | Cycles `longueurs 3 à 8 : 359 instances, dont 99 exactes et 260 non exactes, plus 1 mise de côté` | `range(3, 9)` ($6 \times 60 = 360$), `"instances": 359`, `"exact": 99`, `"inexact": 260`, `"set_aside": 1` | Exact |
| `README.md:23` | `0 désaccord` | `"disagree": 0` | Exact |
| `README.md:25` (`Note:85`) | Graphes `n = 4 à 8` : `216 instances, dont 106 exactes et 110 non exactes` | `range(4, 9)`, `"instances": 216`, `"exact": 106`, `"inexact": 110`, `"set_aside": 0` | Exact |
| `README.md:27` (`Note:87`) | `SDP exact ⟺ L_viol ⪯ L_sat : 0 désaccord` | `"disagree_loewner": 0` | Exact |
| `README.md:28` (`Note:88`) | Borne nécessaire tient sur toutes les exactes / jamais violée | `"necessary_violated_on_exact": 0` | Exact |
| `README.md:29` (`Note:89`) | Borne suffisante `vraie sur 82 instances, toutes exactes` | `"sufficient_true": 82`, `"sufficient_true_but_inexact": 0` | Exact |
| `README.md:30–32` (`Note:33–39`) | CHSH : discret `2`, SDP `2,8284271246`, $2\sqrt{2} =$ `2,8284271247`, $\lambda_{\min} =$ `−0,618` | `"discrete": 2.0`, `"sdp": 2.8284271245700476`, `"tsirelson": 2.8284271247461903`, `"certificate_lam_min_at_best_x": -0.6180339887498948` | Exact (10 d.p. & 3 d.p. rounding) |
| `README.md:34` | `Un critère faux (Σw au lieu de Σ1/w) est en désaccord sur 260 cas` | `"wrong_criterion_disagree": 260` *(Note 5: code tests `w[m] <= sum(delete(w, m))`, which is identically `True`, so disagreements $= \text{inexact} = 260$)* | Count exact; wording imprecise |
| `README.md:35` | `Un certificat muté (y multiplié par 0,9) échoue sur 99 cas où le vrai passe` | `"mutated_cert_fails_where_true_passes": 99` | Exact |
| `README.md:37` | `modules log-uniformes dans [0,2 ; 5], signes au hasard, n ≤ 8` | `exp(uniform(log(0.2), log(5.0)))`, `n <= 8` | Exact |
| `README.md:43–47` | Run-1 journal (`TOL_VAL = 1e-5` after `MARGIN = 1e-3`): `2 désaccords apparents sur les cycles et 1 sur les graphes`; écarts `5,6e-6 et 7,1e-6` pour marges `−0,008 et −0,013`; exactes `au plus 1,3e-10` | `audit_numbers.py` reproduces `(L=4, idx=1)` with `rel_gap = 5.61e-6`, `margin = -0.00800` and `(L=6, idx=47)` with `rel_gap = 7.13e-6`, `margin = -0.01347`; 1 graph `(n=5, idx=4)` with `rel_gap = 6.68e-6`; max exact `rel_gap` $= 1.24 \times 10^{-10} \le 1.3 \times 10^{-10}$ | Exact |
| `Note:110–113` | KCBS pentagon external counts (`231 / 429`, `0 / 3 969`, `f* = (4 − 2m)/(4 − m)`) | Explicitly flagged in §5 & §8 as external (`hors dépôt`, tier X, unverified here) | Disclosed as out-of-repo |
