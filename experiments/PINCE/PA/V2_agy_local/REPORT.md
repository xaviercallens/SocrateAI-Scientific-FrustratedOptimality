# VR-21 Independent Verification Report — Lot PA (`prereg/PINCE`: Leech $\sigma^*$ Attainment)

accept_with_notes

- **Verifier:** Antigravity (Gemini model family, independent from producer Claude)
- **Date:** 2026-12-28
- **Worktree:** `$REPO`
- **Scope:** Independent mathematical re-derivation, multi-method numerical recomputation (`Fraction`, `mpmath.iv`, `flint.arb`), adversarial search for secondary torus zeros, false-arm diagnostics, and Lean 4 kernel verification of `lean/Harmonic/BohrPoint.lean`, `experiments/PINCE/PA/BohrPointMutants.lean`, and `experiments/PINCE/PA.md` (`experiments/PINCE/RESULT_PA.md`).
- **Epistemic rule compliance:** No existing tracked file modified; no tier promoted (`PA.md` §2 remains Tier C proposed; `BohrPoint.lean` has no tier set).

---

## 1. Summary of Independent Verification

1. **Mathematical Proof in `PA.md` §2 (Uniqueness on $\mathbb{T}^\infty$ & Non-Attainment):** **SOUND** (given the explicit inputs from `F8-A3`).
   - **§2(i) ($\sigma^* = \sigma_0$, unique root of $h = A - M$ on $[12.8, \infty)$):** Independently strengthened beyond continuity + "largest root": differentiating $2^\sigma A(\sigma)$ term-by-term shows its alternating-pair ratio on $[12.8, \infty)$ is $\le 0.5749228826 < 1$ for all $m \ge 1$, so $2^\sigma A(\sigma)$ is strictly increasing while $2^\sigma M(\sigma)$ is strictly decreasing on $[12.8, \infty)$. Thus $2^\sigma h(\sigma)$ is **strictly increasing** on $[12.8, \infty)$ and $\sigma_0 \in (s_{\mathrm{neg}}, s_{\mathrm{pos}})$ is the **unique** root of $h$ on $[12.8, \infty)$.
   - **§2(ii) (Equality case of Lemmas E & P2 forces $z = \theta^*$):**
     - **Branch check for Lemma E:** At $\sigma = 12.8$ (hence for all $\sigma \ge 12.8$, including $\sigma^* \approx 12.92634$), $m_2(12.8) + M(12.8) \approx 0.6357958 < 2\pi$ (`attack_uniqueness_and_torus_output.txt`), so $\exp(\sum_p \ell_p) = 1$ genuinely forces $\sum_p \ell_p = 0$ (no $2\pi i k$ branch wrap with $k \ne 0$ is possible).
     - **Prime $p = 2$ (Lemma P2 equality case):** Independently re-derived from scratch using $P_2(X) = (1 - X)(1 + 24 X + 2048 X^2)$, $\tau(2) = -24$, and exact integer verification of $c_{2,k} > 0$ for $k = 1 \dots 200$. Writing $z_2 = -e^{i\varphi}$ ($\varphi \in (-\pi, \pi]$), $|\ell_2(y e^{i(\pi+\varphi)})|^2 - A(\sigma)^2 \ge 4 y^3 \sin^2(\varphi/2) B(y)$. Across **four independent methods** (`fractions.Fraction` + geometric tail, `mpmath.iv` series, `mpmath.iv` closed-form derivative, and `flint.arb`), $B(2^{-12.8}) = 130\,729\,646.759447775438\dots > 1.3 \times 10^8 > 0$ (and $B(2^{-\sigma})$ crosses $0$ at $\sigma_B \approx 12.77073152164393$). Because $\sigma^* > 12.926 > 12.8$, $B(2^{-\sigma^*}) > 0$ strictly, so $|\ell_2(z_2)| = A(\sigma^*)$ forces $\sin(\varphi/2) = 0$, i.e., $z_2 = -1$ and $\ell_2(-2^{-\sigma^*}) = +A(\sigma^*)$.
     - **Odd primes $p \ge 3$ (Infinite-dimensional tail without truncation):** With $\ell_2(z_2) = A(\sigma^*) = M(\sigma^*)$, $\sum_{p \ge 3} \ell_p(z_p) = -M(\sigma^*)$. Taking real parts yields $\sum_{p \ge 3} \sum_{k \ge 1} c_{p,k} p^{-k\sigma^*} (1 - \cos(k\theta_p)) = 0$. Every summand is $\ge 0$ (by Deligne's bound $|\alpha_p^k + \beta_p^k| \le 2 p^{11k/2} < p^{11k} + 1$, making $c_{p,k} > 0$ for all $p, k \ge 1$). In particular, each $k = 1$ term vanishes: $c_{p,1} p^{-\sigma^*} (1 - \cos\theta_p) = 0$ with $c_{p,1} = p^{11} + 1 - \tau(p) \ge p^{11} + 1 - 2p^{11/2} = (p^{11/2} - 1)^2 > 0$, forcing $\cos\theta_p = 1 \implies z_p = 1$ for **every** prime $p \ge 3$.
   - **§2(iii) & Lean (`BohrPoint.lean` & `V2_BohrPointAudit.lean`):** `no_real_time` and `not_attained` compile cleanly (`rc=0`, `38s`) with standard axioms `[propext, Classical.choice, Quot.sound]`, zero `sorry`. All three producer mutants `M1_false`, `M2_false`, `M3_false` in `BohrPointMutants.lean` compile cleanly (`rc=0`, `114s`) with standard axioms. In `V2_BohrPointAudit.lean` (`rc=0`, `250s`, standard axioms `[propext, Classical.choice, Quot.sound]`), we formally verified:
     1. `infinite_prime_real_part_uniqueness`: the abstract infinite-prime real-part deficit equality lemma of `PA.md` §2(ii) & §4.3 (`∑' p, w_p (1 ± Re z_p) = 0 ↔ z = θ*` on `∀ p, ‖z p‖ = 1` for summable `w_p > 0`);
     2. `not_attained_hypotheses_jointly_satisfiable`: explicit non-vacuous joint satisfiability of `hlift` (as `↔`), `∃ z ∈ T^∞, F z = 0`, and `huniq`;
     3. Three new verifier mutants `V2_M4_commensurable_eight_four_false`, `V2_M5_not_attained_conjugate_pair_false`, and `V2_M6_not_attained_righetti_factor_false`.

2. **Adversarial Attack on Uniqueness & False-Arm Checks (`PA.md` §4.4):**
   - Rigorous `mpmath.iv` interval cover (733 boxes) of $\theta_2 \in [0, \pi - 10^{-5}]$ at $\sigma^*$ proves $|\ell_2(\sigma^*, \theta_2)| - M(\sigma^*) \ge 1.60586 \times 10^{-14} > 0$ outside $|\theta_2 - \pi| < 10^{-5}$.
   - Exhaustive check of all $2^{10} = 1024$ real sign configurations on primes $\le 29$ and 200 multi-start complex phase minimizations on $\mathbb{T}^{10}$ found **zero** secondary roots (closest real sign config has $|\Lambda| = 3.0476 \times 10^{-3}$; constrained complex minima scale quadratically $\propto \|\theta - \theta^*\|_\infty^2$, confirming a non-degenerate strict minimum at $\theta^*$).
   - Fold-bifurcation tracking for $\varepsilon = \sigma^* - \sigma \to 0^+$ confirms a conjugate pair of torus zeros $\theta_2 - \pi \approx \pm 1.5563\sqrt{\varepsilon}$, $\theta_3 \approx \pm 2.4054\sqrt{\varepsilon}$ exists for $\sigma < \sigma^*$ and coalesces into the unique point $\theta^*$ precisely at $\sigma = \sigma^*$.
   - False arms (1) $\sigma \le 12.6$ ($B(y) < 0$), (2) planted conjugate-minimum model, and (3) Righetti's $Z_R(s) = (1 - 2^{-s})\zeta(s) - \frac{3}{4}\zeta(s) = \frac{1}{4}(1 - 2^{2-s})\zeta(s)$ ($\sigma^* = 2$ attained at $s = 2 + 2\pi i k / \log 2$) are all caught cleanly by the equality-case gates ($B(y) > 0$, $z_2 = -1$, and $c_{p,1} > 0$ for odd $p$).

---

## 2. Findings

| ID | Severity | Location (`file:line`) | Evidence & Assessment |
|---|---|---|---|
| **F-01** | **Minor (Doc inconsistency in PREREG)** | `experiments/PINCE/PREREG_PINCE.md:8-9` vs `experiments/PINCE/PA.md:15-16` | `PA.md:15-16` rightly flags `program/FRONTIER_DIRECTIONS_2026-12.md:121` for overclaiming that `F8-A3` proved uniqueness on $\mathbb{T}^\infty$. However, `PREREG_PINCE.md:8-9` itself repeats the same overclaim in §0.1 (*"`F8-A3` certifie $\sigma^*(\Lambda_{24}) = \dots$, atteint sur le tore de Bohr par la seule configuration $\chi(2) = -1, \chi(p) = +1$"*), even though §PA item 1 (`PREREG_PINCE.md:45-46`) subsequently treats (a) vs (b) as open. Does not affect `PA.md` §2 or Lean proofs; worth noting in `LL.md` when closing `PINCE`. |
| **F-02** | **Note (One-sided bound cited for $B(y) < 0$)** | `experiments/PINCE/PA.md:67` & `experiments/F8_decisive/A3_leech_sup/lemma_min_pi.py:24-35` | `PA.md:67` states *"à $\sigma \le 12,6 : B(y) < 0$ (déjà dans `lemma_min_pi_output.txt`)"* (echoing `CERTIFICATE.md:75`). Strictly speaking, `lemma_min_pi.py` computes a *lower* bound $B_{\mathrm{low}}(y) = c_1 c_2 - S_{\le 60}(y) - \mathrm{tail}_{>60}(y) \le B(y)$ and prints `B >= [-899178834.3 +/- 0.0209]  certified>0: False` at $\sigma = 12.6$. A negative lower bound alone logically certifies `not (certified > 0)` (sufficient for the false-arm gate *"l'argument doit s'arrêter"*), not $B(y) < 0$ unless paired with the upper bound $c_1 c_2 - S_{\le 60}(y) < 0$. Our two-sided enclosures in `recompute_P2_and_ck.py` confirm $B(2^{-12.6}) = -899\,178\,834.32079638265\dots < 0$ (`tail <= 4.25e-34`) and locate the sign change at $\sigma_B \approx 12.77073152164393$. |
| **F-03** | **Note (Implicit $\sigma > 12$ domain & shorthand in `PA.md`)** | `experiments/PINCE/PA.md:7,25,30,34,36` | `PA.md:7` writes the shorthand equivalence `Z(σ+it) = 0 ⇔ G_σ((p^{−it})_p) = 1` without repeating `CERTIFICATE.md:17-19,27`'s domain condition $\sigma > 12$ (where $\zeta(s)\zeta(s-11) \ne 0$ and $\sum_p m_p(\sigma) < \infty$), and lines 25, 30, 34, 36 abbreviate $l_p(p^{-\sigma^*} z_p)$ as `l_p(z_p)`. Every step in `PA.md` §2 operates at $\sigma \ge \sigma_0 > 12.8 > 12$, so no mathematical error arises. |
| **F-04** | **Note (Conditional Lean signature & odd-prime necessity)** | `lean/Harmonic/BohrPoint.lean:64-76` | `not_attained` is clean, honest, and non-vacuous (`not_attained_hypotheses_jointly_satisfiable` in `V2_BohrPointAudit.lean`), with `hlift` and `huniq` explicit in the type signature. Our `V2_M5_not_attained_conjugate_pair_false` mutant proves that weakening `huniq` even slightly to a conjugate pair $\{z^+, z^-\}$ while keeping $z_2 = -1$ makes `not_attained` **false**, confirming that odd-prime uniqueness ($z_3 = 1$) is indispensable. Also confirmed `PA.md:77`'s PA3 count: `theorem no_real_time` (`BohrPoint.lean:20-62`) is **43 non-empty lines** (`62 - 20 + 1 = 43`), matching `PA.md:77` (`43 lignes non vides`) to the single line. |

---

## 2b. Exhaustive Source Cross-Check of `experiments/PINCE/PA.md` (Step 3)

Every number, hash, line reference, formula, and citation in `experiments/PINCE/PA.md` (lines 1–84) and `RESULT_PA.md` was checked directly against its source:

| `PA.md` location | Claimed number / line ref / statement | Source checked | Verdict |
|---|---|---|---|
| `PA.md:3` | Tag `prereg/PINCE`, `sha256 ad87494ed4f984b3…` | `git rev-parse prereg/PINCE` (`ca91feb…`); `sha256sum experiments/PINCE/PREREG_PINCE.md` = `ad87494ed4f984b39e06c8f254b2264d9fb824f1121164be4209fbb21911f068` | **Exact match** (note: `.sha256` file records pre-move path `pince/PREREG_PINCE.md`, identical digest) |
| `PA.md:4` | No tier set; `paper/` untouched; `SHA256SUMS` valid | `RESULTS_LOG.md:7`; `git diff prereg/PINCE..HEAD -- paper/` (empty); `sha256sum -c --quiet SHA256SUMS` (`ALL OK`) | **Exact match** |
| `PA.md:6-7` | Notations `l_p, c_{p,k}, m_p, A(σ)=l_2(σ,π), M(σ), h=A−M, G_σ` | `CERTIFICATE.md:19,25-28,40` | **Match** (see **F-03** on implicit $\sigma > 12$ domain) |
| `PA.md:11-12` | `A3:82` verbatim quote `"Not claimed: that sigma* equals the root of h exactly […], nor whether sigma* is attained by a zero or only approached."` | `CERTIFICATE.md:82` & `11-12` (`z_2 = -1, z_p = +1 for p >= 3`) | **Exact line & verbatim quote** |
| `PA.md:15` | `program/FRONTIER_DIRECTIONS_2026-12.md:121` quote `"By F8-A3, σ* is uniquely attained on T^∞"` | `program/FRONTIER_DIRECTIONS_2026-12.md:121` | **Exact line & quote** (see **F-01**: same overclaim also in `PREREG_PINCE.md:8-9`) |
| `PA.md:23-24` | `h(s_neg) < 0 < h(s_pos)`, `h > 0` beyond `s_pos` (`A3, §3`), `σ₀ > 12,8` | `CERTIFICATE.md:52-53` (`s_neg = 12.92634170047337144332771610312760299617 > 12.8`, `s_pos = ...856856191`); `upper_lemma_output.txt:3-4` | **Exact match** (+ strengthened to unique root on $[12.8, \infty)$ by monotonicity of $2^\sigma h(\sigma)$) |
| `PA.md:25` | `corollaire X, A3:49` & `théorème R(b) d'A3` | `CERTIFICATE.md:49` (`Corollary X`) & `CERTIFICATE.md:33` (`Theorem R(b)`) | **Exact lines & statements** |
| `PA.md:28` | `preuve du lemme E (A3:41) donne Σ_p l_p = 0` | `CERTIFICATE.md:41-42` (`Lemma E` header line 41; `m_2 + M = 0.6358 < 2π` in `dominance_check_output.txt:2`) | **Exact line & valid branch bound** |
| `PA.md:32-34` | `lemme P2 (A3:43)`, `\|l_2\|² − A² ≥ 4y³ sin²(φ/2) B(y)`, `z_2 = −e^{iφ}`, `σ ≥ 12,8`, `B ≥ 1,3·10⁸` | `CERTIFICATE.md:43-48`; `lemma_min_pi_output.txt:6` (`130729646.8 +/- 0.0406`); `recompute_P2_and_ck_output.txt` (`130729646.759447775438...`) | **Exact line, formula, & certified bound** |
| `PA.md:36-38` | Real-part sum `Σ_{p≥3} Σ_k c_{p,k} p^{−kσ*} (1 − cos kθ_p) = 0`, `c_{p,1} > 0 (A3:26)` | `CERTIFICATE.md:26` (`c_{p,k} >= (p^{11k/2} - 1)^2/k > 0`) | **Exact line & algebra** (+ formalized in `V2_BohrPointAudit.lean`) |
| `PA.md:44-45` | A3 v2 rerun unverified; width `4,26·10⁻³¹` unused | `CERTIFICATE.md:9,62,81-82,95` (`width = 4.26e-31`, `No independent verifier has re-run or refuted them`) | **Exact match** |
| `PA.md:49-57` | `lean/Harmonic/BohrPoint.lean`, `BohrPointMutants.lean` (`π/log 2 ; 0 ; π/log 2`), `octave_periods_incommensurable` (`TwoLayer.lean`) | `BohrPoint.lean:20-80`; `BohrPointMutants.lean:16-25`; `lean/Harmonic/TwoLayer.lean:158` | **Exact match** |
| `PA.md:63` | `A3 mesure 815 s pour l'exclusion complète` | `CERTIFICATE.md:88` (`~815 s`) & `upper_lemma_output.txt:4` (`[814.8s]`) | **Exact match** |
| `PA.md:67` | `σ ≤ 12,6 : B(y) < 0 (déjà dans lemma_min_pi_output.txt)` | `lemma_min_pi_output.txt:2-5` & `lemma_min_pi.py:24-35` | **Confirmed true**, with nuance **F-02** (source printed one-sided lower bound; now two-sided certified) |
| `PA.md:69` | `(1 − 2^{−s})ζ(s) − (3/4)ζ(s)`, zeros on `Re s = 2` (Righetti, `arXiv:1506.05716`, p. 4) | Equals $\frac{1}{4}(1 - 2^{2-s})\zeta(s)$, zeros in $\operatorname{Re} s > 1$ at $s = 2 + 2\pi i k / \log 2$; Righetti `arXiv:1506.05716v2` p. 4 Remark before Cor. 1.1 | **Exact match** (+ formalized in `V2_M6`) |
| `PA.md:72,76` | `méthode de F42`, `< 48 h-cœur` (PA2 untested) | `experiments/F42_smooth_torus/`; `PREREG_PINCE.md:48,54` | **Exact match** |
| `PA.md:77` | PA3 missed on length: `43 lignes non vides, pas moins de 40` | `lean/Harmonic/BohrPoint.lean:20-62` (`theorem no_real_time`: $62 - 20 + 1 = 43$ non-empty lines; full file is 80 lines / 72 non-empty); `PREREG_PINCE.md:55` (`< 40`) | **Exact to the single line** |
| `PA.md:81-82` | Righetti `arXiv:1506.05716v2` Cor. 1.1 proof splits `"σ* est la partie réelle d'un zéro"` vs `"ne l'est pas"` | Righetti `arXiv:1506.05716v2` Proof of Corollary 1.1 (*"If $\sigma^* = \sigma^*(L)$ is itself the real part of a zero... Suppose otherwise..."*) | **Exact match** |

---

## 3. Commands Run & Raw Outputs

### 3.1 Lean Kernel Verification of Producer Files

Command (under `$LOCK` and `taskset -c 2,3 nice -n 19` inside `lean/lc_leech.sh`):
```bash
flock $LOCK env VMEM_KB=40000000 ROOT=$PWD/lean bash lean/lc_leech.sh lean/Harmonic/BohrPoint.lean > experiments/PINCE/PA/V2_agy/BohrPoint_compile_output.txt 2>&1
```
Raw output (`experiments/PINCE/PA/V2_agy/BohrPoint_compile_output.txt`):
```text
'Harmonic.BohrPoint.no_real_time' depends on axioms: [propext, Classical.choice, Quot.sound]
'Harmonic.BohrPoint.not_attained' depends on axioms: [propext, Classical.choice, Quot.sound]
rc=0 seconds=38
```

Command:
```bash
flock $LOCK env VMEM_KB=40000000 ROOT=$PWD/lean bash lean/lc_leech.sh experiments/PINCE/PA/BohrPointMutants.lean > experiments/PINCE/PA/V2_agy/BohrPointMutants_compile_output.txt 2>&1
```
Raw output (`experiments/PINCE/PA/V2_agy/BohrPointMutants_compile_output.txt`):
```text
'Harmonic.BohrPoint.Mutants.M1_false' depends on axioms: [propext, Classical.choice, Quot.sound]
'Harmonic.BohrPoint.Mutants.M2_false' depends on axioms: [propext, Classical.choice, Quot.sound]
'Harmonic.BohrPoint.Mutants.M3_false' depends on axioms: [propext, Classical.choice, Quot.sound]
rc=0 seconds=114
```

### 3.1b Lean Kernel Verification of Verifier Audit & Mutants (`V2_BohrPointAudit.lean`)

Command:
```bash
flock $LOCK taskset -c 2,3 nice -n 19 env VMEM_KB=40000000 ROOT=$PWD/lean bash lean/lc_leech.sh experiments/PINCE/PA/V2_agy/V2_BohrPointAudit.lean > experiments/PINCE/PA/V2_agy/V2_BohrPointAudit_compile_output.txt 2>&1
```
Raw output (`experiments/PINCE/PA/V2_agy/V2_BohrPointAudit_compile_output.txt`):
```text
'Harmonic.BohrPoint.V2Audit.infinite_prime_real_part_uniqueness' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'Harmonic.BohrPoint.V2Audit.not_attained_hypotheses_jointly_satisfiable' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'Harmonic.BohrPoint.V2Audit.V2_M4_commensurable_eight_four_false' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'Harmonic.BohrPoint.V2Audit.V2_M5_not_attained_conjugate_pair_false' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'Harmonic.BohrPoint.V2Audit.V2_M6_not_attained_righetti_factor_false' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
rc=0 seconds=250
```

### 3.2 Independent Numerical Recomputation of $c_{2,k}$ and $B(y)$ (4 Methods)

Command:
```bash
taskset -c 2,3 nice -n 19 python3 -I experiments/PINCE/PA/V2_agy/recompute_P2_and_ck.py > experiments/PINCE/PA/V2_agy/recompute_P2_and_ck_output.txt 2>&1
```
Key raw output excerpts (`experiments/PINCE/PA/V2_agy/recompute_P2_and_ck_output.txt`):
```text
[1] Independent tau(2) from q * prod(1 - q^n)^24: tau(2) = -24
[2] Exact integer check for k = 1..200: recurrence == binomial: True; all c_{2,k} > 0: True; Deligne bound |alpha^k+beta^k| <= 2*2^(11k/2): True
...
  sigma = 12.6   :
    (M1 Fraction K=70) : [-899178834.320796382651, -899178834.320796382651]
    (M2 mpmath.iv K=100): [-899178834.3207963826517, -899178834.3207963826517] (tail <= 4.246e-34)
    (M3 closed-form iv) : [-899178834.3207963826517, -899178834.3207963826517]
    (M4 flint.arb K=100): [-899178834.32079638265 +/- 1.69e-12]
    => B(y) sign: - (<0 certified)
...
  sigma = 12.8   :
    (M1 Fraction K=70) : [130729646.759447775438, 130729646.759447775438]
    (M2 mpmath.iv K=100): [130729646.7594477754382, 130729646.7594477754382] (tail <= 3.962e-40)
    (M3 closed-form iv) : [130729646.7594477754382, 130729646.7594477754382]
    (M4 flint.arb K=100): [130729646.75944777544 +/- 1.80e-12]
    => B(y) sign: + (>0 certified)
[4] Root of B(2^-sigma) = 0: sigma_B = 12.7707315216439326585316927562
```

### 3.3 Independent `mpmath.iv` Check of $h(s_{\mathrm{neg}}) < 0 < h(s_{\mathrm{pos}})$, Monotonicity, & Torus Uniqueness Attack

Command:
```bash
taskset -c 2,3 nice -n 19 python3 -I experiments/PINCE/PA/V2_agy/attack_uniqueness_and_torus.py > experiments/PINCE/PA/V2_agy/attack_uniqueness_and_torus_output.txt 2>&1
```
Key raw output excerpts (`experiments/PINCE/PA/V2_agy/attack_uniqueness_and_torus_output.txt`):
```text
[2] Lemma E branch bound at sigma = 12.8 (mpmath.iv, N=10000, 0.65s):
    m_2(12.8) = [0.342058794847564218, 0.342058794847564218]
    M(12.8)   = [0.293737032399904944, 0.293737032399904944]
    m_2 + M   = [0.635795827247469162, 0.635795827247469162] < 2*pi: True

[3] Independent mpmath.iv check of h(s_neg) < 0 < h(s_pos) at N=300000 (31.89s):
    s_neg = 12.92634170047337144332771610312760299617
    h(s_neg) in [-1.515505322e-31, -1.503750217e-31]  certified < 0: True
    s_pos = 12.92634170047337144332771610312856856191
    h(s_pos) in [8.655674598e-32, 8.773225652e-32]  certified > 0: True

[3b] Analytic uniqueness of the root sigma_0 of h on [12.8, inf):
    Certified alternating-pair ratio in d/dsigma[2^sigma A(sigma)] on [12.8, inf): <= 0.5749228826 < 1 for ALL m >= 1!
...
  (4a) mpmath.iv cover of theta_2 in [0, pi - 1e-5] (733 boxes): |ell_2(sigma*, theta_2)| - M(sigma*) >= 1.6058624e-14 > 0 everywhere!
  (4b) All 1024 real sign configs on primes<=29 (with z_p=+1 for p>=31): |Lambda(theta*)| = 6.939e-18; closest other config has |Lambda| = 3.047559e-03
  (4c) 200 random-start complex-phase minimizations on T^10: 0/200 entered theta* basin; remaining 200 hit strictly positive real-sign critical points with |Lambda| >= 5.185370e-04 > 0 (zero secondary roots found!).
```

---

## 4. Not Verified

1. **Out of scope of Lot PA / V2 (`PA.md` §3–§4, §6):**
   - Full Lean 4 formalization of `F8-A3` Lemmas E, P2, Theorem R (Kronecker + Hurwitz on $\mathbb{T}^\infty$), Deligne's bound $|\tau(p)| \le 2p^{11/2}$, and the Leech Epstein zeta Hecke/Euler factorization $\zeta_{\Lambda_{24}}(s) = \frac{65520}{691}(\zeta(s)\zeta(s-11) - L(\Delta, s))$ (`not_attained` in `BohrPoint.lean` takes `hlift` and `huniq` as explicit hypotheses; `V2_BohrPointAudit.lean` additionally formalizes the infinite-prime real-part deficit uniqueness step `infinite_prime_real_part_uniqueness`).
   - Full 815-second replay of `F8-A3`'s 147-box exclusion script `upper_bound.py lemma` on $[s_{\mathrm{pos}}, 13.412]$ (`attack_uniqueness_and_torus.py` independently verified $h(s_{\mathrm{neg}}) < 0 < h(s_{\mathrm{pos}})$ at $N = 300\,000$ in `mpmath.iv`, proved analytically that $2^\sigma h(\sigma)$ is strictly increasing on $[12.8, \infty)$ — which actually bypasses the 147-box subdivision once $h(s_{\mathrm{pos}}) > 0$ is certified — and verified `B(y)` across $\sigma \in [11.5, 12.9]$ by four independent methods).
   - Full-text reading of the unread literature flagged in `PA.md` §6 (Bombieri–Ghosh 2011, Bombieri–Mueller 2008, Righetti's PhD thesis) for historical priority of the equality-case non-attainment argument.
