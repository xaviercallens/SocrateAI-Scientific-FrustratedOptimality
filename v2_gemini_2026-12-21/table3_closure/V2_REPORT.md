# Rapport de vérification V2 indépendante — Clôture de la Table 3 (`F22b`, `F37e` 23/23, `F39` 7/7)

## Synthèse des verdicts

| Identifiant | Verdict V2 | Fenêtre / portée exécutée | Durée | Commit / tags | SHA-256 du fichier de sortie principal |
|---|---|---|---:|---|---|
| **F22b** (`Thm 2, NaCl` + 2 zéros diamant) | **confirmé** | Complète : rejeu `f22_e1b.py` (byte-identique) + certifieur indépendant Arb 500 bits (`T=100`, dérivée exacte `acb_series` + enroulement 24 arcs) à $r=10^{-8}$ et $r=10^{-11}$ + contrôles C1, C2, C3, N1 | 6,7 s (rejeu) + 18,3 s (indép.) | `30704fa` / `prereg/F22`, `prereg/F22-b` | `8a14ddd6aec1e36fcc8f40311f00ba378c1fabf169761eb8db228ec439f546e6` (`02_f22b_independent.log`) |
| **F37e** (`Thm 3, t \le 11.1 T_2`, NaCl) | **confirmé** | **Fenêtre complète 23/23 rectangles** (`B0..B11`, `G0..G10`, $\sigma \in [1.55, 2.30]$, $t \in [-0.1\,T_2, 11.1\,T_2]$) + contrôle planté haut-$t$ sur `G7` ($s_0 = 2+68i$) + dry-run producteur isolé (`f37c.py test`), **zéro point de reprise réutilisé (piège R-4 évité)** | 486,0 s (4 cœurs) | `30704fa` / `prereg/F37e`, `result/F37e` | `800c8bf346a749349d65c23e7dad4979741729c6d73a3eeeee3c047cca14534d` (`04_f37e_independent_full.log`) |
| **F39** (`pent2`, demi-battement) | **confirmé** | **Fenêtre complète 7/7 rectangles** (`G0, B0, G1, B1, G2, B2, G3`, $\sigma \in [1.55, 2.92]$, $t \in [-0.1\,T_2, 3.3\,T_2]$) + contrôle planté sur `G1` ($s_0 = 2+9i$) + dry-run producteur isolé (`f39.py test`), **zéro point de reprise réutilisé (piège R-4 évité)** | 320,0 s (4 cœurs) | `30704fa` / `prereg/F39`, `result/F39` | `ba7630120ffcd907f3fc1c9947412a2e0244ba8cfb01b38e8739e571d9edee85` (`06_f39_independent_full.log`) |

> **Impact sur la Table 3 de `paper/article_charged_lattice_zeros.tex` (lignes 415 et 417) :**
> Ce dossier complète la vérification inter-familles (V2) sur les **deux seules lignes** qui restaient non rejouées ou partielles dans la Table 3 (`Thm 2, NaCl` : `---` → `confirmé` ; `Thm 3, t <= 11.1 T_2` : `partially confirmed` → `confirmé` sur 23/23 rectangles), ainsi que le recensement complet `F39` (`pent2`, 7/7 rectangles : `confirmé`). **Aucun palier n'est promu ici** ; toute mise à jour de `RESULTS_LOG.md`, de la Table 3 ou des paliers relève exclusivement de Xavier Callens.

---

## Machine, modèle et chronologie d'ordre aveugle

- **Modèle / outil vérificateur :** Antigravity / Gemini (Google) — famille distincte du producteur (Claude, Anthropic).
- **Machine :** Linux `devbox` (`6.18.65 #1-DevBox SMP PREEMPT_DYNAMIC x86_64`), 4 vCPUs, 15 GiB RAM.
- **Chaîne logicielle :** Python `3.12.16`, `python-flint 0.9.0` (Arb), `mpmath 1.4.1`.
- **Commit du dépôt vérifié :** `30704fab03d48068954f6f8e34bd5b9262b6dceb` (`origin/main`), worktree propre isolé (`/home/antigravity/wt_table3_closure`), aucune écriture hors `v2_gemini_2026-12-21/table3_closure/` et `SHA256SUMS`.
- **Empreintes SHA-256 des `PREREG*` relevées avant calcul (`00_prereg_shas.log`) :**
  - `experiments/F22b_crystal_zeros/PREREG.md` : `c1afd0c03caab3df4430057281518a19929c438580a68f5bf6d3766128e436a6`
  - `experiments/F37_harmonic_localisation/PREREG3.md` : `3f417d98f74cbe8efcf5205a8055b22309908cd6decd265a9e6d52ac7be146ce`
  - `experiments/F39_pent2_halfbeat/PREREG.md` : `732f5c5d36b0d525cb7b77bdb00d536f249d0028e7bad672cc4678e5c9b51795`
