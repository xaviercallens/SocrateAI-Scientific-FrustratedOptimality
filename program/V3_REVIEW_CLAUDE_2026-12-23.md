# Relecture et rejeu, par le producteur, de la vérification croisée V3 d'agy (23 déc. 2026)

- Branche relue : `agora/agy/v3-crosscheck`, 5 commits (`63ac2ea`, `8919ba9`, `42855e1`, `03460fd`, `d1bc55e`) au-dessus de `69916b7`.
- Relecteur : Claude (Anthropic), producteur des résultats vérifiés. Ce document n'est donc **pas** une vérification
  indépendante : il dit seulement si les constats d'agy se reproduisent sur une autre machine avec mes propres commandes.
- Journaux bruts de mes rejeux : `program/v3_review_claude_2026-12-23/`.
- Aucun palier promu. `paper/` non modifié. Les rapports d'agy sont intégrés tels quels.

## 1. Intégrité

- 49 fichiers ajoutés, tous sous un dossier `V3_agy/` ; aucun fichier existant modifié.
- Les six `SHA256SUMS` de dossier sont corrects.
- Le `SHA256SUMS` racine n'avait pas été mis à jour par agy (49 fichiers absents). Il est régénéré dans cette PR.

## 2. Constats rejoués

| Constat d'agy | Mon rejeu | Résultat |
|---|---|---|
| F45 : le mutant `tail = (t1 + t2) / 10` dans `lam_coeffs` survit à `f45b_fine.py selftest` | ligne 109 modifiée dans une copie, `selftest` relancé | **reproduit** : rc 0 (`03_…log`) |
| F45 : banc des constantes (÷10, ×10) et majorant ζ_{Z³}(1,51) | `v3_p1_bounds_and_bench.py` relancé (chemins adaptés) | **reproduit** : 8 mutants attrapés (rc 1 ou 2), 1 survivant, 632,1435436487 < 632,14354365 (`04_…log`) |
| F45 : `ZnS[10]` dans une boîte de demi-côté 0,0005 | certifieur d'agy appelé par un pilote à moi | **reproduit** : indice 1 ± 3,08·10⁻¹⁵, écart ∈ [0,09720 ; 0,09737] (`05_…log`) |
| F44 : commentaire obsolète, `cert_check_g.rs` l. 2432–2435 | lecture du fichier | **exact** : le commentaire dit que ce test est le seul garde de `q_max`, alors que `c2_qmax` est maintenant découplé |
| F46 : la règle « pad ≥ majorant de E » ne suffit pas (cs : 0,0218 < 0,0282) | test direct : cs 2,24 avec pad 0,022, 0,027, 0,029 | **reproduit** : rejeté, rejeté, accepté (`02_…log`) |
| F47 : cuprite `[2,1225 ; 2,1275]` certifiée (pad 0,0065) | recherche + contrôleur relancés | **reproduit** : 839 203 nœuds, 419 602 feuilles, rc 0, même empreinte `ca70f320…` (`01_…log`) |
| F47 : cuprite `[2,0995 ; 2,1005]` certifiée (pad 0,00159) | recherche + contrôleur relancés | **reproduit** : 3 586 971 nœuds, 1 793 486 feuilles, pire borne 3,72·10⁻⁷, rc 0, même empreinte `7d4659f2…` (`01_…log`) |
| F48 : polyèdres de Voronoï exacts, h² = 41/96, volume 216 | `v3_wurtzite_voronoi_exact.py` relancé | **reproduit** : 4/4 sites, 15 sommets dont 3 à 41/96, 6 sites équidistants du centre de cage (`06_…log`) |
| Article : légende du tableau 3, « the last two rows » | lecture de `v2_gemini_2026-12-21/table3_closure/` | **exact** : ce dossier contient F22b, F37e et F39, rien sur Lean ; il fournit les lignes 5 et 7, pas la 8 |

Non rejoué par moi : les recomptages longs d'agy (ZnS complet 30 min, trois sous-rectangles CsCl 28 min), les campagnes
basses des six autres réseaux, la chasse au contre-exemple W2, les contrôles Arb de l'article. Je les prends tels que
ses journaux les donnent.

## 3. Le point principal : la cuprite

Ma conclusion dans `experiments/F46_F47_certify/RESULT.md` (« The 2.10 target is not met ») était fausse, et l'explication
que j'en donnais aussi. À σ = 2,10 la recherche sans marge a une `slack` de 0,1618 et rencontre une valeur de centre de
0,1757 : toute marge supérieure à 0,0139 est donc vouée à l'échec, quel que soit le budget. J'avais essayé 0,10 puis 0,06,
tirées du majorant |a(n)| ≤ 2 r₃(n), très lâche pour la cuprite. Avec la marge calculée par agy (0,00159) la bande est
certifiée. Un addendum daté est ajouté à `RESULT.md` ; le texte d'origine reste.

