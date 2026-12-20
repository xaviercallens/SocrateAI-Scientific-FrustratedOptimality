# Rapport de vérification indépendante V2 — `SocrateAI-Scientific-FrustratedOptimality`

**Date :** 20 décembre 2026  
**Dépôt audité :** `xaviercallens/SocrateAI-Scientific-FrustratedOptimality` (commit `HEAD` : `d211dc689e301ec35f6e7ec3b5d1ec05a3989e15`)  
**Rôle :** Vérificateur indépendant **V2** (famille de modèle et machine distinctes du producteur et de V1, exécution en ordre aveugle, aucune écriture sur `main`, aucune promotion de palier).

---

## 0. Tableau récapitulatif des verdicts V2

| Identifiant | Verdict | Fenêtre exécutée | Durée | Commit / Tag | SHA-256 du fichier de sortie V2 |
|---|---|---|---|---|---|
| `SHA256SUMS` (intégrité dépôt) | `V2 : confirmé` | 2 148 / 2 148 fichiers (`sha256sum -c` + `repro/sha256.py check`) | 4,2 s | `d211dc689e` (`HEAD`) | `ad302e47b8447bf8612fd978cddc03aa2b50d80da90a79a39172e415e0fbd72c` (`logs/01_env_and_sha256.log`) |
| `repro/lean_certify.sh` & `lake build Harmonic.*` (portabilité brute) | `V2 : écart` *(outillage)* | Test brut non modifié sur machine V2 (`rc=127` masqué en `ALL OK` ; cible `Harmonic` absente de `lakefile.lean`) | 1,8 s | `d211dc689e` / `lean/harmonic-checkerboard-v1` | `51d6a9c2f4a5baee655d2c4e685ff095fcfa4c16f06acdaa8c381b9aada34b25` (`logs/02_repro_lean_certify_unmodified.log`) |
| `Harmonic.Checkerboard` (P-A) | `V2 : confirmé` | Module complet (21 constantes auditées, Mathlib manifeste `85e3a25e00`) | 111,18 s *(froid)* | `lean/harmonic-checkerboard-v1` (`a564aa3324`) | `24e12cf051dddef76eb58ec2248d530b764a06daaa68fa7aebebaec5ef1e284b` (`logs/PA_01_Checkerboard.log`) |
| `Harmonic.Triangular` (P-A) | `V2 : confirmé` | Module complet (9 constantes auditées, Mathlib manifeste `85e3a25e00`) | 9,80 s | `lean/harmonic-triangular-v1` (`53eea19d69`) | `332ec0f0579b9dc3b41071d1c967d12f9cfa63a8279f6d7828ff9a7bb8934323` (`logs/PA_02_Triangular.log`) |
| `Harmonic.InfiniteZeros` (P-A) | `V2 : confirmé` | Module complet (4 constantes auditées, Mathlib manifeste `85e3a25e00`) | 9,75 s | `lean/harmonic-infinitezeros-v1` (`90822eb366`) | `ea9024c776ec5dfa8d73b2148817df4a6e31da3e2a30900dab9743bc02a8f25b` (`logs/PA_03_InfiniteZeros.log`) |
| `Harmonic.R3Summable` (P-A) | `V2 : confirmé` | Module complet (25 constantes auditées, Mathlib manifeste `85e3a25e00`) | 14,54 s | `lean/harmonic-r3summable-v1` (`056fca37a2`) | `f622bdbbfefc41bfdda40ad4f9e3f5a48498821170d613b72e60afb8a74e84cf` (`logs/PA_04_R3Summable.log`) |
| `Harmonic.RelativeDensity` (P-A) | `V2 : confirmé` | Module complet (7 constantes auditées, Mathlib manifeste `85e3a25e00`) | 24,79 s | `lean/harmonic-relativedensity-v1` (`fdef1fdc83`) | `e7a9bf5276433f85dd210ed535fcf92d905a442a03bf7da613a8e1ea662a5b31` (`logs/PA_05_RelativeDensity.log`) |
| `Harmonic.CrystalDensity` (P-A) | `V2 : confirmé` | Module complet (1 constante auditée, Mathlib manifeste `85e3a25e00`) | 8,94 s | `lean/harmonic-crystaldensity-v1` (`0fbcb20bf7`) | `5cfcf8c78262150a406499de04ef0bf28a937cba211013087a2104f65be75110` (`logs/PA_06_CrystalDensity.log`) |
| `Harmonic.Chi3Mathlib` (P-A) | `V2 : confirmé` | Module complet (10 constantes auditées, Mathlib manifeste `85e3a25e00`) | 9,42 s | `lean/harmonic-chi3mathlib-v1` (`9aa6956ca5`) | `cb0fbe7fe67724b1fe155e7010efd3626cdf000984cafa5f4db486f090960bf4` (`logs/PA_07_Chi3Mathlib.log`) |
| `Harmonic.ZeroCount` (P-A) | `V2 : confirmé` | Module complet (3 constantes auditées, Mathlib manifeste `85e3a25e00`) | 12,14 s | `lean/harmonic-zerocount-v1` (`9aa6956ca5`) | `8d43b72525865c17f3e037eeadcc8d69fd6ee7b1b638ab5c4ef20f9aba282a73` (`logs/PA_08_ZeroCount.log`) |
| `Harmonic.ZeroUpperBound` (P-A) | `V2 : confirmé` | Module complet (4 constantes auditées, Mathlib manifeste `85e3a25e00`) | 11,88 s | `lean/harmonic-zeroupperbound-v1` (`9aa6956ca5`) | `32488734ae2c6fbcbd3b32e0750a96f122b1dea4deca5f9fd1cd1716a52a2e1a` (`logs/PA_09_ZeroUpperBound.log`) |
| `Harmonic.ZeroCountTwoSided` (P-A) | `V2 : confirmé` *(réserve domaine `f 1 ≠ 0`)* | Module complet (6 constantes auditées, Mathlib manifeste `85e3a25e00`) | 34,05 s | `lean/harmonic-zerocounttwosided-v1` (`5030ee7a20`) | `e9c924808a44859d1ac2e48fce3a4a73f1d83542bb6c27324a2705f8fb606972` (`logs/PA_10_ZeroCountTwoSided.log`) |
| `F37p / F37e` — NaCl chargé, Arb 500 bits (P-B) | `V2 : confirmé partiel` | **Fenêtre réduite** sans point de reprise : bandes `G0`, `B1` ($k=1$), `B2` ($k=2$), `B3` ($k=3$), `B11` ($k=11$, $t\approx 100$), `C0`, zéro planté `C2` (`G0`), témoin négatif (`B1`) | 850,0 s *(4 cœurs)* | `prereg/F37p`, `prereg/F37e` → `result/F37e` | `57de054d2b0bd35ae6bf3de7aa81901d70ae658fffac25b685f9deace54ed685` (`logs/PB_F37e_reduced_blind.log`) & `1707abe6645b76b3734d0a40522d80c038f1cb57e0120bc0f84a7b61a9801b60` (`logs/PB_F37e_controls_blind.log`) |
| `F39` — `pent2`, Arb 220 bits producteur (P-B) | `V2 : confirmé partiel` | **Fenêtre réduite** sans point de reprise : bande vide `G0`, bande $k=1$ `B1`, contrôles `C0`/`C1`, zéro planté `C2` (`G1`), témoin négatif (`B1`) | 2 962,5 s *(4 cœurs)* | `prereg/F39` → `result/F39` | `78885e0b167bf1ea9d93a395780780e9b580fc40efc59fe3bb263d388b863cb8` (`logs/PB_F39_reduced_blind.log`) |
| `F39` — `pent2`, réimplémentation aveugle Ewald `mpmath` + Rouché (P-C) | `V2 : confirmé` | **Fenêtre complète** : 7/7 rectangles (`G0..G3`, `B0..B2`), grand rectangle, 5/5 racines polies + disques de Rouché ($r=10^{-3}$), invariance d'Ewald, zéro planté `C2`, témoin négatif | 417,2 s *(2 cœurs)* | `prereg/F39` (`dfbd3f3161`) | `dd165ced5fce7a9172c8cd9d75499f019810b82302e56bfe495be29148d0d6d5` (`logs/PC_F39_independent_blind.log`) & `c3525156433bb5a80f12cc0c24b60a40db863b6f48237ac9203ba75c616f4f4f` (`logs/PC_F39_root5_blind.log`) |
| `F41` — Diamant, demi-plan de dominance Arb 200 bits (P-B) | `V2 : confirmé` *(réserves R-2, R-3)* | **Fenêtre complète** : énumération $N=20000$, contrôles `PI`, `C1`–`C4` + audit indépendant sur grille rationnelle exacte $k/2000$ | 39,3 s | `prereg/F41` → `result/F41` | `b6d4e4c4bb57241d5c315717233f984591292645cd60507226467e7cfc15d487` (`logs/PB_F41_blind.log`) |
| `F38 + F32` — Zéros infinis & dominance des 7 matériaux (P-B) | `V2 : confirmé` *(réserve R-6)* | **Fenêtre complète** : `check_F38.py` (`K1`–`K4`), rejeu `dom_arb.py` + recalcul Arb pur sans flottant des 7 matériaux jusqu'à $N=20000$ (+ `fluorite_check.py` optionnel) | 69,0 s | `prereg/F38` → `result/F38` | `acc7c162e6dbbcb8d1ce13d2b3902189bb62f67442af5d30bf6c7fa9c3f6dd9c` (`logs/PB_F38_F32_blind.log`) |
| `F33` — Tore de Bohr : `check_cert.py` Arb + `torus.rs` `f64` (P-B) | `V2 : confirmé` | **Fenêtre complète** : 5 bandes `nacl` `[2.24..2.29]` + 5 bandes `col` `[2.48..2.53]` + `C1`–`C4`, `C6`, bande hors domaine `[2.10,2.11]` + recompilation Rust `torus.rs` (`selftest-o2` + régénération) | 173,0 s | `prereg/F33`, `prereg/F33-a1` → `result/F33` | `49c62cd5edf6d411776f436f78bbbf5d0efe5742219903806717e26a6d651e27` (`logs/PB_F33_blind.log`) |

