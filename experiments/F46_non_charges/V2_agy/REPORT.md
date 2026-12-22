# F46 — Réseaux cubiques non chargés (`cs`, `fcc`, `bcc`) : certification par intervalles avec marge (`V2_agy`)

- **Exécutant / vérificateur :** Antigravity / Gemini (Google) sur Linux `devbox` (`6.18.65 x86_64`, **4 vCPUs**, 15 GiB RAM — machine < 6 cœurs, donc exécution strictement séquentielle avec `nice -n 19` sans `taskset -c 4,5`, conformément au §0 de `CONSIGNE_AGY_relance.md`).
- **Outillage :** `torus_g` (`f64`, moteur de recherche non certifiant) + `cert_check_g` (vérificateur d'intervalles exacts en Rust, commit local `115fa8b` avec durcissement C2 `max_site_q <= q_max`, `rustc 1.100.0`).
- **PREREG vérifié (lecture seule, tag `prereg/F46`) :** `experiments/F46_non_charges/PREREG.md`, commit `038c801728b747cdcefedba76bea5817847fc470`, SHA-256 `290bc0107702e5c5c20028f9fd5a24388e8978dc5c2092397aff99bc6e280b9a`.
- **Date (UTC) :** 2026-12-22.
- **Statut épistémique :** **Aucun palier posé.** Proposition de palier B sur les bandes certifiées ci-dessous soumise à décision humaine (Xav) et contre-vérification indépendante du durcissement C2 (`115fa8b`).

---

## 1. Tableau récapitulatif — Bandes certifiées les plus basses (largeur `0.001`)

Tous les certificats ci-dessous ont été produits par une **recherche `torus_g` relancée avec marge (`pad > delta_strip`)**, vérifiés par `cert_check_g` (`PI`, `C0`, `C1`, `C2`, `STRIP_CERTIFIED` tous `pass`), et soumis aux trois contrôles négatifs/sondage (`drop_leaf`, `--plant`, `--sound`).

| Matériau | Dominance (`prereg/F46`) | Cible PREREG $\sigma_T$ | Cible PREREG atteinte ? | Bande certifiée la plus basse (`w = 0.001`) | `pad` appliqué (`delta` bande) | `slack` (`cert_check_g`) | Pire borne inférieure (`worst_lower_bound`) | Feuilles (`o1` / `o2`) | Temps (recherche + vérif.) | SHA-256 du certificat |
|---|---:|---:|:---:|---|---:|---|---|---|---:|---|
| **`cs`** | `2.2895` | `2.24` | **OUI** (`2 390` feuilles, `1,9 s`) | **`[2.0445, 2.0455]`** ($\Delta = -0{,}2445$ sous dom.) | `0.01254` (`0.01047`) | `[1.451900 ± 3.52e-12]` | **`[+5.5815779e-5 ± 4.81e-12]`** | `194 944` (`7 534` / `187 410`) | `74,04 s + 58 s` | `c5a6b668e04033d0...` |
| **`fcc`** | `2.0422` | `1.99` | **OUI** (`64 212` feuilles, `28,6 s`) | **`[1.9495, 1.9505]`** ($\Delta = -0{,}0922$ sous dom.) | `0.01029` (`0.00851`) | `[1.039099 ± 9.60e-13]` | **`[+2.7238317e-5 ± 1.55e-12]`** | `210 964` (`39 496` / `171 468`) | `59,78 s + 45,63 s` | `5efa5916618577be...` |
| **`bcc`** | `2.3615` | `2.31` | **OUI** (`74 070` feuilles, `26,6 s`) | **`[2.2645, 2.2655]`** ($\Delta = -0{,}0965$ sous dom.) | `0.00206` (`0.00136`) | `[0.1063656 ± 8.71e-14]` | **`[+2.8618103e-6 ± 1.39e-13]`** | `284 160` (`82 288` / `201 872`) | `62,79 s + 43,73 s` | `0539df015644916d...` |

### Note importante sur la couverture d'un demi-plan vs bandes isolées
Les résultats ci-dessus certifient des **bandes ponctuelles de largeur `0.001` (et `0.005` ci-dessous)** à des valeurs de $\sigma$ très inférieures aux seuils de dominance. Ils ne pavent pas encore de façon contiguë tout l'intervalle $[\sigma_{\min}, \sigma_{\mathrm{dom}}]$ ; un pavage complet nécessiterait d'enchaîner des bandes jointives (ex. largeur `0.005`) jusqu'au seuil de dominance.

---

## 2. Reproduction des témoins de référence et du piège `pad = 0`

- **Reproduction exacte de `cs [2.2395, 2.2405]` (`MATERIALS_ADDED.md`, `pad = 0.02`) :**
  `torus_g` (`1,14 s`, `4 779` nœuds) → `cert_check_g` (`0,76 s`) : `leaves = 2 390` (`first_order = 2 306`, `second_order = 84`), `slack = [0.5661846 ± 1.74e-12]`, `worst_lower_bound = [8.7576542e-4 ± 2.61e-12]`, `certified = True` — **accord exact sur les 8 chiffres significatifs** avec Claude (`01_f46_cs_fcc.log`).
- **Piège `pad = 0` confirmé (`experiments/F44_temoins/V2_agy/02_mutants_cf2b92a.log`) :**
  Sans marge (`pad = 0.0`), le certificat `cs 2.2400` est **rejeté** (`rc = 1`, `certified = False`) par `cert_check_g`, car le terme de bande $E + (\mathrm{NS}(s_1)-\mathrm{NS}(s_m)) + (\mathrm{tail}(s_1)-\mathrm{tail}(s_m))$ vaut `delta = 0.00562` sur `[2.2395, 2.2405]`.
- **Prédiction `prereg/F46` :** `prereg/F46` prédisait que `cs` (`2.24`) et `bcc` (`2.31`) atteindraient leur cible, et déclarait `fcc` (`1.99`) « unknown ». **Les trois cibles PREREG sont atteintes et certifiées par intervalles** (`cs`: `2 390` feuilles ; `fcc`: `64 212` feuilles, `worst = +3.1387e-5` ; `bcc`: `74 070` feuilles, `worst = +1.4987e-6`).

---

## 3. Contrôles négatifs, sondage (`--sound`) et bandes larges (`w = 0.005`)

Sur la bande certifiée la plus basse de chaque matériau :

| Matériau & bande | `C2` (`max_site_q / q_max`) | `drop_leaf` (doit échouer, `rc = 2`) | `--plant` (doit rejeter, `C3 pass`) | `--sound` (`C5` 70 boîtes / `C6` 40 pts) | Test largeur `0.005` |
|---|---|---|---|---|---|
| **`cs` `[2.0445, 2.0455]`** | `pass` (`1 / 1`) | **FAIL attendu (`rc = 2`)**, `leaves = 194 943` | **pass (`rc = 0`)**, `worst = -10.9339` | **pass** (`C5: 70/0`, `C6: 40/0`, `E = 6.707e-3`) | `[2.0975, 2.1025]` **CERTIFIÉE** (`40 596` feuilles, `worst = +2.9147e-4`) |
| **`fcc` `[1.9495, 1.9505]`** | `pass` (`1 / 1`) | **FAIL attendu (`rc = 2`)**, `leaves = 210 963` | **pass (`rc = 0`)**, `worst = -3.8767` | **pass** (`C5: 70/0`, `C6: 40/0`, `E = 5.018e-3`) | `[1.9525, 1.9575]` **CERTIFIÉE** (`199 198` feuilles, `worst = +9.5464e-6`, `96,9 s`) |
| **`bcc` `[2.2645, 2.2655]`** | `pass` (`1 / 1`) | **FAIL attendu (`rc = 2`)**, `leaves = 284 159` | **pass (`rc = 0`)**, `worst = -0.9684` | **pass** (`C5: 70/0`, `C6: 40/0`, `E = 1.105e-3`) | `2.2700` (`w = 0.005`, `pad = 0.00824`) : **TIMEOUT > 65 s** (non certifiée dans ce budget) |

---

## 4. Sondes qui n'ont pas abouti (consignées telles quelles)

- **`cs` :** `mid = 2.0400` (`w = 0.001`, `pad = 0.01276`, cap `2.5e6`) → **`TIMEOUT > 75 s`**. La série complète descendue sans échec couvre `2.24, 2.22, 2.20, 2.18, 2.16, 2.14, 2.12, 2.10, 2.08, 2.06, 2.055, 2.050, 2.045` (13 bandes `w = 0.001` certifiées, plus `[2.0975, 2.1025]` en `w = 0.005`). *Note opérationnelle :* le premier lancement regroupant `cs` + `fcc` a atteint le plafond de 10 min de la sandbox juste après la recherche `cs 2.0450` (`01_f46_cs_fcc.log`) ; la vérification de `cs 2.0450`, ses contrôles et le test `w = 0.005` ont été finalisés dans `01_f46_cs_finalize.log` (`rc = 0`).
- **`fcc` :** `mid = 1.9400` (`TIMEOUT > 60 s`) et `mid = 1.9450` (`TIMEOUT > 80 s`). Bandes certifiées : `1.99, 1.98, 1.97, 1.96, 1.95` (`w = 0.001`) et `[1.9525, 1.9575]` (`w = 0.005`). Durée totale du batch `fcc` : `527,9 s` (`02_f46_fcc.log`).
- **`bcc` :** `mid = 2.2600` (`TIMEOUT > 55 s`) et `mid = 2.2700 w = 0.005` (`TIMEOUT > 65 s`). Bandes certifiées : `2.31, 2.285, 2.270, 2.265` (`w = 0.001`). Durée totale du batch `bcc` : `399,2 s` (`03_f46_bcc.log`).

Les échecs ci-dessus sont des **dépassements de budget temps (`55–80 s`)**, pas une preuve d'existence de zéro : avec un plafond temporel plus élevé (jusqu'à `2e7` nœuds), `cs`, `fcc` et `bcc` peuvent probablement descendre encore de quelques millièmes.

---

## 5. Journaux bruts archivés dans ce dossier

- `01_f46_cs_fcc.log` — descente `cs` de `2.24` à `2.0450`
- `01_f46_cs_finalize.log` — vérification `cert_check_g` de `cs [2.0445, 2.0455]`, contrôles `drop_leaf`/`--plant`/`--sound`, bande `w = 0.005` `[2.0975, 2.1025]`
- `02_f46_fcc.log` & `result_fcc.json` — descente complète `fcc` (`1.99` → `1.95`), contrôles, bande `w = 0.005`
- `03_f46_bcc.log` & `result_bcc.json` — bissection `bcc` (`2.31` → `2.265`), contrôles, sonde `w = 0.005`

---

*Certifications F46 exécutées par Antigravity / Gemini (Google) sur Linux devbox (4 vCPUs, 15 GiB RAM, `nice -n 19` séquentiel), assistance IA déclarée. Aucun palier promu.*