- **Chronologie UTC stricte (ordre aveugle respecté) :**
  1. `2026-12-21T20:46Z` — Lecture des `PREREG*` uniquement et rejeu aveugle `f22_e1b.py` (`01_f22b_replay.log`, `f22_e1b_v2_replay.json`).
  2. `2026-12-21T20:49:42Z – 20:50:00Z` — Certification indépendante F22b (`v2_independent_f22b_rouche.py` → `02_f22b_independent.log`).
  3. `2026-12-21T20:50:18Z – 20:50:39Z` — Dry-runs producteur isolés dans `/tmp/v2_clean_scratch_dry` (`f37c.py test` → `03_f37e_producer_dry.log`, `f39.py test` → `05_f39_producer_dry.log`).
  4. `2026-12-21T20:56:36Z – 21:01:56Z` — Certification indépendante complète **F39 (7/7 + G1 planté)** (`v2_independent_f39_full.py` → `06_f39_independent_full.log`).
  5. `2026-12-21T21:02:14Z – 21:10:20Z` — Certification indépendante complète **F37e (23/23 + G7 planté haut-$t$)** (`v2_independent_f37e_full.py` → `04_f37e_independent_full.log`).
  6. `2026-12-21T21:10:37Z` — **Levée d'aveugle** : ouverture de `F22b/RESULT.md`, `F22b/E1/e1b_results.json`, `F37/RESULT_EXT.md`, `F37/E1/ext_results.json`, `F39/RESULT.md`, `F39/E1/census_results.json`, plus contrôle de convexité N1 diamant (`07_f22b_n1_convexity_check.log`).

---

## 1. F22b — Trois zéros certifiés (`NaCl` Thm 2 + 2 zéros du diamant)

### 1.1 Chiffres V2 (produits à l'aveugle)

