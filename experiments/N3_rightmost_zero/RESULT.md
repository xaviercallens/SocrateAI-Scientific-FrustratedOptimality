# RESULT N3 — zéro le plus à droite à hauteur ≤ 1000 pour 18 valeurs de h, et saut h = 7 / h = 8 (26 déc. 2026)

Producteur : Claude Code (rédigé avec l'assistance d'une IA). Protocole : `PREREG.md` (étiquette `prereg/N3`, figé avant
tout calcul) et deux addenda datés. **Aucun palier posé. Vérification par une autre famille due.** Les nombres ci-dessous
sont copiés des fichiers de `out/`.

## Verdicts, avec les critères figés
| Prédiction | Résultat | Verdict | Estimation du producteur avant calcul |
|---|---|---|---|
| **N3-a** : Spearman(h, Re du zéro certifié le plus à droite) ≤ −0,8 sur 18 points | **−0,9876** ; 18 zéros certifiés | **TENUE** | « j'attends un échec, entre −0,6 et +0,3 » : **fausse** |
| **N3-b** : rapport des changements de signe (h = 7)/(h = 8) ≥ 5 sur [1 ; 10⁵] ; échec si h = 8 en a plus de 50 | 3 617 contre 311 : rapport 11,63 ; mais 311 > 50 | **ÉCHEC** (critère d'échec de FD-M6) | « échec, rapport entre 1 et 3 » : verdict juste, rapport faux |

## N3-a : les zéros (`out/verdict.txt`, `out/cert_rightmost.txt`)
Fenêtre : Re s ∈ [11 ; σ_dom(h)], Im s ∈ [1 ; 1000]. « Certifié » : exactement un zéro dans le carré de demi-côté 10⁻³
(principe de l'argument, enveloppes Arb, subdivision adaptative) ; le carré décalé de 0,01 donne 0 tour.
| h | zéros trouvés dans la fenêtre | zéro certifié le plus à droite trouvé | σ_dom(h) (N2) |
|---|---|---|---|
| 2 | 650 | 12,372720461 + 946,944623094 i | 13,177901 |
| 3 | 649 | 11,882939509 + 946,935927457 i | 12,892685 |
| 4 | 649 | 11,502916022 + 822,202753772 i | 12,722002 |
| 5 | 649 | 11,525750109 + 822,299435662 i | 12,607319 |
| 6 | 648 | 11,519233181 + 650,827410624 i | 12,524603 |
| 7 | 648 | 11,505386935 + 650,879465953 i | 12,461979 |
| 8 | 647 | 11,490659539 + 899,023299787 i | 12,412854 |
| 9 | 644 | 11,476275757 + 898,993377213 i | 12,373256 |
| 10 | 641 | 11,461637191 + 898,967993363 i | 12,340639 |
| 12 | 632 | 11,433154898 + 898,927071940 i | 12,290041 |
| 13 | 626 | 11,419619468 + 898,910257703 i | 12,270014 |
| 14 | 622 | 11,406619884 + 898,895285717 i | 12,252584 |
| 16 | 607 | 11,382217859 + 898,869686528 i | 12,223722 |
| 18 | 584 | 11,359807900 + 898,848496144 i | 12,200796 |
| 22 | 537 | 11,320100334 + 898,815156788 i | 12,166663 |
| 25 | 482 | 11,294001142 + 898,795589472 i | 12,147827 |
| 30 | 391 | 11,255937022 + 898,769725065 i | 12,124403 |
| 46 | 183 | 11,163989960 + 898,717300219 i | 12,082562 |
Témoin (h = 0, Leech) : 539 zéros dans la fenêtre, le plus à droite 12,696350754 + 875,011242136 i, certifié : c'est le
zéro déjà connu du dépôt à t ≤ 1000.
- Seules entorses à la décroissance : h = 4 est à gauche de h = 5, 6 et 7 (trois paires sur 153).
- Pour h ≥ 3 tous ces zéros sont **à gauche de 12**, région que ni F21 ni N2 n'avaient explorée ; pour h ≥ 4 ils sont à
  moins de 0,03 à droite, ou à gauche, de la droite Re s = 11,5 (zéros de ζ(s − 11)).
- À partir de h = 8 le zéro retenu est le même « brin » (hauteur 898,7 à 899,0), qui glisse vers la gauche quand h croît.
- Encadrement demandé par la consigne, [zéro certifié ; σ_dom] : large de 0,8 à 1,2. Le dépôt a mieux à droite pour
  h = 2 à 5 (demi-plans U(h) de F21 : 12,582 ; 12,199 ; 12,008 ; 12,226).

## Ce que N3-a ne dit pas
- **Ce n'est pas σ\*.** Ce sont les zéros les plus à droite *trouvés dans la fenêtre*. L'absence d'un zéro plus à droite
  dans la fenêtre repose sur un comptage en flottant (K6a, K6c), pas sur une preuve.
- Rien au-delà de t = 1000 : pour h = 2, F21 a certifié 12,436035 + 1083,4179 i, plus à droite que le zéro ci-dessus.
- Rien à gauche de Re s = 11. Les nombres de zéros décroissants (650 → 183) reflètent ce bord, pas une rareté.
- Famille très classique ; aucune recherche bibliographique faite sur cette régularité : rien n'est présenté comme nouveau.

## N3-b : changements de signe de M_L(x) sur [1 ; 10⁵] (`out/n3b_X100000.txt`), sommes exactes en entiers
h = 2 à 8 : 97 ; 269 ; 1 108 ; 2 357 ; 3 633 ; 3 617 ; **311** ; puis **1** pour chacune des 11 valeurs h ≥ 9 (l'unique
changement est à n = 2).
- La chute a lieu en deux temps : d'un facteur 11,6 entre h = 7 et h = 8, puis complète entre h = 8 et h = 9. Le seuil
  a(1) = 2K ≈ 189,64 est entre a(1) = 168 (h = 7) et 192 (h = 8) ; h = 8, à 1,2 % au-dessus, garde 311 changements.
- Lecture imposée par la consigne **si** N3-b tenait : non applicable, N3-b échoue. Ce qu'on peut écrire : le seuil 2K
  sépare bien deux régimes du signe de M_L, mais pas net au premier cran ; et N3-a montre que la position du zéro le
  plus à droite ne change pas de régime entre h = 7 et h = 8 (11,5054 puis 11,4907). Pas de « miroir ».

## Contrôles
| Contrôle | Résultat |
|---|---|
| K1 (Rust contre Arb, écart relatif < 10⁻⁹ en 12 points) | **ÉCHEC : 11 sur 12** (`out/k1.txt`) ; le point en défaut est sur un zéro de G (écart absolu 2,2·10⁻¹⁴). Voir `ADDENDUM_2.md` |
| K1′ (remplaçant défini **après coup**, écart absolu < 10⁻¹¹ (1 + |G|)) | passe (pire : 8,4·10⁻¹²) ; plus faible qu'un contrôle figé |
| K2 (trois zéros de F21 pour h = 2 retrouvés) | passe |
| K3 (zéro de Leech 12,3840149465 + 23,3299595748 i) | passe |
| K4 (carré décalé : 0 tour) | passe pour les 19 zéros certifiés |
| K5 (mutant τ(2) = +24 : K2 doit échouer) | passe : les trois témoins disparaissent (`out/k5_k2_mutant.txt`) |
| K6 du PREREG | **vide tel qu'écrit** (erreur de conception, `ADDENDUM_1.md`), remplacé avant calcul par K6a-c |
| K6a (mailles de tour 0 ou +1 ; mailles +1 = zéros affinés) | passe pour les 19 h ; aucun zéro non affiné |
| K6b (sauts de phase ≥ π/2) | 576 à 2 060 par h : **ne discrimine pas** (une maille contenant un zéro en produit forcément) ; second défaut de conception, laissé tel quel |
| K6c (pas moitié sur t ≤ 200) | passe : 1 029 zéros, 0 absent, 0 en plus, écart max 1,3·10⁻¹⁰ (`out/k6c_compare.txt`) |
| N3-b : comptes de F22 à X = 200 000 (130 ; 386 ; 1 831 ; 1) | retrouvés exactement ; mutant (signe du terme) : 45 372 au lieu de 3 617 |

## Fichiers
`PREREG.md`, `ADDENDUM_1.md`, `ADDENDUM_2.md`, `n3b.py`, `rust/` (balayeur), `n3_arb.py` (K1 et certification),
`n3_verdict.py`, `out/`. Durées : balayage 39 min (un cœur), certification 4 min, N3-b 1 min.
Rejeu : `cargo build --release` dans `rust/` ; `n3scan scan 0.01 1 1000 > out/scan_full.txt` ;
`n3_arb.py cert out/scan_full.txt` ; `n3_verdict.py out/scan_full.txt` ; `n3b.py 100000`.

## Palier proposé
B pour les 19 certificats et pour les comptes exacts de N3-b ; X pour la complétude et donc pour le rang « le plus à
droite ». **Demande de vérification** : recertifier trois zéros avec un autre code ; recompter les zéros d'une bande par
le principe de l'argument en Arb (au moins h = 4 et h = 5, à droite de 11,50) ; relire les deux addenda.
