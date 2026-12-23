# Vérification croisée V3 — Priorité 2.2 (volet F46 : `cs`, `bcc`, `fcc` + synthèse complète des 7 réseaux F46/F47)

- **Consigne :** `program/CONSIGNE_AGY_V3_2026-12-23.md` (§2.2)
- **Commit de base (`origin/main`) :** `69916b7f4b1b3fe79fccc5e61b0cdb419711f0a5`
- **Branche locale isolée :** `agora/agy/v3-crosscheck` (aucun push, aucune PR)
- **PREREG de référence (non modifié) :** `experiments/F46_non_charges/PREREG.md` (`prereg/F46`)
- **Rapport compagnon (F47) :** `experiments/F47_cristaux_charges/V3_agy/REPORT.md`
- **Date UTC :** `2026-12-23` (`11:40:33Z` – `12:44:21Z`, levée de l'aveugle `11:51:42Z`)
- **Vérificateur & machine :** Antigravity / Gemini (Google), Linux 6.18.65 x86_64, **4 vCPUs** (< 6 cœurs : exécution strictement séquentielle sous `nice -n 19`, un seul job lourd à la fois), 15 GiB RAM, `rustc 1.100.0`, `Python 3.12.16`, `python-flint 0.9.0`.
- **Politique de paliers :** **Aucun palier promu** par cet agent (seul Xav décide).

---

## Tableau de verdicts (F46)

| Composant vérifié | Verdict | Portion couverte / bande la plus basse certifiée | Durée | Commit | Journal brut |
|---|---|---|---:|---|---|
| Rejeu aveugle producteur `cs 2,24`, `bcc 2,31`, `fcc 1,99` (`F46_F47_certify/`) | **confirmé** | **3/3** empreintes SHA-256 identiques octet pour octet (64/64 hex) et certifiées sur `cert_check_g` durci de `main` | `125,9 s` | `69916b7` | `01_producer_replay_and_pad.log` |
| Audit des marges `pad` producteur (`run_certify.sh`) | **confirmé avec réserve méthodologique** | Les 7 `pad` choisis dépassent `Δslack`, mais la formule de majoration de `E` seule est **insuffisante en principe** (`cs` : `E_crude = 0,02180 < Δslack = 0,02820` !) et **sur-marge massivement** les sous-réseaux clairsemés (`bcc` `6,63×`, `cuprite` `9,25×–15,42×`) | `~10 s` | `69916b7` | `01_producer_replay_and_pad.log` |
| Campagne basse `cs` (dom. `2,2895`, cible `2,24`) | **confirmé** | **`[2,0375 ; 2,0425]`** (`w = 0,005`, `284 886` feuilles, `0,250` sous dom., 3/3 contrôles PASS, SHA identique à `V2_agy`) | `185,9 s` | `69916b7` | `03_campaign_cs.log` |
| Campagne basse `bcc` (dom. `2,3615`, cible `2,31`) | **confirmé** | **`[2,2395 ; 2,2405]`** (`w = 0,001`, `746 500` feuilles, `0,122` sous dom., SHA identique à `V2_agy`) | `286,0 s` | `69916b7` | `04_campaign_bcc.log` |
| Campagne basse `fcc` (dom. `2,0422`, cible `1,99`) | **confirmé** | **`[1,9195 ; 1,9205]`** (`w = 0,001`, `576 530` feuilles, `0,122` sous dom.) ; `[1,9375 ; 1,9425]` (`w = 0,005`) + 3/3 contrôles PASS | `453,2 s` | `69916b7` | `02_campaign_fcc.log` |

---

## 1. Rejeu aveugle des bandes producteur F46 (`experiments/F46_F47_certify/`)

Chronologie UTC : régénération aveugle `11:40:33Z – 11:43:49Z` ; levée de l'aveugle (`certs_sha256.txt`, `certify_output.txt`, `RESULT.md`) à **`11:51:42Z`**.

| Matériau | Bande `[s1, s2]` (`pad`) | Feuilles (`1er` / `2e`) | `slack` (`Iv`) | Pire borne inf. (`Iv`) | SHA-256 régénéré | Accord `certs_sha256.txt` | Temps |
|---|---|---:|---:|---:|---|:---:|---:|
| `cs` | `[2,2375 ; 2,2425]` (`0,04`) | `2 510` (`2 428` / `82`) | `0.5887710 ± 1.75e-12` | `+1.7953362e-3 ± 2.63e-12` | `eb5df17158c47ecd269cd3794d190f8940a0f0bd7b4f9f7c2668034da485f0b0` | **EXACT (64/64)** | `1,0 s + 0,7 s` |
| `bcc` | `[2,3075 ; 2,3125]` (`0,04`) | `277 992` (`244 584` / `33 408`) | `0.09095234 ± 8.71e-14` | `+7.4518077e-8 ± 1.34e-13` | `dc450bf01b1d8661555bbebf21791a5b9d7b86081ce8ae4894e4ac08ef8c47ab` | **EXACT (64/64)** | `61,5 s + 28,1 s` |
| `fcc` | `[1,9875 ; 1,9925]` (`0,07`) | `75 650` (`40 608` / `35 042`) | `0.8270530 ± 9.51e-13` | `+1.0675676e-4 ± 1.49e-12` | `71b33f9a5b8aa8d42af7edda2f7c5c4c61d1a78818c26fd050aab6f5580ed68d` | **EXACT (64/64)** | `22,2 s + 12,4 s` |

Les 3 certificats producteur F46 (et les 3 pérovskites F47, soit **6/6** dans `certs_sha256.txt`) sont reproduits octet pour octet et passent le contrôleur `cert_check_g` durci de `main` (`69916b7`, contrôle `c2_qmax` découplé).

---

## 2. Réponse à la question de la consigne : « Les marges (`pad`) du producteur sont-elles suffisantes ? »

**Réponse en trois points (calcul exact Arb 150 bits, `01_producer_replay_and_pad.log`, largeur `0,005`) :**

| Matériau | $s_m$ | `E_crude` (producteur) | `pad` (producteur) | `E_exact` | `ΔNS` | `Δtail` | **`Δslack` vrai** | `pad / Δslack` | `E_crude > Δslack` ? |
|---|---:|---:|---:|---:|---:|---:|---:|---:|:---:|
| `cs` | `2,24` | `0,0218` | `0,04` | `0,02180` | `0,00624` | `0,00016` | **`0,02820`** | `1,42×` | **NON (`0,0218 < 0,0282`)** |
| `bcc` | `2,31` | `0,0189` | `0,04` | `0,00505` | `0,00092` | `0,00007` | **`0,00604`** | `6,63×` | oui |
| `fcc` | `1,99` | `0,0386` | `0,07` | `0,02277` | `0,00975` | `0,00312` | **`0,03565`** | `1,96×` | oui |
| `perovA` | `2,45` | `0,0581` | `0,10` | `0,02609` | `0,00302` | `0,00006` | **`0,02917`** | `3,43×` | oui |
| `perovO` | `2,01` | `0,1468` | `0,23` | `0,03536` | `0,02030` | `0,00978` | **`0,06544`** | `3,51×` | oui |
| `perovB` | `1,97` | `0,1624` | `0,25` | `0,05765` | `0,03884` | `0,01599` | **`0,11247`** | `2,22×` | oui |
| `cuprite` | `2,10` | `0,0592` | `0,10` / `0,06` | `0,00352` | `0,00130` | `0,00167` | **`0,00649`** | **`15,42×` / `9,25×`** | oui |
| `cuprite` | `2,15` | `0,0592` *(vrai `0,0529`)* | `0,06` | `0,00308` | `0,00099` | `0,00093` | **`0,00500`** | **`11,99×`** | oui |

1. **En pratique pour ces 7 runs : oui, les valeurs numériques finales de `pad` choisies dans `run_certify.sh` dépassent toutes `Δslack`.**
2. **En principe : NON, majorer seulement le terme de bande $E$ ne suffit pas !** `cert_check_g` déplace en effet **trois** termes de $s_m$ vers $s_1$ : $\Delta\mathrm{slack} = E_{\mathrm{exact}} + \Delta\mathrm{NS} + \Delta\mathrm{tail}$. Sur `cs` (où $|a(n)| = r_3(n)$ exactement), `E_crude = E_exact = 0,02180` est **strictement inférieur** à `Δslack = 0,02820` (`ΔNS = 0,00624` manquant) ; `cs 2,24` n'a passé que grâce au facteur de sécurité manuel (`0,0218 → 0,04`).
3. **Effet pervers opposé sur les sous-réseaux clairsemés :** la majoration $|a(n)| \le q_{\max} r_3(n)$ gonfle inutilement l'arbre de `bcc 2,31` (`555 983` nœuds vs `170 595` avec `pad` exact, `3,26×`), de `cuprite 2,15` (`6 205 471` nœuds vs `222 047`, `27,9×`), et **rend mathématiquement impossible la certification de `cuprite 2,10`** (car `pad = 0,06` pousse `slack` à `0,2218 > min|Ztrunc| = 0,2216`).

---

## 3. Campagne V3 achevée — Bande la plus basse certifiée par réseau (tous les 7 réseaux F46 + F47)

La campagne `V2_agy` (qui avait été coupée par la limite de 3 h juste après `cs` et `bcc`) est maintenant **complète sur les 7 réseaux**, tous vérifiés sur `cert_check_g` durci de `main` (`69916b7`) :

| Famille | Réseau | Dominance | Cible PREREG | **Plus basse bande certifiée V3** | Largeur | Distance sous dom. | Nœuds / Feuilles | Pire borne inf. (`Iv`) | SHA-256 | Contrôles (`--plant`, `drop_leaf`, `--sound`) |
|---|---|---:|---:|---|---:|---:|---:|---:|---|:---:|
| F46 | **`cs`** | `2,2895` | `2,24` | **`[2,0375 ; 2,0425]`** | `0,005` | **`−0,250`** | `569 771` / `284 886` | `+3.4030e-5` | `ec025458…` | **3/3 PASS** |
| F46 | **`bcc`** | `2,3615` | `2,31` | **`[2,2395 ; 2,2405]`** | `0,001` | **`−0,122`** | `1 492 999` / `746 500` | `+4.7330e-8` | `79472f50…` | — |
| F46 | **`fcc`** | `2,0422` | `1,99` | **`[1,9195 ; 1,9205]`** | `0,001` | **`−0,122`** | `1 153 059` / `576 530` | `+4.0351e-6` | `ab30c037…` | **3/3 PASS** *(sur `1,94`)* |
| F47 | **`cuprite`** | `2,1536` | `2,10` | **`[2,0995 ; 2,1005]`** | `0,001` | **`−0,054`** | `3 586 971` / `1 793 486` | `+3.7245e-7` | `7d4659f2…` | **3/3 PASS** *(sur `2,15`)* |
| F47 | **`perovA`** | `2,5009` | `2,45` | **`[2,2745 ; 2,2755]`** | `0,001` | **`−0,226`** | `632 135` / `316 068` | `+1.6479e-5` | `69f3ef37…` | **3/3 PASS** *(sur `2,30`)* |
| F47 | **`perovO`** | `2,0638` | `2,01` | **`[1,9695 ; 1,9705]`** | `0,001` | **`−0,094`** | `301 403` / `150 702` | `+8.7275e-5` | `ef6864da…` | — |
| F47 | **`perovB`** | `2,0208` | `1,97` | **`[1,9375 ; 1,9425]`** | `0,005` | **`−0,083`** | `351 227` / `175 614` | `+5.0731e-5` | `9a03448a…` | — |

**Conclusion générale F46/F47 :** **7 réseaux sur 7** atteignent et dépassent leur cible PREREG `dominance − 0,05` sous certification par intervalles `cert_check_g` durci (`main` `69916b7`). Pour `cuprite`, la cible `2,10` est atteinte en largeur `0,001` (`[2,0995 ; 2,1005]`), et `[2,1225 ; 2,1275]` est certifiée en largeur `0,005`.

---

## Ce que ce rapport ne montre pas

1. **Bandes isolées, pas des demi-plans :** comme indiqué dans `F46_F47_certify/RESULT.md`, ces certificats couvrent des bandes isolées et non des demi-plans contigus jusqu'à la dominance.
2. **Bornes basses dépendantes du budget :** `cs 2,03` (`TIMEOUT > 150 s`), `fcc 1,91` (`TIMEOUT`), etc., n'ont pas été poussées jusqu'au plafond `2e7` ; les bandes ci-dessus sont les plus basses certifiées dans nos budgets par bande (`≤ 1,8M–4,5M` nœuds).
3. **Certificats JSON non archivés :** les fichiers JSON sont supprimés après vérification et hachage SHA-256 ; toutes les commandes et empreintes sont archivées.

---

*Vérification croisée V3 (Priorité 2.2 — F46 & synthèse F46/F47) réalisée par Antigravity / Gemini (Google) sur Linux devbox (4 vCPUs, 15 GiB RAM, exécution séquentielle `nice -n 19`) le 2026-12-23, assistance IA déclarée. Aucun palier promu.*
