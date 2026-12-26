# RESULT N1 — témoin exact de Siegel–Weil (26 déc. 2026)

Producteur : Claude (Fable 5.2), hors dépôt. PREREG sha256 5726032d5b8f6b23…
Aucun palier posé. V2 due. Rejeu : `python3 n1.py` (échec) puis `python3 n1.py --a1`.

## Premier passage : ÉCHEC, conservé

(i) Σ 1/|Aut| ≠ masse, donc (ii) aussi. Règle du PREREG : table mal transcrite, aucune conclusion.
Cause : la table était écrite **de mémoire** (écart à la consigne, déclaré avant le calcul).

## Addendum 1 (non aveugle)

L'écart est expliqué par une seule entrée, A₇²D₅² (ordre vrai = double de l'ordre écrit).
Avec cette correction :

- (i) Σ 1/|Aut(L)| = 1027637932586061520960267 / 129477933340026851560636148613120000000, égal à la
  masse recalculée par les nombres de Bernoulli. **Exact.**
- (ii) moyenne pondérée du nombre de racines = 65520/691. **Exact.** Donc Σ c_L/|Aut(L)| = 0.
- Mutant (un ordre doublé) : (i) et (ii) échouent.

## Ce que cela vaut

- La formule de masse a **détecté** une erreur de transcription : le témoin fait son travail.
- La correction a été choisie pour satisfaire (i) : ce second passage n'est pas une prédiction tenue.
  **La table reste à confronter à Conway–Sloane (table 16.1), entrée par entrée**, avant l'article.
- Correction à la consigne : parmi les 23 réseaux à racines il y a **18** nombres de Coxeter distincts
  (2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 16, 18, 22, 25, 30, 46), 19 avec Leech (h = 0). La consigne
  disait « 19 valeurs de h ≥ 2 ».
- Classique (†, Minkowski–Siegel, Siegel–Weil). Palier proposé : B pour l'arithmétique exacte, sous
  réserve de la table.
