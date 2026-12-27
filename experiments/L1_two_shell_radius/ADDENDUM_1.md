# ADDENDUM 1 à PREREG L1 — 27 déc. 2026, après le premier passage (interrompu avant le calcul sur les objets)

Rédigé avec l'assistance d'une IA. Le PREREG n'est pas modifié. Sortie du premier passage conservée :
`out/l1_run1_failed.txt`, `out/l1_run1_failed.err`. **Aucune grandeur des 21 objets n'avait été calculée ni vue.**

1. **T2 a échoué tel qu'écrit** : le témoin négatif donne q = 3⁻² = 0,111, donc 8q = 0,89 < 1, alors que le PREREG
   demandait 8q ≥ 1. Erreur de conception du producteur (calcul de tête non fait). Le verdict « échoué » reste.
   Remplaçant défini après coup, donc plus faible : **T2′** = la même série doit sortir « non satisfaite »
   (par 8q ≥ 1 ou par Q ≥ 1) ; et **T2″** = série a(n) = 4 pour 3 ≤ n ≤ 50, qui doit donner 8q ≥ 1 (q = 4/9).
2. **T3 a planté** (dépassement de capacité dans une assertion du script, quand l₂ − l₁ est très petit). Défaut du
   script de contrôle, pas du théorème. Correction : on compare ‖P(z)‖ / (|a| e^(−l₁(Re c + r))) à la borne, calculé
   comme e^(−l₁(Re z − Re c − r)) · |1 + (b/a) e^(−(l₂−l₁) z)|, sans passer par la factorisation du lemme ; même graine,
   mêmes lois de tirage.
3. Rien d'autre ne change : objets, paires, grandeurs, prédiction L1.