---

## 1. Machine, modèle et mise en place

- **Modèle IA et outil :** Gemini (famille Google DeepMind), exécuté dans l'environnement **Google Antigravity** (session VM distante isolée, famille de modèle et infrastructure indépendantes de la famille Claude ayant produit les résultats et effectué les filtres V1). Assistance IA intégralement déclarée.
- **Système d'exploitation :** Ubuntu 24.04.5 LTS (`Noble Numbat`), noyau Linux `6.18.65 #1-DevBox SMP PREEMPT_DYNAMIC x86_64`.
- **Matériel :** 4 vCPU `Intel(R) Xeon(R) CPU @ 2.30GHz` (1 thread/cœur, 4 cœurs), `15 GiB` de RAM (`8 GiB` de swap).
- **Chaîne logicielle vérifiée :**
  - **Git commit `HEAD` cloné à neuf :** `d211dc689e301ec35f6e7ec3b5d1ec05a3989e15` (`https://github.com/xaviercallens/SocrateAI-Scientific-FrustratedOptimality.git`, `git fetch --tags`).
  - **Lean 4 :** `leanprover/lean4:v4.34.0-rc2` (`commit 6a10ac8c22beadecabdbb0919c2b50214762f91d`, Release), `Lake 5.0.0-src+6a10ac8`.
  - **Mathlib (`lean/lake-manifest.json`) :** `85e3a25e006c35636f0e53b0e9296caca2685bc0` (les 9 dépendances du manifeste — `mathlib`, `plausible`, `LeanSearchClient`, `importGraph`, `proofwidgets`, `aesop`, `Qq`, `batteries`, `Cli` — ont été vérifiées bit à bit à leurs révisions exactes du manifeste, identiques sur `HEAD` et sur chacun des 10 tags `lean/harmonic-*-v1`).
  - **Rust :** `rustc 1.100.0 (0ef1bc386 2026-11-09)`, `cargo 1.100.0 (3acc79c0c 2026-11-05)`.
  - **Python & bibliothèques numériques :** `Python 3.12.16`, `python-flint 0.9.0` liée à `FLINT 3.6.0` (arithmétique de boules Arb/Acb), `mpmath 1.4.1`.
- **Horodatage global de la session V2 :** début `2026-12-20T11:01:48Z`, fin `2026-12-20T12:35:00Z`.
- **Contrôle d'intégrité initial (`SHA256SUMS`) :**
  - `sha256sum -c --quiet SHA256SUMS` → **succès (`rc=0`, 2 148 fichiers, 0 écart)**.
  - `python3 -I -B repro/sha256.py check` → **`2148 files listed, 0 difference(s)` (`rc=0`)**.
- **Correspondance des noms vérifiée :** ce que la consigne externe antérieure appelait F34 correspond à **F37** (`experiments/F37_harmonic_localisation/`), et F34a correspond à **F38** (`experiments/F38_infinite_zeros/`). Un dossier distinct `experiments/F34_ionic_cert/` (résultat négatif tore de Bohr CsCl/blende) existe également dans le dépôt.
- **Intégrité des fichiers `PREREG*.md` (aucun fichier modifié ; comparaison inter-tags et `SHA256SUMS`) :**
  - `F37/PREREG2.md` (`prereg/F37p` = `result/F37e` = `HEAD` = `SHA256SUMS`) : `35a0074bbafa36bc56de6af68c620e9a60f167a5e8719b8833a5836151a8065a` (**exact**).
  - `F37/PREREG3.md` (`prereg/F37e` = `result/F37e` = `HEAD` = `SHA256SUMS`) : `3f417d98f74cbe8efcf5205a8055b22309908cd6decd265a9e6d52ac7be146ce` (**exact**).
  - `F38/PREREG.md` (`prereg/F38` = `result/F38` = `HEAD` = `SHA256SUMS`) : `6470a3c7a052ca77f63bcea419162c5870231e9f1c22e7094c4bc5904c3b0178` (**exact**).
  - `F39/PREREG.md` (`prereg/F39` = `result/F39` = `HEAD` = `SHA256SUMS`) : `732f5c5d36b0d525cb7b77bdb00d536f249d0028e7bad672cc4678e5c9b51795` (**exact**).
  - `F41/PREREG.md` (`prereg/F41` = `result/F41` = `HEAD` = `SHA256SUMS`) : `faa7d18007191220c9a3ff74b0fba645ac044a9b7ca154cf45b57d0579ecccad` (**exact**).
  - `F33/PREREG.md` : `09f6953e5bb606855c2dc5cc9242bc62d8cb1710665d750e62cd5871a1a183d3` à `prereg/F33`, puis addendum post hoc divulgué et re-taggé avant l'essai 2 sous `prereg/F33-a1` (`64159a1aee8865afbae25a095f878373eee5674bfbf9a74c8c96c6afcaa9607c`, identique à `result/F33`, `HEAD` et `SHA256SUMS`).

---

## 2. Périmètre P-A — Vérification des dix modules Lean `Harmonic.*`

### 2.1 Protocole et anomalie de portabilité des scripts de lancement

1. **Test brut de `bash repro/lean_certify.sh` (`2026-12-20T11:03:07Z`) :** lancé tel quel sur une machine tierce où `/mnt/data/home/xavkal/.elan` n'existe pas, `lean/lc_leech.sh` échoue avec `rc=127` (`No such file or directory`), mais `repro/lean_certify.sh` n'inspecte ni `rc != 0` ni le cas `n == 0` (`0 #print axioms lines`), cherche uniquement la chaîne `"error"` en minuscules, et **affiche à tort `OK` sur les 16 fichiers puis `ALL OK` avec code de sortie `0`** (`logs/02_repro_lean_certify_unmodified.log`, réserve **R-1**).
2. **Test brut de `lake build Harmonic.Checkerboard` (`2026-12-20T11:04:40Z`) :** retourne `error: unknown target 'Harmonic.Checkerboard'` (`rc=1`, `logs/03_lake_build_target_test.log`) car `lean/lakefile.lean` ne déclare que `lean_lib FrustratedOptimality`.
3. **Compilation réelle V2 depuis chaque tag annoté (`2026-12-20T11:05:12Z` → `11:11:03Z`, avant lecture des `*_compile_output.txt` à `11:11:58Z`) :** conformément à la notice d'en-tête de `repro/lean_certify.sh` (*« on another machine set ELAN_HOME / package paths there »*), chaque module a été extrait en `detached HEAD` à son tag exact `lean/harmonic-<module>-v1`, scanné contre tout jeton interdit (`sorry`, `admit`, `native_decide`, `axiom`, `unsafe`, `implemented_by`, `extern`), compilé par `lean v4.34.0-rc2` (`-DautoImplicit=false`) contre le Mathlib exact du manifeste (`85e3a25e006c35636f0e53b0e9296caca2685bc0`), puis soumis à un **audit métaprogrammé exhaustif de toutes les déclarations du module** via `Lean.collectAxioms`.
4. **Résultat commun aux 10 modules :** `COMPILE_RC = 0`, `AUDIT_RC = 0`, `BAD_COUNT = 0`, zéro `sorry`, zéro `native_decide`, zéro `axiom` déclaré ; toutes les constantes dépendent exclusivement de `{propext, Classical.choice, Quot.sound}`. La comparaison post-aveugle (`11:11:58Z`, `logs/PA_11_post_blind_comparison.log`) avec les `lean/Harmonic/*_compile_output.txt` du producteur montre une concordance intégrale des axiomes et des avertissements du compilateur.

### 2.2 Audit de fidélité des énoncés Lean (module par module)

