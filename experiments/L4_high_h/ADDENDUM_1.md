# ADDENDUM 1 à L4 — 27 déc. 2026 : second balayage, de 10⁶ à 10⁷

Rédigé avec l'assistance d'une IA. Le PREREG n'est pas modifié. Écrit après le premier résultat (L4-a manquée :
h = 10, 12, 13 tranchés, pas h = 14, 16, 18) et **avant** le second balayage.
Écart au PREREG à signaler : le second balayage y était prévu « si L4-a tient » ; elle ne tient pas. Il est lancé quand
même, comme nouveau tour, parce que la question (existe-t-il un zéro à droite ?) reste entière pour h ≥ 14.
- Fenêtre : t de 10⁶ à 10⁷, pas 0,04 (0,02 au premier tour), en 18 tranches de 5·10⁵, deux cœurs, reprise possible
  (`run_night.sh`). Les événements de h = 10, 12, 13 ne sont pas gardés (déjà tranchés ; ils rempliraient le disque).
- Ce que le premier tour apprend (compte des candidats par million) : environ 22 000 pour h = 10, 43 pour h = 12,
  1 pour h = 13, 0 au-delà. Le rapport d'une hauteur à la suivante est de l'ordre de 40 à 500.
- **Prédiction figée L4-c** : au moins un zéro certifié à droite du zéro réel pour h = 14 ; aucun pour h ≥ 16.
  Échec : pas de zéro pour h = 14, ou un zéro pour un h ≥ 16.
- Si rien n'est trouvé pour un h, la conclusion est « non tranché jusqu'à 10⁷ », pas « pas de zéro ».
