# L7 — journal d'exécution

Rédigé avec l'assistance d'une IA (Claude).

- 27 déc. 2026 : recensements faits ; `l7.py` lancé (cœur 3) ; deux premiers passages ratés (colonne, glob), sorties
  gardées dans `out/l7_first_run_column_error.txt` et `out/l7_second_run_glob_error.txt`.
- 28 déc. 2026, 1 h 45 : somme T = 10⁵ finie (`out/sum_T1e5.txt`) ; somme T = 10⁶ lancée par `l7.py`
  (`census sum`, cœur 4, ε = 5·10⁻⁶, pas ε/5 = 10⁻⁶ en y, 122 531 zéros).
- 28 déc. 2026, 23 h 59 : après 22 h (11 h de CPU, le cœur 4 étant partagé avec L6c), cette somme est **suspendue**
  (SIGSTOP, PID du processus `census sum`) jusqu'à la fin de L6c, puis reprise (SIGCONT). Raison : le pas de 10⁻⁶ en y
  impose 10⁶ points par unité de y, et chaque point où la borne des termes mineurs ne suffit pas coûte 122 531 termes ;
  la durée restante n'est pas connue (la sortie est capturée par `l7.py`). C'est une **erreur de conception** du PREREG
  (ε = 5/T rend la grille cent fois plus fine à T = 10⁶ qu'à 10⁵), écrite ici ; elle ne change pas le calcul en cours.
- Lu avant la fin, dans `out/l7.txt` : K-a (haut) **FAIL** (pire écart 14,26 %), K-b **FAIL** (deux lignes), K-c PASS,
  K-d PASS, K-e [T1e5] PASS, K-e [T1e6] **FAIL** (2,93·10⁻⁹ contre 10⁻⁹). Somme T = 10⁵ : premier y = 38,103 ;
  log₁₀ x₂(10⁵) = 16,55. Aucun verdict de L7-a ou L7-b n'est écrit avant la fin de la somme T = 10⁶.
- 29 déc. 2026, 23 h : la somme T = 10⁶ tourne de nouveau (L6c fini) ; 23 h 49 de CPU sur le cœur 4 à cet instant. Pas de sortie
  intermédiaire, durée restante inconnue.
- 31 déc. 2026, 16 h 26 : somme T = 10⁶ finie (`out/sum_T1e6.txt`), puis la mesure de l'addendum (T = 10⁵, bord 11,42) à 17 h 01 ; `l7.py` terminé. Verdicts dans `RESULT.md` : L7-a MANQUÉE (14,59), L7-b TENUE (écart 1,95) ; contrôles en échec : K-a (haut), K-b (deux lignes), K-e [T1e6].