#### 1. `Harmonic.Checkerboard` — tag `lean/harmonic-checkerboard-v1` (`a564aa3324`)
- **Compilation V2 :** `rc = 0`, `111,18 s` (chargement initial Mathlib), 21 déclarations auditées, axiomes `[propext, Classical.choice, Quot.sound]`. Compile sur le Mathlib figé du manifeste.
- **Énoncé Lean du théorème principal :**
  ```lean
  theorem checkerboard_factorisation
      (jacobi : ∀ n : ℕ, 0 < n → (r2 n : ℂ) = 4 * ∑ d ∈ n.divisors, chi4 d)
      {s : ℂ} (hs : 1 < s.re) :
      LSeries c s = -4 * (1 - (2 : ℂ) ^ (1 - s)) * riemannZeta s * LSeries chi4 s
  ```
- **Fidélité à `RESULTS_LOG.md` :** L'énoncé dit exactement ce que `RESULTS_LOG.md` affirme pour $\operatorname{Re}(s) > 1$, et le théorème des deux carrés de Jacobi (`jacobi`) figure bien comme **hypothèse explicite du théorème** et non comme axiome. *(Réserve mineure : `sols n` filtre la boîte finie `[-n, n]²` sans lemme `fib_eq` prouvant en Lean qu'aucune solution entière n'existe hors de `[-n, n]²`, fait mathématiquement immédiat et cohérent entre `c` et `r2`.)*

#### 2. `Harmonic.Triangular` — tag `lean/harmonic-triangular-v1` (`53eea19d69`)
- **Compilation V2 :** `rc = 0`, `9,80 s`, 9 déclarations auditées, axiomes `[propext, Classical.choice, Quot.sound]`. Compile sur le Mathlib du manifeste.
- **Énoncé Lean du théorème principal :**
  ```lean
  theorem triangular_factorisation
      (eisenstein : ∀ n : ℕ, 0 < n → (r n : ℂ) = 6 * ∑ d ∈ n.divisors, chi3 d)
      {s : ℂ} (hs : 1 < s.re) :
      LSeries (fun n => (r n : ℂ)) s = 6 * riemannZeta s * LSeries chi3 s
  ```
- **Fidélité à `RESULTS_LOG.md` :** L'énoncé correspond fidèlement au journal pour $\operatorname{Re}(s) > 1$, avec l'identité classique d'Eisenstein (`eisenstein`) passée en **hypothèse explicite** (non axiomatisée) et `chi3` défini localement modulo 3. *(Même remarque de définition sur la boîte `[-n, n]²`, explicitement signalée dans `RESULTS_LOG.md`.)*

#### 3. `Harmonic.InfiniteZeros` — tag `lean/harmonic-infinitezeros-v1` (`90822eb366`)
- **Compilation V2 :** `rc = 0`, `9,75 s`, 4 déclarations auditées, axiomes `[propext, Classical.choice, Quot.sound]`. Compile sur le Mathlib du manifeste.
- **Énoncé Lean du théorème principal :**
  ```lean
  theorem crystal_infinitely_many_zeros {f : ℕ → ℂ} {g : ℕ → ℝ} (hfg : ∀ n, ‖f n‖ ≤ g n)
      (hg0 : ∀ n, 0 ≤ g n)
      (hg : ∀ σ : ℝ, 3 / 2 < σ → LSeriesSummable (fun n => (g n : ℂ)) σ)
      {z0 w : ℂ} (hz0 : 3 / 2 < z0.re) (h0 : LSeries f z0 = 0) (hw : 3 / 2 < w.re)
      (hw0 : LSeries f w ≠ 0) {ε : ℝ} (hε : 0 < ε) (T : ℝ) :
      ∃ s : ℂ, |s.re - z0.re| < ε ∧ T < s.im ∧ LSeries f s = 0
  ```
- **Fidélité à `RESULTS_LOG.md` :** L'énoncé prouve exactement l'existence de zéros de partie imaginaire arbitrairement grande dans toute bande $|\operatorname{Re}(s) - \operatorname{Re}(z_0)| < \varepsilon$, sous les hypothèses explicites de majoration, de sommabilité de `g`, d'un zéro `z0` et d'un point non nul `w` dans $\{\operatorname{Re} > 3/2\}$ (entrées numériques Arb non instanciées dans Lean ; au stade de `prereg/F38`, diamant et fluorite ne sont pas couverts).

#### 4. `Harmonic.R3Summable` — tag `lean/harmonic-r3summable-v1` (`056fca37a2`)
- **Compilation V2 :** `rc = 0`, `14,54 s`, 25 déclarations auditées, axiomes `[propext, Classical.choice, Quot.sound]`. Compile sur le Mathlib du manifeste.
- **Énoncés Lean principaux :**
  ```lean
  theorem r3_LSeriesSummable {σ : ℝ} (hσ : 3 / 2 < σ) :
      LSeriesSummable (fun n => (r3 n : ℂ)) σ

  theorem crystal_infinitely_many_zeros_r3 {f : ℕ → ℂ} (hfg : ∀ n, ‖f n‖ ≤ (r3 n : ℝ))
      {z0 w : ℂ} (hz0 : 3 / 2 < z0.re) (h0 : LSeries f z0 = 0) (hw : 3 / 2 < w.re)
      (hw0 : LSeries f w ≠ 0) {ε : ℝ} (hε : 0 < ε) (T : ℝ) :
      ∃ s : ℂ, |s.re - z0.re| < ε ∧ T < s.im ∧ LSeries f s = 0
  ```
- **Fidélité à `RESULTS_LOG.md` :** L'énoncé décharge sans aucune hypothèse additionnelle la sommabilité de $\sum r_3(n) n^{-\sigma}$ pour tout réel $\sigma > 3/2$ (et démontre ici `fib_eq`, établissant que `sols3 n` sur `[-n, n]³` capture toutes les représentations dans $\mathbb{Z}^3$).

#### 5. `Harmonic.RelativeDensity` — tag `lean/harmonic-relativedensity-v1` (`fdef1fdc83`)
- **Compilation V2 :** `rc = 0`, `24,79 s`, 7 déclarations auditées, axiomes `[propext, Classical.choice, Quot.sound]`. Compile sur le Mathlib du manifeste.
- **Énoncés Lean principaux :**
  ```lean
  theorem zeros_relatively_dense_generic {f : ℕ → ℂ} {σ1 : ℝ}
      (hS : ∀ σ : ℝ, σ1 < σ → LSeriesSummable f σ)
      {z0 w : ℂ} (hz0 : σ1 < z0.re) (h0 : LSeries f z0 = 0) (hw : σ1 < w.re)
      (hw0 : LSeries f w ≠ 0) {ε : ℝ} (hε : 0 < ε) :
      ∃ L : ℝ, 0 < L ∧ ∀ T : ℝ, ∃ s : ℂ, |s.re - z0.re| < ε ∧ T ≤ s.im ∧ s.im ≤ T + L ∧
        LSeries f s = 0

  theorem leech_zeros_relatively_dense {δ : ℝ} (hδ : 0 < δ) :
      ∃ L : ℝ, 0 < L ∧ ∀ T : ℝ, ∃ s : ℂ, T ≤ s.im ∧ s.im ≤ T + L ∧ 12.384 - δ < s.re ∧
        s.re < 12.385 + δ ∧ LSeries leechCoeff s = 0
  ```