- **Rejeu direct de `experiments/F22b_crystal_zeros/E1/f22_e1b.py`** (`01_f22b_replay.log`, `f22_e1b_v2_replay.json`, `6.72 s`, `rc=0`) : `HC1_three_zeros_certified: true`, `controls_ok: true`.
- **Certifieur indépendant `v2_independent_f22b_rouche.py`** (`02_f22b_independent.log`, `v2_independent_f22b_rouche_results.json`, `18.34 s`, `rc=0`) :
  - **Indépendance algorithmique :** précision `500` bits (vs `400`), coupure Mellin `T = 100` (vs `T = 80`), dérivée exacte $F'(c)$ par dérivation formelle `acb_series` de $\Lambda(s)$ (zéro différence finie), **ET** calcul indépendant rigoureux de l'indice (enroulement) sur le cercle $|s-c|=r$ via 24 arcs enclos par Taylor d'ordre 1 + reste de Cauchy ($R_b = 0.2$) aux deux rayons $r = 10^{-8}$ et $r = 10^{-11}$.
  - **C1 Madelung** $-Z_{\mathrm{NaCl}}(1/2) = [1.74756459463318219063621203554 \pm 4.40\times 10^{-30}]$.
  - **C2 somme directe** à $s = 4$ ($|x|^2 \le 1600$) : somme directe $[-5.34556577326462 \pm 3.95\times 10^{-15}]$ vs Mellin $[-5.34556577330410 \pm 3.06\times 10^{-15}]$, écart $3.95\times 10^{-11}$ (queue de troncature attendue).
  - **Zéro NaCl** ($1.75209738616538 + 9.41645709877172\,i$) :
    - $r = 10^{-8}$ : Rouché `True`, $[3.421751\times 10^{-13}] < [6.630795\times 10^{-8}]$, enroulement 24 arcs $= [1.00000000000 \pm 3\times 10^{-17}]$.
    - $r = 10^{-11}$ : Rouché `True`, $[3.106897\times 10^{-14}] < [6.630795\times 10^{-11}]$, enroulement 24 arcs $= [1.00000000000 \pm 3\times 10^{-17}]$.
  - **Zéro diamant #1** ($1.73678582972512 + 16.3484202187122\,i$) :
    - $r = 10^{-8}$ : Rouché `True`, $[6.570942\times 10^{-13}] < [9.006296\times 10^{-8}]$, enroulement 24 arcs $= [1.00000000000 \pm 3\times 10^{-17}]$.
    - $r = 10^{-11}$ : Rouché `True`, $[2.180068\times 10^{-13}] < [9.006296\times 10^{-11}]$, enroulement 24 arcs $= [1.00000000000 \pm 3\times 10^{-17}]$.
  - **Zéro diamant #2** ($1.77530332831049 + 22.2175771310805\,i$) :
    - $r = 10^{-8}$ : Rouché `True`, $[3.089063\times 10^{-13}] < [9.358865\times 10^{-8}]$, enroulement 24 arcs $= [1.00000000000 \pm 3\times 10^{-17}]$.
    - $r = 10^{-11}$ : Rouché `True`, $[8.808457\times 10^{-14}] < [9.358865\times 10^{-11}]$, enroulement 24 arcs $= [1.00000000000 \pm 3\times 10^{-17}]$.
  - **C3 témoin négatif** ($1.9 + 9.4\,i$, NaCl) : Rouché `False`, enroulement 24 arcs $= [\pm 1.33\times 10^{-60}]$ (certifié 0 zéro).

### 1.2 Comparaison ligne à ligne avec le producteur (après levée d'aveugle)