Réserve qui demeure : la bande à 2,10 a une largeur de 0,001, les six autres 0,005. La bande de largeur 0,005 à 2,10
n'a été poussée au plafond de nœuds par personne.

## 4. Preuve de la wurtzite (`PROOF_1PAGE.md`)

Relue ligne à ligne ; je n'y trouve pas de faute.
- §1 : la forme n = 8(D₁² − D₁D₂ + D₂²) + 3D₃² et la séparation des espèces (n ≡ 0 ou 3 mod 8) sont justes.
- §2 : τ et ρ échangent bien les quatre translatés ; le groupe engendré est transitif ; volume √2/4, soit 216 après homothétie.
- §3 : la majoration par 1/3 + (3/16)²·(8/3) = 41/96 et l'atteinte au point (u_C, 3c/16) sont justes.
- §4 : les deux inégalités de queue découlent de |y − x̃| ≤ h̃ ; l'intégrale et le changement de variable sont justes.

Périmètre « prouvé / supposé » : d'accord avec agy, avec deux précisions.
1. La preuve porte sur la formule mathématique. Que `cert_check_g` calcule cette formule-là n'est établi que par le test
   numérique (queue > borne inférieure > somme directe à deux valeurs de σ), pas par la preuve.
2. Le script annonce « zéro flottant » : c'est vrai pour la géométrie ; deux `math.sqrt` servent seulement à dimensionner
   la boîte de la somme directe.
Ni agy ni moi ne sommes des relecteurs humains ; la preuve reste à lire par un mathématicien.

## 5. Désaccords et remarques sur le travail d'agy

- Aucun désaccord sur le fond.
- Les scripts d'agy contiennent les chemins de sa machine (`/home/antigravity/…`) : ils ne se relancent pas tels quels.
  Je les ai adaptés dans une copie, sans toucher aux fichiers intégrés.
- CsCl (F45) reste « confirmé partiel » : 116 des 300 unités de frontière recomptées indépendamment, plus 9/9 boîtes.
- W3 `e8 4,45` et W2 `cb2dshift 2,05` ne sont pas rejoués par agy (limite de 10 min par commande).
- Le mutant survivant de F45 montre une limite de mon `selftest` : la formule de queue de `lam_coeffs` n'est gardée par
  aucun contrôle automatique. Le recomptage indépendant d'agy la couvre pour ZnS en entier et pour CsCl en partie.

## 6. Points à arbitrer par Xav