- **Fidélité à `RESULTS_LOG.md` :** Fidèle au journal : démontre la densité relative des hauteurs de zéros (longueur de fenêtre $L > 0$ non explicite) à la fois sous forme générique et inconditionnellement pour la série L de Leech (en s'appuyant sur `Zero1` et `M2d`, toujours avec les seuls trois axiomes standard).

#### 6. `Harmonic.CrystalDensity` — tag `lean/harmonic-crystaldensity-v1` (`0fbcb20bf7`)
- **Compilation V2 :** `rc = 0`, `8,94 s`, 1 déclaration auditée, axiomes `[propext, Classical.choice, Quot.sound]`. Compile sur le Mathlib du manifeste.
- **Énoncé Lean du théorème principal :**
  ```lean
  theorem crystal_zeros_relatively_dense_r3 {f : ℕ → ℂ}
      (hfg : ∀ n, ‖f n‖ ≤ (Harmonic.R3Summable.r3 n : ℝ))
      {z0 w : ℂ} (hz0 : 3 / 2 < z0.re) (h0 : LSeries f z0 = 0) (hw : 3 / 2 < w.re)
      (hw0 : LSeries f w ≠ 0) {ε : ℝ} (hε : 0 < ε) :
      ∃ L : ℝ, 0 < L ∧ ∀ T : ℝ, ∃ s : ℂ, |s.re - z0.re| < ε ∧ T ≤ s.im ∧ s.im ≤ T + L ∧
        LSeries f s = 0
  ```
- **Fidélité à `RESULTS_LOG.md` :** Fidèle au journal (`R3Summable` + `RelativeDensity` assemblés sous les hypothèses explicites `hfg`, `z0`, `w`, sans constante $L$ explicite ni comptage).

#### 7. `Harmonic.Chi3Mathlib` — tag `lean/harmonic-chi3mathlib-v1` (`9aa6956ca5`)
- **Compilation V2 :** `rc = 0`, `9,42 s`, 10 déclarations auditées, axiomes `[propext, Classical.choice, Quot.sound]`. Compile sur le Mathlib du manifeste.
- **Énoncé Lean du théorème principal :**
  ```lean
  theorem triangular_factorisation_LFunction
      (eisenstein : ∀ n : ℕ, 0 < n →
        (Harmonic.Triangular.r n : ℂ) = 6 * ∑ d ∈ n.divisors, Harmonic.Triangular.chi3 d)
      {s : ℂ} (hs : 1 < s.re) :
      LSeries (fun n => (Harmonic.Triangular.r n : ℂ)) s
        = 6 * riemannZeta s * DirichletCharacter.LFunction chi3D s
  ```
- **Fidélité à `RESULTS_LOG.md` :** Fidèle au journal : identifie `chi3` au caractère de Dirichlet quadratique modulo 3 de Mathlib (`chi3D : DirichletCharacter ℂ 3`) et relie `LSeries chi3` à `DirichletCharacter.LFunction chi3D` pour $\operatorname{Re}(s) > 1$, `eisenstein` restant une hypothèse explicite.

#### 8. `Harmonic.ZeroCount` — tag `lean/harmonic-zerocount-v1` (`9aa6956ca5`)
- **Compilation V2 :** `rc = 0`, `12,14 s`, 3 déclarations auditées, axiomes `[propext, Classical.choice, Quot.sound]`. Compile sur le Mathlib du manifeste.
- **Énoncé Lean du théorème principal :**
  ```lean
  theorem crystal_zeros_linear_lower_bound_r3 {f : ℕ → ℂ}
      (hfg : ∀ n, ‖f n‖ ≤ (Harmonic.R3Summable.r3 n : ℝ))
      {z0 w : ℂ} (hz0 : 3 / 2 < z0.re) (h0 : LSeries f z0 = 0) (hw : 3 / 2 < w.re)
      (hw0 : LSeries f w ≠ 0) {ε : ℝ} (hε : 0 < ε) :
      ∃ c T0 : ℝ, 0 < c ∧ ∀ T : ℝ, T0 ≤ T → ∃ S : Finset ℂ,
        (∀ s ∈ S, |s.re - z0.re| < ε ∧ 0 ≤ s.im ∧ s.im ≤ T ∧ LSeries f s = 0) ∧
        c * T ≤ (S.card : ℝ)
  ```
- **Fidélité à `RESULTS_LOG.md` :** Fidèle au journal, y compris la réserve V1 déjà documentée dans l'en-tête : la conclusion ne répète pas `3/2 < s.re` (pour $\varepsilon < \operatorname{Re}(z_0) - 3/2$, la bande entière reste dans le demi-plan d'analyticité, et la preuve construit de fait ses témoins dans $\{\operatorname{Re} > 3/2\}$).

#### 9. `Harmonic.ZeroUpperBound` — tag `lean/harmonic-zeroupperbound-v1` (`9aa6956ca5`)
- **Compilation V2 :** `rc = 0`, `11,88 s`, 4 déclarations auditées, axiomes `[propext, Classical.choice, Quot.sound]`. Compile sur le Mathlib du manifeste.
- **Énoncé Lean du théorème principal :**
  ```lean
  theorem LSeries_zero_count_le {f : ℕ → ℂ} {g : ℕ → ℝ} {σ1 : ℝ}
      (hS : ∀ σ : ℝ, σ1 < σ → LSeriesSummable f σ) (hg : ∀ n, ‖f n‖ ≤ g n)
      {c : ℂ} {r R : ℝ} (hr : 0 < r) (hrR : r < R) (hσ : σ1 < c.re - R)
      (hsum : Summable (fun n : ℕ => if n = 0 then (0 : ℝ) else g n / (n : ℝ) ^ (c.re - R)))
      (hc : LSeries f c ≠ 0) :
      ∑ᶠ u, MeromorphicOn.divisor (LSeries f) (closedBall c |r|) u ≤
        Real.log (max 1 (∑' n : ℕ, (if n = 0 then (0 : ℝ) else g n / (n : ℝ) ^ (c.re - R))) /
          ‖LSeries f c‖) / Real.log (R / r)
  ```
- **Fidélité à `RESULTS_LOG.md` :** Fidèle au journal : borne supérieure de Jensen sur un disque fermé $\overline{D}(c, r) \subset D(c, R) \subset \{\operatorname{Re} > \sigma_1\}$, comptée avec multiplicité via `MeromorphicOn.divisor`.

#### 10. `Harmonic.ZeroCountTwoSided` — tag `lean/harmonic-zerocounttwosided-v1` (`5030ee7a20`)
- **Compilation V2 :** `rc = 0`, `34,05 s`, 6 déclarations auditées, axiomes `[propext, Classical.choice, Quot.sound]`. Compile sur le Mathlib du manifeste.
- **Énoncé Lean du théorème principal :**
  ```lean
  theorem crystal_zeros_two_sided_r3 {f : ℕ → ℂ}
      (hfg : ∀ n, ‖f n‖ ≤ (Harmonic.R3Summable.r3 n : ℝ)) (hf1 : f 1 ≠ 0)
      {z0 w : ℂ} (hz0 : 3 / 2 < z0.re) (h0 : LSeries f z0 = 0) (hw : 3 / 2 < w.re)
      (hw0 : LSeries f w ≠ 0) {ε : ℝ} (hε : 0 < ε) (hσ : 3 / 2 < z0.re - ε) :
      ∃ c1 c2 T0 : ℝ, 0 < c1 ∧ 0 ≤ c2 ∧ 1 ≤ T0 ∧ ∀ T : ℝ, T0 ≤ T →
        (∃ S : Finset ℂ, (∀ s ∈ S, |s.re - z0.re| < ε ∧ 0 ≤ s.im ∧ s.im ≤ T ∧ LSeries f s = 0) ∧
          c1 * T ≤ (S.card : ℝ)) ∧
        (∀ S : Finset ℂ, (∀ s ∈ S, |s.re - z0.re| < ε ∧ 0 ≤ s.im ∧ s.im ≤ T ∧ LSeries f s = 0) →
          (S.card : ℝ) ≤ c2 * T)
  ```
- **Fidélité à `RESULTS_LOG.md` et réserve de domaine importante (R-2) :** La ligne `Harmonic.ZeroCountTwoSided` de `RESULTS_LOG.md` mentionne honnêtement l'hypothèse `f 1 ≠ 0` (et l'encadrement sans multiplicité des sous-ensembles finis `S : Finset ℂ` de zéros dans $0 \le \operatorname{Im}(s) \le T$, avec $3/2 < \operatorname{Re}(z_0) - \varepsilon$). **En revanche**, `experiments/F41_diamond_dominance/RESULT.md` affirme que `Harmonic.ZeroCountTwoSided` couvre désormais la zêta du diamant comme les quatre cristaux de F38 : c'est inexact tel que formalisé, car en coordonnées entières doublées/quadruplées dans $\mathbb{Z}^3$ (seules coordonnées où `LSeries (f : ℕ → ℂ)` vérifie `‖f n‖ ≤ r₃(n)`), **le diamant, la blende (ZnS) et CsCl ont `f 1 = f 2 = 0` et première couche $n_1 = 3$** (`a(3) = ±4` ou `-8`). `crystal_zeros_two_sided_r3` s'applique donc directement à **NaCl et `pent2`** ($n_1 = 1$), mais **pas** au diamant, à ZnS ni à CsCl sans généraliser `dominance` de `f 1 ≠ 0` à $\exists n_1 \ge 1, f(n_1) \ne 0$.

---

## 3. Périmètres P-C et P-B — Calculs indépendants, rejeux certifiés et comparaisons ligne à ligne

### 3.1 P-C — Réimplémentation indépendante aveugle de F39 (`pent2`, fenêtre complète)

- **Ordre aveugle respecté :**
  - **(a) Lecture de `F39/PREREG.md` uniquement** (*sans ouvrir `E1/f39.py`, ni `RESULT.md`, ni la ligne F39 de `RESULTS_LOG.md`*) : `2026-12-20T11:05:29Z`.
  - **(b) Exécution complète et archivage des chiffres V2 P-C :** `2026-12-20T11:08:15Z` → `11:15:38Z` (`v2_f39_independent_mpmath.py`, journaux `logs/PC_F39_independent_blind.log`, `logs/PC_F39_independent_blind.json`, `logs/PC_F39_root5_blind.log`).
  - **(c) Ouverture de `F39/RESULT.md` et `census_results.json` :** `2026-12-20T12:28:56Z` (après achèvement de P-C **et** de P-B F39).
