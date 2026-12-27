# ADDENDUM 1 à PREREG N3 — 26 décembre 2026, écrit avant tout calcul de N3-a (N3-b déjà calculé, sans rapport)

Rédigé avec l'assistance d'une IA (Claude Code). Le PREREG n'est pas modifié.

**Erreur de conception relevée en écrivant le programme.** Le contrôle K6 du PREREG (nombre de tours sur le bord du
rectangle = nombre de candidats) est **vide** tel qu'écrit : avec les mêmes échantillons, la somme des tours des mailles
est identiquement le tour du bord. Il ne peut pas échouer. Il est remplacé, avant calcul, par trois contrôles qui
peuvent échouer :
- K6a : toutes les mailles ont un tour 0 ou +1 (G − w est holomorphe dans la fenêtre : un tour négatif ou ≥ 2 signale
  un repliement de phase ou deux zéros dans une maille) ; le nombre de mailles de tour +1 égale le nombre de zéros
  affinés distincts.
- K6b : le plus grand saut de phase entre deux points voisins de la grille est relevé pour chaque h ; un saut ≥ π/2
  est signalé, et les mailles concernées sont listées.
- K6c : recomptage à pas moitié (0,005) sur la sous-fenêtre t ∈ [1 ; 200] : mêmes zéros à 10⁻⁶ près.
Autre précision : la grille en σ va jusqu'au premier nœud ≥ σ_dom(h).
N3-b (déjà calculé) : le script a aussi tourné à X = 200 000 pour le contrôle F22 ; seul X = 100 000 sert au verdict.
