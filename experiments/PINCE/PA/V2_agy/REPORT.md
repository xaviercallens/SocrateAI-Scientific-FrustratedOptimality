# Cross-Family V2 Verification Report — PINCE-PA (`VR-21`)

- **Date (UTC):** 2026-12-28
- **Verifier:** Antigravity (`agy` / Gemini, remote Linux devbox — separate model family and separate machine from producer Claude Code)
- **Target:** `origin/agora/claude/pince-pa @ 7b68f55` (PR #64, `prereg/PINCE`, lot PA)
- **Role & Epistemic Rule:** `Producer ≠ Verifier`. **No epistemic tier promoted** (`H-TIER` remains owner-only). Producer files untouched.
- **Verdict:** **`accept_with_notes`**

---

## Summary Table

| Check | Target | Outcome | Reference |
|---|---|---|---|
| **V2-1** | `PA.md` §1–§2 uniqueness proof & Lemma P2 equality case | **CONFIRMED** (modulo F8-A3 inputs & minor prose note F1) | §1 below |
| **V2-2** | Independent 60-digit `mpmath` recomputation (`B_lower`, `m_2+M < 2π`, `h(s_neg)`, `h(s_pos)`, `13.412` tail) | **CONFIRMED** (exact sign & numerical match; negative control `σ = 12.6` fails as required) | `v2_pa_recompute_output.txt` |
| **V2-3** | Lean 4 compilation + `#print axioms` + `leanchecker -v` (`BohrPoint.lean` & `BohrPointMutants.lean`) | **CONFIRMED** (`v4.34.0-rc2`, Mathlib `85e3a25e00`, standard axioms only, 0 `sorry`) | `v2_lean_output.txt` |
| **V2-4** | Two V2-authored adversarial Lean mutants (`m4_drop_huniq`, `m5_two_four`) | **CONFIRMED** (2/2 rejected by Lean kernel, `exit=1`) | `mutants/`, `v2_lean_output.txt` |
| **V2-5** | Statement adequacy & honesty of `BohrPoint.lean` and `PA.md` | **CONFIRMED** (`hlift`, `huniq` explicit; PA1/PA2/PA3 verdicts accurate) | §3 below |
| **V2-6** | Repository integrity (`repro/sha256.py check` on `7b68f55`) | **CONFIRMED** (`3271 files listed, 0 difference(s)`) | §4 below |

---

## Findings

| ID | Severity | Location | Finding |
|---|---|---|---|
| **F1** | **Minor / Prose** | `experiments/F8_decisive/A3_leech_sup/CERTIFICATE.md:48`, `lemma_min_pi.py:12` | **Omitted `y^{-3}` factor in displayed truncation formula (code is correct).** Both prose descriptions write the Lemma P2 tail for `B(y)` as `m_2 (K+1) ρ^{K+1} / (1-ρ)^2`, omitting the division by `y^3` coming from `f(φ) - f(0) ≥ 4 y^3 sin^2(φ/2) B(y)`. The executable code (`lemma_min_pi.py:34`) **does** divide by `((1 - rho) ** 2 * y ** 3)`, so the numerical bound `B(2^{-12.8}) ≥ 1.307296 × 10^8` is mathematically sound. |
| **F2** | **Info / Scope** | `experiments/PINCE/PA.md:42-43` | **Transitive dependency on F8-A3's 147-box Arb exclusion (already disclosed).** Step (i) of `PA.md` §2 relies on `h(σ) > 0` for all `σ ∈ [s_pos, 13.412]`, certified in F8-A3 (`upper_bound.py`, 147 boxes, Arb 256-bit). This devbox lacks `python-flint`; V2 independently verified endpoint signs (`s_neg`, `s_pos`), `B_lower(12.6 / 12.8 / 12.92634)`, `m_2 + M < 2π` at `12.8`, and `tail_infinity` at `13.412` in 60-digit `mpmath`, but did **not** re-run the 147-box Arb exclusion. |
| **F3** | **Info / Sync** | PR #64 (`7b68f55`) vs `main` (`8b665d0`) | **Stack divergence after PR #63 (`2239b8f`).** `7b68f55` was branched from `63d03e8` prior to PR #63's commits `79519b5` and `2239b8f`, producing append-only merge conflicts solely in `RESULTS_LOG.md`, `VERIFICATION_REQUESTS.md`, and `SHA256SUMS`. Resolved cleanly on integration branch `agora/agy/pince-pa-v2-integration` without altering any producer file. |

---

## 1. First-Principles Audit of `PA.md` §1–§2 and Lemma P2 Equality Case

### 1.1 PA1 Verdict & Citation Check
- Confirmed against `experiments/F8_decisive/A3_leech_sup/CERTIFICATE.md:82`: F8-A3 explicitly states *"Not claimed: that sigma* equals the root of h exactly [...], nor whether sigma* is attained by a zero or only approached."* Thus PA1 (`(b)`) holds literally, and flagging `program/FRONTIER_DIRECTIONS_2026-12.md:121` as an overstatement is warranted.

### 1.2 Step (i): $\sigma^* = \sigma_0$ (largest root of $h = A - M$)
- Given F8-A3's continuity of $h$ on $(12, \infty)$, $h(s_{\text{neg}}) < 0 < h(s_{\text{pos}})$, and $h(\sigma) > 0$ on $[s_{\text{pos}}, \infty)$ (147 Arb boxes + `tail_infinity` at `13.412`), the largest root $\sigma_0$ of $h$ lies in $(s_{\text{neg}}, s_{\text{pos}}) \subset (12.8, \infty)$.
- By Corollary X (Lemmas E + P2), no zero exists with $\operatorname{Re} s > \sigma_0$, so $\sigma^* \le \sigma_0$.
- Conversely, at $\theta^* = (-1, 1, 1, \dots) \in \mathbb{T}^\infty$, $\sum_p l_p(p^{-\sigma_0}\theta^*_p) = A(\sigma_0) - M(\sigma_0) = h(\sigma_0) = 0$, so $G_{\sigma_0}(\theta^*) = 1$, and Theorem R(b) (Kronecker + Hurwitz on the non-identically-zero analytic function $f(w) = \exp(\Lambda_w(\theta^*)) - 1$) yields $\sigma^* \ge \sigma_0$. Hence $\sigma^* = \sigma_0$ and $A(\sigma^*) = M(\sigma^*)$. **Valid modulo F8-A3 inputs.**

### 1.3 Step (ii): First-Principles Re-Derivation of Lemma P2 and Equality Case
Let $y = 2^{-\sigma} > 0$, $c_k := c_{2,k} = (1 + 2^{11k} - \alpha^k - \beta^k)/k$, where $\alpha + \beta = -24$, $\alpha\beta = 2^{11}$, $|\alpha| = |\beta| = 2^{11/2}$ (Deligne). Then for all $k \ge 1$,
$$c_k \ge \frac{(2^{11k/2} - 1)^2}{k} > 0.$$
Setting $z_2 = -e^{i\phi}$ (i.e., $\theta_2 = \pi + \phi$) and $a_k = (-1)^k c_k y^k$, we have $l_2(\sigma, \pi+\phi) = -\sum_{k \ge 1} a_k e^{ik\phi}$ and $A(\sigma) = l_2(\sigma, \pi) = -\sum_{k \ge 1} a_k > 0$ (for $\sigma \ge 12.8$, $A(\sigma) > 0$ because $c_1 y > \sum_{k \ge 2} c_k y^k$). Expanding $f(\phi) = |l_2(\sigma, \pi + \phi)|^2$:
$$f(\phi) - f(0) = \sum_{j,k \ge 1} a_j a_k (\cos((k-j)\phi) - 1) = 4 \sum_{1 \le j < k} (-1)^{j+k+1} c_j c_k y^{j+k} \sin^2\!\left(\frac{(k-j)\phi}{2}\right).$$
- For $k - j$ **odd**, $(-1)^{j+k+1} = +1$, so every odd-difference term is $\ge 0$. Retaining only $(j,k) = (1,2)$ gives $+4 c_1 c_2 y^3 \sin^2(\phi/2)$.
- For $k - j$ **even** ($d = k-j \ge 2$), $(-1)^{j+k+1} = -1$, and $\sin^2(du) \le d^2 \sin^2 u$ gives:
  $$f(\phi) - f(0) \ge 4 y^3 \sin^2(\phi/2)\, B(y), \qquad B(y) := c_1 c_2 - \sum_{\substack{1 \le j < k \\ k-j \text{ even}}} (k-j)^2 c_j c_k y^{j+k-3}.$$
- Since every subtracted term has $j + k - 3 \ge 1 + 3 - 3 = 1 > 0$ and positive coefficient, $B(y)$ is strictly decreasing in $y$ (strictly increasing in $\sigma$).
- **Truncation tail for $k > K$:** Since $k c_k \le 1 + 2^{11k} + 2 \cdot 2^{5.5k} \le (1 + 2^{11} + 2\cdot 2^{5.5})^k$, we have $c_k y^k \le \rho^k / k$ with $\rho := (1 + 2^{11} + 2\cdot 2^{5.5})y < 1$. For $k > K$ and $1 \le j < k$, $(k-j)^2 c_j y^j c_k y^k \le k^2 (c_j y^j)(\rho^k/k) = (c_j y^j) k \rho^k$. Summing over $j \ge 1$ gives $\le m_2(y) \sum_{k > K} k \rho^k \le m_2(y) (K+1)\rho^{K+1}/(1-\rho)^2$. Dividing by $y^3$ to pass from $f(\phi)-f(0)$ to $B(y)$ yields:
  $$\text{tail}_B(y) = \frac{m_2(y)(K+1)\rho^{K+1}}{(1-\rho)^2 y^3}.$$
  This confirms both the mathematical soundness of `lemma_min_pi.py:34` and the minor prose omission noted in Finding **F1**.
- **Equality case at $\sigma^* > 12.8$:** Suppose $G_{\sigma^*}(z) = 1$. Since $m_2(\sigma^*) + M(\sigma^*) \le m_2(12.8) + M(12.8) \approx 0.6358 < 2\pi$, Lemma E gives $\sum_p l_p(p^{-\sigma^*} z_p) = 0$. Then
  $$A(\sigma^*) \le |l_2(z_2)| = \left|\sum_{p \ge 3} l_p(z_p)\right| \le \sum_{p \ge 3} m_p(\sigma^*) = M(\sigma^*) = A(\sigma^*).$$
  Hence $|l_2(z_2)| = A(\sigma^*)$, so $f(\phi) = f(0)$. Because $B(2^{-\sigma^*}) > B(2^{-12.8}) > 1.3 \times 10^8 > 0$, we must have $\sin^2(\phi/2) = 0$, forcing $z_2 = -1$ and $l_2(z_2) = A(\sigma^*)$.
  Consequently $\sum_{p \ge 3} l_p(z_p) = -A(\sigma^*) = -M(\sigma^*)$. Taking real parts with $z_p = e^{i\theta_p}$:
  $$\sum_{p \ge 3} \sum_{k \ge 1} c_{p,k} p^{-k\sigma^*} (1 - \cos(k\theta_p)) = 0.$$
  Since every summand is $\ge 0$ and $c_{p,1} \ge (p^{11/2} - 1)^2 > 0$ for every prime $p \ge 3$, every term vanishes, forcing $\cos\theta_p = 1$, i.e., $z_p = 1$ for **all** primes $p \ge 3$ simultaneously, with zero prime truncation. **Proof verified.**

- **Negative-control consistency check (`PA.md` §4(3)):** For Righetti's example $(1 - 2^{-s})\zeta(s) - \tfrac{3}{4}\zeta(s) = (\tfrac{1}{4} - 2^{-s})\zeta(s)$, zeros on $\operatorname{Re} s = 2$ satisfy only the single-prime constraint $2^{-it} = 1$, so `no_real_time` does not apply and $\sigma^* = 2$ is genuinely attained.

---

## 2. Independent 60-Digit Recomputation (`v2_pa_recompute.py`)

Written from scratch without importing any file from `F8-A3`, computing $L(\Delta, s)$ via the exact Mellin functional equation $\Lambda(s) = \Lambda(12-s)$ with exact integer $\tau(1..80)$ from Jacobi's cube identity $\prod (1-q^n)^3 = \sum (-1)^k (2k+1) q^{k(k+1)/2}$, at `mpmath.mp.dps = 60` (`/usr/bin/python3 -I`, `mpmath 1.2.1`). Full output in `v2_pa_recompute_output.txt`:

- `sigma = 12.6` (negative control): `B_lower = -899178834.320796 < 0` (`B > 0: False`) — **control fails as required**
- `sigma = 12.8`: `B_lower = +130729646.759448 > 0` (`B > 0: True`, `tail = 1.9667e-19`) — **confirms A3 `B >= 1.3e8`**
- `sigma = 12.92634`: `B_lower = +633724133.375515 > 0` (`B > 0: True`)
- `sigma = 12.8` (Lemma E): `m2 + M = 0.635795827247 < 2π (6.28318530718)` (`True`) — **confirms A3 `0.6358`**
- `s_neg = 12.92634170047337144332771610312760299617`: `h = -1.51550532085e-31 < 0`
- `s_pos = 12.92634170047337144332771610312856856191`: `h = +8.65567460867e-32 > 0`
- `sigma = 13.412` (`tail_infinity`): `2*c1*y0 - m2 = 0.169943363428 > M = 0.112383241869` (`True`) — **confirms A3 `0.16994 > 0.11238`**

---

## 3. Lean 4 Verification, Kernel Replay, and V2 Mutants (`v2_lean_output.txt`)

- **Toolchain:** `Lean (version 4.34.0-rc2, x86_64-unknown-linux-gnu, commit 6a10ac8c22beadecabdbb0919c2b50214762f91d, Release)` with pinned Mathlib `85e3a25e006c35636f0e53b0e9296caca2685bc0` (exact match to `lean/lake-manifest.json`).
- **Compilation & `#print axioms`:**
  - `lean/Harmonic/BohrPoint.lean` (`exit=0`, 0 `sorry`):
    - `Harmonic.BohrPoint.no_real_time`: `[propext, Classical.choice, Quot.sound]`
    - `Harmonic.BohrPoint.not_attained`: `[propext, Classical.choice, Quot.sound]`
  - `experiments/PINCE/PA/BohrPointMutants.lean` (`exit=0`, 0 `sorry`):
    - `M1_false`, `M2_false`, `M3_false`: `[propext, Classical.choice, Quot.sound]`
- **Independent Kernel Replay (`leanchecker -v`):**
  - `leanchecker -v Harmonic.BohrPoint`: **PASS** (`exit=0`)
  - `leanchecker -v BohrPointMutants`: **PASS** (`exit=0`)
- **Two V2-Authored Adversarial Mutants (must fail compilation):**
  - `mutants/m4_drop_huniq.lean` (drops uniqueness hypothesis `huniq` in `not_attained`): **REJECTED** (`exit=1`, `Type mismatch`)
  - `mutants/m5_two_four.lean` (replaces prime `3` by `4` in `no_real_time`): **REJECTED** (`exit=1`, `Type mismatch`)
- **Statement Adequacy:**
  - `no_real_time` faithfully states `¬ ∃ t : ℝ, (2 : ℂ) ^ (-(I * t)) = -1 ∧ (3 : ℂ) ^ (-(I * t)) = 1`.
  - `not_attained` is explicitly conditional on `hlift` (Bohr lift) and `huniq` (uniqueness of `(-1, 1, 1, …)` on `T^∞`) for arbitrary `σ, Z, F` — nothing is hidden as an axiom, and `PA.md` §3 accurately states that uniqueness for Leech is not formalized in Lean.
  - PA3 ("< 40 lines") is honestly recorded as missed (43 non-empty lines).

---

## 4. Checked File Digests (`7b68f55`)

```text
ad87494ed4f984b39e06c8f254b2264d9fb824f1121164be4209fbb21911f068  experiments/PINCE/PREREG_PINCE.md
c1e773f0a27d412e2b5fa40255a00e2e439ee6074ca1850249913969f8a5fe4d  experiments/PINCE/PA.md
a91b1472d6547379757fa3c4a874ab03e01209b42077efc7ffbc73f1615d0a4c  experiments/PINCE/RESULT_PA.md
da3e02ec5682bac8bd610f5ca6a209fef3eaeba1f05f2d0569d9321090dd3b38  lean/Harmonic/BohrPoint.lean
4107a721b610ad4a8ff88eba2696ec080ee6cc9c46a5e10595fdc31d9b6db7ea  experiments/PINCE/PA/BohrPointMutants.lean
b486b952f028dbdc712dddea8127cfdd29d27237f3cad8e9cf964ccff116ca7e  experiments/F8_decisive/A3_leech_sup/CERTIFICATE.md
c81acd3dfaa5a8cf677c343072cde5189e1b0228c0cc2bba9bde3003639276e1  experiments/F8_decisive/A3_leech_sup/lemma_min_pi.py
```

`repro/sha256.py check` on `origin/agora/claude/pince-pa @ 7b68f55`: `3271 files listed, 0 difference(s)`.

---

## 5. What Was NOT Checked

1. **Full 147-box Arb exclusion of `h > 0` on `[s_pos, 13.412]` (`F8-A3` `upper_bound.py`)**: `python-flint` is not installed on this remote devbox, so the 60-digit `mpmath` recomputation is an independent floating-point check of the endpoints, `B_lower`, `m_2 + M`, and `tail_infinity`, **not** a ball-arithmetic replay of the 147 boxes.
2. **Literature novelty search**: Bombieri–Ghosh (2011), Bombieri–Mueller (2008), and Righetti's thesis were not consulted.
3. **PA2 torus-covering timing**: Not tested by the producer (`PA.md` §5) and not tested here.

---

*V2 cross-family verification performed by Antigravity (`agy` / Gemini) on a separate Linux machine (AI assistance declared). No epistemic tier promoted.*
