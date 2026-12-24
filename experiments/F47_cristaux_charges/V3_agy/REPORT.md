# Vérification croisée V3 — Priorité 2.2 (volet F47 : `cuprite`, `perovA`, `perovO`, `perovB`)

- **Consigne :** `program/CONSIGNE_AGY_V3_2026-12-23.md` (§2.2)
- **Commit de base (`origin/main`) :** `69916b7f4b1b3fe79fccc5e61b0cdb419711f0a5`
- **Branche locale isolée :** `agora/agy/v3-crosscheck` (aucun push, aucune PR)
- **PREREG de référence (non modifié) :** `experiments/F47_cristaux_charges/PREREG.md` (`prereg/F47`)
- **Date UTC :** `2026-12-23` (`11:40:33Z` – `12:33:17Z`, levée de l'aveugle `11:51:42Z`)
- **Vérificateur & machine :** Antigravity / Gemini (Google), Linux 6.18.65 x86_64, **4 vCPUs** (< 6 cœurs : exécution strictement séquentielle sous `nice -n 19`, un seul job lourd à la fois), 15 GiB RAM, `rustc 1.100.0`, `Python 3.12.16`, `python-flint 0.9.0`.
- **Politique de paliers :** **Aucun palier promu** par cet agent (seul Xav décide).

---

## Tableau de verdicts

| Composant vérifié | Verdict | Portion couverte / bande la plus basse certifiée | Durée | Commit | Journal brut |
|---|---|---|---:|---|---|
| Rejeu aveugle producteur `perovA 2,45`, `perovO 2,01`, `perovB 1,97` (`F46_F47_certify/`) | **confirmé** | **3/3** empreintes SHA-256 identiques octet pour octet (64/64 hex) et certifiées sur `cert_check_g` durci de `main` | `48,4 s` | `69916b7` | `../F46_non_charges/V3_agy/01_producer_replay_and_pad.log` |
| Rejeu aveugle producteur `cuprite 2,15` (`pad = 0,06`) | **confirmé partiel** | Bande `[2,1475 ; 2,1525]` non terminée en `420 s` au `pad = 0,06` (`12×` sur-margé) ; **certifiée en `24,3 s`** (`222 047` nœuds, `27,9×` moins) avec `pad = 0,00575` | `420 s` (rejeu) / `24,3 s` (ajusté) | `69916b7` | `01_cuprite_producer_replay.log`, `02_campaign_cuprite_w005.log` |
| Audit des marges `pad` producteur (`run_certify.sh` / `run_cuprite_retry.sh`) | **erreur trouvée (diagnostic `cuprite 2,10`)** | Les `pad` producteur sont suffisants (`2,22×` à `15,42×` `Δslack`), mais la sur-marge `9,25×` sur `cuprite` (`0,06` vs `0,00649`) est la **cause directe** de l'échec du producteur à `2,10` (`slack = 0,2218 > min|Ztrunc| = 0,2216`) | `~10 s` | `69916b7` | `../F46_non_charges/V3_agy/01_producer_replay_and_pad.log`, `01_cuprite_producer_replay.log` |
| Campagne basse `cuprite` (dom. `2,1536`, cible `2,10`) | **confirmé (cible `2,10` atteinte !)** | **`[2,0995 ; 2,1005]`** (`w = 0,001`, `pad = 0,00159`, `1 793 486` feuilles, `worst = +3,72e-7`, `rc = 0`) ; et `[2,1225 ; 2,1275]` en `w = 0,005` (`419 602` feuilles) | `554,7 s` | `69916b7` | `02_campaign_cuprite_w005.log`, `03_campaign_cuprite_210_w001.log` |
| Campagne basse `perovA` (dom. `2,5009`, cible `2,45`) | **confirmé** | **`[2,2745 ; 2,2755]`** (`w = 0,001`, `316 068` feuilles, `0,226` sous dom.) ; `[2,2975 ; 2,3025]` en `w = 0,005` + 3/3 contrôles | `254,1 s` | `69916b7` | `04_campaign_perovA.log`, `05_campaign_perovA2275_perovO.log` |
| Campagne basse `perovO` (dom. `2,0638`, cible `2,01`) | **confirmé** | **`[1,9695 ; 1,9705]`** (`w = 0,001`, `150 702` feuilles, `0,094` sous dom.) ; `[1,9775 ; 1,9825]` en `w = 0,005` | `144,1 s` | `69916b7` | `05_campaign_perovA2275_perovO.log`, `06_campaign_perovO197_perovB.log` |
| Campagne basse `perovB` (dom. `2,0208`, cible `1,97`) | **confirmé** | **`[1,9375 ; 1,9425]`** (`w = 0,005`, `175 614` feuilles, `0,083` sous dom.) | `85,1 s` | `69916b7` | `06_campaign_perovO197_perovB.log` |

---

## 1. Rejeu aveugle des bandes producteur (`experiments/F46_F47_certify/`)

Chronologie UTC : exécution aveugle `11:40:33Z – 11:51:31Z` ; levée de l'aveugle (`certs_sha256.txt`, `certify_output.txt`, `cuprite_retry_output.txt`, `RESULT.md`) à **`11:51:42Z`**. Tous les contrôles ont été exécutés avec le binaire `cert_check_g` **durci** de `main` (`69916b7`, incluant `c2_qmax` découplé).

| Matériau | Bande `[s1, s2]` (`pad`) | Feuilles (`1er` / `2e`) | `slack` (`Iv`) | Pire borne inf. (`Iv`) | SHA-256 régénéré | Accord `certs_sha256.txt` | Temps |
|---|---|---:|---:|---:|---|:---:|---:|
| `perovA` | `[2,4475 ; 2,4525]` (`0,10`) | `12 860` (`11 158` / `1 702`) | `0.3124811 ± 6.13e-13` | `+2.6687409e-6 ± 1.18e-12` | `cfae4df0b334882218825aa011c89ef6348500b9e56a45d30af306121a7bcb29` | **EXACT (64/64)** | `4,1 s + 2,2 s` |
| `perovO` | `[2,0075 ; 2,0125]` (`0,23`) | `33 458` (`17 622` / `15 836`) | `1.980979 ± 3.01e-12` | `+7.7328612e-5 ± 4.22e-12` | `8778aba3204f42af9942158b0122b298f002d762b1ba681c5da358e63e45248f` | **EXACT (64/64)** | `11,3 s + 7,1 s` |
| `perovB` | `[1,9675 ; 1,9725]` (`0,25`) | `51 498` (`24 680` / `26 818`) | `3.652702 ± 4.93e-12` | `+1.1334945e-4 ± 6.88e-12` | `5efc8534b65b81ea3e0093ee7b9ec7d01b24e14aadfb95a0395b7d4bbf1fd398` | **EXACT (64/64)** | `14,7 s + 9,0 s` |
| `cuprite` | `[2,1475 ; 2,1525]` (`0,06`) | *timeout > 420 s* (`6,21M` nœuds annoncés) | — | — | *non terminé au `pad = 0,06`* | *(pas dans `certs_sha256.txt`)* | `> 420 s` |

---

## 2. Audit exact (Arb 150 bits) des marges `pad` et diagnostic de l'échec `cuprite 2,10`

Pour qu'un certificat généré à $s_m$ avec une marge `pad` passe `cert_check_g` sur $[s_1, s_2]$, il faut couvrir la variation totale du `slack` entre $s_m$ et $s_1$ :
$$\Delta\mathrm{slack}(s_1, s_2) = E_{\mathrm{exact}}(s_1, s_2) + \big(\mathrm{NS}(s_1) - \mathrm{NS}(s_m)\big) + \big(\mathrm{tail}(s_1) - \mathrm{tail}(s_m)\big).$$
Calcul exact en Arb (`01_producer_replay_and_pad.log`, largeur `0,005`) :

| Matériau | $s_m$ | `E_crude` (producteur) | `pad` (producteur) | `E_exact` | `ΔNS` | `Δtail` | **`Δslack` vrai** | Ratio `pad / Δslack` | Verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `perovA` | `2,45` | `0,0581` | `0,10` | `0,02609` | `0,00302` | `0,00006` | **`0,02917`** | `3,43×` | Suffisant (sur-margé) |
| `perovO` | `2,01` | `0,1468` | `0,23` | `0,03536` | `0,02030` | `0,00978` | **`0,06544`** | `3,51×` | Suffisant (sur-margé) |
| `perovB` | `1,97` | `0,1624` | `0,25` | `0,05765` | `0,03884` | `0,01599` | **`0,11247`** | `2,22×` | Suffisant (sur-margé) |
| `cuprite` | `2,10` | `0,0592` | `0,10` / `0,06` | `0,00352` | `0,00130` | `0,00167` | **`0,00649`** | **`15,42×` / `9,25×`** | **Sur-marge destructrice !** |
| `cuprite` | `2,15` | `0,0592` *(vrai `0,0529`)* | `0,06` | `0,00308` | `0,00099` | `0,00093` | **`0,00500`** | **`11,99×`** | Sur-marge (arbre `27,9×` trop gros) |

**Constat critique sur `experiments/F46_F47_certify/RESULT.md` (lignes 28–32) :**
1. L'affirmation *« the earlier pad-0 success at 2.10 did not survive a pad that covers the strip term … The 2.10 target is not met »* est un **artefact de la majoration grossière $|a(n)| \le 2 r_3(n)$**, qui ignore que la cuprite n'occupe que **6 sites sur 64** de $\mathbb{Z}^3$.
2. Notre sonde aveugle (`01_cuprite_producer_replay.log`, `cap = 500 000`) confirme que `pad = 0,06` porte le `slack` de recherche à `0,2218`, **strictement au-dessus** de `min|Ztrunc| = 0,2216` (et au-dessus du minimum vrai `0,1757` observé à `2,10`) : à `pad = 0,06`, la recherche est **mathématiquement vouée à l'échec** quel que soit le budget de nœuds.
3. En remplaçant la majoration grossière par le vrai `Δslack` (`pad = 1,12·Δslack + 1,5e-4`), **`cuprite` certifie non seulement `[2,1475 ; 2,1525]` en `24,3 s` (`222 047` nœuds au lieu de `6 205 471`), mais aussi `[2,1225 ; 2,1275]` en largeur `0,005` (`419 602` feuilles), ET la cible PREREG `[2,0995 ; 2,1005]` en largeur `0,001` (`3 586 971` nœuds, `5,6×` sous le plafond de `2e7`, `rc = 0`) !**

---

## 3. Campagne V3 complète des bandes les plus basses certifiées (F47)

Toutes les bandes ci-dessous sont certifiées avec `torus_g` (`M = 13`, `N = 20 000`, `smooth o2`) + `cert_check_g` durci de `main` (`69916b7`, contrôles `PI`, `C0`, `C1`, `C2` avec `c2_qmax` découplé tous verts) :

| Matériau (dom. / cible) | Bande certifiée $[s_1, s_2]$ | Largeur | `pad` (`Δslack`) | Nœuds / Feuilles | `slack` (`Iv`) | Pire borne inf. (`Iv`) | SHA-256 certificat | Temps (rech. + vérif.) | Contrôles (`--plant`, `drop_leaf`, `--sound`) |
|---|---|---:|---:|---:|---:|---:|---|---:|:---:|
| `cuprite` (`2,1536` / `2,10`) | `[2,1475 ; 2,1525]` | `0,005` | `0,00575` (`0,00500`) | `222 047` / `111 024` | `0.1193424` | `+1.4343648e-7` | `bfbbbc1c7935cd84…` | `15,7 s + 8,6 s` | **3/3 PASS** |
| `cuprite` | `[2,1225 ; 2,1275]` | `0,005` | `0,00650` (`0,00567`) | `839 203` / `419 602` | `0.1411632` | `+1.5734042e-7` | `ca70f3202a8c867a…` | `60,2 s + 38,5 s` | — |
| **`cuprite` (plus basse)** | **`[2,0995 ; 2,1005]`** | `0,001` | `0,00159` (`0,00129`) | **`3 586 971` / `1 793 486`** | `0.1630812` | **`+3.7244721e-7`** | `7d4659f2d75cfbb4…` | `249,0 s + 182,7 s` | — |
| `perovA` (`2,5009` / `2,45`) | `[2,2975 ; 2,3025]` | `0,005` | `0,04552` (`0,04051`) | `365 043` / `182 522` | `0.5963613` | `+4.2645277e-6` | `cce523fb878b5912…` | `57,2 s + 35,6 s` | **3/3 PASS** |
| **`perovA` (plus basse)** | **`[2,2745 ; 2,2755]`** | `0,001` | `0,00976` (`0,00858`) | **`632 135` / `316 068`** | `0.6339986` | **`+1.6479335e-5`** | `69f3ef3735bb1a09…` | `97,4 s + 64,0 s` | — |
| `perovO` (`2,0638` / `2,01`) | `[1,9775 ; 1,9825]` | `0,005` | `0,08589` (`0,07655`) | `187 211` / `93 606` | `2.395506` | `+6.0487129e-5` | `7848779890f53fb3…` | `31,6 s + 24,0 s` | — |
| **`perovO` (plus basse)** | **`[1,9695 ; 1,9705]`** | `0,001` | `0,01815` (`0,01607`) | **`301 403` / `150 702`** | `2.492787` | **`+8.7274845e-5`** | `ef6864da88b8830b…` | `50,4 s + 38,1 s` | — |
| **`perovB` (plus basse)** | **`[1,9375 ; 1,9425]`** | `0,005` | `0,14826` (`0,13224`) | **`351 227` / `175 614`** | `4.406869` | **`+5.0730835e-5`** | `9a03448aacb24180…` | `48,8 s + 36,3 s` | — |

**Frontières de budget observées (non certifiées dans les budgets courts ci-dessous) :**
- `cuprite [2,0975 ; 2,1025]` (`w = 0,005`, `pad = 0,00741`) : `TIMEOUT > 200 s` (n'implique pas qu'elle soit impossible à budget `2e7`).
- `perovA [2,2495 ; 2,2505]` (`w = 0,001`) : `TIMEOUT > 200 s`.
- `perovO [1,9595 ; 1,9605]` (`w = 0,001`) : `TIMEOUT > 120 s`.
- `perovB [1,9245 ; 1,9255]` (`w = 0,001`) : `TIMEOUT > 120 s`.

---

## Ce que ce rapport ne montre pas

1. **Bandes isolées, pas des demi-plans :** chaque ligne certifie une bande $[s_1, s_2]$ isolée de largeur `0,001` ou `0,005`, et non tout le demi-plan jusqu'à la dominance (ce qui nécessiterait un pavage contigu complet de bandes).
2. **Certificats JSON non versionnés :** conformément au dépôt, les fichiers JSON de certificats sont supprimés après hachage SHA-256 et vérification ; ils sont reproductibles de façon déterministe par les commandes archivées.
3. **Les bornes basses ci-dessus dépendent du budget :** une bande notée `TIMEOUT > 120 s` ou `> 200 s` n'exclut pas une certification avec un plafond de nœuds plus élevé (jusqu'à `2e7`) ou un temps supérieur.

---

*Vérification croisée V3 (Priorité 2.2 — F47) réalisée par Antigravity / Gemini (Google) sur Linux devbox (4 vCPUs, 15 GiB RAM, exécution séquentielle `nice -n 19`) le 2026-12-23, assistance IA déclarée. Aucun palier promu.*
