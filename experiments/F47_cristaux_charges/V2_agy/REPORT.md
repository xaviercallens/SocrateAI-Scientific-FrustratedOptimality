# F47 — Cristaux chargés (`cuprite`, `perovA`, `perovB`, `perovO`) : certification par intervalles avec marge (`V2_agy`)

- **Exécutant / vérificateur :** Antigravity / Gemini (Google) sur Linux `devbox` (`6.18.65 x86_64`, **4 vCPUs**, 15 GiB RAM — machine < 6 cœurs, donc exécution strictement séquentielle avec `nice -n 19` sans `taskset -c 4,5`, conformément au §0 de `CONSIGNE_AGY_relance.md`).
- **Outillage :** `torus_g` (`f64`, moteur de recherche non certifiant) + `cert_check_g` (vérificateur d'intervalles exacts en Rust, commit local `115fa8b` avec durcissement C2 `max_site_q <= q_max`, `rustc 1.100.0`).
- **PREREG vérifié (lecture seule, tag `prereg/F47`) :** `experiments/F47_cristaux_charges/PREREG.md`, commit `3f7f8b5a833bd39585b16271a611bbde5f513d9c`, SHA-256 `6a73e7d358d2742c26a77a6c9e247f903698c4091d66c66bf6862fa8a4201e0e`.
- **Date (UTC) :** 2026-12-22.
- **Statut épistémique :** **Aucun palier posé.** Proposition de palier B sur les bandes certifiées ci-dessous soumise à décision humaine (Xav) et contre-vérification indépendante du durcissement C2 (`115fa8b`).

---

## 1. Tableau récapitulatif — Bandes certifiées les plus basses (largeur `0.001`)

Tous les certificats ci-dessous ont été produits par une **recherche `torus_g` relancée avec marge (`pad > delta_strip`)** pour couvrir le terme de variation en $\sigma$ de la bande, vérifiés par `cert_check_g` (`PI`, `C0`, `C1`, `C2` avec vérification `max_site_q <= q_max`, `STRIP_CERTIFIED` tous `pass`), et soumis aux trois contrôles négatifs/sondage (`drop_leaf`, `--plant`, `--sound`).

| Matériau | $q_{\max}$ | Dominance (`prereg/F47`) | Cible PREREG $\sigma_T$ | Cible PREREG atteinte ? | Bande certifiée la plus basse (`w = 0.001`) | `pad` appliqué (`delta` bande) | `slack` (`cert_check_g`) | Pire borne inférieure (`worst_lower_bound`) | Feuilles (`o1` / `o2`) | Temps (recherche + vérif.) | SHA-256 du certificat |
|---|---:|---:|---:|:---:|---|---:|---|---|---|---:|---|
| **`cuprite`** | `2` | `2.1536` | `2.10` | **OUI** (`1 874 468` feuilles, `464 s`) | **`[2.0995, 2.1005]`** ($\Delta = -0{,}0536$ sous dom.) | `0.00198` (`0.00129`) | `[0.1630812 ± 5.68e-14]` | **`[+3.7244721e-7 ± 8.53e-14]`** | `1 874 468` (`252 312` / `1 622 156`) | `266 s + 198 s` | `e998268d80772cda...` |
| **`perovA`** | `4` | `2.5009` | `2.45` | **OUI** (`9 998` feuilles, `5,1 s`) | **`[2.2945, 2.2955]`** ($\Delta = -0{,}2059$ sous dom.) | `0.00989` (`0.00817`) | `[0.5772036 ± 1.21e-12]` | **`[+4.8588411e-6 ± 1.71e-12]`** | `182 986` (`82 634` / `100 352`) | `57,25 s + 37,63 s` | `64b5c341e12daa82...` |
| **`perovB`** | `4` | `2.0208` | `1.97` | **OUI** (`42 950` feuilles, `19,8 s`) | **`[1.9345, 1.9355]`** ($\Delta = -0{,}0858$ sous dom.) | `0.03157` (`0.02702`) | `[4.442071 ± 4.96e-12]` | **`[+7.7735327e-7 ± 7.09e-12]`** | `210 454` (`26 968` / `183 486`) | `60,61 s + 44,95 s` | `721429ef67484bf3...` |
| **`perovO`** | `4` | `2.0638` | `2.01` | **OUI** (`25 396` feuilles, `14,0 s`) | **`[1.9695, 1.9705]`** ($\Delta = -0{,}0938$ sous dom.) | `0.01898` (`0.01607`) | `[2.492787 ± 3.01e-12]` | **`[+8.7274845e-5 ± 4.31e-12]`** | `151 052` (`14 502` / `136 550`) | `50,66 s + 39,14 s` | `4489f38e7bd2effb...` |

### Note sur la prédiction figée de `prereg/F47` et sur la couverture de bandes
- **Prédiction `prereg/F47` :** *« Prediction: each target is reached. »* **Confirmée pour les 4/4 matériaux** par certification d'intervalles exacts : `cuprite` (`2.10`), `perovA` (`2.45`), `perovB` (`1.97`) et `perovO` (`2.01`) atteignent tous leur cible figée avec marge de bande.
- **Bandes isolées vs demi-plan contigu :** comme pour F46, chaque certificat ci-dessus prouve l'absence de zéro sur la bande `[s1, s2]` indiquée (de largeur `0.001` ou `0.005`), pas encore un pavage contigu jusqu'au seuil de dominance.

---

## 2. Contrôles négatifs, sondage (`--sound`) et bandes larges (`w = 0.005`)

Sur la bande certifiée la plus basse de chaque matériau (et également vérifié sur `cuprite [2.1195, 2.1205]`) :

| Matériau & bande | `C2` (`max_site_q / q_max`) | `drop_leaf` (doit échouer, `rc = 2`) | `--plant` (doit rejeter, `C3 pass`) | `--sound` (`C5` 70 boîtes / `C6` 40 pts) | Bande large (`w = 0.005`) certifiée |
|---|---|---|---|---|---|
| **`cuprite` `[2.0995, 2.1005]`** | `pass` (`2 / 2`) | **FAIL attendu (`rc = 2`)**, `leaves = 1 874 467` | **pass (`rc = 0`)**, `worst = -0.18715` | **pass** (`C5: 70/0`, `C6: 40/0`, `E = 6.999e-4`) | `[2.1225, 2.1275]` **CERTIFIÉE** (`430 584` feuilles, `worst = +1.5734e-7`, `103,1 s`) |
| **`cuprite` `[2.1195, 2.1205]`** | `pass` (`2 / 2`) | **FAIL attendu (`rc = 2`)**, `leaves = 460 803` | **pass (`rc = 0`)**, `worst = -0.21005` | **pass** (`C5: 70/0`, `C6: 40/0`, `E = 6.636e-4`) | *(ci-dessus)* |
| **`perovA` `[2.2945, 2.2955]`** | `pass` (`4 / 4`) | **FAIL attendu (`rc = 2`)**, `leaves = 182 985` | **pass (`rc = 0`)**, `worst = -0.16292` | **pass** (`C5: 70/0`, `C6: 40/0`, `E = 6.830e-3`) | `[2.2975, 2.3025]` **CERTIFIÉE** (`183 342` feuilles, `worst = +4.2645e-6`, `94,4 s`) |
| **`perovB` `[1.9345, 1.9355]`** | `pass` (`4 / 4`) | **FAIL attendu (`rc = 2`)**, `leaves = 210 453` | **pass (`rc = 0`)**, `worst = -4.97726` | **pass** (`C5: 70/0`, `C6: 40/0`, `E = 1.266e-2`) | `[1.9375, 1.9425]` **CERTIFIÉE** (`176 898` feuilles, `worst = +5.0731e-5`, `89,3 s`) |
| **`perovO` `[1.9695, 1.9705]`** | `pass` (`4 / 4`) | **FAIL attendu (`rc = 2`)**, `leaves = 151 051` | **pass (`rc = 0`)**, `worst = -2.07058` | **pass** (`C5: 70/0`, `C6: 40/0`, `E = 7.833e-3`) | `[1.9725, 1.9775]` **CERTIFIÉE** (`129 416` feuilles, `worst = +1.8235e-4`, `80,0 s`) |

Les **4/4 bandes larges (`w = 0.005`)** passent la certification d'intervalles avec des marges positives strictes.

---

## 3. Sondes qui n'ont pas abouti (consignées telles quelles)

- **`cuprite` :**
  - Dans la passe rapide (`01_f47_cuprite.log`, `451,5 s`), `mid = 2.1000` (`TIMEOUT > 90 s`), `2.1100` (`TIMEOUT > 70 s`) et `2.1150` (`TIMEOUT > 70 s`) ont dépassé le plafond court de bissection ; `2.1200` (`460 804` feuilles) et `2.1250 w = 0.005` (`430 584` feuilles) ont été certifiées.
  - Sonde approfondie #1 sur la cible PREREG `2.1000` (`05_f47_cuprite_target210_probe.log`) : `torus_g` a achevé ses `3 748 935` nœuds (`CERT_NO_ZERO(f64)`) juste avant `timeout 260` et a été interrompu (`rc = 124`) pendant l'écriture du JSON.
  - Sonde approfondie #2 sans ce plafond court (`06_f47_cuprite_21000_cert.log`) : recherche achevée en `266 s` (`3 748 935` nœuds), certifiée par `cert_check_g` en `198 s` (`1 874 468` feuilles, `worst = +3.7245e-7`, tous les contrôles `pass`). Note : `min|Ztrunc| = 0.1757` n'est plus qu'à `0.012` au-dessus de `slack = 0.1631` à `2.1000`, signe que la frontière du tore de `cuprite` (à $M = 13, N = 20\,000$) est très proche sous `2.10`.
- **`perovA` (`02_f47_perovA.log`, `575,8 s`) :** `2.2500` (`TIMEOUT > 55 s`), `2.2750` (`TIMEOUT > 65 s`), `2.2850` (`TIMEOUT > 65 s`), `2.2900` (`TIMEOUT > 65 s`). Bandes certifiées : `2.45, 2.40, 2.35, 2.30, 2.295` (`w = 0.001`) et `[2.2975, 2.3025]` (`w = 0.005`).
- **`perovB` (`03_f47_perovB.log`, `396,8 s`) :** `1.9200` (`TIMEOUT > 55 s`), `1.9300` (`TIMEOUT > 65 s`). Bandes certifiées : `1.97, 1.945, 1.935` (`w = 0.001`) et `[1.9375, 1.9425]` (`w = 0.005`).
- **`perovO` (`04_f47_perovO.log`, `342,0 s`) :** `1.9600` (`TIMEOUT > 55 s`), `1.9650` (`TIMEOUT > 65 s`). Bandes certifiées : `2.01, 1.985, 1.970` (`w = 0.001`) et `[1.9725, 1.9775]` (`w = 0.005`).

Ces échecs sont tous des dépassements du budget temps par sonde (`55–90 s`), et non des preuves d'existence de zéros.

---

## 4. Comparaison a posteriori avec `prereg/F47:RESULT.md` (ordre aveugle respecté)

Ouvert **après** achèvement et archivage de tous nos calculs ci-dessus : `prereg/F47:experiments/F47_cristaux_charges/RESULT.md` ne contient que les faits de départ (premières couches $(n, a(n))$ et seuils de dominance grossiers). Toutes les premières couches concordent exactement avec notre énumération Wyckoff indépendante (`experiments/F44_temoins/V2_agy/REVIEW_MATERIALS.md`).

---

## 5. Journaux bruts archivés dans ce dossier

- `01_f47_cuprite.log` & `result_cuprite.json` — passe rapide `cuprite` (`2.1200` + `2.1250 w = 0.005` certifiées, timeouts sur `2.10/2.11/2.115`)
- `05_f47_cuprite_target210_probe.log` — sonde `cuprite 2.1000` interrompue à `260 s` pendant l'écriture JSON
- `06_f47_cuprite_21000_cert.log` — certification complète de la cible PREREG `cuprite [2.0995, 2.1005]` (`1 874 468` feuilles, `266 s + 198 s`) et tous ses contrôles
- `02_f47_perovA.log` & `result_perovA.json` — descente et bissection `perovA` (`2.45` → `2.295`), contrôles, bande `w = 0.005`
- `03_f47_perovB.log` & `result_perovB.json` — bissection `perovB` (`1.97` → `1.935`), contrôles, bande `w = 0.005`
- `04_f47_perovO.log` & `result_perovO.json` — bissection `perovO` (`2.01` → `1.970`), contrôles, bande `w = 0.005`

---

*Certifications F47 exécutées par Antigravity / Gemini (Google) sur Linux devbox (4 vCPUs, 15 GiB RAM, `nice -n 19` séquentiel), assistance IA déclarée. Aucun palier promu.*
