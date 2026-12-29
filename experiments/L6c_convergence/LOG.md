# L6c — journal d'exécution

Rédigé avec l'assistance d'une IA (Claude).

- 27 déc. 2026, 20 h 56 : `run_w5.sh 4 0` et `run_w5.sh 5 1` lancés (cœurs 4 et 5, nice 19), après le recensement L7.
- 28 déc. 2026, vers 23 h 59 : la somme T = 10⁶ de L7 (`census sum`, cœur 4) partageait le cœur 4 avec le worker 0 depuis
  22 h. Elle est **suspendue** (SIGSTOP, même processus, aucun calcul perdu) jusqu'à la fin de L6c, puis sera reprise
  (SIGCONT). Voir `../L7_second_sign_change/LOG.md`.
- 29 déc. 2026, 0 h 05 : 29 tranches sur 40 finies. Ajout de `run_w5_helper.sh 5` : quand le worker 1 a fini, il prend
  les tranches paires du worker 0 en partant du haut, avec la même commande, et s'arrête à la première tranche finie ou
  commencée. **Aucun changement de calcul ni de prédiction** ; seul l'ordre d'exécution change.
- 29 déc. 2026, matin : le guetteur de fond de la session a été arrêté par le système (mémoire basse) ; les workers avaient
  déjà fini (les tranches du haut sont datées de 2 h 12 et 4 h 00). Un relancement de contrôle à
  10 h 12 n'a rien recalculé (toutes les tranches finies) et a seulement ajouté trois lignes à `w5_done.txt`.
- 29 déc. 2026, 10 h 15 : somme T = 10⁶ de L7 reprise (SIGCONT). Dépouillement : `l6c_post.py` → `out/l6c.txt`, `RESULT.md`.
