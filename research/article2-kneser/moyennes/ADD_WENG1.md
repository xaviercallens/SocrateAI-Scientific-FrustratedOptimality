# Addendum WENG1 (22 décembre 2026, 18 h 25)

Passage 1 (`weng1.py`, `RESULT_WENG1_passage1_INVALIDE.json`) : **invalide**. Les contrôles W1 et W2 ont échoué (1e-4 au lieu de 1e-9).
Cause : perte de précision en double. Λ(3/4 + iT) décroît comme e^(−πT/4)·… et vaut ~1e-14 dès T ≈ 20, obtenu par différence de
termes d'ordre 1. Les comptages de ce passage ne valent rien. Les contrôles ont joué leur rôle.

Passage 2 (`weng1b.py`) : même objet, même fenêtre, mêmes prédictions ; seule change la méthode numérique (rotation du contour de
Mellin, t = x·e^{iφ}, qui supprime la compensation). **Pas à l'aveugle** : j'avais vu les comptages invalides du passage 1.
Deux réglages indépendants (2 500 nœuds, δ = 0,35 ; 4 000 nœuds, δ = 0,45) donnent les mêmes comptages.
