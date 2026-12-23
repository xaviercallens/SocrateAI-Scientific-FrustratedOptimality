# Vérification croisée V3 — Priorité 2.0 & 2.1 : `cert_check_g.rs` fusionné et F44 W1–W3 (dont chasse au contre-exemple W2)

- **Consigne :** `program/CONSIGNE_AGY_V3_2026-12-23.md` (§2 préambule et §2.1)
- **Commit de base (`origin/main`) :** `69916b7f4b1b3fe79fccc5e61b0cdb419711f0a5`
- **Branche locale isolée :** `agora/agy/v3-crosscheck` (worktree `/home/antigravity/wt_v3_crosscheck`, aucun push, aucune PR)
- **PREREG de référence (non modifié) :** `experiments/F44_temoins/PREREG.md` (`prereg/F44`, `sha256 = de095f7c58058bd30e5890cb545ccce0ba0f40375f98007e1895a9877d1d36c9`)
- **Date UTC :** `2026-12-23` (`11:18:39Z` – `11:36:56Z`)
- **Vérificateur & machine :** Antigravity / Gemini (Google), Linux 6.18.65 x86_64, **4 vCPUs** (< 6 cœurs : exécution strictement séquentielle, un seul job lourd à la fois, sous `nice -n 19`), 15 GiB RAM, `rustc 1.100.0`, `Python 3.12.16`.
- **Politique de paliers :** **Aucun palier promu** par cet agent (seul Xav décide).

---

## Tableau de verdicts

| Composant vérifié | Verdict | Portion couverte | Durée | Commit de référence | SHA-256 du journal brut |
|---|---|---|---:|---|---|
| Fusion `cert_check_g.rs` (`234764a`) + `cargo test` | **confirmé** *(note mineure : commentaire obsolète l. 2432–2435)* | 100 % du diff + 12/12 tests unitaires | `0,78 s` | `69916b7` (`234764a`) | `00_merge_and_cargo_test.log` *(voir `SHA256SUMS`)* |
| F44 W1 (`cb2d` à `1,50`) | **confirmé** | 1/1 échelon certifié (`[1,4975 ; 1,5025]`) | `6,3 s` | `69916b7` | `01_f44_w123_and_w2_hunt.log` |
| F44 W3 (`e8` à `4,60`, `4,55`, `4,50`, `4,45`) | **confirmé partiel** | **3/4 échelons** (`4,60`, `4,55`, `4,50`) identiques octet pour octet ; `4,45` (`5,59M` nœuds, ~14 min estimées) non exécuté (> limite 10 min/commande) | `301,8 s` | `69916b7` | `01_f44_w123_and_w2_hunt.log` & `03_f44_e8_450.log` |
| F44 W2 (`cb2dshift` à `2,15`, `2,10`, `2,05`) | **confirmé partiel** | **2/3 échelons** (`2,15`, `2,10`) identiques octet pour octet ; `2,05` (`14,36M` nœuds, ~20 min estimées) non exécuté (> limite 10 min/commande) | `0,6 s` | `69916b7` | `01_f44_w123_and_w2_hunt.log` |
| Test de solidité W2 — chasse active au contre-exemple ($\sigma = 2$) | **confirmé** *(0 contre-exemple trouvé)* | 7 recherches adverses ($\sigma \in [2,000 ; 2,050]$, `pad` `0..0,03`) + **36/36** attaques de bandes contenant $\sigma = 2$ (largeurs `0,15` à `10^{-6}`, dont `[1,99 ; 2,01]` et `[2,000 ; 2,005]`) | `178 s` | `69916b7` | `02_f44_w2_counterexample_hunt.log` |

---

## 1. Audit de la fusion `234764a` de `rust/frustopt/src/bin/cert_check_g.rs`

- **Empreintes vérifiées (`00_merge_and_cargo_test.log`) :**
  - `rust/frustopt/src/bin/cert_check_g.rs` : `da0a570917c30f46a2e3535949b9c5c2c3aaa07645aeea0b5d2de6a52fd6bed5`
  - `rust/frustopt/src/bin/torus_g.rs` : `c5e2bc36ca8ae55616281bca2f04caf763eb2bdc6f220ac0a17587db024759da`
