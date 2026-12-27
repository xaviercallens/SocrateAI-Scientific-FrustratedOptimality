# N2 — rejeu dans le dépôt (Claude Code, rejoueur, 26 déc. 2026)

Rédigé avec l'assistance d'une IA. Rôle : rejouer, pas corriger les verdicts. Aucun palier. V2 (agy) due.

## Rejeu
`n2.py` (50 s de calcul, dont la table de τ) puis `n2_nonvac.py` (2 min), python-flint 0.9.0 et numpy 2.5.5 :
`RESULT_N2.json` et `RESULT_N2_nonvac.json` **identiques octet pour octet** aux fichiers fournis. Durées annoncées
dans le RESULT : 4 s et 30 s ; durées mesurées ici plus longues, sans effet sur les nombres.
Dépendance non déclarée : `n2_nonvac.py` demande numpy en plus de python-flint.

## Confrontation au chiffre exact de F2
Le dépôt donne 13,4110697057 (`experiments/F1_leech_zeros/dominance_output.txt`) et 13,411069705661
(`experiments/F3_generic_prediction/primitive_dominance_output.txt`) ; la borne certifiée arrondie est 13,412
(`certify_dominance.py`, LL.md). Le lot donne l'encadrement [13,411069705660339 ; 13,411069705661248] : **accord**
sur tous les chiffres communs.

## Écart signalé : ce lot recoupe un tour existant (règle 0.1 de la consigne)
`experiments/F21_niemeier/RESULT.md` (partie B) contient déjà, pour les mêmes 19 valeurs de h, un demi-plan sans zéro
certifié U(h), obtenu par le meilleur de deux critères. **N2 est donc une contre-vérification de F21, pas un tour neuf.**

| h | σ_dom de N2 | U(h) de F21 | critère de F21 | lecture |
|---|---|---|---|---|
| 0 | 13,411070 | 13,412 | i0 | accord |
| 2 | 13,177901 | 12,582 | ii | F21 est meilleur de 0,596 |
| 3 | 12,892685 | 12,199 | ii | F21 est meilleur de 0,694 |
| 4 | 12,722002 | 12,008 | ii | F21 est meilleur de 0,714 |
| 5 | 12,607319 | 12,226 | ii | F21 est meilleur de 0,381 |
| 6 | 12,524603 | 12,525 | i | accord (arrondi par excès) |
| 7 | 12,461979 | 12,462 | i | accord |
| 8 | 12,412854 | 12,413 | i | accord |
| 9 à 46 (11 valeurs) | 12,373256 … 12,082562 | 12,374 … 12,083 | i | accord sur les 11 |

Conséquences, que je signale sans toucher aux verdicts du lot :
1. Pour h ≥ 6 (14 valeurs) et h = 0, N2 retrouve F21 indépendamment : c'est une confirmation.
2. Pour h = 2 à 5, la borne de N2 est le critère (i) seul ; F21 a une borne certifiée bien plus basse (critère ii).
   Le verdict « **N2-c FAUSSE** » (σ_dom(2) = 13,178 > 12,95) est exact pour la quantité définie dans le PREREG
   (dominance du premier terme), mais la phrase de lecture « son voisin 24A₁ est à 0,23, pas à 0,4 » ne vaut que pour
   ce critère : avec les demi-plans certifiés de F21, l'écart entre Leech (13,412) et 24A₁ (12,582) est 0,83.
3. « N2-b strictement décroissante » vaut pour σ_dom ; U(h) de F21 n'est pas monotone (12,008 à h = 4, 12,525 à h = 6).
4. Non-vacuité : le zéro 12,366224 + 14,008193 i trouvé pour h = 2 (t ≤ 200) est à gauche du zéro déjà certifié dans
   F21 pour h = 2 : 12,436035 + 1083,4179 i (bord gauche certifié 12,4350, t ≤ 1500).
5. Le RESULT cite « Leech a un zéro certifié en Re s = 12,926 (F8) » : le dépôt dit plus, F8 encadre le supremum
   lui-même (`experiments/F8_decisive/A3_leech_sup/CERTIFICATE.md` : 12,926341700473371…, existence et exclusion).

## Conséquence pour N3 (à décider par Xav avant de lancer)
F21 (partie A) a déjà cherché, pour chaque h, les zéros de partie réelle > 12,003 jusqu'à t = 1500 : 75 candidats pour
h = 0, 82 pour h = 2, **aucun pour les 17 valeurs h = 3 à 46**. La prédiction N3-a (corrélation de rang sur 18 points)
n'aurait donc que deux points au-dessus de 12,003 ; il faudrait soit descendre la fenêtre sous 12, soit reformuler.
