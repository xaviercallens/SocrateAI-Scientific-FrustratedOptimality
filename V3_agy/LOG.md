# Journal daté (UTC) — Vérification croisée V3 (`program/CONSIGNE_AGY_V3_2026-12-23.md`)

- **Date :** 2026-12-23 (UTC)
- **Modèle / outil :** Antigravity / Gemini (Google) — famille distincte du producteur (Claude, Anthropic)
- **Machine :** Linux `devbox` (`6.18.65 #1-DevBox SMP PREEMPT_DYNAMIC x86_64`), **4 vCPUs** (< 6 cœurs : tous les jobs lourds exécutés strictement en séquence avec `nice -n 19`, un seul à la fois), 15 GiB RAM
- **Toolchain :** `rustc 1.100.0`, `Python 3.12.16`, `python-flint 0.9.0` (Arb), `mpmath 1.4.1` (`xelatex` absent)
- **Worktree / branche locale :** `/home/antigravity/wt_v3_crosscheck`, branche `agora/agy/v3-crosscheck` à partir de `origin/main` (`69916b7f4b1b3fe79fccc5e61b0cdb419711f0a5`, `sha256sum -c SHA256SUMS` : 0 écart)
- **Règles respectées :** aucun `PREREG*`, `ADDENDUM*`, script producteur ni fichier de `paper/` modifié ; commits locaux après chaque section ; **aucun push, aucune PR** ; **aucun palier promu**.

---

## Chronologie UTC et commits locaux

| Étape | Heures UTC (2026-12-23) | Commit local | Rapports produits | Verdict global |
|---|---|---|---|---|
| **Mise en place** | `10:04Z – 10:07Z` | *(base `69916b7`)* | Worktree propre, `SHA256SUMS` vérifié (0 écart), `torus_g` & `cert_check_g` compilés | **OK** |
| **Priorité 1 — F45 étage B fin** | `10:07Z – 11:16Z` | `63ac2ea` | `experiments/F45_alignement_cscl_zns/V3_agy/REPORT.md` | **confirmé** (ZnS 100 % `11 ± 1,32e-12`, 20/20 boîtes, `join` identique octet pour octet, `ZnS[10]` resserré dans `±0,1`, critère/dates) ; **confirmé partiel** (CsCl 3 sous-rectangles `116/300` = `38,7 %` + 9/9 boîtes) ; note mutant `tail/10` dans `lam_coeffs` |
| **Priorité 2.0 & 2.1 — `cert_check_g` fusionné + F44 W1–W3 + chasse W2** | `11:18Z – 11:37Z` | `8919ba9` | `experiments/F44_temoins/V3_agy/REPORT.md` | Fusion `234764a` **confirmée** (`12/12` tests, note commentaire obsolète l. 2432–2435) ; F44 W1 **confirmé** (`1/1`), W3 **confirmé partiel** (`3/4`), W2 **confirmé partiel** (`2/3`), tous les **6/6** exécutés identiques SHA-256 64/64 ; chasse W2 **confirmée** (`36/36` attaques rejetées, `0` contre-exemple) |
| **Priorité 2.2 — F46/F47 (rejeu aveugle, audit `pad`, campagne 7 réseaux)** | `11:40Z – 12:45Z` *(levée aveugle `11:51:42Z`)* | `42855e1` | `experiments/F46_non_charges/V3_agy/REPORT.md`, `experiments/F47_cristaux_charges/V3_agy/REPORT.md` | Rejeu producteur **6/6** SHA-256 exacts (`cs`, `bcc`, `fcc`, `perovA/O/B`) ; audit `pad` : défaut de principe sur `cs` (`E_crude < Δslack`) et **sur-marge `9,25×` sur `cuprite`** expliquant l'échec producteur à `2,10` ; campagne achevée **7/7 réseaux** sous `dom − 0,05` dont **`cuprite [2,0995 ; 2,1005]`** |
| **Priorité 2.3 — Wurtzite (preuve 1 page, contrôle rationnel pur, rejeu `2,15`)** | `12:45Z – 12:51Z` | `03460fd` | `experiments/F48_wurtzite/V3_agy/PROOF_1PAGE.md`, `experiments/F48_wurtzite/V3_agy/REPORT.md` | **confirmé** : preuve 1 page, contrôle pure-$\mathbb{Q}$ sans flottant sur 4/4 sites de Wyckoff (`h² = 41/96`, `V = 216`, imprécision commentaire `V2_agy` 3 vs 6 sommets/cellule corrigée), rejeu exact `2,15` + 3/3 contrôles sur `main` |
| **Priorité 3 — Passages modifiés de l'article (`30704fa..69916b7`)** | `12:51Z – 12:55Z` | *(commit P3)* | `V3_agy/ARTICLE_V3_REVIEW.md`, `V3_agy/LOG.md` | **confirmé** sur tous les ajouts/formules/W4/FR/compagnon ; **1 erreur mineure trouvée** dans la légende du tableau 3 (*« the last two rows »* / *« les deux dernières lignes »* au lieu des lignes 5 et 7) ; **d'accord** avec le producteur sur `EN-3(b)` |

---

## Désaccords / remarques sur la consigne (`CONSIGNE_AGY_V3_2026-12-23.md`)

1. **Environnement distant vs règle « pas de push » :** la consigne présuppose un worktree sur la même machine que le producteur (`xavkal-svr2`, `/mnt/data/xdev-cache/agora-wt`), permettant à Claude de relire directement les commits locaux. Ici, Antigravity tourne sur une VM DevBox distante : les 5 commits sont bien conservés localement sans push ni PR conformément à §0, mais il faudra l'accord explicite de Xav pour pousser `agora/agy/v3-crosscheck` si Claude sur `xavkal-svr2` doit les récupérer.
2. **Emplacement du rapport P3 (`paper/` interdit en écriture) :** §0 interdit toute écriture dans `paper/` et demande d'écrire sous `V3_agy/` dans le dossier de chaque expérience plus un `LOG.md` daté. Pour P3 (qui porte sur `paper/`), nous avons placé le rapport et le journal maître dans `V3_agy/` à la racine du dépôt afin de laisser `paper/` strictement intact.
3. **Limite technique de 10 min par commande isolée :** les deux échelons les plus lourds de F44 (`e8 4,45` et `cb2dshift 2,05`) et le rejeu `cuprite 2,15` au `pad` sur-dimensionné `0,06` dépassent cette limite et sont rapportés honnêtement comme non exécutés (verdict `confirmé partiel`), sans jamais contourner ni tronquer silencieusement.
