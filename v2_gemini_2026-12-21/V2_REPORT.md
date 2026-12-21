# Rapport de vérification V2b indépendante — F42, F40-a1/F35 et Lean Q5 (2026-12-21)

**Dépôt :** `xaviercallens/SocrateAI-Scientific-FrustratedOptimality`
**Consigne exécutée :** *Consigne Antigravity (Gemini) — vérification V2b : résultats F42, F40-a1/F35 et Lean Q5* (version 1, 21 décembre 2026), complétant le Lot 1 fusionné (`PR #9`, `5b0f7f9`, `v2_gemini_2026-12-20/`) et conservant les journaux complémentaires du Lot 2 (`F22c-cert`, `F41-a3`, `F29`, `F34`, `AP0076d`).
**Rôle :** Vérificateur indépendant V2 (famille de modèles Gemini, distincte de la famille Claude productrice/V1, sur une autre machine Linux isolée).
**Politique de palier :** **Aucun palier promu.** Tous les paliers (A, B, C, X) restent `proposé` ; seul Xavier « Xav » Callens les pose. Aucune écriture sur `main`, aucun contact extérieur, aucune publication.

---

## 1. Tableau récapitulatif des verdicts V2b (périmètre P-A, P-B, P-C)

| Identifiant | Périmètre vérifié | Verdict V2b | Fenêtre exécutée | Durée V2b | Commit / Tag | Fichier de sortie & SHA-256 |
|---|---|---|---|---|---|---|
| **Mise en place & PREREG** | `SHA256SUMS` (`2 317` fichiers), `test_controls.py` (`30/30`), empreintes `prereg/F42*`, `prereg/F40*`, `prereg/F35*`, `prereg/F18*`, chronologie UTC de 82 tags | **confirmé** | Dépôt complet + 82 tags git + artefacts `start*.txt` | 9 s | `de4ce18` / `e722183` | `logs/11_v2b_setup_and_prereg_shas.log` (`f4ba8ea5c0affbf0259221bea5a3dcc144ef157e2dad9e016b7ef333217b4dc4`) |
| **P-A1 : `repro/lean_certify.sh` & 16 modules Lean** | Rejeu non modifié de `lean_certify.sh` (test échec fermé R-1) + compilation fraîche des **16 fichiers** sur Mathlib épinglé (`85e3a25e...`) + audit `Lean.collectAxioms` (**306 constantes**) | **confirmé** *(avec réserve R2b-2 sur le chemin absolu `/mnt/data/home/xavkal/...`)* | 16/16 modules de `lean_certify.sh` (`rc=0`, `0` axiome utilisateur, `{propext, Classical.choice, Quot.sound}`) | 373 s | `de4ce18` (= `e722183` sur tous les `.lean`) | `logs/12_v2b_PA_all16_lean_fresh.log` (`913bacbeb701afcc5dc554839bcef9bb16c552d29d67db593befa250dc649929`) |
| **P-A2 : `ArgBound.Q5` (`q5_ne_zero_arctan`) — test de non-vacuité** | Fidélité de l'énoncé et évaluation indépendante Arb (200 bits) + `mpmath` (80 dps) de l'hypothèse `hA` ($A_b(\sigma) < \pi$) aux seuils F18 (`1.136`, `1.133`, `1.1323`) | **écart** *(écart majeur de portée/non-vacuité sur F18c `1.133` et F18e `1.1323` ; **confirmé** pour F18b `1.136` et le noyau Lean seul)* | Seuils exacts $\sigma_0^*, \sigma_b^*, \sigma_c^*$ + encadrement Arb 200 bits de $A_b(\sigma) - \pi$ | 204 s | `e722183` / `de4ce18` | `logs/13_v2b_PA_q5_nonvacuity_threshold.log` (`4d5b1cef3db3710469fc9c060951b8db70b9d081d29500bb0b6de01ed928f967`) |
| **P-B1 : `F42` — certificats, mutants, contrôles, 19/19 bandes** | Recompilation Rust `torus` dans dossier vierge (**Piège R-4**), selftest partition, **9/9 mutants**, contrôles `--plant`/`drop_leaf`/`--sound`, **19/19 bandes** (`1 791 948` feuilles) certifiées en Arb/Acb 96 bits via réimplémentation factorisée multi-cœurs + rejeu direct de `check_cert42.py` non modifié sur `cscl [2.360,2.365]` et **6/6 échecs ZnS `[2.170,2.200]`** | **confirmé** *(19/19 bandes via vérificateur Arb/Acb indépendant)* / **confirmé partiel** *(fenêtre réduite 7/19 bandes pour `check_cert42.py` non modifié ; réserve R2b-3 `F41` vs `F32`)* | 19/19 bandes `torus` + `v2_f42_parallel_arb_check.py` ; 7/19 bandes `check_cert42.py` non modifié (`cscl [2.360,2.365]` + 6 échecs `zns [2.170,2.200]`) | ~2 360 s cumulés | `prereg/F42`…`-a3` → `result/F42` (`96a9fd4`) | `logs/16_v2b_PB_unmodified_check_cert42_top.log` (`7327ecf0a9f3741ef758f72a067f244dcb2b27fa2f11cb8f83567f7147bac294`), `logs/17_v2b_PB_unmodified_check_cert42_zns_fails.log` (`78b5daf9c2d6ea99ddbaf713d2f6a9009c14f63cb81ea86b2a0ae41caea79049`), `logs/08d..08f_*.log` |
| **P-B2 : `F42` — réimplémentation partielle `mpmath` & grille dense `Z_CsCl`** | Calcul indépendant `mpmath` 50 dps du slack (`cscl [2.360,2.365]`), 250 points aléatoires sur $\mathbb{T}^6 \times 3$ valeurs de $\sigma$, grille dense `24 012` points de $Z_{\text{CsCl}}(s)$ ($N=100\,000$, $\sigma \in [2.31,2.365]$, $t \in [0,100]$) + contrôle Mellin exact à 95 dps | **confirmé** *(l'échantillonnage ne certifie rien)* | `cscl [2.360,2.365]` (`NS`, `tail`, `E`), `750` pts tore, `24 012` pts grille $N=100\,000$ | 75.7 s | `result/F42` (`96a9fd4`) | `logs/14_v2b_PB_f42_mpmath_and_grid.log` (`c00aa64a2908ca2147092e9a86314c0077413af0cb24961b52751e27f5706f80`) |
| **P-C1 : `F40` + `F40-a1` (`C2b`)** | Géométrie exacte $s_0 \in G_{13}, s_1 \notin G_{13}$ ; **comptage indépendant par principe de l'argument adaptatif (Acb 550 bits sans Taylor, croisé `mpmath` 140 dps) sur 10/10 bandes `G11..B16` + `C2b`** ; localisation du zéro de `B14` ; recalcul Arb 1000 bits de `B14` (`258` pièces) et `G13` `C2b` (`802/802` pièces) | **confirmé** *(sur `C2b` et comptage adaptatif 10/10 bandes)* / **confirmé partiel** *(rejeu Arb 1000 bits Taylor sur `B14` + `H4` + `G13 C2b` uniquement ; fenêtre à 1 seul zéro, prédiction non réfutée ≠ confirmée)* | 10/10 bandes `G11..B16` ($11.1 T_2 < t \le 16.1 T_2$, $\sigma \in [1.55, 2.30]$) + `C2b` sur `G13` | 57.7 s (adaptatif) + 1 260 s (Arb 1000 bits) | `prereg/F40`, `prereg/F40-a1` → `result/F40-a1` (`53f90c2`) | `logs/15_v2b_PC_f40_independent_arg_principle.log` (`9bd046b3049319e6ab222fe76ab40fa22c5a2061e6e6a3ef11f2b0282aba7c89`), `logs/10f_f40_c2b_g13_slice3_final.log` (`6ec0173573ebb968d652761a631e35f11a2650726dd6f1b97d01027f5c9cba2c`) |
| **P-C2 : `F35` (`prereg/F35-pred`)** | Lecture directe du tag gelé `prereg/F35-pred` (`n̂ = 2.33`, règle `W ∈ {1..4}`) + rejeu aveugle `jessen.py 20000 20000` (`C1–C4`) | **confirmé partiel** *(fenêtre Monte Carlo réduite `K = 20 000` au lieu de `200 000` ; `W = 1` au bord bas)* | `K = 20 000`, `N = 20 000`, `C1–C4` | ~390 s | `prereg/F35`, `prereg/F35-pred` → `53f90c2` | `logs/10b_step5_batchB_blind.log` (`cee0ba1d4e757ebc5932803dc46de74f268b36b9d7a7459486b047a3bce7565e`) |

*Annexe (vérifications complémentaires du Lot 2 archivées dans le même dossier `v2_gemini_2026-12-21/logs/` : `VR-06` F18b–e **confirmé** [Arb + `mpmath` 80 dps], `VR-03` F22c-cert **confirmé** [Arb 300 bits + `mpmath` 60 dps sur 20 chiffres], `F41-a3` **confirmé** [`4413/2000`, 5/5 mutants], `VR-05` F29 **confirmé** [palier X, `P1` échoue], `VR-13` F34 **confirmé** [échec à `20M` nœuds], `AP0076d` **confirmé** [`rc=0`, axiomes standard]).*

---

## 2. Machine, modèle, versions et transparence sur l'ordre aveugle

- **Modèle IA & outil :** Google Gemini (famille Gemini, distincte de la famille Claude productrice/V1), exécuté via **Antigravity** (`SocrateAI Lab`, assistance IA déclarée).
- **Matériel & OS :** VM Linux isolée (`Linux 6.18.65 x86_64 GNU/Linux`, Ubuntu 24.04), `Intel(R) Xeon(R) CPU @ 2.30GHz` (`4` vCPUs), `15 GiB` RAM.
- **Versions exactes :**
  - **Lean :** `Lean (version 4.34.0-rc2, x86_64-unknown-linux-gnu, commit 6a10ac8c22beadecabdbb0919c2b50214762f91d, Release)`
  - **Mathlib épinglé (`lean/lake-manifest.json`) :** `85e3a25e006c35636f0e53b0e9296caca2685bc0`
  - **Rust :** `rustc 1.100.0 (0ef1bc386 2026-11-09)`, `cargo 1.100.0 (3acc79c0c 2026-11-05)`
  - **Python (Arb/mpmath venv) :** `Python 3.12.16`, `python-flint 0.9.0` (FLINT `3.6.0` / Arb), `mpmath 1.4.1`
  - **Python système (NumPy + mpmath pour P-B grille et F29/F35) :** `Python 3.12.3` (`/usr/bin/python3`), `numpy 1.26.4`, `python3-mpmath`
- **Commits audités :**
  - Passe Lot 2 aveugle : `2026-12-21T05:58:43Z → 07:58:44Z`, sur `96a9fd47657b82c253311ac052dddd04c2692d61` (`result/F42`) puis `53f90c2269f2e8445fa2bc0381f233c0b90bdbbd` (`result/F40-a1`).
  - Passe Consigne V2b dédiée : `2026-12-21T10:18:06Z → 10:40:04Z`, sur **`HEAD = de4ce18b79c75faff012ccd3dd60ba8e8b60f4a8`** (`SHA256SUMS` : `2 317` fichiers, `0` écart). Différence entre `e722183` et `de4ce18` sur `lean/` et `experiments/F18_beyond_lattices/lean/` : **0 octet modifié dans les fichiers `.lean`** (seules 3 lignes ajoutées à `lean/CERTIFICATION.md`).
- **Transparence stricte sur l'ordre aveugle et Piège R-4 :**
  - Lors de la première passe (`05:58Z–07:56Z`), chaque résultat (`Lean`, `F18b–e`, `F42`, `F22c`, `F29`, `F34`, `F35`, `F40/F40-a1`) a été calculé et journalisé en **ordre strictement aveugle** avant l'ouverture de tout `RESULT.md` ou `c2b_output.txt` (horodatages UTC dans `logs/04..10f`).
  - Lors de la seconde passe dédiée à la Consigne V2b (`10:18Z–10:40Z`), les résultats producteur avaient déjà été consultés lors de la comparaison post-aveugle de la première passe ; par honnêteté épistémique, nous le divulguons explicitement. Les trois nouveaux scripts indépendants V2b (`v2b_PA_q5_exact_threshold.py`, `v2b_PB_f42_independent_mpmath_and_grid.py`, `v2b_PC_f40_independent_arg_principle.py`) ont néanmoins été écrits uniquement à partir des définitions mathématiques des `PREREG.md` (sans copier ni importer de code producteur).
  - **Piège R-4 :** toutes les régénérations `torus` et vérifications `F42` ont été exécutées dans un dossier de travail vierge (`/home/antigravity/v2_verify/f42_scratch/`, recréé par `rm -rf` sans aucun sous-dossier `verdicts/` ni `certs/` préexistant).

---

## 3. Résultats détaillés par périmètre (chiffres V2b vs producteur)

### 3.1 Mise en place et empreintes SHA-256 des PREREG (`logs/11_v2b_setup_and_prereg_shas.log`)

Aucun écart SHA-256 : le dépôt `de4ce18` vérifie `sha256sum -c SHA256SUMS` (`2 317 / 2 317` OK), et chaque `PREREG.md` sur `HEAD` est bit-à-bit identique à son dernier tag gelé :

| Tag / Ref | Fichier | SHA-256 | Horodatage du commit (UTC) |
|---|---|---|---|
| `prereg/F42` | `experiments/F42_smooth_torus/PREREG.md` | `3830c011c5cd232e846bdbc6004fdc66d738533e5918e54da99a4bcb72efbbdc` | `2026-12-20T10:56:10Z` |
| `prereg/F42-a1` | `experiments/F42_smooth_torus/PREREG.md` | `3fa4419f0b0a98035f6eef2dbc85c8f8867838c0c917eb7cab8a7531f8496178` | `2026-12-20T11:56:38Z` |
| `prereg/F42-a2` | `experiments/F42_smooth_torus/PREREG.md` | `5dd7210c02eaea3ee6f7da4ed4c6baade33d9e49a505ed50f5cace7a51e6f75c` | `2026-12-20T12:30:40Z` |
| `prereg/F42-a3` (= `HEAD`) | `experiments/F42_smooth_torus/PREREG.md` | `49361da2d60ddb717174a675ef6872cba1ca3b8d3467343773be2ed66f4a9c9c` | `2026-12-20T13:38:37Z` |
| `prereg/F40` | `experiments/F40_beat_outofsample/PREREG.md` | `852b7176175e28a49e834e69970379370e3c6fa7b09390c4132074cfd0ff8660` | `2026-12-19T23:19:44Z` |
| `prereg/F40-a1` (= `HEAD`) | `experiments/F40_beat_outofsample/PREREG.md` | `e8974473338cfba10429b73d9cc4a00fa7069dff9d13bf2817dd871e276839df` | `2026-12-20T22:21:07Z` |
| `prereg/F35` | `experiments/F35_jessen_density/PREREG.md` | `8586276eb6bfb76298b7abba10826f9294c3751d98770d78e255bc5ba23cff3f` | `2026-12-20T17:50:50Z` |
| `prereg/F35-pred` (= `HEAD`) | `experiments/F35_jessen_density/PREREG.md` | `e89adf7fa35b35974b5c25310d2f004138cc38cf346ed089292fc79b99b9d02f` | `2026-12-20T18:47:26Z` |

Chronologie vérifiée (`logs/02_chronology_audit.log`) : `0` inversion `result < prereg`. En particulier `prereg/F35-pred` (`18:47:26Z`) précède `result/F40` (`22:16:33Z`) de **3 h 29 m**, et `prereg/F40-a1` (`22:21:07Z`) précède le lancement de `C2b` (`04:07:23Z` le 21 déc.) de **5 h 46 m**.

---

### 3.2 P-A — Lean : `Q5.lean` (`q5_ne_zero_arctan`) et certification complète des 16 fichiers

#### (1) Rejeu de `bash repro/lean_certify.sh` et compilation des 16 fichiers sur Mathlib épinglé

- **Commande non modifiée `bash repro/lean_certify.sh`** (`logs/03_lean_certify_r1_retest.log`) : retourne **`rc = 1` (`FAIL ... rc=127 ... FAILED`)** sur cette VM, car le script code en dur `/mnt/data/home/xavkal/.elan/toolchains/leanprover--lean4---v4.34.0-rc2/bin/lean` et `/mnt/data/xdev-cache/leech-olean`. Cela prouve deux choses : (i) le **correctif R-1 (`0d84935`) fonctionne** (plus de faux vert `ALL OK` sur `rc=127`), et (ii) le script reste **non reproductible tel quel hors de la machine du producteur** sans variable d'environnement de surdéfinition.
- **Compilation fraîche des 16 fichiers sur le Mathlib épinglé du manifeste** (`85e3a25e006c35636f0e53b0e9296caca2685bc0`, `logs/12_v2b_PA_all16_lean_fresh.log`) + **audit métaprogrammé `Lean.collectAxioms` sur les 306 constantes** :

| # | Module Lean (`repro/lean_certify.sh`) | `rc` | Durée V2b | Durée prod. (`lean_certify_output.txt`) | `#print axioms` | Constantes `collectAxioms` | Axiomes bruts / hors standard | Hypothèses explicites du théorème principal (toutes en hypothèses, `0` axiome) |
|---|---|---|---|---|---|---|---|---|
| 1 | `ArgCriterion` | `0` | 117.85 s | 92 s | 6 | 10 | 0 / 0 | `ne_zero_of_support` : `hc : c ≠ 0`, `hφ : 0 < φ ∧ φ < π`, `hsum`, `hbd`, `hlt : ∑' k < π sin φ` |
| 2 | `ArgBound.OnePrime` | `0` | 13.03 s | 17 s | 2 | 2 | 0 / 0 | `abs_im_log_one_sub_le_arcsin` : `hz : ‖z‖ < 1` |
| 3 | `ArgBound.Criterion` | `0` | 11.41 s | 15 s | 3 | 3 | 0 / 0 | `ne_zero_of_euler_ratio` : `hc : c ≠ 0`, `hu/hv : ‖·‖ < 1`, sommabilités, `hlt : ∑ (arcsin‖u‖+arcsin‖v‖) < π` |
| 4 | `ArgBound.TailInt` | `0` | 12.47 s | 16 s | 2 | 2 | 0 / 0 | `tsum_tail_rpow_le` : `hα : 1 < α`, `hN : 1 ≤ N` |
| 5 | `ArgBound.Q5` | `0` | 17.75 s | 39 s | 8 | 114 | 0 / 0 | `q5_ne_zero` : `hs : 1 < s.re`, `hA` (`arcsin`) ; **`q5_ne_zero_arctan`** : `hs : 1 < s.re`, `hA` (`arctan` + `arcsin(5^-σ) + arcsin(3·5^-σ) < π`) |
| 6 | `Harmonic.TwoLayer` | `0` | 13.55 s | 25 s | 12 | 42 | 0 / 0 | `two_layer_zero_iff` / `two_layer_zero_iff_same` : `ha, hb, hn1, hn2 > 0`, `n1 ≠ n2` (`decide +kernel` sans `Lean.ofReduceBool`) |
| 7 | `Harmonic.Checkerboard` | `0` | 12.48 s | 19 s | 5 | 35 | 0 / 0 | `checkerboard_factorisation` : hypothèse explicite `jacobi` (deux carrés) et `1 < s.re` |
| 8 | `Harmonic.Triangular` | `0` | 13.82 s | 14 s | 2 | 9 | 0 / 0 | `triangular_factorisation` : hypothèse explicite `eisenstein` et `1 < s.re` |
| 9 | `Harmonic.InfiniteZeros` | `0` | 11.37 s | 14 s | 4 | 5 | 0 / 0 | `crystal_infinitely_many_zeros` : `‖f n‖ ≤ g n`, sommabilité de `g` sur `> 3/2`, zéro `z0`, point `w` (`LSeries f w ≠ 0`) |
| 10 | `Harmonic.R3Summable` | `0` | 14.95 s | 26 s | 4 | 29 | 0 / 0 | `r3_LSeriesSummable` : `3/2 < σ` (sans hypothèse externe) ; corollaire sous `‖f n‖ ≤ r3 n`, `z0`, `w` |
| 11 | `Harmonic.RelativeDensity` | `0` | 26.33 s | 50 s | 6 | 10 | 0 / 0 | `zeros_relatively_dense_generic` : sommabilité `> σ1`, zéro `z0`, point `w` non nul, `ε > 0` |
| 12 | `Harmonic.CrystalDensity` | `0` | 11.30 s | 12 s | 1 | 1 | 0 / 0 | `crystal_zeros_relatively_dense_r3` : `‖f n‖ ≤ r3 n`, `z0`, `w` dans `Re > 3/2`, `ε > 0` |
| 13 | `Harmonic.Chi3Mathlib` | `0` | 11.29 s | 13 s | 5 | 12 | 0 / 0 | `triangular_factorisation_LFunction` : hypothèse explicite `eisenstein` et `1 < s.re` |
| 14 | `Harmonic.ZeroCount` | `0` | 15.50 s | 18 s | 3 | 11 | 0 / 0 | `crystal_zeros_linear_lower_bound_r3` : `‖f n‖ ≤ r3 n`, `z0`, `w` dans `Re > 3/2`, `ε > 0` |
| 15 | `Harmonic.ZeroUpperBound` | `0` | 12.05 s | 22 s | 2 | 5 | 0 / 0 | `LSeries_zero_count_le` : sommabilité, `‖f n‖ ≤ g n`, `0 < r < R`, `σ1 < c.re - R`, `LSeries f c ≠ 0` |
| 16 | `Harmonic.ZeroCountTwoSided` | `0` | 37.02 s | 71 s | 5 | 16 | 0 / 0 | `crystal_zeros_two_sided_r3` : `‖f n‖ ≤ r3 n`, **`hf1 : f 1 ≠ 0`** (exclut le diamant), `z0`, `w` dans `Re > 3/2`, `ε > 0` |

Chaque constante parmi les **306 constantes** compilées dépend exclusivement d'un sous-ensemble de `{propext, Classical.choice, Quot.sound}` (`0` `sorryAx`, `0` `Lean.ofReduceBool`, `0` `axiom` utilisateur).

#### (2) Audit de fidélité de `q5_ne_zero_arctan` (copie littérale de `lean/ArgBound/Q5.lean`, lignes 490–495)

```lean
/-- **Main theorem, arctan form (the inequality A(σ) < π certified by F18b/c/e in Arb).** -/
theorem q5_ne_zero_arctan (s : ℂ) (hs : 1 < s.re)
    (hA : 2 * ∑' p : {p : ℕ // p.Prime ∧ (p % 5 = 2 ∨ p % 5 = 3)}, Real.arctan ((p : ℝ) ^ (-s.re))
          + Real.arcsin ((5 : ℝ) ^ (-s.re)) + Real.arcsin (3 * (5 : ℝ) ^ (-s.re)) < Real.pi) :
    (1 / 2 : ℂ) * (1 + 3 * (5 : ℂ) ^ (-s)) * riemannZeta s
      + (1 / 2 : ℂ) * LSeries (fun n => (χ5 n : ℂ)) s ≠ 0 := by
```

**Fidélité en une phrase :** L'énoncé Lean prouve bien que $\frac{1}{2}(1 + 3\cdot 5^{-s})\zeta(s) + \frac{1}{2} L(\chi_5, s) \neq 0$ pour $\operatorname{Re}(s) > 1$ sous l'hypothèse explicite $A_b(\sigma) := 2 \sum_{p \equiv 2,3 \pmod 5} \arctan(p^{-\sigma}) + \arcsin(5^{-\sigma}) + \arcsin(3 \cdot 5^{-\sigma}) < \pi$, mais **contrairement à sa docstring (`F18b/c/e`) et à la formulation du journal, cette inégalité est celle de `F18b` uniquement, pas celle de `F18c` ni celle de `F18e`**.

#### (3) Test de non-vacuité (leçon VR-02 / R9) — **ÉCART MAJEUR SUR F18c ET F18e**

Notre script indépendant [`v2b_PA_q5_exact_threshold.py`](file:///home/antigravity/xaviercallens/SocrateAI-Scientific-FrustratedOptimality/v2_gemini_2026-12-21/v2b_PA_q5_exact_threshold.py) (`logs/13_v2b_PA_q5_nonvacuity_threshold.log`) évalue l'hypothèse exacte `hA` ($A_b(\sigma) < \pi$) en **Arb 200 bits** et calcule les racines exactes $A(\sigma^*) = \pi$ en **`mpmath` 80 dps** :

| Seuil $\sigma$ | Rôle dans F18 / Lean | $A_b(\sigma)$ (Arb 200 bits) — hypothèse `hA` de `q5_ne_zero_arctan` | $A_b(\sigma) - \pi$ (Arb 200 bits) | Statut de `hA` (`A_b < π`) | $A_c(\sigma)$ (`F18c`, borne jointe $p=5$) |
|---|---|---|---|---|---|
| `1.15040943246` | Seuil exact $\sigma_0^*$ de `q5_ne_zero` (`arcsin`) | `3.02988... < π` | `< 0` | **VRAIE** | `< π` |
| **`1.1360`** | **Seuil certifié `F18b`** (`E5`) | `[3.139015633578 ± 4.96e-13]` | `[-0.0025770200 ± 1.23e-11]` | **VRAIE (non vacante)** | `[3.113807747789 ± 3.18e-13]` (`< π`) |
| **`1.13567610176`** | **Seuil exact $\sigma_b^*$ de `q5_ne_zero_arctan`** | Encadré en Arb : $A_b(1.135676002) > \pi$ et $A_b(1.135676202) < \pi$ | `0` | **FRONTIÈRE EXACTE** | `< π` |
| `1.1350` | Juste sous `F18b` | `[3.146990744625 ± 5.60e-13]` | `[+0.0053980910 ± 3.50e-11]` | **FAUSSE** | `[3.121659260559 ± 5.75e-13]` (`< π`) |
| **`1.1330`** | **Seuil certifié `F18c`** (`E6`) | `[3.163110409471 ± 2.32e-13]` | **`[+0.021517756 ± 1.20e-10]`** | **STRICTEMENT FAUSSE** | `[3.137529879785 ± 3.79e-13]` (`< π`, seuil $\sigma_c^* = 1.13249257$) |
| **`1.1323`** | **Seuil certifié `F18e`** (`E8`, titre `RESULTS_LOG`) | `[3.168806637886 ± 5.31e-13]` | **`[+0.027213984 ± 2.96e-10]`** | **STRICTEMENT FAUSSE** | `[3.143138356073 ± 1.83e-13]` (**FAUSSE aussi**, $> \pi$) |

**Verdict P-A sur `q5_ne_zero_arctan` : `écart` (écart majeur de portée / non-vacuité par rapport à la docstring `F18b/c/e` et au seuil F18 `Re s ≥ 1,1323`).**
- Pour **`F18b` ($\operatorname{Re}(s) \ge 1.136$)** : `q5_ne_zero_arctan` est **confirmé et non vacant** (marge $2.58 \times 10^{-3}$ sous $\pi$).
- Pour **`F18c` ($\sigma = 1.133$)** : l'hypothèse `hA` est fausse de `+0.02152` ; il manque en Lean la borne circulaire jointe de Möbius $\arcsin(4r/(1+3r^2))$ pour $p=5$.
- Pour **`F18e` ($\sigma = 1.1323$)** : les deux bornes `A_b` et `A_c` sont fausses ; `F18e` utilise la fonction d'appui inclinée ($\varphi = \pi/2 + 0.035$), dont seule l'étape abstraite finale est dans `ArgCriterion.ne_zero_of_support` (non reliée au produit d'Euler de `Q5.lean`).

---

### 3.3 P-B — `F42` (tore friable $M=13, N=20\,000$, ordre 2, CsCl & ZnS)

#### (1) Porte des 9 mutants, selftest partition et 3 contrôles (bande haute `cscl [2.360, 2.365]`)

Exécutés dans le dossier vierge `/home/antigravity/v2_verify/f42_scratch/` (`logs/08a_f42_build_mutants_and_top.log`, `logs/08b_f42_all_torus_and_controls.log`) :
- `torus_partition_check.py --selftest` : `4 valid trees accepted, 7 invalid trees rejected`.
- `mutants.py` sur `cert_cscl_2.4000.json` (SHA-256 `ef91501dfdd7eeda1712e5327641a595f93c176e2f7c5afc8d06744292ad2449`) :
  - `baseline: T1 rc=0 []  T2 rc=2 ['C1_complete_tree'] -> OK`
  - `drop_quadratic_remainder     CAUGHT (T1 rc=2 FAIL ['C5_bounds_below_point_values'])`
  - `plus_linear_term             CAUGHT (T1 rc=2 FAIL ['C5_bounds_below_point_values'])`
  - `drop_first_order_variation   CAUGHT (T1 rc=2 FAIL ['C5_bounds_below_point_values'])`
  - `E_not_added_to_slack         CAUGHT (T1 rc=2 FAIL ['C6_strip_term_bounds_sigma_variation'])`
  - `E_zero                       CAUGHT (T1 rc=2 FAIL ['C6_strip_term_bounds_sigma_variation'])`
  - `nonsmooth_dropped            CAUGHT (T1 rc=2 FAIL ['C6_strip_term_bounds_sigma_variation'])`
  - `nonsmooth_zeroed             CAUGHT (T1 rc=2 FAIL ['C6_strip_term_bounds_sigma_variation'])`
  - `tail_halved                  CAUGHT (T1 rc=2 FAIL ['C2_tail_formula_exceeds_lower_bound_of_true_tail'])`
  - `partition_bypassed           CAUGHT (T2 rc=0: crafted non-cover accepted)`
  - **`mutants caught: 9/9 ALL_CAUGHT`**
- Contrôles sur `cert_cscl_2.3625.json` (`b2593d2441a82a97cfac00743b2d3de884412648f8284bd14b0240c1da179d22`) :
  - `--plant` : `certified=False worst_lower_bound=[-0.10434448 +/- 6.11e-10]` → `C3_planted_zero_not_certified: pass`, `rc = 0` (`18 s`).
  - `drop_leaf` : `C1_complete_tree_drop_leaf: FAIL {'kraft': '262143/262144', 'leaves': 55955, 'exact_partition': False}`, `rc = 2` (`2 s`).
  - `--sound` : `C5_bounds_below_point_values: pass {'boxes': 70, 'violations': 0}`, `C6_strip_term_bounds_sigma_variation: pass {'points': 40, 'violations': 0, 'E': '[0.00453056 +/- 4.65e-9]', 'slack_decomposition': True}`, `rc = 0` (`31 s`).

#### (2) Comparaison ligne à ligne des 19 bandes (dont les 5 bandes prioritaires V2b)

Les **19 certificats** régénérés par `torus` (`rustc 1.100.0`) dans le dossier vierge produisent **19/19 empreintes SHA-256 identiques bit-à-bit** aux fichiers `E1/verdicts/*.txt` du producteur. Les 19 bandes ont toutes été vérifiées en boules Arb/Acb 96 bits par notre vérificateur multi-cœurs indépendant [`v2_f42_parallel_arb_check.py`](file:///home/antigravity/xaviercallens/SocrateAI-Scientific-FrustratedOptimality/v2_gemini_2026-12-21/v2_f42_parallel_arb_check.py), et `check_cert42.py` **non modifié** a en outre été exécuté directement sur `cscl [2.360, 2.365]` (`314 s`, `rc=0`) et sur **les 6 bandes ZnS en échec `[2.170, 2.200]`** (`logs/16` et `logs/17`) :

| Bande (★ = fenêtre min. V2b) | SHA-256 V2b vs Producteur | Feuilles | `v2_f42_parallel_arb_check.py` (Acb/Arb 96 bits) | `check_cert42.py` non modifié (V2b) | Producteur (`E1/verdicts/*.txt`) | Statut |
|---|---|---|---|---|---|---|
| ★ `cscl [2.360, 2.365]` | `b2593d24...` (**64/64 hex**) | 55 956 | `[+8.2371393e-6 ± 6.08e-15]` (`o1=32964, o2=22992`, `40.2 s`) | **`[+8.2371393e-6 ± 6.09e-15]`** (`rc=0`, `314 s`) | `[+8.2371393e-6 ± 6.09e-15]` (`rc=0`) | **Certifiée** |
| `cscl [2.355, 2.360]` | `e58e38e0...` (**64/64 hex**) | 64 258 | `[+4.7042008e-7 ± 2.61e-15]` (`45.4 s`) | non exécuté *(est. ~360 s)* | `[+4.7042008e-7 ± 2.61e-15]` (`rc=0`) | **Certifiée** |
| `cscl [2.350, 2.355]` | `38771a71...` (**64/64 hex**) | 74 522 | `[+1.8649595e-6 ± 1.74e-14]` (`54.2 s`) | non exécuté *(est. ~420 s)* | `[+1.8649595e-6 ± 1.74e-14]` (`rc=0`) | **Certifiée** |
| `cscl [2.345, 2.350]` | `827fadce...` (**64/64 hex**) | 86 356 | `[+4.3041332e-6 ± 1.50e-15]` (`62.9 s`) | non exécuté *(est. ~490 s)* | `[+4.3041332e-6 ± 1.50e-15]` (`rc=0`) | **Certifiée** |
| `cscl [2.340, 2.345]` | `98d42ce0...` (**64/64 hex**) | 100 394 | `[+1.3019123e-6 ± 3.15e-14]` (`73.8 s`) | non exécuté *(est. ~580 s)* | `[+1.3019123e-6 ± 3.15e-14]` (`rc=0`) | **Certifiée** |
| ★ `cscl [2.335, 2.340]` | `97fb072d...` (**64/64 hex**) | 117 100 | **`[+3.7133517e-6 ± 2.55e-14]`** (`o1=52766, o2=64334`, `86.5 s`) | non exécuté *(est. ~680 s > 600 s)* | `[+3.7133517e-6 ± 2.55e-14]` (`rc=0`) | **Certifiée** |
| `cscl [2.330, 2.335]` | `dde88d3a...` (**64/64 hex**) | 139 766 | `[+1.7239954e-6 ± 9.21e-15]` (`105.2 s`) | non exécuté *(est. ~820 s)* | `[+1.7239954e-6 ± 9.21e-15]` (`rc=0`) | **Certifiée** |
| `cscl [2.325, 2.330]` | `ddccd1a3...` (**64/64 hex**) | 148 872 | `[+2.3495295e-6 ± 1.25e-14]` (`117.3 s`) | non exécuté *(est. ~910 s)* | `[+2.3495295e-6 ± 1.25e-14]` (`rc=0`) | **Certifiée** |
| `cscl [2.320, 2.325]` | `ad4d2200...` (**64/64 hex**) | 183 740 | `[+8.3223783e-7 ± 2.31e-15]` (`143.7 s`) | non exécuté *(est. ~1 130 s)* | `[+8.3223783e-7 ± 2.31e-15]` (`rc=0`) | **Certifiée** |
| `cscl [2.315, 2.320]` | `98551817...` (**64/64 hex**) | 238 780 | `[+1.6029449e-6 ± 3.21e-14]` (`187.2 s`) | non exécuté *(est. ~1 480 s)* | `[+1.6029449e-6 ± 3.21e-14]` (`rc=0`) | **Certifiée** |
| ★ `cscl [2.310, 2.315]` | `295f3ad6...` (**64/64 hex**) | 326 808 | **`[+1.8546480e-6 ± 4.53e-14]`** (`o1=57086, o2=269722`, `263.0 s`) | non exécuté *(est. ~2 050 s > 600 s)* | `[+1.8546480e-6 ± 4.53e-14]` (`rc=0`) | **Certifiée** |
| ★ `zns [2.205, 2.210]` | `532bbb98...` (**64/64 hex**) | 114 668 | **`[+3.5306813e-7 ± 4.13e-15]`** (`o1=57694, o2=56974`, `63.2 s`) | non exécuté *(est. ~510 s)* | `[+3.5306813e-7 ± 4.08e-15]` (`rc=0`) | **Certifiée** |
| `zns [2.200, 2.205]` | `784888ff...` (**64/64 hex**) | 140 728 | `[+1.3675413e-6 ± 2.33e-14]` (`o1=66554, o2=74174`, `78.3 s`) | non exécuté *(est. ~630 s)* | `[+1.3675413e-6 ± 2.28e-14]` (`rc=0`) | **Certifiée** |
| ★ `zns [2.195, 2.200]` | `149c8d7b...` (**64/64 hex**) | 172 764 | `certified=False` (`< 0`) | **`[-2.3194052e-5 ± 4.67e-13]`** (`o1=66, o2=38`, `rc=2`) | `[-2.3194052e-5 ± 4.67e-13]` (`rc=2`) | **Échec reproduit** |
| `zns [2.190, 2.195]` | `e9ffd8ad...` (**64/64 hex**) | 211 452 | `certified=False` (`< 0`) | **`[-7.2393480e-5 ± 3.65e-13]`** (`o1=138, o2=506`, `rc=2`) | `[-7.2393480e-5 ± 3.65e-13]` (`rc=2`) | **Échec reproduit** |
| `zns [2.185, 2.190]` | `83f60688...` (**64/64 hex**) | 236 948 | `certified=False` (`< 0`) | **`[-7.9166076e-5 ± 2.01e-13]`** (`o1=75, o2=35`, `rc=2`) | `[-7.9166076e-5 ± 2.01e-13]` (`rc=2`) | **Échec reproduit** |
| `zns [2.180, 2.185]` | `daf6f15f...` (**64/64 hex**) | 287 288 | `certified=False` (`< 0`) | **`[-9.9099931e-5 ± 4.13e-13]`** (`o1=32, o2=14`, `rc=2`) | `[-9.9099931e-5 ± 4.13e-13]` (`rc=2`) | **Échec reproduit** |
| `zns [2.175, 2.180]` | `7a35805d...` (**64/64 hex**) | 357 652 | `certified=False` (`< 0`) | **`[-8.9041865e-5 ± 2.53e-13]`** (`o1=92, o2=80`, `rc=2`) | `[-8.9041865e-5 ± 2.53e-13]` (`rc=2`) | **Échec reproduit** |
| `zns [2.170, 2.175]` | `ac9a072a...` (**64/64 hex**) | 465 738 | `certified=False` (`< 0`) | **`[-2.0095054e-5 ± 2.65e-13]`** (`o1=27, o2=22`, `rc=2`) | `[-2.0095054e-5 ± 2.65e-13]` (`rc=2`) | **Échec reproduit** |

#### (3) Réimplémentation indépendante partielle (`v2b_PB_f42_independent_mpmath_and_grid.py`, `logs/14`)

1. **Calcul indépendant du `slack` de `cscl [2.360, 2.365]` en `mpmath` 50 dps** (`528` termes $13$-friables) :
   - Partie non friable `NS(2.360)` : `0.0660993042362332`
   - Queue géométrique $\mathbb{Z}^3$ (`N = 20 000`) : `0.00152046159554935`
   - Terme de variation en $\sigma$ (`E`) : `0.00453056464596516`
   - **Total `slack` (`mpmath` 50 dps) = `0.0721503304777478`** (contre `0.0721503` annoncé — écart `3.05e-8`, identique sur tous les chiffres imprimés).
2. **Contrôle sur `250` points aléatoires du tore $\mathbb{T}^6$ × `{2.360, 2.3625, 2.365}` (`750` évaluations `mpmath` 50 dps) :**
   - `σ = 2.3600` : $\min |Z_S| = 0.2270055311$ (marge `+0.154855`, **`0` violation**)
   - `σ = 2.3625` : $\min |Z_S| = 0.2269202451$ (marge `+0.154770`, **`0` violation**)
   - `σ = 2.3650` : $\min |Z_S| = 0.2268330085$ (marge `+0.154683`, **`0` violation**)
3. **Échantillonnage dense de la fonction complète $Z_{\text{CsCl}}(s)$ (`N = 100 000`, `33 336` couches non nulles, `24 012` points sur $\sigma \in [2.310, 2.365]$ pas `0.005`, $t \in [0, 100]$ pas `0.05`) :**
   - Minimum global sur la grille : **`|Z_100k| = 0.21214774`** en `s = 2.3100 + 45.30i` (aucun zéro approché).
   - Recroisement des 5 minima de grille par quadrature **Mellin-thêta exacte non tronquée en `mpmath` 95 dps** : `2.3100 + 45.30i` (`0.2121477401`), `2.3100 + 89.60i` (`0.232760131`), `2.3650 + 44.95i` (`0.2527362891`), `2.3650 + 90.00i` (`0.2920205293`), `2.3650 + 65.20i` (`0.2959873777`) — accord sur 8 chiffres significatifs.
   - **Avertissement explicite :** un échantillonnage sur grille ne certifie rien. De plus, comme le divulgue le journal (`EXPLORATION.md`), les bandes de `F42` ont été choisies après une exploration en flottant (non à l'aveugle).

---

### 3.4 P-C — `F40` (addendum 1, `C2b`) et `F35` (`prereg/F35-pred`)

- **Changement de conception post-échec (divulgué) :** `F40` initial avait rendu **NO VERDICT** parce que le témoin planté `C2` ($g = Z + \varepsilon \cdot 1.3^{-s}$) donnait un enroulement de `2.0000` au lieu de `1` (terme ajouté de taille comparable à $|Z|$). L'addendum `prereg/F40-a1` (gelé `5 h 46 m` avant l'exécution de `C2b`) remplace `C2` par `C2b` sans relancer le recensement de `Z`.
- **Vérification géométrique et analytique de `C2b` ($g(s) = Z(s)\cdot (s - s_0)/(s - s_1)$ sur `G13`) :**
  - `G13 = [1.55, 2.30] × [118.7478357152, 125.9996119420]`.
  - $s_0 = 2 + 122.4i$ est **strictement intérieur à `G13`** (distance minimale au bord : `0.300000`).
  - $s_1 = 3 + 122.4i$ est **strictement extérieur à `G13`** (distance horizontale au bord droit : `0.700000` ; hors du voisinage $R_0 = 0.04$ de tous les disques de Taylor avec marge `0.660000 > 0`).
  - Par le principe de l'argument, $g$ ajoute exactement **1 zéro simple** et **0 pôle** dans `G13`, donc $\text{winding}(g, G_{13}) - \text{winding}(Z, G_{13}) = +1$ exactement.
- **Comptage indépendant de toutes les 10 bandes `G11..B16` par méthode différente (`v2b_PC_f40_independent_arg_principle.py`, `logs/15`) :**
  - **Méthode indépendante :** aucun modèle de Taylor (`acb_series`), aucun import de `f40.py` ; évaluation ponctuelle Acb 550 bits de l'intégrale de Mellin-thêta sur `[1, 180]` (vérifiée contre `mpmath` 140 dps pur sans FLINT à `1.43e-14` sur 3 points) + **subdivision adaptative du pas** le long des 35 arêtes (`891` évaluations, `17.3 s`, $\min |Z| = 0.112909$ sur toutes les frontières) :

| Bande (`σ ∈ [1.55, 2.30]`) | Intervalle de $t$ | Comptage indépendant V2b (adaptatif Acb 550 bits) | Recalcul V2 Arb 1000 bits (modèle Taylor) | Chiffre producteur (`F40/RESULT.md` / `c2b_output.txt`) | Comparaison |
|---|---|---|---|---|---|
| `G11` | `[100.6184, 107.8702]` | `-0.0000000000` (**0**) | `0` (audit checkpoint `[± 3.68e-6]`) | `0 ± 4e-6` | Identique |
| `B12` | `[107.8702, 109.6831]` | `-0.0000000000` (**0**) | `0` (audit checkpoint `[± 2.10e-6]`) | `0` | Identique |
| `G12` | `[109.6831, 116.9349]` | `+0.0000000000` (**0**) | `0` (audit checkpoint `[± 3.92e-6]`) | `0 ± 4e-6` | Identique |
| `B13` | `[116.9349, 118.7478]` | `+0.0000000000` (**0**) | `0` (audit checkpoint `[± 3.72e-6]`) | `0` | Identique |
| `G13` (`Z`) | `[118.7478, 125.9996]` | `+0.0000000000` (**0**) | `0` (audit checkpoint `[± 3.76e-6]`) | `0 ± 4e-6` | Identique |
| **`B14`** | **`[125.9996, 127.8126]`** | **`+1.0000000000` (1)** | **`[1.00000 ± 2.77e-6]`** (`258` pièces, `mid_diff = 0`) | `1.00000 ± 2.8e-6` | **Identique bit-à-bit** |
| `G14` | `[127.8126, 135.0643]` | `-0.0000000000` (**0**) | `0` (audit checkpoint `[± 3.77e-6]`) | `0 ± 4e-6` | Identique |
| `B15` | `[135.0643, 136.8773]` | `+0.0000000000` (**0**) | `0` (audit checkpoint `[± 2.68e-6]`) | `0` | Identique |
| `G15` | `[136.8773, 144.1291]` | `+0.0000000000` (**0**) | `0` (audit checkpoint `[± 3.44e-6]`) | `0 ± 4e-6` | Identique |
| `B16` | `[144.1291, 145.9420]` | `+0.0000000000` (**0**) | `0` (audit checkpoint `[± 2.96e-6]`) | `0` | Identique |
| **Total `W`** | `[100.6184, 145.9420]` | **`+1.0000000000` (1)** | `[1.0000 ± 3.28e-5]` | `1.0000 ± 2.9e-5` | Identique |
| **`G13` `C2b` (`g - Z`)** | `[118.7478, 125.9996]` | **`+1.0000000000` (+1)** | **`[1.0000 ± 3.15e-5]`** (`802/802` pièces, `913 s`) | `[1.0000 ± 3.15e-5]` (`802` pièces) | **Identique bit-à-bit** |

- **Localisation indépendante du seul zéro de `B14` (`logs/15`) :**
  $s^* = [1.649841268503624638040 \pm 1.63\times 10^{-22}] + [126.8904434955429253957 \pm 3.44\times 10^{-21}]i$, $|Z(s^*)| = [1.38 \times 10^{-57} \pm 2.3\times 10^{-65}]$, enroulement à 16 points sur $|s - s^*| = 10^{-4}$ égal à `1.000000`, et $t^*/T_2 = 13.99827458$ (écart `-0.001725` par rapport à $14\cdot T_2$).
- **Audit de `F35` (`prereg/F35-pred`) :** la lecture directe du commit figé `prereg/F35-pred` (`logs/11`) confirme les chiffres inscrits avant `result/F40` : $c = 0.051410 \pm 0.000685$, $\hat{n} = c \cdot 45.3236 = \mathbf{2.33}$, tolérance `2`, règle de succès **`W ∈ {1, 2, 3, 4}`**. Avec $W = 1$, la règle est satisfaite au bord inférieur. Notre rejeu aveugle à échantillon réduit `jessen.py 20000 20000` (`logs/10b`) passe `C1–C4` et donne `c = 0.051486 ± 0.002091`, `pred_F40 = 2.3335` (`confirmé partiel` car `K = 20 000 < 200 000`).
- **Rappel épistémique obligatoire :** *« prédiction non réfutée »* ne signifie pas *« loi confirmée »* ; la fenêtre de `F40` ne contient qu'**un seul zéro** (`B14`), ce qui donne une faible puissance statistique tant à l'alignement qu'au test de densité `F35` ($P(\text{Poisson}(2.33)=1) \approx 0.23$).

---

### 3.5 P-D — Hors périmètre (non vérifié et non cité comme vérifié)

Conformément à P-D, aucun des éléments suivants n'a été vérifié ni cité comme vérifié : affirmations sur `691 / R₁ / H-F / échelle Planck–Hubble`, flâneries (`L1`, `ADM`, `ADM_HD.lean`), dépôt amont de rétro-ingénierie des chtoucas absolus, ni le moteur Rust `torus` pris comme preuve (il ne fournit qu'un arbre candidat ; seul le vérificateur Arb compte).

---

## 4. Écarts et réserves (R2b-1 à R2b-6)

1. **`R2b-1` (ÉCART MAJEUR — non-vacuité / domaine de `lean/ArgBound/Q5.lean` `q5_ne_zero_arctan` et `lean/ArgBound/README.md`) :**
   La docstring ligne 490 (*« the inequality A(σ) < π certified by F18b/c/e in Arb »*) et l'entrée `RESULTS_LOG.md` ligne 13 (*« l'inégalité que F18 certifie en Arb »*) surestiment la portée de `q5_ne_zero_arctan`. Nos calculs Arb 200 bits et `mpmath` 80 dps établissent le seuil exact $\sigma_b^* = 1.13567610176...$ : l'hypothèse `hA` est vraie pour **`F18b` (`1.136`)**, mais **strictement fausse pour `F18c` (`1.133`, $A_b - \pi = +0.02152$)** et **strictement fausse pour `F18e` (`1.1323`, $A_b - \pi = +0.02721$)**. Le demi-plan `Re s ≥ 1.1323` ne repose donc pas sur `q5_ne_zero_arctan`, mais sur la preuve manuelle `d.1` + `ArgCriterion.ne_zero_of_support` (non connecté au produit d'Euler de `Q5.lean`).
2. **`R2b-2` (Portabilité de `repro/lean_certify.sh` et avertissements Lean) :**
   Bien que R-1 soit corrigé (`FAIL`, `exit 1` sur `rc=127`), `repro/lean_certify.sh` code en dur `/mnt/data/home/xavkal/.elan/...` et `/mnt/data/xdev-cache/leech-olean` (`non reproductible tel quel` sur une autre machine sans surdéfinition). En outre, `grep -nE "^axiom "` (ligne 31) ne capterait pas un `  axiom` indenté non atteint par `#print axioms` (couvert ici par notre audit métaprogrammé `Lean.collectAxioms` sur 306 constantes). Avertissements bénins du compilateur : 26 dépréciations Mathlib dans `Q5.lean` (`if_pos`/`if_neg`/`Set.mem_setOf_eq`) et 1 variable inutilisée `h₂` ligne 152 de `TwoLayer.lean`.
3. **`R2b-3` (Citation `F41` au lieu de `F32` dans `experiments/F42_smooth_torus/RESULT.md`, ligne 11) :**
   Le texte attribue l'abscisse de dominance `2.2065` de la blende (ZnS) à `F41` (diamant non chargé) au lieu de `F32` (blende chargée). Les deux valeurs coïncident numériquement car $|a_{\text{ZnS}}(n)| = a_{\text{diamant}}(n)$, mais la référence exacte pour ZnS est `F32`.
4. **`R2b-4` (Fenêtre de rejeu direct de `check_cert42.py` non modifié) :**
   À cause de la limite de `600 s` par commande sur la VM distante, `check_cert42.py` non modifié (mono-cœur, `528` appels trigonométriques par feuille) a été exécuté directement sur **`cscl [2.360, 2.365]` (`314 s`, `rc=0`)** et sur **toutes les 6 bandes ZnS en échec `[2.170, 2.200]` (`rc=2`)**, tandis que les **19/19 bandes (`1 791 948` feuilles)** ont été intégralement certifiées en boules Arb/Acb 96 bits par notre vérificateur multi-cœurs indépendant (`v2_f42_parallel_arb_check.py`), reproduisant exactement les décomptes `o1`/`o2` et les 8 chiffres significatifs de `worst_lower_bound`.
5. **`R2b-5` (Tirages indépendants dans `C1` de `F35/E1/jessen.py`, ligne 63) :**
   Bien que le commentaire mentionne *« same seed »*, `La` (`N=20000, block=500`) et `Lb` (`N=50000, block=200`) tirent des matrices `rng.uniform` de largeurs différentes (`20001` vs `50001`) et ne partagent donc pas les mêmes phases $\theta_p$ (`3 * hypot(sa, sb)` reste valide pour des tirages indépendants).
6. **`R2b-6` (Limites structurelles de `F40` / `F40-a1`) :**
   Le comptage adaptatif indépendant (`v2b_PC_f40_independent_arg_principle.py`) vérifie les 10 bandes `G11..B16` en 550 bits avec contrôle de cohérence pas/demi-pas (`< 1e-4`), ce qui est une validation numérique très forte mais non un certificat d'enveloppe d'intervalle sur segment continu ; le certificat Arb 1000 bits rigoureux à modèles de Taylor a été rejoué de zéro sur `B14` (`258` pièces), `H4` (`38` pièces) et `G13 C2b` (`802/802` pièces), tandis que les autres arêtes des 9 bandes vides ont été vérifiées depuis `align_checkpoint.json`.

---

## 5. Ce que ce rapport ne montre pas

- **(a)** Un rejeu (et même une réimplémentation indépendante) ne prouve pas que le pré-enregistrement (`PREREG`) était bien posé ni statistiquement puissant.
- **(b)** Les bandes de `F42` ont été choisies après une exploration en flottant (`EXPLORATION.md`) et ne constituent pas un test à l'aveugle ; par ailleurs le moteur Rust `torus` ne constitue pas une preuve.
- **(c)** L'échantillonnage de $Z_{\text{CsCl}}(s)$ sur grille (`24 012` points à `N = 100 000`) et les `250` points aléatoires sur $\mathbb{T}^6$ ne certifient rien.
- **(d)** « `F40` non réfutée » ne signifie pas « loi d'alignement confirmée » (fenêtre courte à **un seul zéro** en `B14`), et le contrôle `C2b` est un **changement de conception après l'échec de `C2`**, sans témoin négatif dédié.
- **(e)** Les énoncés Lean ne couvrent que ce qu'ils disent formellement (en particulier `q5_ne_zero_arctan` couvre `F18b` $\sigma \ge 1.136$ mais **pas** `F18c` `1.133` ni `F18e` `1.1323` ; `ZeroCountTwoSided` exige `f 1 ≠ 0` et exclut le diamant ; aucune affirmation physique n'est formalisée).

---

**Signature :**
Vérification V2b réalisée par Google Gemini (via Antigravity) sur machine virtuelle Linux isolée (`x86_64`, `Intel Xeon @ 2.30GHz`, 4 vCPUs, 15 GiB RAM), assistance IA déclarée. Aucun palier promu.