1. Cuprite : accepter l'addendum (cible 2,10 atteinte sur une bande de largeur 0,001) ; lancer ou non la bande de largeur 0,005.
2. Légende du tableau 3 (EN l. 441–442, FR l. 487–488) : corriger « the last two rows » ; cela touche `paper/`.
3. F45 : ajouter un contrôle qui attrape le mutant de queue ; finir ou non le recomptage indépendant de CsCl (184 unités).
4. F44 : rejouer `e8 4,45` et `cb2dshift 2,05` par la seconde famille ; corriger le commentaire obsolète du contrôleur
   (cela change l'empreinte du fichier citée dans les rapports).
5. Règle des marges : remplacer dans les scripts la règle « majorant de E » par le calcul de la variation complète de `slack`.
6. Wurtzite : relecture humaine de `PROOF_1PAGE.md`.
7. Rien de F44–F48 n'entre dans l'article sans décision ; aucun palier n'est posé ici.

## 7. Suite du 23 déc. (après fusion de la PR #34) : les cinq points restants

| Point | Ce qui a été fait | Résultat |
|---|---|---|
| 1 bis. Cuprite, bande de largeur 0,005 à 2,10 | recherche (pad 0,00741) + contrôleur | **certifiée** : 7 147 883 nœuds, rc 0 (`experiments/F46_F47_certify/RESULT.md`, addendum 2). Passage du producteur, pas encore rejoué par agy |
| 2. Légende du tableau 3 | corrigée (PR #36, fusionnée) | fait |
| 3 a. F45, mutant de queue | nouveau contrôle `B/test_tail_assembly.py` | la borne de queue dépasse la vraie queue d'un facteur ≥ 47,7 : diviser par 10 laisse une borne valide (ce n'était pas un mutant faux) ; diviser par 100 ou plus est attrapé |
| 3 b. F45, recomptage CsCl restant | code d'agy lancé par moi sur [296, 390] et [390, 480] | 3 + 3 zéros ; total 9 avec les trois sous-rectangles d'agy (`V3_cscl_recount_completion/`) |
| 4 a. F44, `e8 4,45` et `cb2dshift 2,05` | rejoués par agy (`experiments/F44_temoins/V3b_agy/`) | **identiques** : empreintes 64/64, sorties identiques ligne à ligne, rc 0 ; 4 témoins négatifs rejetés. 8/8 échelons F44 rejoués par la seconde famille |
| 4 b. Commentaire obsolète de `cert_check_g.rs` | corrigé (commentaire seul, 12/12 tests) | empreinte du fichier : `da0a5709…` → `c7da8f45…` ; les rapports d'agy citent l'ancienne |
| 5. Règle des marges | `experiments/F46_F47_certify/certify_with_measured_pad.sh` | marge mesurée sur la `slack` du contrôleur ; 3 bandes essayées, 3 certifiées |
| 6. Preuve wurtzite | rien : attend un lecteur humain | ouvert |

Chemins de machine et nom de compte remplacés par `OUT`, `CHECKOUT`, `HOST` et `USER` dans le rapport et les journaux d'agy du dossier `V3b_agy/` ;
rien d'autre n'y est changé. Reste ouvert : rejeu par agy de la bande cuprite large ; relecture humaine. Aucun palier promu.

## 8. Troisième passage d'agy (23 déc., soir) : `experiments/F46_F47_certify/V3c_agy/`

- **Cuprite, bande de largeur 0,005 à 2,10 : confirmée** par la seconde famille (même empreinte, mêmes nombres, rc 0 ; variation de
  `slack` recalculée en Arb ; trois témoins négatifs rejetés).
- **Mon contrôle `test_tail_assembly.py` (version 1) était insuffisant.** agy a construit quatre fautes réelles qu'il laissait passer :
  il s'arrêtait à j = 3 alors que le calcul va jusqu'à j = 24 ; il ne voyait pas la seconde queue ; une faute indépendante de la
  coupure s'annulait entre ses deux appels. Sa phrase « attrapé exactement quand K dépasse la marge » était fausse entre 47,7 et 58,3.
- **Version 2** : chaque borne est comparée à une intégrale directe de ce qui est coupé, pour tout j de 0 à 24. Marges mesurées :
  47,7 pour la première queue, 1,05 pour la seconde (les valeurs d'agy). Table de mutants : ÷10 sur la somme survit (borne encore
  valide), les six autres sont attrapés ; une ligne d'assemblage changée est refusée par le contrôle d'ancre. Cette version 2 n'a
  pas été relue par agy.
- Dans le dossier d'agy, chemins de machine et nom de compte remplacés par `OUT`, `CHECKOUT`, `PYTHON_ARB`, `DATA_DISK`, `HOST`,
  `USER` ; son journal interne (`agy.log`) n'est pas versionné ; rien d'autre n'est changé.

## 9. Quatrième passage d'agy (23 déc., nuit) : `experiments/F45_alignement_cscl_zns/V3d_agy/`

- agy a rejoué la version 2 de `test_tail_assembly.py` à l'identique, confirmé les marges (47,68 et 1,0500 par son propre calcul à
  2000 bits), et montré que ses quatre fautes précédentes étaient bien attrapées.
- **Mais la version 2 restait insuffisante** : huit fautes nouvelles la passaient, dont cinq donnent un encadrement faux dans la fenêtre
  de F45. Cause commune : rien ne comparait le coefficient rendu à une valeur indépendante en un point complexe (partie imaginaire,
  milieu de la boule, borne d'intégration).
- **Version 3** : contrôle D ajouté (référence indépendante à coupure six fois plus grande, en c = σ + 40 i, σ = 1,51 et 2,35, pour
  tout j, sur les parties réelle et imaginaire) ; contrôle B étendu à σ = 2,35 ; contrôles A et B à grande coupure (tmax = 200).
- **Prévision manquée, dite telle quelle** : au premier passage de la version 3, la faute N5 (t1 divisé par Tc1^1,06) survivait alors
  que je l'avais annoncée attrapée. Elle ne devient fausse qu'aux grandes coupures ; les points à tmax = 200 ont été ajoutés après.
- Table finale (16 fautes) : 14 attrapées ; 2 survivent et laissent un résultat valide (somme ÷10 ; boule construite sur t1 seul, tant
  que la coupure de la seconde intégrale garde son plancher). Sortie : `B/test_tail_assembly_output.txt`.
- Remarques d'agy non traitées : la borne du reste au-delà de 6·Tc est écrite sans son facteur polynomial dans la docstring (reste
  négligeable, 5·10⁻⁶³⁰) ; la référence partage les fonctions thêta `G1`, `G2` avec le code testé ; le script `f45b_fine.py` non
  modifié n'a été mis en défaut par aucun de ces passages. La version 3 n'a pas été relue par agy.
- Dans le dossier d'agy, mêmes remplacements de chemins que plus haut ; son journal interne n'est pas versionné.