- **Rejeu producteur :** `cmp -s experiments/F22b_crystal_zeros/E1/e1b_results.json f22_e1b_v2_replay.json` → **byte-identique** (`1 802` octets, 0 octet d'écart).
- **Contrôle de convexité diamant (Note N1 de `F22b/RESULT.md`, `07_f22b_n1_convexity_check.log`) :** vérifié explicitement en Arb 300 bits : pour les deux zéros diamant, les plus proches voisins ont $|x|^2 = 3/4 < 1$, mais $F_{\mathrm{diam}}(\sigma)$ est convexe en $\sigma$ et $F_{\mathrm{diam}}(\sigma_{\mathrm{lo}}) > F_{\mathrm{diam}}(\sigma_{\mathrm{hi}})$ strictement (`175.635 > 19.892` pour #1 ; `88.329 > 18.798` pour #2), confirmant la validité de la borne $M$.

| Élément | Producteur (`e1b_results.json`) | V2 indépendant (`02_f22b_independent.log`) | Accord |
|---|---|---|---|
| C1 Madelung | `1.747564594633182190636212 ± 3.56e-26` | `1.74756459463318219063621203554 ± 4.40e-30` | Exact |
| NaCl $r=10^{-8}$ | `3.42175e-13 < 6.63080e-8` (`True`) | `3.421751e-13 < 6.630795e-8` (`True`), `W = 1 ± 3e-17` | Exact (+ certifié à $r=10^{-11}$) |
| Diam #1 $r=10^{-8}$ | `6.57094e-13 < 9.00630e-8` (`True`) | `6.570942e-13 < 9.006296e-8` (`True`), `W = 1 ± 3e-17` | Exact (+ certifié à $r=10^{-11}$) |
| Diam #2 $r=10^{-8}$ | `3.08906e-13 < 9.35886e-8` (`True`) | `3.089063e-13 < 9.358865e-8` (`True`), `W = 1 ± 3e-17` | Exact (+ certifié à $r=10^{-11}$) |
| C3 négatif `1.9+9.4i` | `certified = false` (`ok = true`) | `rouche = False`, `W = ± 1.33e-60` | Exact |

**Verdict F22b : `confirmé`.**

---

## 2. F37e — Recensement complet NaCl (`Thm 3, t \le 11.1 T_2`, 23/23 rectangles)

### 2.1 Méthode indépendante (arithmétique par boules rigoureuse, zéro flottant non contrôlé)

Le script `v2_independent_f37e_full.py` ne réutilise **aucun code ni aucun point de reprise** de `f37c.py` / `f37b.py` (zéro `acb_series`, zéro intégrale des 17 dérivées $\Lambda^{(j)}$) :
1. **Interpolation de Chebyshev-Lobatto de degré $D = 8$** ($x_k = -\cos(\pi k / 8)$) sur chaque sous-segment $[p, q]$ de demi-longueur $h$, avec **borne de reste de contour de Cauchy-Hermite** :
   $$|g(w) - P_8(w)| \le \frac{M_{\mathrm{eff}} R \, h^9}{2^7 (R - h) \prod_{k=0}^8 (R - h |x_k|)}$$
   où $M(\sigma_{\mathrm{lo}}) = \zeta_{\Z^3}(\sigma_{\mathrm{lo}})$ est précalculé par majoration Arb rigoureuse sur $\sigma_{\mathrm{lo}} \in \{1.51, 1.55, 1.65, 1.80, 1.95, 2.10\}$ et le rayon $R \le \sigma_m - \sigma_{\mathrm{lo}}$ est choisi localement optimal.
2. **Théorème de demi-plan exact :** sur 16 sous-intervalles couvrant $[-1, 1]$, on vérifie en arithmétique par boules Arb stricte que $\Re\big((P_8(I_j) + \mathrm{Ball}(0, \varepsilon_{\mathrm{CH}})) / g(0)\big) > 0$. L'incrément continu d'argument vaut alors **exactement** $\mathrm{Arg}(g(0)/g(-h)) + \mathrm{Arg}(g(+h)/g(0))$, sans aucune fuite de $\varepsilon_{\mathrm{CH}}$ dans l'enroulement final (d'où des rayons Arb de $\pm 3\times 10^{-23}$ à $\pm 10^{-55}$).
3. **Coupure Mellin et précision distinctes :** `prec = 380` bits, `T = 140` (vs producteur `500` bits, `T = 120`), contre-vérifié en 3 points ($t = 9.4, 50.0, 100.6$) contre `mpmath` pur à 140 décimales (zéro FLINT, $|\text{écart}| \le 5.16\times 10^{-14}$).
4. **Dry-run producteur isolé (`03_f37e_producer_dry.log`) :** `f37c.py test` copié dans `/tmp/v2_clean_scratch_dry` (sans `ext_checkpoint.json`), `rc=0`, PI pass, C0 diff $= 4.12\times 10^{-47}$.

### 2.2 Chiffres V2 (produits à l'aveugle) et comparaison ligne à ligne

- Exécution complète 4 cœurs : `486.0 s` (`455.2 s` de balayage, `4 789` morceaux, `38 412` évaluations de $Z_{\mathrm{NaCl}}/g$, **`max_depth = 0`** — zéro bissection nécessaire sur tout le contour, $\min |Z/g| = 0.076040$).

| Rectangle | $[t_{\mathrm{lo}}, t_{\mathrm{hi}}]$ | Prédiction `PREREG3` | V2 indépendant Arb (`04_f37e_independent_full.log`) | Producteur (`ext_results.json`) | Accord |
|---|---|---:|---|---|---|
| `B0` | `[-0.9065, 0.9065]` | 0 | `0` (`[+/- 9.55e-56]`) | `[+/- 1.87e-6]` | Exact |
| `G0` | `[0.9065, 8.1582]` | 0 | `0` (`[+/- 9.55e-56]`) | `[+/- 3.76e-6]` | Exact |
| `B1` | `[8.1582, 9.9712]` | **1** | **1** (`[1.00000000000000000 +/- 3e-23]`) | `[1.00000 +/- 2.21e-6]` | Exact |
| `G1` | `[9.9712, 17.2230]` | 0 | `0` (`[+/- 9.55e-56]`) | `[+/- 3.46e-6]` | Exact |
| `B2` | `[17.2230, 19.0359]` | 0 | `0` (`[+/- 9.55e-56]`) | `[+/- 3.25e-6]` | Exact |
| `G2` | `[19.0359, 26.2877]` | 0 | `0` (`[+/- 9.55e-56]`) | `[+/- 3.97e-6]` | Exact |
| `B3` | `[26.2877, 28.1006]` | 0 | `0` (`[+/- 9.55e-56]`) | `[+/- 2.36e-6]` | Exact |
| `G3` | `[28.1006, 35.3524]` | 0 | `0` (`[+/- 9.55e-56]`) | `[+/- 3.44e-6]` | Exact |
| `B4` | `[35.3524, 37.1654]` | **1** | **1** (`[1.00000000000000000 +/- 3e-23]`) | `[1.00000 +/- 2.54e-6]` | Exact |
| `G4` | `[37.1654, 44.4171]` | 0 | `0` (`[+/- 9.55e-56]`) | `[+/- 3.82e-6]` | Exact |
| `B5` | `[44.4171, 46.2301]` | **1** | **1** (`[1.00000000000000000 +/- 3e-23]`) | `[1.00000 +/- 2.03e-6]` | Exact |
| `G5` | `[46.2301, 53.4818]` | 0 | `0` (`[+/- 9.55e-56]`) | `[+/- 3.84e-6]` | Exact |
| `B6` | `[53.4818, 55.2948]` | 0 | `0` (`[+/- 9.55e-56]`) | `[+/- 2.46e-6]` | Exact |
| `G6` | `[55.2948, 62.5466]` | 0 | `0` (`[+/- 9.55e-56]`) | `[+/- 3.65e-6]` | Exact |
| `B7` | `[62.5466, 64.3595]` | 0 | `0` (`[+/- 9.55e-56]`) | `[+/- 2.70e-6]` | Exact |
| `G7` | `[64.3595, 71.6113]` | 0 | `0` (`[+/- 9.70e-56]`) | `[+/- 3.73e-6]` | Exact |
| `B8` | `[71.6113, 73.4242]` | **1** | **1** (`[1.00000000000000000 +/- 3e-23]`) | `[1.00000 +/- 3.05e-6]` | Exact |
| `G8` | `[73.4242, 80.6760]` | 0 | `0` (`[+/- 1.46e-51]`) | `[+/- 3.42e-6]` | Exact |
| `B9` | `[80.6760, 82.4890]` | 0 | `0` (`[+/- 1.70e-55]`) | `[+/- 3.29e-6]` | Exact |
| `G9` | `[82.4890, 89.7407]` | 0 | `0` (`[+/- 3.07e-51]`) | `[+/- 3.91e-6]` | Exact |
| `B10` | `[89.7407, 91.5537]` | **1** | **1** (`[1.00000000000000000 +/- 3e-23]`) | `[1.00000 +/- 2.07e-6]` | Exact |
| `G10` | `[91.5537, 98.8055]` | 0 | `0` (`[+/- 2.48e-42]`) | `[+/- 3.59e-6]` | Exact |
| `B11` | `[98.8055, 100.6184]` | **1** | **1** (`[1.00000000000000000 +/- 3e-23]`) | `[1.00000 +/- 2.93e-6]` | Exact |
| **TOTAL (23/23)** | `[-0.9065, 100.6184]` | **6** | **6** (`sum = big_rect = [6.00000000000000000 +/- 3e-22]`) | `[6.0000 +/- 6.15e-5]` | Exact |
| **Contrôle planté haut-$t$ (`G7`)** | $s_0=2+68i$, $s_1=3.5+68i$ | `+1` | `W(g,G7) - W(Z,G7) = [1.00000000000000000 +/- 1e-22]` | (non relancé par producteur ; limite notée en `PREREG3.md`) | **Nouveau contrôle V2 réussi** |

**Verdict F37e : `confirmé` (fenêtre complète 23/23 rectangles + contrôle planté haut-$t$ certifié).**

---

## 3. F39 — Recensement complet `pent2` (7/7 rectangles `G0..G3`)

### 3.1 Méthode indépendante (voie `modular_theta` + Chebyshev-Lobatto + correction R-5)

Le script `v2_independent_f39_full.py` est indépendant de `f39.py` sur trois plans :
1. Zéro modèle de Taylor degré 16 (`acb_series`), remplacé par la certification Chebyshev-Lobatto ($D=8$) + Cauchy-Hermite + théorème de demi-plan exact.
2. Évaluation de $\Theta_{\mathrm{pent2}}(t)$ via `acb.modular_theta(tau)[2]` en $z = 1/5, 2/5$ (voie thêta Jacobi de FLINT, différente de la somme cosinus finie de `f39.py`), et ajout explicite sur chaque facteur de $\Phi_{\mathrm{pent2}}(u)$ de la boule de troncature rigoureuse $\pm 10^{-58}$ (corrigeant explicitement la remarque **R-5** dans notre implémentation), avec queue prouvée $1.4 e^{-6\pi T/25} + 7 T^2 e^{-\pi T} < 2\times 10^{-59}$ à $T = 180$ (`prec = 240` bits). Contre-vérification contre `mpmath` pur (80 décimales, zéro FLINT) en 3 points : $|\text{écart}| \le 1.44\times 10^{-15}$.
3. **Dry-run producteur isolé (`05_f39_producer_dry.log`) :** `f39.py test` dans `/tmp/v2_clean_scratch_dry` (sans `census_checkpoint.json`), `rc=0`, PI pass, C1 $|Z| = 1.35\times 10^{-11} < 10^{-8}$, C0 diff $= 1.57\times 10^{-24}$.

### 3.2 Chiffres V2 (produits à l'aveugle) et comparaison ligne à ligne

- Exécution complète 4 cœurs : `320.0 s` (`283.9 s` de balayage, `1 549` morceaux, `12 438` évaluations, **`max_depth = 0`**, $\min |Z/g| = 0.053554$).

| Rectangle | $[t_{\mathrm{lo}}, t_{\mathrm{hi}}]$ | Prédiction `PREREG` | V2 indépendant Arb (`06_f39_independent_full.log`) | Producteur (`census_results.json`) | Accord |
|---|---|---:|---|---|---|
| `G0` | `[-0.9065, 2.7194]` | 0 | `0` (`[+/- 1.32e-45]`) | `[+/- 2.22e-5]` | Exact |
| `B0` | `[2.7194, 6.3453]` | **1** | **1** (`[1.00000000000000000 +/- 3e-23]`) | `[1.0000 +/- 4.23e-5]` | Exact |
| `G1` | `[6.3453, 11.7841]` | 0 | `0` (`[+/- 2.37e-41]`) | `[+/- 5.10e-5]` | Exact |
| `B1` | `[11.7841, 15.4100]` | **2** | **2** (`[2.00000000000000000 +/- 3e-22]`) | `[2.0000 +/- 5.26e-5]` | Exact |
| `G2` | `[15.4100, 20.8489]` | 0 | `0` (`[+/- 3.40e-42]`) | `[+/- 4.03e-5]` | Exact |
| `B2` | `[20.8489, 24.4747]` | **2** | **2** (`[2.00000000000000000 +/- 3e-22]`) | `[2.0000 +/- 4.82e-5]` | Exact |
| `G3` | `[24.4747, 29.9136]` | 0 | `0` (`[+/- 3.19e-37]`) | `[+/- 3.81e-5]` | Exact |
| **TOTAL (7/7)** | `[-0.9065, 29.9136]` | **5** | **5** (`sum = big_rect = [5.00000000000000000 +/- 3e-22]`) | `[5.000 +/- 2.23e-4]` | Exact |
| **Contrôle planté (`G1`)** | $s_0=2+9i$, $s_1=4.5+9i$ | `+1` | `W(g,G1) - W(Z,G1) = [1.00000000000000000 +/- 3e-23]` | `1.0000 ± 3.2e-5` (avec $Z+\varepsilon 1.3^{-s}$) | Exact |

**Verdict F39 : `confirmé` (fenêtre complète 7/7 rectangles + contrôle planté certifié).**

---

## Écarts et réserves

1. **Aucun écart numérique ni de verdict** sur F22b, F37e (23/23) ou F39 (7/7) : tous les comptes d'entiers et toutes les inégalités de Rouché coïncident exactement, et nos encadrements Arb sont plus serrés de 16 à 17 ordres de grandeur sur les enroulements grâce au théorème de demi-plan exact.
2. **Piège R-4 (points de reprise versionnés) :** `experiments/F37_harmonic_localisation/E1/ext_checkpoint.json` et `experiments/F39_pent2_halfbeat/E1/census_checkpoint.json` sont présents dans le dépôt ; nos dry-runs producteur (`f37c.py test`, `f39.py test`) ont été exécutés dans `/tmp/v2_clean_scratch_dry` sans aucun point de reprise, et nos certifications complètes utilisent nos propres scripts sans point de reprise.
3. **Remarque R-5 (F39 `Phi_p2`) :** le code producteur `f39.py` n'ajoute pas explicitement la boule `1e-60` sur chaque facteur de `Phi_p2` (absorbée par sa queue globale `1e-50`) ; notre implémentation indépendante ajoute explicitement `± 1e-58` sur chaque facteur et obtient les mêmes comptes exacts.
4. **Note N1 (F22b diamant) :** le majorant $|F_{\mathrm{diam}}| \le F_{\mathrm{diam}}(\Re c - R)$ sur le disque repose sur la convexité de $F_{\mathrm{diam}}(\sigma)$ (les termes $|x|^2 = 3/4 < 1$ croissant avec $\sigma$) ; nous l'avons revérifié en Arb (`07_f22b_n1_convexity_check.log`).
5. **Rationnel $T_2 = 9.0647202836$ :** comme dans les `PREREG`, toutes les arêtes utilisent le rationnel exact `Fr("9.0647202836")` ($0 < 2\pi/\log 2 - T_2 < 5.5\times 10^{-11}$).

## Ce que ce rapport ne montre pas

1. **Prédictions *in-sample* (F37e et F39) :** dans les deux cas, les prédictions figées proviennent de balayages flottants antérieurs (`scan_nacl.txt` pour F37e ; `pilot_pent2.json` pour F39). La certification prouve rigoureusement l'exactitude des comptes dans ces fenêtres finies, elle **ne constitue pas** un test hors échantillon ni une loi universelle pour grand $t$.
2. **Domaines exclus :** rien n'est prouvé pour $\sigma < 1.55$ (ex. zéro `pent2` à $t = 27.26, \sigma = 1.52$, ou les trois zéros `NaCl` à $1.52 < \sigma < 1.55$), ni pour $t$ au-delà des fenêtres certifiées.
3. **Validité des PREREG et relecture humaine :** un rejeu ou une réimplémentation indépendante ne remplace pas la relecture mathématique humaine (`H`). Aucun palier épistémique n'a été promu.

---

## Fichiers et journaux bruts archivés dans ce dossier

- `00_prereg_shas.log` — empreintes SHA-256 des trois `PREREG*`
- `01_f22b_replay.log`, `f22_e1b_v2_replay.json` — rejeu aveugle de `f22_e1b.py` (byte-identique à `e1b_results.json`)
- `v2_independent_f22b_rouche.py`, `02_f22b_independent.log`, `v2_independent_f22b_rouche_results.json` — certification indépendante F22b (500 bits, `T=100`, dérivée exacte + 24 arcs, $r=10^{-8}$ et $10^{-11}$)
- `07_f22b_n1_convexity_check.log` — contrôle Arb de la note de convexité diamant N1
- `03_f37e_producer_dry.log` — dry-run isolé `f37c.py test` (sans checkpoint)
- `v2_independent_f37e_full.py`, `04_f37e_independent_full.log`, `v2_independent_f37e_full_results.json` — certification indépendante complète F37e (23/23 rectangles + contrôle planté haut-$t$ `G7`)
- `05_f39_producer_dry.log` — dry-run isolé `f39.py test` (sans checkpoint)
- `v2_independent_f39_full.py`, `06_f39_independent_full.log`, `v2_independent_f39_full_results.json` — certification indépendante complète F39 (7/7 rectangles + contrôle planté `G1`)
- `SHA256SUMS` — empreintes SHA-256 de tous les fichiers de ce dossier

---

*Vérification V2 réalisée par Antigravity / Gemini (Google) sur Linux devbox (4 vCPUs, 15 GiB RAM), assistance IA déclarée. Aucun palier promu.*
