# L6 — résultat : une loi de rareté par le modèle des phases aléatoires (27 déc. 2026)

Rédigé avec l'assistance d'une IA (Claude). Aucun palier posé. Calcul flottant (palier X proposé). Tous les nombres sont
copiés de `out/l6.txt` (produit par `l6_post.py ../L4_high_h/out`) ; `out/l6_forecast_before_night.txt` a été committé
(b90cd2a) avant la lecture des tranches de nuit au-delà de 4,5·10⁶.

## Verdicts des prédictions figées

- **L6-a : MANQUÉE.** h = 10 : les trois comptes sont à un facteur 2 près (rapports attendu/observé 1,775 ; 1,013 ; 1,014).
  h = 12 : total attendu 201,73 pour 43 observés, hors du facteur 3.
- **L6-b : MANQUÉE.** h = 14 sur ]10⁶ ; 10⁷] : attendu 6,22 (intervalle [2, 12]), observé 0. Sur la seule partie non lue
  avant le gel, ]4,5·10⁶ ; 10⁷] : attendu 3,8 (intervalle [1, 8]), observé 0.

## Contrôles

- K1 (Fourier contre un million de tirages, trois rectangles) : PASS, écarts 0,05 % à 0,70 %.
- **K2 (normalisation et bord de grille) : FAIL**, max |1 − p| = 8,4e-06 et bord 2,0e-02. Le bord n'est gros qu'aux
  abscisses ≥ 11,86 (il vaut 1,5e-40 à 11,50 et 4,7e-09 à 11,74), où la densité est sous 1e-7 ; les intégrales c(h) pour
  h ≤ 14 sont portées par les abscisses proches du zéro réel. C'est une lecture du producteur, pas un contrôle :
  K2 reste en échec, et les valeurs pour h ≥ 16 (environ 1,1e-8, les mêmes pour toutes les coupures) sont du bruit.
- K3 (pas de Fourier divisé par 2, quadrature doublée) : PASS, 5,54e-12.
- K4 (mutant sans le facteur |Λ'|²) : PASS, rapports 0,0195 ; 0,0084 ; 0,0071.

## Ce que le tour montre et ne montre pas

- Pour h = 10, avec la coupure P prise au milieu géométrique de la fenêtre, le modèle donne 7219 pour 7125 observés et
  15129 pour 14918. **Cet accord dépend de la coupure** : pour la fenêtre ]4·10⁵ ; 10⁶], l'attendu va de 4,54e+03
  (P = 2·10³) à 2,4e+04 (P = 10⁸). Ce n'est donc pas une loi sans paramètre.
- Pour h = 12, 13, 14 le modèle surestime, quelle que soit la coupure parmi celles calculées (h = 12, fenêtre ]4·10⁵ ; 10⁶] :
  de 54,4 à 147 attendus pour 35 observés).
- Les « observés » sont des candidats ou des tours perdus en flottant, pas des zéros certifiés.
- Aucune recherche de littérature n'a été refaite après le résultat. Rien ici n'est nouveau tant que ce n'est pas fait.

Suite : `../L6c_convergence` (pré-enregistré, étiquette `prereg/L6c`) teste si l'écart se referme quand la fenêtre monte.
Vérification par une autre famille de modèles : due.