- **Méthode indépendante construite à partir de la seule définition mathématique $Z(s) = \sum_{v \in \mathbb{Z}^3 \setminus \{0\}} \cos(2\pi(x+y+2z)/5) |v|^{-2s}$ :**
  - Décomposition d'Ewald en fonctions gamma incomplètes (`mpmath 1.4.1`, `mp.gammainc`, précision déclarée `28 dps` $\approx 93$ bits pour le contour et `38 dps` $\approx 126$ bits pour la 5e racine, aucune quadrature numérique de Mellin et aucun modèle de Taylor) :
    $$\pi^{-s}\Gamma(s)Z(s) = \sum_{n \ge 1} c_n (\pi n)^{-s}\Gamma(s, \pi\alpha n) - \frac{\alpha^s}{s} + \sum_{N \ge 6} d_N \left(\frac{\pi N}{25}\right)^{s - 3/2} \Gamma\!\left(\frac{3}{2}-s, \frac{\pi N}{25\alpha}\right).$$
  - Auto-contrôle interne d'invariance d'Ewald entre $\alpha = 0,55$ (34 couches directes, 51 duales) et $\alpha = 1,35$ (18 directes, 139 duales) sur 7 points tests : écart maximal `3,162e-15` à $s = 1,6 + 25i$ (dû au facteur $|\Gamma(1,6+25i)| \sim 10^{-17}$ à `28 dps`, et `< 6e-22` pour $t \le 15$).
  - Principe de l'argument à pas adaptatif sur les 22 arêtes partagées des 7 rectangles (`|Δarg Z| ≤ 0,20` rad et corde relative `|Z(b)-Z(a)| / min(|Z(a)|,|Z(b)|) ≤ 0,30` garantissant géométriquement l'absence d'annulation de la corde linéaire ; 724 évaluations, $\min |Z| = 6,1812 \times 10^{-2}$ sur la grille).
  - Polissage indépendant des 5 racines (`mp.findroot`) et **contrôle de Rouché** sur 32 points du cercle $|s - z_*| = r = 10^{-3}$, vérifiant $\max_{|s-z_*|=r} |Z(s) - Z'(z_*)(s-z_*)| / (|Z'(z_*)| r) < 1,24 \times 10^{-3} \ll 1$ (multiplicité 1 et disques deux à deux disjoints).

| Bande / Contrôle F39 | Chiffres V2 P-C (`mpmath` Ewald, `11:15:38Z`) | Chiffres V2 P-B (Arb 220 bits frais, `12:28:20Z`) | Chiffres producteur (`F39/RESULT.md` & `census_results.json`) | Comparaison |
|---|---|---|---|---|
| `G0` ($[-0,1 ; 0,3]\,T_2$) | `5,41e-25` → **0** | `[+/- 2.22e-5]` → **0** | `[+/- 2.22e-5]` → **0** | Concordance exacte |
| `B0` ($[0,3 ; 0,7]\,T_2$) | `1,000000000000000` → **1** | *(non exécuté en Arb, couvert par P-C)* | `[1.0000 +/- 4.23e-5]` → **1** | Concordance exacte (P-C) |
| `G1` ($[0,7 ; 1,3]\,T_2$) | `0,000000000000000` → **0** | *(exécuté avec zéro planté C2)* | `[+/- 5.10e-5]` → **0** | Concordance exacte (P-C) |
| `B1` ($[1,3 ; 1,7]\,T_2$) | `2,000000000000000` → **2** | `[2.0000 +/- 5.26e-5]` → **2** | `[2.0000 +/- 5.26e-5]` → **2** | Concordance bit pour bit |
| `G2` ($[1,7 ; 2,3]\,T_2$) | `0,000000000000000` → **0** | *(non exécuté en Arb, couvert par P-C)* | `[+/- 4.03e-5]` → **0** | Concordance exacte (P-C) |
| `B2` ($[2,3 ; 2,7]\,T_2$) | `2,000000000000000` → **2** | *(non exécuté en Arb, couvert par P-C)* | `[2.0000 +/- 4.82e-5]` → **2** | Concordance exacte (P-C) |
| `G3` ($[2,7 ; 3,3]\,T_2$) | `0,000000000000000` → **0** | *(non exécuté en Arb, couvert par P-C)* | `[+/- 3.81e-5]` → **0** | Concordance exacte (P-C) |
| Total grand rectangle | `5,000000000000000` (**5**) | *(fenêtre réduite)* | `[5.000 +/- 2.23e-4]` (**5**) | Concordance exacte |
| Contrôle `C1` $\|Z(\text{zéro F30})\|$ | `1,353706e-11 < 1e-8` | `[1.3537e-11 +/- 6.29e-17] < 1e-8` | `< 1e-8` (passé) | Concordance à 5 chiffres |
| Contrôle `C0` ($1,9 + 14i$) | $\|Z_{0,55} - Z_{1,35}\| = 5,71\times 10^{-22}$ | `[1.5701e-24 +/- 2.11e-29] < 1e-20` | `< 1e-20` (passé) | Concordance |
| Zéro planté `C2` (`G1`, $2+9i$) | `1,000000000000` (**1**) | `[1.0000 +/- 3.22e-5]` (**1**) | `1.0000 ± 3.2e-5` (**1**) | Concordance exacte |
| Témoin négatif (`Z + C` dominant) | `-0,000000000000` sur `B0` ($\ne 1$) | `[+/- 3.69e-8]` sur `B1` ($\ne 2$, `Guard rc=2`) | *(absent en CLI, ajouté par V2)* | Rejeté comme attendu |

**Racines simples isolées par P-C dans la fenêtre F39 (avec ratios de Rouché sur $|s - z_*| = 10^{-3}$) :**
1. `B0` : $z_1 = 2,360909684076779172 + 3,8895047199264187504\,i$ ($t/T_2 = 0,429082$, ratio Rouché $6,52\times 10^{-4} < 1$) ;
2. `B1` : $z_2 = 1,8070096738669840357 + 13,236162083509748038\,i$ ($t/T_2 = 1,460184$, ratio Rouché $1,21\times 10^{-3} < 1$) ;
3. `B1` : $z_3 = 1,9739546970706079169 + 14,974166562719370944\,i$ ($t/T_2 = 1,651917$, ratio Rouché $1,05\times 10^{-3} < 1$) ;
4. `B2` : $z_4 = 1,8843540587332305319 + 21,256710682336721694\,i$ ($t/T_2 = 2,344994$, ratio Rouché $1,24\times 10^{-3} < 1$) ;
5. `B2` : $z_5 = 2,083490136432786508921 + 23,91537852349135417731\,i$ ($t/T_2 = 2,638292$, ratio Rouché $9,70\times 10^{-4} < 1$).

*(Note méthodologique importante : P-C est une réimplémentation flottante haute précision `mpmath` à 28–38 chiffres décimaux, pas une preuve par intervalles ; c'est la combinaison de P-C sur la fenêtre complète et du rejeu Arb 220 bits P-B sur fenêtre réduite qui établit à la fois l'indépendance mathématique et la rigueur par boules.)*

---

### 3.2 P-B — F37p / F37e (NaCl chargé, Arb 500 bits, fenêtre réduite sans point de reprise)

- **Ordre aveugle respecté :**
  - **(a) Lecture de `PREREG2.md`, `PREREG3.md`, `f37b.py`, `f37c.py` :** `2026-12-20T11:09:15Z` – `11:09:42Z`.
  - **(b) Exécution Arb fraîche (sans `ext_checkpoint.json`) :** `test` controls `11:17:08Z` → `11:18:10Z` ; bandes `G0`, `B1`, `B2`, `B3`, `B11` `11:21:24Z` → `11:31:14Z` ; zéro planté `C2` (`G0`) et témoin négatif (`B1`) `11:31:56Z` → `11:37:16Z`.
  - **(c) Ouverture de `F37/RESULT.md`, `RESULT_EXT.md`, `pilot_results.json`, `ext_results.json` :** `2026-12-20T11:37:37Z` et `11:44:43Z`.
- **Audit sans flottant non contrôlé :** le chemin certifiant de `f37b.py`/`f37c.py` utilise uniquement des coordonnées `fractions.Fraction` converties en boules `arb` à 500 bits (`A(f)`), `acb.integral`, séries `acb_series` de degré $J=16$, reste de Cauchy avec $M = \zeta_{\mathbb{Z}^3}(1,51) = [632,1435436 \pm 4,88\times 10^{-8}]$, et test de boule `lowb > 4 * epsM and rad < abs(mid) / 2`. Aucun `f64` n'intervient dans la certification.