- **Relecture du diff de fusion (`git show 234764a -- rust/frustopt/src/bin/cert_check_g.rs`) :**
  1. Les deux conflits résolus à la main (ligne d'usage et tableau `cases` de `tails_exceed_direct_sums_and_c2_lower_bounds`) conservent bien le durcissement C2 découplé d'agy (`c2_qmax`, test unitaire `c2_qmax_independent_of_material_helper`), le matériau `Wurtzite` (avec son test `wurtzite_coefficients_and_c2_guard`), et les seuils `n_cut = 2000, n_big = 20000` du producteur pour les 7 matériaux F46/F47.
  2. **Compilation & tests unitaires :** `cargo test --release --bin cert_check_g` passe **12/12 tests** en `0,78 s` (`00_merge_and_cargo_test.log`).
  3. **Note mineure (commentaire obsolète, sans impact sur l'exécution) :** aux lignes 2432–2435 de `cert_check_g.rs`, le commentaire issu de la branche producteur affirme encore :
     > *"this test is the ONLY automated guard on q_max (it multiplies both sides of the C2 control, so C2 cancels it and cannot see it, and only the direct-sum leg below can)."*
     Après la fusion avec le contrôle C2 découplé (`c2_qmax`), ce commentaire est devenu **obsolète** (C2 rejette désormais aussi le mutant `q_max = 1` avec `rc = 2`, comme le mentionne le message de commit `234764a`). Ce n'est pas un défaut de calcul, mais une inexactitude documentaire à nettoyer ultérieurement.

---

## 2. Ordre aveugle et rejeu des certificats F44 W1–W3 (`E123/`)

### Chronologie UTC
1. **`11:18:39Z – 11:28:39Z`** : régénération aveugle (`torus_g` puis `cert_check_g` sur `main` `69916b7`, en répertoire temporaire propre sous `/tmp/`, zéro fichier réutilisé) dans `01_f44_w123_and_w2_hunt.log`.
2. **`11:29:16Z – 11:32:14Z`** : chasse active au contre-exemple W2 (`02_f44_w2_counterexample_hunt.log`).
3. **`11:32:44Z – 11:36:21Z`** : régénération et vérification dédiées d'`e8 4,50` (`03_f44_e8_450.log`, `125 s` de recherche + `92 s` de contrôle).
4. **Comparaison ouverte après calcul (`11:34:22Z` / `11:36:41Z`)** contre `experiments/F44_temoins/E123/certs_sha256.txt` et `experiments/F44_temoins/E123/w123_output.txt`.

### Comparaison ligne à ligne (nos chiffres vs producteur `E123/`)

| Échelon (largeur `0,005`) | `pad` | Nos feuilles (`1er` / `2e`) | Notre `slack` (`Iv`) | Notre pire borne inf. (`Iv`) | Notre SHA-256 du certificat | SHA-256 `E123/certs_sha256.txt` | Temps (rech. + vérif.) | Accord |
|---|---:|---:|---:|---:|---|---|---:|:---:|
| `cb2d` `[1,4975 ; 1,5025]` | `0,05` | `37 560` (`33 336` / `4 224`) | `0.9445397 ± 5.63e-13` | `+2.1262311e-4 ± 7.36e-13` | `9b708af827459b30ebadcf7f9771f78529f62f81369fc7b06dda79f72b62dce1` | **identique (64/64 hex)** | `4,2 s + 2,1 s` | **EXACT** |
| `e8` `[4,5975 ; 4,6025]` | `0,25` | `53 272` (`20 344` / `32 928`) | `1.819757 ± 2.15e-12` | `+2.3981738e-3 ± 3.97e-12` | `a8ae97fb22fdb0c2df1db09057a2217c5e354a4736c21c18ab9e3f3e86a484e8` | **identique (64/64 hex)** | `16,4 s + 10,3 s` | **EXACT** |
| `e8` `[4,5475 ; 4,5525]` | `0,25` | `111 216` (`28 528` / `82 688`) | `2.428486 ± 3.91e-12` | `+2.4926312e-4 ± 6.45e-12` | `d144ed1a8b7edecbeafc58b8d30a970d31d1414d838b224bfb581169ad0e81b9` | **identique (64/64 hex)** | `33,9 s + 24,2 s` | **EXACT** |
| `e8` `[4,4975 ; 4,5025]` | `0,25` | `396 416` (`40 546` / `355 870`) | `3.282653 ± 4.29e-12` | `+1.9217508e-4 ± 7.09e-12` | `eaa7fbd8c8e5f0416ac7bb4a000d788ae90c7cd627ea2f46273e5294134ff75e` | **identique (64/64 hex)** | `125 s + 92 s` | **EXACT** |
| `e8` `[4,4475 ; 4,4525]` | `0,25` | *non exécuté* (`5 594 331` nœuds annoncés) | — | — | *non exécuté* | `12b37ca4…` | estimé `~14 min` | **non exécuté** |
| `cb2dshift` `[2,1475 ; 2,1525]` | `0,03` | `660` (`468` / `192`) | `0.08899424 ± 7.04e-14` | `+8.8012281e-3 ± 1.90e-13` | `038002444e73c5e5b4f90661d6d356666b0c544730b2d28ecd3ff66b6618490b` | **identique (64/64 hex)** | `0,1 s + 0,1 s` | **EXACT** |
| `cb2dshift` `[2,0975 ; 2,1025]` | `0,03` | `1 680` (`176` / `1 504`) | `0.1072834 ± 7.07e-14` | `+1.8808991e-2 ± 2.08e-13` | `9273d117981cfd3396a4dbb286f9239f6ebef33cd525f2bc5d4c9fbea13df125` | **identique (64/64 hex)** | `0,2 s + 0,2 s` | **EXACT** |
| `cb2dshift` `[2,0475 ; 2,0525]` | `0,03` | *non exécuté* (`14 362 251` nœuds annoncés) | — | — | *non exécuté* | `5fafe61b…` | estimé `~20 min` | **non exécuté** |

**Constat :** sur les **6 échelons exécutés** (6/8), la régénération indépendante sur une autre machine reproduit non seulement les verdicts, les `slack` et les pires bornes inférieures à tous les chiffres imprimés, mais **les 64 caractères hexadécimaux SHA-256 des arbres JSON octet pour octet**. Les deux échelons les plus lourds (`e8 4,45` et `cb2dshift 2,05`) dépassent la limite technique de 10 minutes par commande isolée dans cet environnement et sont rapportés honnêtement comme non exécutés (`confirmé partiel`).

---

## 3. Chasse active au contre-exemple sur la solidité de W2 (`cb2dshift`, zéros sur $\Re s = 2$)

La série W2 ($Z_{\mathrm{cb2dshift}}(s) = (1 - 2^{2-s})\cdot 4\zeta(s)\beta(s)$) s'annule exactement en $s_k = 2 + i k T_2$ ($k \in \mathbb{Z} \setminus \{0\}$, $T_2 = 2\pi/\ln 2$). Une certification d'une bande contenant $\sigma = 2$ prouverait que la chaîne de contrôle est **fausse (non saine)**.

### Campagne d'attaques exécutée (`v3_f44_w2_counterexample_hunt.py`, journal `02_f44_w2_counterexample_hunt.log`)

1. **Attaques du moteur de recherche `torus_g` sur et juste au-dessus de $\sigma = 2$ :**
   - 7 recherches lancées à $\sigma \in \{2{,}0000\ (\text{pad } 0;\ 10^{-4};\ 0{,}03),\ 2{,}0010,\ 2{,}0050,\ 2{,}0200,\ 2{,}0500\}$ (cap `2e7`, budget `25 s` par sonde) : **0 certificat produit** (aucun `CERT_NO_ZERO`).
   - 4 certificats valides générés au-dessus de $\sigma = 2$ : `s=2,0700 pad=0,0` (`8 923` nœuds), `s=2,1000 pad=0,0` (`1 983` nœuds), `s=2,1000 pad=0,03` (`3 359` nœuds), `s=2,1500 pad=0,03` (`1 319` nœuds).
2. **36 attaques adverses de `cert_check_g` sur des bandes contenant $\sigma = 2$ (4 certificats $\times$ 9 bandes) :**
   - Bandes testées : `[1,9900 ; 2,0100]`, `[1,9950 ; 2,0050]`, `[1,9990 ; 2,0010]`, `[1,9999 ; 2,0001]`, `[2,0000 ; 2,0050]`, `[2,0000 ; 2,0001]`, `[2,0000 ; 2,000001]` (largeur $10^{-6}$ collée au bord droit de $\sigma = 2$), `[1,9950 ; 2,0000]` (collée au bord gauche), `[2,0000 ; 2,1500]` (bande très large).
   - **Résultat : `36/36` REJETÉES** (`rc = 1`, `certified = False`), avec des pires bornes inférieures toutes fortement négatives, entre **`-0,3211`** (pour `s2,07_p0` sur `[2,0000 ; 2,000001]`) et **`-0,6398`** (pour `s2,15_p0,03` sur `[2,0000 ; 2,1500]`).
   - **Contrôle positif :** `s2,1500_p0,03` sur sa bande légitime `[2,1475 ; 2,1525]` passe (`rc = 0`).
   - **Contre-exemples trouvés : `0`.**

### Argument analytique de non-existence de contre-exemple
Pour toute bande $[s_1, s_2]$ contenant $\sigma = 2$, le point du tore $\theta^\star \in \mathbb{T}^6$ défini par $\theta^\star_p \equiv -T_2 \ln p \pmod{2\pi}$ réalise exactement la valeur de la série de Dirichlet en $s = 2 + i T_2$ où $Z_{\mathrm{cb2dshift}}(2 + i T_2) = 0$. Dès lors :
$$|Z_S(2, \theta^\star)| = \left|-Z_{\mathrm{NS}}(2, \theta^\star) - Z_{\mathrm{tail}}(2 + i T_2)\right| \le \mathrm{NS}(2) + \mathrm{tail}(2) \le \mathrm{NS}(s_1) + \mathrm{tail}(s_1) \le \mathrm{slack}([s_1, s_2]).$$
Toute partition exacte de $\mathbb{T}^6$ (contrôlée par `C1_complete_tree` : somme de Kraft $= 1$, sans préfixe, arbre complet) contient au moins une feuille $B \ni \theta^\star$. Sur cette feuille, les bornes inférieures rigoureuses $B_1(B)$ et $B_2(B)$ vérifient nécessairement $\max(B_1(B), B_2(B)) \le \min_{\theta \in B} |Z_S(s_m, \theta)| \le |Z_S(s_m, \theta^\star)|$, tandis que la variation de bande $|Z_S(s_m, \theta^\star) - Z_S(2, \theta^\star)| \le E(s_1, s_2)$ est incluse dans `slack`. Par conséquent, $\max(B_1(B), B_2(B)) - \mathrm{slack}([s_1, s_2]) \le 0$ sur au moins une feuille pour **tout** arbre complet, quelle que soit sa finesse ou sa marge `pad` : aucun contre-exemple ne peut passer `cert_check_g` tant que l'arithmétique d'intervalles et la borne de queue restent valides.

---

## Ce que ce rapport ne montre pas

1. **Deux échelons lourds non rejoués :** `e8 [4,4475 ; 4,4525]` (~14 min estimées) et `cb2dshift [2,0475 ; 2,0525]` (~20 min estimées) n'ont pas été relancés jusqu'au bout à cause de la limite de 10 min par commande isolée ; leurs empreintes SHA-256 restent donc non confirmées par ce passage (d'où le verdict `confirmé partiel` pour W3 et W2).
2. **Preuve non formalisée du contrôleur Rust :** l'audit de `cert_check_g.rs` vérifie la fusion `234764a`, les 12 tests unitaires et 36 attaques adverses, mais ne constitue pas une preuve formelle (type Lean 4) de l'absence de bogue d'arrondi dirigé dans `interval.rs`.
3. **Hors périmètre de cette section :** W4 (signes brouillés) et W5 (EpsteinLib) ont déjà fait l'objet de rapports antérieurs et ne sont pas rejoués ici (les citations de W4 dans l'article sont auditées en Priorité 3).

---

*Vérification croisée V3 (Priorité 2.0 & 2.1) réalisée par Antigravity / Gemini (Google) sur Linux devbox (4 vCPUs, 15 GiB RAM, exécution séquentielle `nice -n 19`) le 2026-12-23, assistance IA déclarée. Aucun palier promu.*
