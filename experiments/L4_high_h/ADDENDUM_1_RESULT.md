# L4, addendum 1 — résultat du second balayage (10⁶ à 10⁷), 27 déc. 2026

Rédigé avec l'assistance d'une IA (Claude). Aucun palier posé. Calcul flottant (palier X proposé) : rien n'est certifié ici.

## Verdict de la prédiction figée L4-c

Prédiction : au moins un zéro certifié à droite du zéro réel pour h = 14 ; aucun pour h ≥ 16.

**MANQUÉE.** Le balayage ne voit aucun tour perdu pour h = 14 entre 10⁶ et 10⁷ (somme des tours sur les 18 tranches :
−0,0677). La seconde moitié de la prédiction est tenue (aucun tour perdu pour h = 16, 18, 22, 25, 30, 46), mais la
prédiction était une conjonction : elle est manquée.

Selon la règle écrite dans l'addendum, la conclusion pour h ≥ 14 est « non tranché jusqu'à 10⁷ », pas « pas de zéro ».

## Nombres (copiés de `out/night_summary.txt`, lui-même produit à partir des 18 fichiers de tranche)

| h | somme des tours sur ]10⁶ ; 10⁷] | arrondi |
|---|---|---|
| 10 | −286942,2379 | −286942 |
| 12 | −1101,1155 | −1101 |
| 13 | −23,0869 | −23 |
| 14 | −0,0677 | 0 |
| 16 | −0,0448 | 0 |
| 18 … 46 | entre −0,0318 et −0,0040 | 0 |

Un tour perdu le long de la droite d'abscisse du zéro réel correspond à un zéro complexe à droite (principe de
l'argument, en flottant, pas 0,04). Les tours par tranche ne sont pas entiers parce qu'une tranche n'est pas un contour fermé.

## Limites

- Flottant, sans certificat : aucun des zéros comptés ici pour h = 10, 12, 13 n'est certifié (les trois zéros certifiés
  de `RESULT.md` sont sous 10⁶).
- Un pas de 0,04 peut manquer un tour si G varie vite ; le contrôle du premier tour (accord avec les zéros certifiés)
  n'a pas été refait à ces hauteurs.
- Vérification par une autre famille de modèles : due.