| Élément F37p / F37e | Chiffres V2 (Arb 500 bits recalculé à neuf, `11:37:16Z`) | Chiffres producteur (`RESULT.md` / `ext_results.json`) | Comparaison |
|---|---|---|---|
| `M_bound` ($\sigma \ge 1,51$) | `[632.1435436 +/- 4.88e-8]` | `≈ 632` (`[632.14354 +/- 3.65e-6]` à 8 chiffres) | Identique |
| Contrôle `C0` ($1,75 + 9,4i$) | `\|co[0] - f0\| ≤ 1,7302e-107 < 1e-30` (`rc=0`) | `< 1e-30` (passé) | Identique |
| Contrôle `C0` ($1,75 + 99,8i$) | `\|co[0] - f0\| ≤ 4,1196e-47 < 1e-30` (`rc=0`) | `< 1e-30` (passé) | Identique |
| `G0` ($[0,1 ; 0,9]\,T_2$, 802 pièces) | `[+/- 3.76e-6]` → **0** | `[+/- 3.76e-6]` → **0** | Concordance bit pour bit |
| `B1` ($k=1$, $[0,9 ; 1,1]\,T_2$, 258 pièces) | `[1.00000 +/- 2.21e-6]` → **1** | `[1.00000 +/- 2.21e-6]` → **1** | Concordance bit pour bit |
| `B2` ($k=2$, $[1,9 ; 2,1]\,T_2$, 258 pièces) | `[+/- 3.25e-6]` → **0** | `[+/- 3.25e-6]` → **0** | Concordance bit pour bit |
| `B3` ($k=3$, $[2,9 ; 3,1]\,T_2$, 258 pièces) | `[+/- 2.36e-6]` → **0** | `[+/- 2.36e-6]` → **0** | Concordance bit pour bit |
| `B11` ($k=11$, $[10,9 ; 11,1]\,T_2$, 258 pièces) | `[1.00000 +/- 2.93e-6]` → **1** | `[1.00000 +/- 2.93e-6]` → **1** | Concordance bit pour bit |
| Zéro planté `C2` (`G0`, $2+4,53i$, 802 pièces) | `[1.0000 +/- 2.34e-5]` → **1** | `1.0000 ± 2.3e-5` → **1** | Concordance exacte |
| Témoin négatif (`B1`, $Z + 2500\cdot 1,3^{-s}$, 258 pièces) | `[+/- 1.76e-8]` → **0** ($\ne 1$, `Guard rc=2`) | *(absent en CLI, ajouté par V2)* | Rejeté comme attendu |

**Verdict F37p / F37e :** **`V2 : confirmé partiel`** (conformément à la règle P-B.2 : **fenêtre réduite** de 5 bandes sur 23 recalculées intégralement à neuf + tous les contrôles positifs et négatifs).

---

### 3.3 P-B — F41 (Dominance du diamant, Arb 200 bits, fenêtre complète)

- **Ordre aveugle respecté :**
  - **(a) Lecture de `F41/PREREG.md` et `dom_diamond.py` :** `2026-12-20T11:09:17Z` – `11:09:25Z`.
  - **(b) Exécution V2 (tag `prereg/F41`, audit rationnel exact $k/2000$, puis tag `result/F41`) :** `2026-12-20T11:13:25Z` → `11:14:41Z` (`logs/PB_F41_blind.log`).
  - **(c) Ouverture de `F41/RESULT.md` :** `2026-12-20T11:17:24Z`.

| Élément F41 | Chiffres V2 (`11:14:41Z`) | Chiffres producteur (`F41/RESULT.md`) | Comparaison |
|---|---|---|---|
| Exécution à `prereg/F41` (`35af81b`) | `ModuleNotFoundError: No module named 'numpy'` (`rc=1`) | *(modification non mentionnée dans `RESULT.md`, voir R-3)* | **Écart documentaire R-3** |
| Exécution à `result/F41` (`9201da9`) | `diamond sigma_dom = 2.2065` (`rc=0`, 23,30 s) | `σ_dom(diamond) = 2.2065` | Concordance exacte |
| Audit V2 sur grille rationnelle exacte $k/2000$ | `2.2065` (`4413/2000`), marge `+[0.0072315349 ± 9.4e-15]` ; à `2.2060` : `-[0.0009903025 ± 3.4e-14]` | `2.2065` | Seuil exact confirmé sans flottant |
| Contrôle `C4` premières couches ($n_4=3,8,11$) | `{'3': 4, '8': 12, '11': 12}` | `4, 12, 12` | Identique |
| Contrôle `C2` $Z(4)$ vs F22b | `[13.6909866462, 13.6909866585]` encadre `13.69098664761` | `[13.6909866462, 13.6909866585]` | Identique |
| Contrôle négatif `C3` (parité seule) | `wrong = 32.72753907` vs `right = 13.69098665` | `32.73` vs `13.69` | Identique |

---

### 3.4 P-B — F38 et demi-plan de dominance F32 (7 matériaux + contrôles K1–K4)

