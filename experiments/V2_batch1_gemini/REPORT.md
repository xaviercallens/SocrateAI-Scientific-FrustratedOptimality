# Independent Cross-Family Verification Report — Batch 1 (`VR-02`, `VR-12`, `VR-04`, `F41` Addenda)

- **Repository / Worktree**: `/mnt/data/xdev-cache/agora-wt/agy/SocrateAI-Scientific-FrustratedOptimality/v2-vr-batch1`
- **Audited commit**: `041fbd2beb628862199669bd9211dc7be487dc1a` (`041fbd2`)
- **Verifier**: Gemini Carbon (High) (different model family from producer Claude; adversarial independent audit)
- **Date**: 2026-12-20
- **Tier promotion**: None (per `AGENTS.md` Rule 3, verifiers never promote tiers).
- **Artifacts directory**: `verify_vr1/` (no files modified outside `verify_vr1/`; no `lake`, `run.sh`, or `lean.lock` used; no commit/push/PR).

---

## Task 1 — VR-02: `lean/ArgBound/Q5.lean` vs `README.md`

### 1.1 Exact statement and complete list of parameters / hypotheses

No `variable` declarations exist in `lean/ArgBound/Q5.lean`. The main theorem (`lean/ArgBound/Q5.lean:317-321`) is:

```lean
theorem q5_ne_zero (s : ℂ) (hs : 1 < s.re)
    (hA : 2 * ∑' p : {p : ℕ // p.Prime ∧ (p % 5 = 2 ∨ p % 5 = 3)}, Real.arcsin ((p : ℝ) ^ (-s.re))
          + Real.arcsin ((5 : ℝ) ^ (-s.re)) + Real.arcsin (3 * (5 : ℝ) ^ (-s.re)) < Real.pi) :
    (1 / 2 : ℂ) * (1 + 3 * (5 : ℂ) ^ (-s)) * riemannZeta s
      + (1 / 2 : ℂ) * LSeries (fun n => (χ5 n : ℂ)) s ≠ 0
```

Every parameter and hypothesis of `ArgBound.q5_ne_zero`:

1. **`(s : ℂ)`**: The single complex point at which non-vanishing is asserted (the theorem is pointwise in `s`; monotonicity of the left-hand side of `hA` in `s.re` to conclude a half-plane $\operatorname{Re} s \ge \sigma_0$ from a single point $\sigma_0$ is not proved in `Q5.lean`).
2. **`(hs : 1 < s.re)`**: Half-plane hypothesis $\operatorname{Re} s > 1$, needed for absolute convergence and Mathlib's Euler product theorems `riemannZeta_eulerProduct_hasProd` and `DirichletCharacter.LSeries_eulerProduct_hasProd`, and for $3 \cdot 5^{-\operatorname{Re} s} < 1$ (`rv5`).
3. **`(hA : 2 * ∑' p : {p : ℕ // p.Prime ∧ (p % 5 = 2 ∨ p % 5 = 3)}, Real.arcsin ((p : ℝ) ^ (-s.re)) + Real.arcsin ((5 : ℝ) ^ (-s.re)) + Real.arcsin (3 * (5 : ℝ) ^ (-s.re)) < Real.pi)`**: Numerical upper bound on the sum of per-prime `arcsin` argument bounds over primes inert in $\mathbb{Q}(\sqrt{5})$ ($p \equiv 2, 3 \pmod 5$) plus the $p = 5$ terms.

Static hygiene check across `lean/ArgBound/Q5.lean`, `lean/ArgBound/OnePrime.lean`, `lean/ArgBound/Criterion.lean`, and `experiments/F18_beyond_lattices/lean/ArgCriterion.lean`: zero `sorry`, `admit`, `axiom`, `native_decide`, `opaque`, `unsafe`, or `implemented_by`; archived `#print axioms ArgBound.q5_ne_zero` (`lean/ArgBound/Q5_compile_output.txt:1`) lists only `[propext, Classical.choice, Quot.sound]`. Under `hs : 1 < s.re`, `χ5` (`Q5.lean:21-32`) is genuinely the Legendre symbol $(\cdot / 5)$ (`0 ↦ 0, 1 ↦ 1, 2 ↦ -1, 3 ↦ -1, 4 ↦ 1` mod 5) and `LSeries (fun n => (χ5 n : ℂ)) s` equals $L(s, \chi_5)$.

### 1.2 Comparison against `README.md` (and `lean/ArgBound/README.md`, `lean/CERTIFICATION.md`)

**Does `q5_ne_zero` state what `README.md` says (only the `arcsin` hypothesis)? No — for two substantive reasons:**

