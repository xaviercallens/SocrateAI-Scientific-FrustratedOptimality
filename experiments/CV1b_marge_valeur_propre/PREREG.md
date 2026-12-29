# CV1b — contrôle des graphes avec marge sur la valeur propre (pré-enregistrement)

Rédigé avec l'assistance d'une IA (Claude). Palier X. Aucun palier posé.

## Pourquoi
La relecture de seconde famille de CV1 (voir `../CV1_certificats_duaux/README.md`) a relevé que le
contrôle des graphes n'avait pas de marge sur la valeur propre du certificat. Près de la frontière, l'écart
du SDP est quadratique dans cette marge et peut passer sous la tolérance du solveur. CV1b refait ce
contrôle avec la marge, sur un nouveau tirage. CV1 n'est pas modifié.

## Protocole (figé avant tout calcul)
- Graine 20261230. Même loi de poids que CV1 (modules log-uniformes dans [0,2 ; 5], signes au hasard),
  **hors** des familles WP5 (aucun ±J Erdős–Rényi, aucun J gaussien).
- Graphes : n = 4..9, 60 tirages par n, densité uniforme dans [0,35 ; 0,9], au moins n arêtes.
  Optimum discret exhaustif ; SDP par SCS (eps 1e-10), fonctions reprises de `check_certificats.py`.
- Cycles frustrés : longueurs 3..10, 40 tirages par longueur.
- **Marge.** Pour chaque instance, μ = max sur les optima discrets x de m(x), où m(x) = λ_min(Z_x) si
  λ_min(Z_x) < −10⁻⁸, sinon λ₂(Z_x). L'instance est **mise de côté** si |μ| < 10⁻⁴, ou si l'écart relatif
  du SDP est dans (10⁻⁸, 10⁻⁶) comme dans CV1. Les deux comptes sont publiés.
- Classement : SDP exact ⟺ écart relatif ≤ 10⁻⁸.

## Prédictions
- P1 : 0 désaccord entre « SDP exact » et « L_viol ⪯ L_sat en un optimum » sur les graphes gardés.
- P2 : la borne nécessaire max w_e R_sat(e) ≤ 1 tient en tout optimum de chaque instance exacte.
- P3 : la borne suffisante Σ w_e R_sat(e) ≤ 1 n'est jamais vraie sur une instance inexacte, et elle est
  vraie au moins une fois.
- P4 : 0 désaccord à trois (SDP, certificat, critère en série) sur les cycles gardés.
- P5 (témoin négatif littéral) : le critère faux a·Σ_{j≠min} w_j ≤ 1 (avec a = w_min) est en désaccord
  avec le SDP sur au moins 10 % des cycles gardés.
- P6 (non-vacuité) : au moins 20 instances exactes et 20 inexactes, parmi les graphes comme parmi les cycles.

Un échec s'écrit tel quel dans `RESULT.md` ; une correction serait un nouveau tour.
