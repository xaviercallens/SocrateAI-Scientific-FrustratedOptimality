# ADDENDUM 3 à L1 — 27 déc. 2026 : les 315 hypothèses sont fausses

Rédigé avec l'assistance d'une IA. Le PREREG, les addenda 1 et 2 et le RESULT de L1 ne sont pas modifiés.
L1 classait 307 paires « hors domaine » (non tranchées) et 8 « exclues ». Depuis :
- 296 des 307 (cubique simple non chargé, Leech, 18 séries de Niemeier) : l'hypothèse est fausse parce que la fonction a
  un pôle réel (s = 3/2 ou s = 12) dans le demi-plan demandé. Constat du vérificateur de L1 (`verify_agy/REPORT.md`).
- les 11 restantes (sel gemme chargé) : fausse par le théorème de Bohr (1913) — une série de Dirichlet bornée sur un
  demi-plan y converge uniformément, et l'abscisse de convergence absolue (ici 3/2) dépasse l'abscisse de convergence
  uniforme d'au plus 1/2 ; il faudrait une hauteur d'équilibre > 1, or les 11 sont ≤ 1 (test en entiers). Pari B4 de
  `experiments/L2_four_bets/`, argument relu et accepté par une autre famille de modèles.
- les 8 du domaine : fausses par la moyenne de Bohr (déjà dans L1).
**Bilan : 296 + 11 + 8 = 315 hypothèses fausses sur 315**, pour le théorème du demi-plan
(`twoShell_zeros_on_beat_lattice`) et les 6 premières couches de chaque série. Non couvert : le théorème sur un seul
disque (`twoShell_zero`), et les couches au-delà de la sixième. Aucun palier posé.