- **Ordre aveugle respecté :**
  - **(a) Lecture de `F38/PREREG.md`, `F32/PREREG.md`, `check_F38.py`, `dom_coef.py`, `dom_arb.py` :** `2026-12-20T11:09:16Z` – `11:10:02Z`.
  - **(b) Exécution V2 (`dom_arb.py` + recalcul indépendant 100 % Arb pur sans `f64` des 7 matériaux jusqu'à $N=20000$ + `check_F38.py` + `fluorite_check.py`) :** `2026-12-20T11:14:41Z` → `11:15:50Z` (`logs/PB_F38_F32_blind.log`).
  - **(c) Ouverture de `F38/RESULT.md`, `F32/RESULT.md`, `F32/VERIFY.md` :** `2026-12-20T11:17:25Z`.

| Matériau / Contrôle F32–F38 | Rejeu V2 `dom_arb.py` (`11:15:02Z`) | Recalcul V2 **100 % Arb pur** (grille rationnelle $k/2000$, marge à $\sigma_{\text{dom}}$ / $\sigma_{\text{dom}}-0,0005$) | Producteur (`F32/RESULT.md` & `F38/RESULT.md`) | Comparaison |
|---|---|---|---|---|
| `nacl` ($\sigma_{\text{dom}}$) | `2.29` | **`2.2900`** (`229/100`, `+4.623e-3` / `-2.873e-4`) | `2.2900` (`w = 2.39`) | Concordance exacte |
| `col` ($\sigma_{\text{dom}}$) | `2.531` | **`2.5310`** (`2531/1000`, `+6.214e-4` / `-8.029e-4`) | `2.5310` | Concordance exacte |
| `pent2` ($\sigma_{\text{dom}}$) | `2.9175` | **`2.9175`** (`1167/400`, `+1.016e-4` / `-1.200e-4`) | `2.9175` (`w = 3.0175`) | Concordance exacte |
| `tri3` ($\sigma_{\text{dom}}$) | `1.9635` | **`1.9635`** (`3927/2000`, `+3.334e-3` / `-1.099e-3`) | `1.9635` | Concordance exacte |
| `pent` ($\sigma_{\text{dom}}$) | `1.847` | **`1.8470`** (`1847/1000`, `+2.282e-4` / `-6.727e-3`) | `1.8470` | Concordance exacte |
| `cscl` ($\sigma_{\text{dom}}$) | `2.363` | **`2.3630`** (`2363/1000`, `+7.554e-5` / `-3.192e-4`) | `2.3630` (`w = 2.463`) | Concordance exacte |
| `zns` ($\sigma_{\text{dom}}$) | `2.2065` | **`2.2065`** (`4413/2000`, `+3.395e-4` / `-4.652e-5`) | `2.2065` (`w = 2.3065`) | Concordance exacte |
| `check_F38.py` (`K1`–`K4`) | `ALL K1/K2 OK`, couverts : `['cscl', 'nacl', 'pent2', 'zns']`, `diam NOT COVERED` (`rc=0`) | *(diamant couvert ensuite via F41 `w = 2.3065`)* | Identique | Concordance exacte |
| `fluorite_check.py` *(optionnel P-D, `f64`)* | `ratio = 4.000000000000415` (témoin faux : `1.8676`, `rc=0`) | *(palier X exploratoire uniquement, origine Ca)* | `4.000000000000` | Concordance (palier X) |

*(Remarque : notre recalcul 100 % Arb pur jusqu'à $N=20000$ comble également la lacune signalée dans `F32/VERIFY.md` où V1 n'avait pas réexécuté Arb ni vérifié `col`, `tri3`, `pent`, `cscl`, `zns` au-delà de $N=2000$.)*

---

### 3.5 P-B — F33 (Tore de Bohr : `check_cert.py` Arb + outil Rust `torus.rs`, fenêtre complète)

- **Ordre aveugle respecté :**
  - **(a) Lecture de `F33/PREREG.md`, `check_cert.py`, `torus.rs` :** `2026-12-20T11:09:18Z` – `11:09:26Z`.
  - **(b) Exécution complète de `check_cert.py` sur les 10 certificats + 4 contrôles + compilation Rust `torus.rs` + régénération fraîche :** `2026-12-20T11:17:05Z` → `11:19:58Z` (`logs/PB_F33_blind.log`).
  - **(c) Ouverture de `F33/RESULT.md` :** `2026-12-20T11:21:23Z`.
- **Séparation stricte `f64` / boules Arb vérifiée :** `rust/frustopt/src/bin/torus.rs` travaille intégralement en flottants IEEE-754 `f64` (**il ne constitue pas un certificat à intervalles** ; son rôle se limite à proposer un arbre binaire de découpage). Le vérificateur `E1/check_cert.py` recalcule indépendamment les coefficients entiers exacts $a(n)$, vérifie la complétude de l'arbre sans préfixe et l'identité de Kraft $\sum 2^{-\text{profondeur}} = 1$ en rationnels exacts (`fractions.Fraction`), puis certifie l'inégalité de borne inférieure sur chaque feuille en arithmétique de boules `arb` à 200 bits sur toute l'épaisseur de bande $\sigma \in [s_1, s_2]$ (`decimal_ball`). Aucun `f64` n'entre dans la décision de `check_cert.py`.

| Bande / Contrôle F33 | Feuilles (Kraft = 1) | `worst_lower_endpoint` V2 (`11:19:58Z`) | Producteur (`F33/RESULT.md`) | Verdict bande |
|---|---|---|---|---|
| `nacl [2.24, 2.25]` | 21 540 | `+0.106191` (`rc=0`) | `0.106 to 0.121` (certifié) | Certifié (> 0) |
| `nacl [2.25, 2.26]` | 14 532 | `+0.115632` (`rc=0`) | `0.106 to 0.121` (certifié) | Certifié (> 0) |
| `nacl [2.26, 2.27]` | 9 516 | `+0.115137` (`rc=0`) | `0.106 to 0.121` (certifié) | Certifié (> 0) |
| `nacl [2.27, 2.28]` | 6 382 | `+0.117754` (`rc=0`) | `0.106 to 0.121` (certifié) | Certifié (> 0) |
| `nacl [2.28, 2.29]` *(archivé & régénéré à neuf par Rust→Arb)* | 4 512 | `+0.121318` (`rc=0`, identique sur arbre frais) | `0.106 to 0.121` (certifié) | Certifié (> 0) |
| `col [2.48, 2.49]` | 57 062 | `+0.028327` (`rc=0`) | Certifié booléen (essai 1) | Certifié (> 0) |
| `col [2.49, 2.50]` | 30 280 | `+0.023389` (`rc=0`) | Certifié booléen (essai 1) | Certifié (> 0) |
| `col [2.50, 2.51]` | 16 022 | `+0.028326` (`rc=0`) | Certifié booléen (essai 1) | Certifié (> 0) |
| `col [2.51, 2.52]` | 8 272 | `+0.022307` (`rc=0`) | Certifié booléen (essai 1) | Certifié (> 0) |
| `col [2.52, 2.53]` | 5 064 | `+0.022805` (`rc=0`) | `0.0228` (certifié) | Certifié (> 0) |
| Contrôle `C3` (`--plant`, $a(1)=0$ sur `nacl [2.24,2.25]`) | 21 540 | `-1.102040` (`certified=False`, `rc=0`) | Non certifié (passé) | Contrôle validé |
| Contrôle `C4` (`drop_leaf`) | 21 539 (`8191/8192`) | `NO VERDICT: C1_complete_tree_drop_leaf` (`rc=2`) | Rejeté `rc=2` (passé) | Contrôle validé |
| Contrôle `C6` (bande ponctuelle `[2.24, 2.24]`) | 21 540 | `+0.140641` (`certified=True`, `rc=0`) | *(omis par le producteur, vérifié ici)* | Contrôle validé |
| Témoin négatif V2 (mauvaise bande `[2.10, 2.11]`) | 21 540 | `-1.865266` (`NO VERDICT`, `rc=2`) | *(ajouté par V2)* | Rejeté comme attendu |
| `torus selftest-o2` (Rust `rustc 1.100.0`) | 400 boîtes × 300 pts | `min(sampled-b1)=1.975e-4`, `min(sampled-b2)=4.431e-6` (`rc=0`) | — | Auto-test `f64` OK |

---

## 4. Écarts et réserves

Même lorsqu'ils n'invalident pas les résultats numériques ou les théorèmes Lean, tous les écarts observés sont consignés ci-dessous :

1. **R-1 — Faux-positif critique de `repro/lean_certify.sh` hors machine producteur et absence de cible `Harmonic` dans `lean/lakefile.lean` (`écart d'outillage`) :**
   - `lean/lc_leech.sh` fige en dur `ELAN_HOME=/mnt/data/home/xavkal/.elan`, `P=/mnt/data/home/xavkal/lake_packages` et `OUT=/mnt/data/xdev-cache/leech-olean` sans repli `${VAR:-...}`.
   - Plus grave : `repro/lean_certify.sh` n'échoue ni lorsque le code retour `rc` de `lc_leech.sh` est non nul (`rc=127`), ni lorsque `n=0` (`0 #print axioms lines`). Exécuté tel quel sur une autre machine, il affiche `OK ... (0 #print axioms lines, standard axioms only) rc=127` sur les 16 fichiers et termine par **`ALL OK` (`exit 0`)** sans avoir compilé une seule ligne de Lean (`logs/02_repro_lean_certify_unmodified.log`).
   - Par ailleurs, `lean/lakefile.lean` ne déclare que `lean_lib FrustratedOptimality` : la commande `lake build Harmonic.<Module>` échoue donc avec `error: unknown target` (`rc=1`).
2. **R-2 — Écart de domaine dans `F41/RESULT.md` à propos de `Harmonic.ZeroCountTwoSided` :**
   - `F41/RESULT.md` (§ *Use for F38*) affirme que `Harmonic.ZeroCountTwoSided` couvre désormais la zêta du diamant au même titre que `Harmonic.CrystalDensity`. Or `ZeroCountTwoSided.crystal_zeros_two_sided_r3` (tout comme `dominance` et `zeros_two_sided`) impose l'hypothèse explicite `(hf1 : f 1 ≠ 0)`.
   - En coordonnées entières $\mathbb{Z}^3$ doublées ou quadruplées (nécessaires pour représenter la série comme `LSeries (f : ℕ → ℂ)` majorée par `r₃(n)`), **le diamant, la blende (ZnS) et CsCl vérifient `f 1 = f 2 = 0` et ont leur premier terme non nul en $n_1 = 3$**. `Harmonic.CrystalDensity` et `Harmonic.ZeroCount` s'appliquent bien à ces cristaux (à la renormalisation non nulle $4^s$ ou $16^s$ près), mais pas `Harmonic.ZeroCountTwoSided` tant que `hf1` n'est pas généralisé à un indice dominant $n_1 \ge 1$ quelconque.
   - La **fluorite** reste non couverte par F38/F41 (l'identité `fluorite = 4 × blende` vue d'un site `Ca` est seulement testée en flottants à $s=4$ dans l'addendum 4 de F38, palier X, et dépend du choix d'origine : fausse vue d'un site `F`).
3. **R-3 — Modification post-tag de `dom_diamond.py` entre `prereg/F41` et `result/F41` non signalée dans `F41/RESULT.md` :**
   - Au tag `prereg/F41` (`35af81b`), `dom_diamond.py` importe `numpy`, absent de l'environnement virtuel Arb (`ModuleNotFoundError`, `rc=1`). Au tag `result/F41` (`9201da9`), `counts()` a été réécrit en boucles Python pures (`rc=0`, `sigma_dom = 2.2065`). Contrairement à `F37e` et `F39` (qui divulguent explicitement la suppression d'une ligne `tot = sum(...)` inutilisée avant réassemblage), `F41/RESULT.md` ne mentionne pas cette retouche technique.
4. **R-4 — Court-circuit silencieux par les points de reprise committés (`ext_checkpoint.json`, `census_checkpoint.json`) et absence d'option CLI `--wrong` dans `f37b.py`/`f37c.py`/`f39.py` :**
   - Dans `f37c.py` et `f39.py`, `elem()` exécute `if k in ck: return` en lisant le fichier `*_checkpoint.json` situé dans le même dossier — or ces fichiers de reprise sont versionnés dans le dépôt. Un vérificateur qui lancerait `python3 -I f37c.py run` ou `f39.py run` dans un clone du dépôt ne recalculerait aucune intégrale Arb et ne ferait que relire les chaînes JSON du producteur en moins d'une seconde. Tous nos rejeux V2 ont été exécutés dans un répertoire propre dépourvu des fichiers `*_checkpoint.json`.
   - Ni `f37b.py`, ni `f37c.py`, ni `f39.py` n'exposent de mode CLI dédié au témoin négatif (contrairement à `--plant` / `drop_leaf` dans F33) ; nous avons construit et exécuté un témoin négatif explicite via l'argument `planted` dominant.
5. **R-5 — Omission de la boule de troncature dans `Phi_p2` (`f39.py`) vis-à-vis de `F39/PREREG.md` :**
   - `F39/PREREG.md` stipule : *« explicit real sums, n,m ∈ [−6,6], truncation error ≤ 1e-60 per factor added to the ball »*. Dans `f39.py`, `th_real` ajoute bien `1e-60` à la boule (ligne 18), mais `Phi_p2` (lignes 20–26) n'ajoute aucune boule de troncature, et pour $a=2, m=-7, u=1$ le terme omis vaut $e^{-\pi(-7 + 2/5)^2} = e^{-43,56\pi} \approx 3,70 \times 10^{-60} > 10^{-60}$. Cet oubli est numériquement absorbé par la boule de queue d'intégrale `4^j * 1e11 * e^{-140} ≈ 1,58e-50 * 4^j` ajoutée ligne 44 (neuf ordres de grandeur au-dessus), et nos comptages P-C indépendants confirment tous les enroulements, mais l'implémentation s'écarte sur ce point de la lettre du PREREG.
6. **R-6 — Portabilité de `F32/E1/dom_coef.py`, signe de la marge `+1e-8` sur la première couche `a₁` et pas flottant `0.0005` :**
   - `dom_coef.py` contient un chemin absolu en dur `/home/xavkal/...` et requiert `numpy` (échec avec `python3 -I` hors machine producteur).
   - `dom_coef.py` écrit `|a(n)| + 1e-8` pour toutes les couches **y compris la couche dominante `a(n₁)`** (`coef[0]`), où la solidité mathématique exige au contraire une minoration `|a(n₁)| - 1e-8` ; en outre `dom_arb.py` et `dom_diamond.py` passent `mid * 0.0005` en flottant binaire `f64` à `arb()` et évaluent la somme exacte du contrôle `C1` en `float`. Notre recalcul V2 100 % Arb pur (sans `f64` et sur la grille rationnelle exacte $k/2000$) démontre que la marge positive minimale (`+7,55e-5` pour `cscl`) excède `1e-8` d'un facteur $7\,500$ et que les 8 seuils `σ_dom` publiés (F32 + F41) demeurent inchangés à 4 décimales.
7. **R-7 — Réserves mineures (rédaction, définitions sur boîte finie, avertissements compilateur, fenêtres réduites) :**
   - *Coquille dans `F37/RESULT_EXT.md` (ligne 6) :* le texte parle de *« preregistered half-beat bands »* pour NaCl chargé, alors que NaCl est testé sur les bandes de **battement entier** $|t - k\,T_2| \le 0,1\,T_2$ (les demi-battements $(k+1/2)T_2$ concernent `pent2` dans F39).
   - *Domaine du tore dans `F33` :* `F33/PREREG.md` écrit `[-π, π]^d` tandis que `torus.rs` et `check_cert.py` pavent `[0, 2π]^d` (équivalent par $2\pi$-périodicité).
   - *Boîtes finies `[-n, n]²` dans Lean :* `Harmonic.Checkerboard` et `Harmonic.Triangular` définissent `r2 n` et `r n` par filtrage de `[-n, n]²` sans prouver en Lean le lemme d'équivalence avec $\mathbb{Z}^2$ entier (contrairement à `Harmonic.R3Summable.fib_eq` qui le prouve sur $\mathbb{Z}^3$).
   - *Avertissements Lean v4.34.0-rc2 :* 7 modules sur 10 émettent des avertissements bénins de dépréciation Mathlib (`if_neg`, `dif_pos`, `ite_cond_eq_false`, `if_false`, `if_true`, `ENat.some_eq_coe`, `ENat.map_coe`) ou de variables/arguments `simp` inutilisés (`Checkerboard`, `Triangular`, `R3Summable`, `RelativeDensity`, `ZeroCount`, `ZeroUpperBound`, `ZeroCountTwoSided`). Seuls `InfiniteZeros`, `CrystalDensity` et `Chi3Mathlib` compilent sans aucun avertissement.
   - *Fenêtres réduites Arb (P-B) :* les rejeux Arb lourds de F37e (5/23 bandes + contrôles) et F39 (2/7 bandes + contrôles) ont été exécutés en fenêtre réduite ; leurs verdicts P-B sont donc limités à `V2 : confirmé partiel` (tandis que F39 dispose en parallèle d'une confirmation sur fenêtre complète par la réimplémentation indépendante P-C).
   - *Avertissement Python bénin dans notre script P-C :* `v2_f39_independent_mpmath.py` émet un `SyntaxWarning: invalid escape sequence '\ '` sur une formule LaTeX de sa docstring (ligne 12), conservé tel quel pour préserver l'intégrité bit à bit du script exécuté en aveugle.

---

## 5. Ce que ce rapport ne montre pas

1. **Bien-fondé a priori des pré-enregistrements :** un rejeu (même indépendant) vérifie la conformité du calcul au protocole figé dans `PREREG*.md`, mais ne prouve pas à lui seul que la question ou la fenêtre choisie dans le PREREG était exempte de biais de sélection antérieur.
2. **Absence de test hors échantillon dans F37e et F39 :** dans F37e (`scan_nacl.txt`) comme dans F39 (`pilot_pent2.json`), la prédiction figée provenait d'un balayage flottant préalable qui avait déjà observé ces zéros dans cette même fenêtre. La certification Arb confirme rigoureusement l'existence, le comptage exact et l'absence d'autres zéros dans les rectangles testés, mais **ne teste pas** la loi de battement ou de demi-battement hors échantillon pour $t$ plus grand ou pour $\sigma < 1,55$ (ainsi, pour `pent2`, un zéro connu vers $t \approx 27,26$, $\sigma \approx 1,5217 < 1,55$ se trouve hors du rectangle certifié).
3. **Portée exacte des théorèmes Lean (`Harmonic.*`) :**
   - `Harmonic.Checkerboard` et `Harmonic.Triangular` / `Chi3Mathlib` ne prouvent que l'identité algébrique/analytique de séries de Dirichlet pour $\operatorname{Re}(s) > 1$ **conditionnellement** aux hypothèses arithmétiques classiques `jacobi` et `eisenstein` (non prouvées dans Mathlib/Lean), sans aucun énoncé physique.
   - `Harmonic.InfiniteZeros`, `CrystalDensity`, `ZeroCount` et `ZeroCountTwoSided` ne sont jamais connectés dans le noyau Lean aux certificats numériques Arb (`z0`, `w`) ni à l'inégalité `‖f n‖ ≤ r₃(n)` d'un cristal particulier : la jonction entre les théorèmes Lean conditionnels et les certificats Arb reste externe au noyau Lean (et `ZeroCountTwoSided` ne couvre directement que le cas `f 1 ≠ 0`).
4. **Éléments hors périmètre (P-D) non vérifiés :**
   - **F42** (tore lisse, CsCl) : exploration palier X hors périmètre, non exécutée et non citée comme vérifiée.
   - Analogies et conjectures autour de **691 / $R_1$ / hypothèse H-F** : hors périmètre, aucune vérification V2 effectuée.
   - **Relecture humaine (H) :** la présente vérification V2 est réalisée par un agent IA d'une autre famille de modèles et reste distincte d'une relecture mathématique humaine.

---

## 6. Index des journaux bruts et fichiers livrés dans `v2_gemini_2026-12-20/`

- `V2_REPORT.md` : le présent rapport V2.
- `SHA256SUMS` : empreintes SHA-256 de tous les fichiers du dossier livrable.
- `v2_f39_independent_mpmath.py` : script de réimplémentation aveugle P-C de F39 (`mpmath`, décomposition d'Ewald en gamma incomplètes, principe de l'argument adaptatif et disques de Rouché).
- `scripts/run_pa_audit.sh`, `scripts/run_pb_f37_f39_reduced.py`, `scripts/run_pb_f39_batches.py` : scripts d'orchestration V2 (sans modification du code producteur).
- `logs/01_env_and_sha256.log` : inventaire matériel/logiciel et vérification complète de `SHA256SUMS` (2 148 fichiers).
- `logs/02_repro_lean_certify_unmodified.log` & `logs/03_lake_build_target_test.log` : traces brutes documentant l'écart d'outillage R-1.
- `logs/PA_00_summary_blind.log`, `logs/PA_01_Checkerboard.log` … `logs/PA_10_ZeroCountTwoSided.log`, `logs/PA_11_post_blind_comparison.log` : journaux bruts horodatés de compilation Lean et d'audit exhaustif des axiomes sur les 10 tags `lean/harmonic-*-v1`, suivis de la comparaison post-aveugle.
- `logs/PC_F39_independent_blind.log`, `logs/PC_F39_independent_blind.json`, `logs/PC_F39_root5_blind.log` : journaux bruts horodatés de la réimplémentation aveugle P-C de F39.
- `logs/PB_F41_blind.log` : journal brut horodaté du rejeu aveugle de F41 (`prereg/F41`, `result/F41` et audit rationnel exact).
- `logs/PB_F38_F32_blind.log` : journal brut horodaté de F38 (`K1`–`K4`), du rejeu `dom_arb.py`, de l'audit Arb pur sans `f64` des 7 matériaux de F32, et de `fluorite_check.py`.
- `logs/PB_F33_blind.log` : journal brut horodaté de `check_cert.py` sur les 10 bandes F33, des 4 contrôles et de la recompilation Rust de `torus.rs`.
- `logs/PB_F37_F39_test_controls_blind.log`, `logs/PB_F37e_reduced_blind.log`, `logs/PB_F37e_controls_blind.log` : journaux bruts horodatés des contrôles et de la fenêtre réduite Arb 500 bits de F37p/F37e.
- `logs/PB_F39_reduced_blind.log`, `logs/PB_F39_reduced_blind.json`, `logs/PB_F39_fresh_edges_checkpoint.json` : journaux bruts horodatés des lots Arb 220 bits à neuf de F39 (fenêtre réduite + contrôles).

---

**Signature :**  
*Vérification V2 réalisée par Gemini (Google DeepMind, via Antigravity) sur VM Linux DevBox Ubuntu 24.04.5 LTS (`Intel(R) Xeon(R) CPU @ 2.30GHz`, 4 vCPU, 15 GiB RAM), assistance IA déclarée. Aucun palier promu.*