1. **Omission of `hs : 1 < s.re` (`README.md:252-254`, `lean/CERTIFICATION.md:12`) and the Mathlib `tsum = 0` junk-value trap**:
   - Root `README.md:252-254` states:
     > « `Q5.lean` prouve que ½(1+3·5^−s)ζ(s)+½L(s,χ5) ≠ 0 dès que l'inégalité en arcsin de F18 tient (hypothèse, certifiée en Arb et non en Lean). »
   - `lean/CERTIFICATION.md:12` similarly states only *« si l'inégalité arcsin tient | `hA` »*, omitting `1 < s.re` (whereas `lean/ArgBound/README.md:28` and `Q5.lean:3` do state `Re s > 1`).
   - Crucially, in Lean/Mathlib `hs : 1 < s.re` is **not** implied by `hA`. In Mathlib, `∑' p, f p` (`tsum`) is defined to be `0` whenever `f` is not `Summable`. For every $s \in \mathbb{C}$ in the strip $\frac{\log 3}{\log 5} < \operatorname{Re} s \le 1$ ($0.682606\dots < \operatorname{Re} s \le 1$), the inert-prime series $\sum_{p \equiv \pm 2 (5)} \arcsin(p^{-\operatorname{Re} s})$ diverges (by Dirichlet's theorem on primes in arithmetic progressions), so Lean evaluates the `∑'` in `hA` to **`0`**, leaving `0 + arcsin(5^{-σ}) + arcsin(3·5^{-σ}) < arcsin(1/3) + π/2 ≈ 1.9106 < π`. Thus `hA` holds *by junk value* throughout $\log_5(3) < \operatorname{Re} s \le 1$; omitting `hs : 1 < s.re` would make the Lean theorem statement false (and `LSeries` in the conclusion does not represent the analytic continuation of $L(s, \chi_5)$ for $\operatorname{Re} s \le 1$ either).

2. **Formula mismatch between `hA` (`arcsin` on inert primes) and F18's Arb-certified inequality (`arctan` on inert primes) (`README.md:253`, `lean/ArgBound/README.md:30`, `lean/CERTIFICATION.md:12`, `lean/ArgBound/Q5.lean:4`)**:
   - `README.md:253` claims `hA` is *« l'inégalité en arcsin de F18 (hypothèse, certifiée en Arb et non en Lean) »*, `lean/ArgBound/README.md:30` claims *« The numerical hA itself (Σ over inert primes) is not proved in Lean: it is the Arb part (F18c/e) »*, `lean/CERTIFICATION.md:12` claims *« `hA` (inégalité numérique, certifiée en Arb, pas en Lean) »*, and `Q5.lean:4` cites *« Hand proof: b.1 of `experiments/F18_beyond_lattices/PREREG.md` »*.
   - **This is factually false.** In F18b (`experiments/F18_beyond_lattices/PREREG.md:249`, `E5/f18_e5.py:7`) and F18c (`PREREG.md:277`, `E6/f18_e6.py:10`), each inert prime factor $\frac{1 - p^{-s}}{1 + p^{-s}}$ is bounded jointly via the sharp Möbius-circle bound $|\arg((1-z)/(1+z))| \le 2\mathbf{\arctan}|z|$:
     $$A_{\text{F18b}}(\sigma) := 2 \sum_{p \equiv \pm 2 (5)} \mathbf{\arctan}(p^{-\sigma}) + \arcsin(5^{-\sigma}) + \arcsin(3 \cdot 5^{-\sigma}),$$
     while F18e bounds a tilted support function $D(\sigma, \varphi)$. By contrast, `Q5.lean` bounds $\operatorname{Log}(1 - p^{-s})$ and $\operatorname{Log}(1 + p^{-s})$ separately via the triangle inequality (`Q5.lean:216-226`), yielding:
     $$A_{\text{Q5}}(\sigma) := 2 \sum_{p \equiv \pm 2 (5)} \mathbf{\arcsin}(p^{-\sigma}) + \arcsin(5^{-\sigma}) + \arcsin(3 \cdot 5^{-\sigma}).$$
   - Because $\arcsin x > x > \arctan x$ for all $x \in (0, 1)$, $A_{\text{Q5}}(\sigma) > A_{\text{F18b}}(\sigma)$ strictly for all $\sigma > 1$. Our independent 200-bit Arb script (`verify_vr1/vr02_q5_check.py`, raw output `verify_vr1/vr02_q5_check_out.txt`), using Hurwitz-zeta evaluation of $L(s, \chi_5)$ and Möbius prime-zeta inversion, reproduces F18b's `arctan` values to all 12 digits and proves that **`hA` is false at every threshold certified in F18b/c/e (and even at F18b's `HE2` point $\sigma = 1.150$)**:

| $\sigma$ | Context in F18 | $A_{\text{F18b}}(\sigma)$ (`arctan`) | $A_{\text{Q5}}(\sigma)$ (`Q5.lean` `hA`) | Finite LB on $A_{\text{Q5}}$ ($p \le 10^5$ only) | Does `Q5.lean`'s `hA` ($< \pi$) hold? |
|---|---|---|---|---|---|
| `1.1323` | F18e support threshold | `3.168806637886` ($> \pi$) | `3.285364839923` | `3.188738936632` ($> \pi$) | **NO** (`> π` certified) |
| `1.133` | F18c `A'` threshold | `3.163110409471` ($> \pi$) | `3.279477069909` | `3.183996942785` ($> \pi$) | **NO** (`> π` certified) |
| `1.136` | F18b `A` threshold | `3.139015633578` ($< \pi$) | `3.254565251925` | `3.163826683690` ($> \pi$) | **NO** (`> π` even on finite prefix!) |
| `1.150` | F18b `HE2` | `3.032843455773` ($< \pi$) | `3.144661374402` | `3.072852019025` | **NO** (`> π` certified) |
| `1.151` | First 0.001 grid point for `hA` | `3.025623535033` ($< \pi$) | `3.137179930991` | `3.066545256838` | **YES** (`< π` certified) |
| `1.1733` | F18b `HE1` (float N4) | `2.875376020610` ($< \pi$) | `2.981268504814` | `2.932049915213` | **YES** (`< π` certified) |
| `2.0` | Large $\sigma$ | `0.942310431912` ($< \pi$) | `0.959089957321` | `0.959089154072` | **YES** (`< π` certified) |
| `3.0` | Elementary analytic witness | `0.362190963194` ($< \pi$) | `0.364187449197` | `0.364187449193` | **YES** (`< π` certified) |

   - The root of $A_{\text{Q5}}(\sigma) = \pi$ is bracketed in Arb to $\sigma_* \in [1.150409432460, 1.150409432461]$. Thus combining `Q5.lean` as written with F18b/c/e's published Arb certificates **does not** prove non-vanishing at $\sigma = 1.136$, $1.133$, $1.1323$, or $1.150$.

### 1.3 Vacuity check

**`ArgBound.q5_ne_zero` itself is non-vacuous**: both hypotheses `hs : 1 < s.re` and `hA` hold simultaneously for every $s \in \mathbb{C}$ with $\operatorname{Re} s > 1.150409432461\dots$.
- **Elementary hand proof without Arb** at $s = 3$ ($\operatorname{Re} s = 3 > 1$): By `Q5.lean`'s own lemma `arcsin_le_mul` ($\arcsin x \le \frac{\pi}{2} x$ on $[0, 1]$),
  $$2 \sum_{p \equiv \pm 2 (5)} \arcsin(p^{-3}) \le \pi \sum_{n=2}^\infty n^{-3} \le \pi \left(\frac{1}{8} + \int_2^\infty x^{-3}\,dx\right) = \frac{\pi}{4},$$
  and $\arcsin(5^{-3}) + \arcsin(3 \cdot 5^{-3}) \le \frac{\pi}{2}\left(\frac{1}{125} + \frac{3}{125}\right) = \frac{2\pi}{125}$, giving $\text{LHS}(3) \le \frac{133}{500}\pi < \pi$ (Arb value: $0.364187449197 < \pi$).

---

## Task 2 — VR-12: `lean/Harmonic/Checkerboard.lean` and `lean/Harmonic/Triangular.lean`

### 2.1 Compilation and `#print axioms` (run sequentially via `lc.sh`)

Commands executed (one at a time, no `.olean` written, no `lean.lock`):

1. `bash /mnt/data/xdev-cache/v2-vr-batch1/lc.sh lean/Harmonic/Checkerboard.lean` → **`rc=0`, `seconds=67`** (`verify_vr1/vr12_checkerboard_compile.txt`):
   - `'Harmonic.Checkerboard.c_eq' depends on axioms: [propext, Classical.choice, Quot.sound]`
   - `'Harmonic.Checkerboard.g_two_mul' depends on axioms: [propext, Classical.choice, Quot.sound]`
   - `'Harmonic.Checkerboard.L_g' depends on axioms: [propext, Classical.choice, Quot.sound]`
   - `'Harmonic.Checkerboard.alt_g' depends on axioms: [propext, Classical.choice, Quot.sound]`
   - `'Harmonic.Checkerboard.checkerboard_factorisation' depends on axioms: [propext, Classical.choice, Quot.sound]`
2. `bash /mnt/data/xdev-cache/v2-vr-batch1/lc.sh lean/Harmonic/Triangular.lean` → **`rc=0`, `seconds=20`** (`verify_vr1/vr12_triangular_compile.txt`):
   - `'Harmonic.Triangular.L_g' depends on axioms: [propext, Classical.choice, Quot.sound]`
   - `'Harmonic.Triangular.triangular_factorisation' depends on axioms: [propext, Classical.choice, Quot.sound]`
3. Grep for `sorry`, `admit`, `axiom`, `native_decide`, `opaque`, `unsafe`, `implemented_by` across both files: **0 occurrences** (only `#print axioms` commands at the bottom of each file).

### 2.2 Classical lattice-sum comparison

Both factorisations are **exact classical 2D lattice-sum identities** (Lorenz 1871; Hardy 1919; Glasser & Zucker 1980, *Theoretical Chemistry: Advances and Perspectives* Vol. 5, pp. 67–139, Table I; Borwein, Glasser, McPhedran, Wan & Zucker 2013, *Lattice Sums Then and Now*, CUP, Ch. 1, Table 1.1, eqs. (1.2.10) and (1.3.4)):

- **2D Checkerboard (`Checkerboard.lean:171-174`)**:
  $$\sum_{(x,y) \in \mathbb{Z}^2 \setminus \{(0,0)\}} \frac{(-1)^{x+y}}{(x^2 + y^2)^s} = \sum_{n=1}^\infty c(n) n^{-s} = -4 (1 - 2^{1-s}) \zeta(s) L(s, \chi_{-4}) = -4 \eta(s) \beta(s) \quad (\operatorname{Re} s > 1).$$
  - Sign, prefactor $-4$, Dirichlet eta factor $(1 - 2^{1-s})\zeta(s)$, and Dirichlet beta factor $L(s, \chi_{-4})$ (`ZMod.χ₄`) are all right (origin carries $+1$, four nearest neighbors $(\pm 1, 0), (0, \pm 1)$ carry $-1$, so $c(1) = -4, c(2) = +4, c(3) = 0, c(4) = +4, c(5) = -8$).
  - Lean writes `(-1 : ℂ) ^ (p.1 + p.2).natAbs` (`Checkerboard.lean:25`), which equals $(-1)^{x+y}$ identically for all $(x,y) \in \mathbb{Z}^2$ since $|m| \equiv m \pmod 2$.
  - Mathlib's `LSeries` sets the $n = 0$ term to `0`, which matches excluding $(x, y) = (0, 0)$ since $x^2 + y^2 = 0 \iff (x, y) = (0, 0)$.

- **2D Triangular / Hexagonal $A_2$ (`Triangular.lean:51-54`)**:
  $$\sum_{(x,y) \in \mathbb{Z}^2 \setminus \{(0,0)\}} (x^2 + xy + y^2)^{-s} = \sum_{n=1}^\infty r(n) n^{-s} = 6 \zeta(s) L(s, \chi_{-3}) = 6 \zeta_{\mathbb{Q}(\sqrt{-3})}(s) \quad (\operatorname{Re} s > 1).$$
  - Matches the Dedekind zeta factorisation of the Eisenstein integers $\mathbb{Z}[\omega]$ ($|O_K^\times| = 6$, norm $N(x - y\omega) = x^2 + xy + y^2$): $r(1) = 6, r(2) = 0, r(3) = 6, r(4) = 6, r(7) = 12$.

### 2.3 Explicitness of Jacobi / Eisenstein hypotheses, vacuity, and statement adequacy

- **Explicit hypotheses**:
  - `checkerboard_factorisation` takes `(jacobi : ∀ n : ℕ, 0 < n → (r2 n : ℂ) = 4 * ∑ d ∈ n.divisors, chi4 d)` and `{s : ℂ} (hs : 1 < s.re)` explicitly (`Checkerboard.lean:172-173`).
  - `triangular_factorisation` takes `(eisenstein : ∀ n : ℕ, 0 < n → (r n : ℂ) = 6 * ∑ d ∈ n.divisors, chi3 d)` and `{s : ℂ} (hs : 1 < s.re)` explicitly (`Triangular.lean:52-53`).
- **Non-vacuity check (bounding box `[-n, n]²` completeness)**:
  - Because `jacobi` and `eisenstein` constrain `r2 n = (sols n).card` and `r n = (sols n).card`, if `sols n` (`Finset.Icc (-n) n ×ˢ Finset.Icc (-n) n` filtered by the quadratic form) ever missed an integer solution for some $n \ge 1$, the hypothesis `jacobi` or `eisenstein` would become **false (vacuous)**!
  - We proved analytically that `[-n, n]²` captures **every** solution in $\mathbb{Z}^2$ for all $n \ge 0$:
    - Square form: $x^2 + y^2 = n \ge 1 \implies |x|, |y| \le \sqrt{n} \le n$.
    - Hexagonal form: $4(x^2 + xy + y^2) = (2x + y)^2 + 3y^2 = 4n \implies y^2 \le \frac{4}{3}n$; for $n = 1$, $|y| \le 1 = n$, and for $n \ge 2$, $\frac{4}{3}n < 2n \le n^2 \implies |y| < n$ (and symmetrically $|x| \le n$).
  - Empirical check (`verify_vr1/vr12_sanity.py`, output `verify_vr1/vr12_sanity_out.txt`): verified exact equality of the Lean `[-n, n]²` `Finset` definitions against `4 Σ_{d|n} χ₄(d)` and `6 Σ_{d|n} χ₃(d)` for all $1 \le n \le 120$, and numerical L-series agreement at $s = 4$ to $3.5 \times 10^{-13}$ and $1.5 \times 10^{-10}$.
- **Statement adequacy notes (non-blocking)**:
  1. Neither file proves in Lean that `(x, y) ∈ sols n ↔ Q(x, y) = n` (`Checkerboard.lean:20-21`, `Triangular.lean:19-20`; disclosed for `Triangular.lean` in `lean/CERTIFICATION.md:15`). Adding a short `mem_sols_iff` lemma in both files would eliminate bounding-box completeness from the unverified trust surface.
  2. In `Triangular.lean:51-59`, because `eisenstein` already equates `r n` directly to `6 * ∑ d ∈ n.divisors, chi3 d`, neither `r` nor `sols` nor the quadratic form $x^2 + xy + y^2$ is ever unfolded in any proof in `Triangular.lean` (it proves only the Dirichlet convolution $L(6(1 * \chi_3), s) = 6 \zeta(s) L(s, \chi_3)$, and `chi3` at `Triangular.lean:24` is a local `mod 3` definition, bridged separately in `Chi3Mathlib.lean`). By contrast, `Checkerboard.lean` genuinely proves the parity reduction $c(n) = (-1)^n r_2(n)$, 2-adic invariance $g(2m) = g(m)$, and the alternating series twist `alt_g`.

---

## Task 3 — VR-04: `experiments/F30_pent2_cert`

### 3.1 Independent zero re-derivation and independent Argument-Principle certification

Before reading `RESULT.md`, `VERIFY.md`, or `f30_results.json`, we wrote an independent evaluator and certifier from scratch (`verify_vr1/vr04_pent2_independent.py`, raw outputs `verify_vr1/vr04_pent2_independent_out.txt` and `verify_vr1/vr04_pent2_independent.json`, run with `/mnt/data/xdev-cache/venv-arb/bin/python3 -I` at 300-bit Arb precision) sharing **zero code and zero special functions** with `f30_e1.py`:

- **Stated function**:
  $$Z(s) = \sum_{v \in \mathbb{Z}^3 \setminus \{0\}} \cos\!\left(\frac{2\pi(x + y + 2z)}{5}\right) |v|^{-2s}.$$
- **Independent evaluation method**: Exact integer shell enumeration $|v|^2 \le 64$ with exact algebraic $\mathbb{Q}(\sqrt{5})$ cosines $\cos(2\pi/5) = \frac{\sqrt{5}-1}{4}$, $\cos(4\pi/5) = \frac{-\sqrt{5}-1}{4}$ + Ewald / Mellin upper-incomplete-gamma expansion (`acb.gamma_upper`, no `modular_theta` and no `acb.integral` quadrature) over real shells $1 \le n \le 64$ and dual shells $6 \le K = (5m_1+1)^2 + (5m_2+1)^2 + (5m_3+2)^2 \le 1600$, with analytically proved total tail $|\varepsilon(s)| \le 2 \times 10^{-74}$ for $\operatorname{Re} s \in (1.3, 5.0)$.
  - Direct lattice-sum cross-check at $s = 4.5$ over $[-55, 55]^3$: `Z_ewald(4.5) = -0.459230073561806359 ± 2.89e-19` vs `direct = -0.459230073561806358 ± 1.12e-20` (`|diff| = 1.28e-18`).
- **Independent certification method**: 1D Argument Principle on closed squares $[\operatorname{Re} c \pm h] \times [\operatorname{Im} c \pm h]$ at **both $h = 10^{-8}$ and $h = 10^{-12}$** ($6$ subdivisions per side = $24$ boundary segments), avoiding LL-27 $1/\Gamma(s)$ ball blowup via exact Peano-kernel $C^2$ chord interpolation plus an elementary Voronoi majorant $M_0(\sigma_0)$ on $Z_{\mathbb{Z}^3}(\sigma_0)$ ($\rho = 0.15$):
  $$\left|Z\big((1-t)p_{k-1} + t p_k\big) - \big((1-t)Z(p_{k-1}) + t Z(p_k)\big)\right| \le \frac{M_0(\sigma_0) \, \delta^2}{(\rho - \delta)^2}.$$
  On every segment $k = 1, \dots, 24$, $\operatorname{Re}(W_k / Z(p_{k-1})) > 0$ holds strictly in Arb, certifying zero-freeness on $\partial Q$ and winding number $W = 1$:

| Zero | Independent 22-digit location (`vr04_pent2_independent.py`) | `f30_results.json` 20-digit centre | Quoted $t$ (`VERIFICATION_REQUESTS.md:18`) | $\|Z(c)\|$ (Ewald) | Box $\pm 10^{-12}$ winding $W$ | Shifted ($+10^{-6}$) neg. ctrl $W$ |
|---|---|---|---|---|---|---|
| 1 | `2.360909684076779171962 + 3.889504719926418750371 i` | `2.3609096840767791720 + 3.8895047199264187504 i` | **`3.8895`** (exact 4-dp rounding) | `< 9.87e-72` | `1.00000000000000000 ± 3e-23` | `0 ± 1.98e-64` |
| 2 | `1.807009673866984035745 + 13.23616208350974803842 i` | `1.8070096738669840357 + 13.236162083509748038 i` | **`13.2362`** (exact 4-dp rounding) | `< 6.27e-66` | `1.00000000000000000 ± 3e-23` | `0 ± 1.06e-58` |
| 3 | `1.973954697070607916913 + 14.97416656271937094389 i` | `1.9739546970706079169 + 14.974166562719370944 i` | **`14.9742`** (exact 4-dp rounding) | `< 4.99e-65` | `1.00000000000000000 ± 3e-23` | `0 ± 9.46e-58` |
| 4 | `1.884354058733230506677 + 21.25671068233672170315 i` | `1.8843540587332305067 + 21.256710682336721703 i` | **`21.2567`** (exact 4-dp rounding) | `< 7.93e-61` | `1.00000000000000000 ± 3e-23` | `0 ± 1.28e-53` |

All four zeros agree to **all 20 digits** printed in `f30_results.json`, lie strictly in $\operatorname{Re} s > 3/2$, and are certified unique simple zeros of the stated function.

### 3.2 Audit of `f30_e1.py` certificate logic and `RESULT.md`

- **Theta/Poisson/Mellin formulas (`f30_e1.py:20-48`)**: Sound. Because $v \mapsto -v$ cancels the odd $\sin$ part on every norm shell, $\Theta(t) = \vartheta_1(t)^2 \vartheta_2(t)$ matches FLINT's convention $\theta_3(z \mid \tau) = \sum_{n \in \mathbb{Z}} e^{2\pi i n z + \pi i n^2 \tau}$ at $z = a/5, \tau = i t$. We verified directly in `python-flint` that `modular_theta` returns `nan + nanj` whenever an input ball touches $\operatorname{Im} \tau \le 0$ ($\operatorname{Re} t \le 0$), satisfying `acb.integral`'s domain-holomorphicity contract on $[1, 100]$, and the dead `.real if False` branch (`f30_e1.py:23`) is disabled so holomorphicity on complex quadrature ellipses is preserved.
- **Tail bounds at $T = 100$ for $\operatorname{Re} s \in (1.3, 4.5)$ (`f30_e1.py:15, 42`)**: Sound for both `pent2` and `z3`:
  - $|\Theta(t) - 1| \le \vartheta_3(0 \mid it)^3 - 1 = 6 e^{-\pi t} + O(e^{-2\pi t}) < 7 e^{-\pi t}$ for $t \ge 100$; for $\sigma \le 4.5$, $\int_{100}^\infty 7 t^{3.5} e^{-\pi t}\,dt < 7 \int_{100}^\infty t^4 e^{-\pi t}\,dt \approx 2.261 \, T^4 e^{-\pi T} < 10 \, T^4 e^{-\pi T}$ (and for `z3`, the second term $t^{1/2 - \sigma} \le 100^{-0.8} \approx 0.025$ adds $< 0.06 \, T^4 e^{-\pi T}$, still well below $10 \, T^4 e^{-\pi T}$).
  - For $u \ge 100$, $0 \le \Phi(u) \le (1 + 10^{-26})^3 e^{-(1+1+4)\pi u/25} < 1.1 e^{-6\pi u/25}$, and for $\sigma \ge 1.3$, $\int_{100}^\infty u^{1/2-\sigma} \Phi(u)\,du \le 1.1 \int_{100}^\infty e^{-6\pi u/25}\,du = \frac{27.5}{6\pi} e^{-6\pi T/25} \approx 1.4589 \, e^{-6\pi T/25} < 1.5 \, e^{-6\pi T/25}$.
- **Cauchy / Rouché certificate logic (`f30_e1.py:81-91`)**: Sound.
  - On $\overline{D(c, R_b)}$ with $R_b = 0.2$ and $\sigma = \operatorname{Re} c - R_b > 1.5$ (asserted in Arb at line 85), $|Z_{\text{pent2}}(s)| \le \sum_{v \neq 0} |v|^{-2\sigma} = Z_{\mathbb{Z}^3}(\sigma) \le M$.
  - By Cauchy's estimates $|a_k| \le M / R_b^k$ on the Taylor series $f(s) = \sum_{k \ge 0} a_k (s - c)^k$:
    - Nonlinear remainder on $|s - c| = r = 10^{-8} < R_b$: $|\sum_{k \ge 2} a_k (s - c)^k| \le \sum_{k \ge 2} M (r/R_b)^k = \frac{M r^2}{R_b(R_b - r)} = \texttt{rem}$.
    - Central-difference derivative error ($e = 10^{-10} < R_b$): $|D - f'(c)| = |\sum_{m \ge 1} a_{2m+1} e^{2m}| \le \frac{M e^2}{R_b(R_b^2 - e^2)} < \frac{M e^2}{(R_b - e)^3} = \texttt{errD}$.
    - On $|s - c| = r$, comparing $f(s)$ against the linear map $g(s) = f'(c)(s - c)$: $|f(s) - g(s)| = |f(c) + R_2(s)| \le |f(c)| + \texttt{rem} \le \texttt{lhs}$, while $|g(s)| = |f'(c)| r \ge (|D| - \texttt{errD}) r = \texttt{rhs}$. Since $\texttt{lhs} \ge 0$, $\texttt{lhs} < \texttt{rhs}$ implies $|f'(c)| > 0$ (so $g$ has a unique simple zero at $c \in D(c, r)$) and $|f(s) - g(s)| < |g(s)|$ on $\partial D(c, r)$, certifying by Rouché's theorem that $Z_{\text{pent2}}$ has **exactly one simple zero** in $D(c, 10^{-8})$. (Note `errD * r` is conservatively included in `lhs` as well as subtracted from `rhs`.)
- **Factual error found in `experiments/F30_pent2_cert/RESULT.md:4` (missed by V1 `VERIFY.md`)**:
  - Line 4 claims: *« Four zeros of the five-state order ..., each alone in a disc of radius 1e-8, **Re s > 1.88 > 3/2** (R = 0.2) »*.
  - Line 8 immediately lists the second zero `1.8070096739 + 13.2361620835 i`, whose real part is **`1.8070... < 1.88`**! (`PREREG.md:8` had `all with Re > 1.7 > 3/2`; with $R = 0.2$, the Cauchy disc reaches $\sigma = 1.6070... > 3/2$, so the certificate itself is completely valid, only the summary bound `Re s > 1.88` in `RESULT.md:4` is false.)
- **Minor defensive-coding note (`f30_e1.py:84`)**: `Rb` is computed from the unrefined float string `float(re) - 1.55` rather than the Newton-refined `c.real`, though line 85 immediately checks `assert sig > arb("1.5")` on the refined `c.real - Rb`, preventing any unsoundness.

---

## Task 4 — F41 Addenda 1–2 (`experiments/F41_diamond_dominance/`)

### 4.1 Mathematical audit of controls `C2`, `C5`, `C6`, and `tail/2` soundness

We replayed `dom_diamond_v2.py` and `tail_upper_check.py` inside `verify_vr1/` (`verify_vr1/f41_dom_v2_replay_out.txt`, `verify_vr1/f41_tail_upper_replay_out.txt` — exact match: `diamond sigma_dom = 4413/2000 = 2.2065`, margin `[0.007231534864 +/- 9.44e-15]`), and wrote an independent 260-bit Arb audit & Ewald incomplete-gamma diamond evaluator (`verify_vr1/f41_audit_and_mutant.py`, outputs `verify_vr1/f41_audit_and_mutant_out.txt` and `verify_vr1/f41_audit_results.json`).

1. **Diamond & $D_3$ geometry (first-principles check)**:
   - $D_3 = \{x \in \mathbb{Z}^3 : x_1 + x_2 + x_3 \equiv 0 \pmod 2\}$ is an index-$2$ sublattice of $\mathbb{Z}^3$, so its Voronoi cells tile $\mathbb{R}^3$ with volume $\operatorname{Vol}(V) = [\mathbb{Z}^3 : D_3] \cdot 1 = \mathbf{2}$.
   - **Covering radius $\rho(D_3) = 1$**: For any $y \in \mathbb{R}^3$, let $n \in \mathbb{Z}^3$ be the coordinatewise nearest integer vector ($d_i = |y_i - n_i| \le 1/2$). If $\sum n_i$ is even, $n \in D_3$ and $|y - n|^2 \le 3/4 < 1$. If $\sum n_i$ is odd, flipping the coordinate with largest $d_3 = \max_i d_i \in [0, 1/2]$ to its second-nearest integer produces $\tilde{n} \in D_3$ with $|y - \tilde{n}|^2 = d_1^2 + d_2^2 + (1 - d_3)^2 \le 3 d_3^2 - 2 d_3 + 1 \le \max(1, 3/4) = 1$, with equality at $(1, 0, 0)$. Hence $V(x) \subset \overline{B(x, 1)}$ for every $x \in D_3$ (and by translation isometry, for every $x \in D_3 + (\frac{1}{2}, \frac{1}{2}, \frac{1}{2})$).

2. **Control `C2` (`dom_diamond_v2.py:41-45`) — VALID**:
   - Our independent Ewald incomplete-gamma evaluation gives $Z_{\text{diamond}}(4) = 13.6909866476136507574895000714 \pm 2.36 \times 10^{-30}$, confirming all 24 digits of `TH = 13.6909866476136507574895 ± 1e-21`.
   - The check `lo.upper() < TH.lower() and TH.upper() < hi.lower()` uses worst-case Arb endpoints on both sides, rigorously certifying strict interval inclusion $Z_{\text{trunc}}(4) < Z_{\text{diamond}}(4) < Z_{\text{trunc}}(4) + \text{tail}_d(4)$.

3. **Control `C5` (`dom_diamond_v2.py:48-52`) — VALID (as a 1-coset lower bound)**:
   - Since $D_3 \subset \text{diamond}$, $T_{\text{true}}(s) := \sum_{v \in \text{diamond}, |v| > R} |v|^{-2s} \ge \sum_{x \in D_3, |x| > R} |x|^{-2s}$ ($R = \sqrt{N}/2$).
   - For $x \in D_3$ and $y \in V(x)$, $|x| \le |y| + 1 \implies |x|^{-2s} \ge (|y| + 1)^{-2s}$, and $|y| > R + 1 \implies |x| \ge |y| - 1 > R$, so $\{|y| > R + 1\} \subset \bigcup_{x \in D_3, |x| > R} V(x)$. Dividing by $\operatorname{Vol}(V(x)) = 2$ and substituting $u = r + 1 \ge R + 2 = T_0$:
     $$T_{\text{true}}(s) \ge \frac{1}{2} \int_{|y| > R + 1} (|y| + 1)^{-2s}\,dy = 2\pi \int_{T_0}^\infty (u - 1)^2 u^{-2s}\,du = 2\pi \left[\frac{T_0^{3-2s}}{2s-3} - \frac{2 T_0^{2-2s}}{2s-2} + \frac{T_0^{1-2s}}{2s-1}\right],$$
     which matches `lower_tail_D3(s)` (`dom_diamond_v2.py:48-50`) identically, with worst-case Arb comparison `tail_d(x).lower() > lower_tail_D3(x).upper()`.

4. **Control `C6` (`dom_diamond_v2.py:61-64`) — VALID**:
   - Since $M_{\text{true}}(s) = 2 a_1 (n_1/4)^{-s} - Z_{\text{trunc}}(s) - T_{\text{true}}(s)$ and $T_{\text{true}}(s) \ge \texttt{lower\_tail\_D3}(s)$, `true_margin_upper(k)` is a valid rigorous upper bound on $M_{\text{true}}(k/2000)$, and `margin(k).upper() < true_margin_upper(k).lower()` is a valid worst-case Arb check.

5. **Is `tail_d(s) / 2` really a sound weakening? YES**:
   - Diamond is the disjoint union of **two** cosets of $D_3$ ($D_3$ and $D_3 + (\frac{1}{2}, \frac{1}{2}, \frac{1}{2})$), each with Voronoi cell volume $2$ and covering radius $1$. For $R = 50\sqrt{2} \approx 70.71 > 2$, $|x| > R$ and $y \in V(x)$ imply $|y| > R - 1$ and $0 < |y| - 1 \le |x|$, giving for each coset $\sum_{x \in L, |x| > R} |x|^{-2s} \le \frac{1}{2} \int_{|y| > R-1} (|y|-1)^{-2s}\,dy$, and for both cosets combined:
     $$T_{\text{true}}(s) \le 4\pi \int_{R-2}^\infty (u + 1)^2 u^{-2s}\,du = \texttt{upper\_true}(s),$$
     matching `tail_upper_check.py:10-13` and `PREREG.md:22`.
   - Geometrically, doubled diamond $2 \cdot X_{\text{diam}} \subset \mathbb{Z}^3$ occupies $\frac{1}{16} + \frac{1}{16} = \frac{1}{8}$ of $\mathbb{Z}^3$, so `tail_d(s) = 4^s * tail3(s)` is $\approx 8.2\text{–}8.7 \times T_{\text{true}}(s)$ and `tail_d(s) / 2` is still $\approx 4.1\text{–}4.3 \times T_{\text{true}}(s)$.
   - While `tail_upper_check.py:14` only checked 5 points in $[2.2, 3.5]$, our audit verified the strict Arb chain
     $$\texttt{lower\_tail\_D3}(s) < 2\,\texttt{lower\_tail\_D3}(s) < T_{\text{true}}(s) < \texttt{upper\_true}(s) < \frac{\texttt{tail\_d}(s)}{2} < \texttt{tail\_d}(s)$$
     across **all 51 grid points on the full domain $s \in [1.6, 4.0]$** (covering the entire bisection interval $[1.6, 3.5]$ and `C2`'s $s = 4.0$):

| $s$ | `1 * lower_tail_D3` (`C5`/`C6`) | `2 * lower_tail_D3` (2-coset LB) | Exact $T_{\text{true}}(s)$ (Ewald) | `upper_true(s)` (2-coset UB) | `tail_d(s) / 2` | `tail_d / T_true` |
|---|---|---|---|---|---|---|
| `1.6` | `13.26912` | `26.53824` | `26.80907` | `27.09475` | `109.4997` | `8.169×` |
| `2.2` | `0.01093513` | `0.02187025` | `0.02310972` | `0.02446793` | `0.09579334` | `8.290×` |
| `2.2065` | `0.01024665` | `0.02049330` | `0.02166392` | `0.02294721` | `0.08981467` | `8.292×` |
| `3.0` | `5.336559e-6` | `1.067312e-5` | `1.184722e-5` | `1.319620e-5` | `5.008442e-5` | `8.455×` |
| `4.0` | `6.042383e-10` | `1.208477e-9` | `1.421630e-9` | `1.681092e-9` | `6.159630e-9` | `8.666×` |

   - Our Ewald solver also confirms the exact infinite-crystal dominance abscissa:
     $$\sigma_{\text{true}} = 2.195532543074566327699781 \pm 2.51 \times 10^{-25} < 2.2065 = \frac{4413}{2000},$$
     with $M_{\text{true}}(4391/2000 = 2.1955) = -0.000496684042 < 0$ (dominance **false**) and $M_{\text{true}}(4392/2000 = 2.1960) = +0.007130182537 > 0$ (dominance **true**).

### 4.2 Replay of Addendum-2 mutants and our new custom unsound mutants

All mutant runs were executed strictly inside `verify_vr1/f41_mutants/` (`verify_vr1/f41_audit_and_mutant.py`):

- **Addendum-2's 4 mutants**: All 4 are genuinely unsound and **4/4 CAUGHT** (`rc=2, wrote=False`), reproducing `E1/mutants_f41_a2_output.txt`.
- **New Custom Unsound Mutant 1 (`custom_unsound_margin_tail_div15` — ESCAPES ALL CONTROLS!)**:
  - **Mutation** (`dom_diamond_v2.py:57`, same target expression as `mutants_f41.py`'s first two mutants): replace `+ tail_d(s)` in `margin(k)` by `+ tail_d(s) / 15`.
  - **Proof of unsoundness**:
    1. Across $s \in [1.6, 3.5]$, `tail_d(s) / 15` ($\approx 0.55 \, T_{\text{true}}(s)$, e.g. `0.012772` vs $T_{\text{true}}(2.2) = 0.023110$ and $2\,\texttt{lower\_tail\_D3}(2.2) = 0.021870$) underestimates the true diamond tail by **45%**, so `margin(k)` strictly overestimates $M_{\text{true}}(s)$.
    2. Even worse, it certifies a **false dominance half-plane**: when run, it **passes every control** (`PI`, `C4`, `C1`, `C2`, `C5`, `C3`, `C6`, `B0`, `B1`, `PRED`), exits with **`rc = 0` (`wrote = True`)**, and writes `{"diamond_sigma_dom": "4390/2000", "version": "a1"}` ($\sigma_{\text{dom}} = \mathbf{2.1950} < \sigma_{\text{true}} = 2.1955325\dots$), where true dominance **fails** ($M_{\text{true}}(2.1950) \approx -0.0081 < 0$)!
  - **Root cause & 1-character fix**: `tail_upper_check.py:13` summed over **both** $D_3$ cosets of diamond, whereas `lower_tail_D3(s)` (`dom_diamond_v2.py:48-50`) summed over only **one** $D_3$ coset, leaving a $2\times$ blind spot `[1 * lower_tail_D3, T_true] ≈ [0.47 * T_true, T_true]` in `C5` and `C6`. Because translation is an Euclidean isometry, the exact same Voronoi lower bound applies to $D_3 + (\frac{1}{2}, \frac{1}{2}, \frac{1}{2})$, so multiplying `lower_tail_D3(s)` by **`2`** (`4 * PI * (...)` at `dom_diamond_v2.py:50`) tightens the lower bound to `~0.95 * T_true` and immediately catches `margin_tail_div15`!
- **New Custom Unsound Mutant 2 (`custom_unsound_global_tail_div10` — CAUGHT by `C2`, missed by `C5`/`C6`)**:
  - **Mutation** (`dom_diamond_v2.py:10`): replace `def tail_d(s): return arb(4) ** s * tail3(s)` with `... / 10`.
  - **Proof of unsoundness & outcome**: `tail_d(s) / 10` ($\approx 0.83\text{–}0.87 \, T_{\text{true}}(s)$) is strictly below both $2\,\texttt{lower\_tail\_D3}(2.2) = 0.021870$ (`0.019159`) and $T_{\text{true}}(4) = 1.42163 \times 10^{-9}$ (`1.23193e-9`). Because of the 1-coset factor of $2$, `C5` and `C6` miss it, and `C2` catches it (`rc = 2, wrote = False`).
- **Minor documentation discrepancy (`PREREG.md:22`)**: Addendum 2 cites `E1/mutants_f41_output.txt` for the 3/4 Addendum-1 gate output; the actual file in the repository is `E1/mutants_f41_a1_output.txt`.

---

## What Was NOT Verified

- Full `lake build` or `repro/lean_certify.sh` across the repository (explicitly forbidden by brief rules to avoid `lean.lock` and `.olean` writes); `Q5.lean` was audited mathematically and via its archived `#print axioms` output rather than recompiled because its local imports (`ArgBound.OnePrime`, `ArgBound.Criterion`, `ArgCriterion`) are not in the prebuilt Mathlib `LEAN_PATH` of `lc.sh`.
- Completeness of the `pent2` zero list or the heuristic F29 beat-alignment discussion in `F30/RESULT.md` (explicitly marked post hoc / Tier X by the producer).
- Fluorite dominance (explicitly excluded from F41).

---

## Archive Manifest in `verify_vr1/`

- `REPORT.md` — this verification report.
- `vr02_q5_check.py`, `vr02_q5_check_out.txt` — 200-bit Arb comparison of `Q5.lean`'s `arcsin` sum $A_{\text{Q5}}(\sigma)$ vs F18b's `arctan` sum $A_{\text{F18b}}(\sigma)$ and root bracketing $\sigma_* \approx 1.150409432460$.
- `vr12_checkerboard_compile.txt`, `vr12_triangular_compile.txt` — raw `lc.sh` compilation logs, `rc=0`, timings, and `#print axioms` outputs.
- `vr12_sanity.py`, `vr12_sanity_out.txt` — exact `[-n, n]²` Finset sanity check ($1 \le n \le 120$) and Hurwitz-zeta cross-check at $s = 4$.
- `vr04_pent2_independent.py`, `vr04_pent2_independent_out.txt`, `vr04_pent2_independent.json` — independent 300-bit Arb Ewald incomplete-gamma zero refinement and $C^2$-chord Argument-Principle certificates ($\pm 10^{-8}$ and $\pm 10^{-12}$) for all 4 `pent2` zeros.
- `f41_audit_and_mutant.py`, `f41_audit_and_mutant_out.txt`, `f41_audit_results.json`, `f41_mutants/` — independent 260-bit Ewald diamond audit ($Z_{\text{diamond}}(4)$, $\sigma_{\text{true}}$, 51-point $[1.6, 4.0]$ tail chain) + Addendum-2 and custom unsound mutant runs.
- `f41_replay/dom_diamond_v2.py`, `f41_dom_v2_replay_out.txt`, `f41_tail_upper_replay_out.txt` — clean replays of `dom_diamond_v2.py` and `tail_upper_check.py`.

---

## Verdicts and Findings Summary

| Task | Target | Verdict | Summary |
|---|---|---|---|
| **1. VR-02** | `lean/ArgBound/Q5.lean` vs `README.md` | **`reject`** | `q5_ne_zero` itself is sound, non-vacuous ($\operatorname{Re} s > 1.15041$), and uses standard axioms, **but** `README.md` / `ArgBound/README.md` / `CERTIFICATION.md` falsely equate `hA` (`arcsin` on inert primes) with F18's Arb-certified inequality (`arctan` on inert primes; `hA` is **false** at F18b/c/e's certified thresholds $\sigma = 1.136, 1.133, 1.1323$ and even $\sigma = 1.150$) and `README.md` / `CERTIFICATION.md` omit `1 < s.re` (without which `hA` holds by `tsum = 0` divergence on $\log_5(3) < \operatorname{Re} s \le 1$). |
| **2. VR-12** | `lean/Harmonic/Checkerboard.lean`, `Triangular.lean` | **`accept_with_notes`** | Both compile cleanly (`rc=0`, 67 s and 20 s), standard axioms only, zero `sorry`/`admit`/`axiom`/`native_decide`, exact classical identities matching Lorenz / Glasser–Zucker / Borwein et al., explicit non-vacuous Jacobi/Eisenstein and `1 < s.re` hypotheses; minor notes on unproved `[-n, n]²` box completeness in Lean and `Triangular.lean`'s delegation of quadratic-form content to `eisenstein`. |
| **3. VR-04** | `experiments/F30_pent2_cert` | **`accept_with_notes`** | All 4 zeros independently re-derived and certified to $\pm 10^{-12}$ via Ewald incomplete-gamma + Argument Principle (20-digit match); `f30_e1.py` Mellin/Poisson/tail/Rouché logic is sound; one factual wording error caught in `RESULT.md:4` (`Re s > 1.88` fails for the second zero `Re s = 1.8070...`). |
| **4. F41 addenda** | `experiments/F41_diamond_dominance` Addenda 1–2 | **`accept_with_notes`** | Certified value `4413/2000 = 2.2065` ($\sigma_{\text{true}} = 2.1955325\dots$), `C2`, `C5`, `C6`, `tail_d/2` soundness across $[1.6, 4.0]$, and 4/4 Addendum-2 mutants are mathematically valid; custom unsound mutant `margin_tail_div15` escapes all controls and certifies a false $\sigma_{\text{dom}} = 2.1950 < \sigma_{\text{true}}$ because `lower_tail_D3` in `C5`/`C6` sums over only 1 of diamond's 2 disjoint $D_3$ cosets (1-character fix: `2 * lower_tail_D3`). |

### Indexed Findings (`file:line`)

- **`[MAJOR]` `README.md:253`, `lean/ArgBound/README.md:30`, `lean/CERTIFICATION.md:12`, `lean/ArgBound/Q5.lean:4`, `lean/ArgBound/Q5.lean:318`** — `hA` in `q5_ne_zero` sums `2 * Real.arcsin(p^(-s.re))` over inert primes, whereas F18b/c (`experiments/F18_beyond_lattices/PREREG.md:249,277`) certified `2 * arctan(p^(-σ))` in Arb. `hA` was never certified in F18 and is strictly false (`> π`) at F18e's `1.1323` (`3.2854`), F18c's `1.133` (`3.2795`), F18b's `1.136` (`3.2546`, finite $p \le 10^5$ prefix alone `3.1638 > π`), and F18b's `1.150` (`3.1447 > π`); its true threshold is $\sigma_* \approx 1.150409432460$.
- **`[MODERATE]` `README.md:252-254`, `lean/CERTIFICATION.md:12`, `lean/ArgBound/Q5.lean:317`** — Both documentation lines omit hypothesis `(hs : 1 < s.re)` of `q5_ne_zero`. Because Mathlib's `tsum` returns `0` on divergent series, `hA` evaluates to `< π` by junk value on the entire strip $\log_5(3) < \operatorname{Re} s \le 1$, so `1 < s.re` is essential and not implied by `hA`.
- **`[MODERATE]` `experiments/F41_diamond_dominance/E1/dom_diamond_v2.py:48-52,57,61-64`** — `lower_tail_D3(s)` bounds only one $D_3$ coset instead of both disjoint translates $D_3$ and $D_3 + (\frac{1}{2}, \frac{1}{2}, \frac{1}{2})$ (unlike `tail_upper_check.py:13`), leaving a $2\times$ gap `[0.47 * T_true, T_true]` in `C5` and `C6`. Our custom unsound mutant `margin_tail_div15` (`+ tail_d(s) / 15` at line 57) underestimates the true tail by 45%, passes all controls (`rc=0`), and falsely certifies `4390/2000 = 2.1950 < σ_true = 2.1955325...`. Fix: multiply `lower_tail_D3` by `2`.
- **`[MINOR]` `experiments/F30_pent2_cert/RESULT.md:4,8`** — Line 4 states `Re s > 1.88 > 3/2` for all four certified zeros, contradicting line 8 (`1.8070096739 + 13.2361620835 i`, where `Re s = 1.8070... < 1.88`; `PREREG.md:8` correctly wrote `Re > 1.7 > 3/2`).
- **`[MINOR]` `lean/Harmonic/Checkerboard.lean:20-21`, `lean/Harmonic/Triangular.lean:19-21,51-59`** — Bounding-box completeness `(x, y) ∈ sols n ↔ Q(x, y) = n` for `[-n, n]²` is mathematically true for all $n \ge 0$ (so `jacobi` and `eisenstein` are non-vacuous) but stated only in comments rather than proved in Lean; `Triangular.lean` also leaves all quadratic-form content inside `eisenstein`.
- **`[MINOR]` `experiments/F30_pent2_cert/E1/f30_e1.py:23,84`** — Dead `if False` branch on line 23; `Rb` on line 84 uses unrefined `float(re)` rather than refined `c.real` (guarded by `assert sig > arb("1.5")` on line 85).
- **`[MINOR]` `experiments/F41_diamond_dominance/PREREG.md:22`, `experiments/F41_diamond_dominance/E1/tail_upper_check.py:14`** — `PREREG.md:22` cites non-existent `E1/mutants_f41_output.txt` (actual filename: `E1/mutants_f41_a1_output.txt`); `tail_upper_check.py:14` checks $s \in [2.2, 3.5]$ rather than the full bisection/control range $[1.6, 4.0]$ (verified sound across $[1.6, 4.0]$ here).
