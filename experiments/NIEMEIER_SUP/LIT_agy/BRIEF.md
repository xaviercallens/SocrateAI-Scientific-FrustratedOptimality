# VR-33 — recherche d'antériorité pour le lot NIEMEIER-SUP

Vous cherchez si les énoncés ci-dessous sont déjà dans la littérature. Le producteur (Claude) n'a **pas** fait cette recherche
(prédiction P6 du PREREG, non traitée). Un résultat « c'est connu, voici la référence » est un succès.

Travaillez uniquement dans `experiments/NIEMEIER_SUP/LIT_agy/`. Règles du dépôt (LL-20 §4) : pour chaque référence, dire si elle a
été lue en texte intégral (L), seulement en résumé (S) ou non trouvée (U) ; donner théorème, page, et la phrase qui porte l'énoncé
(citation courte) ; ne jamais citer de mémoire. Aucun contact avec les auteurs.

## Énoncés à situer
- E1. Pour un réseau de Niemeier N, Z_N(s) = Z_Leech(s) + 24h·L(Δ, s) (conséquence de θ_N = E₁₂ + cΔ) : source écrite standard.
- E2. Le changement de signe de κ(h) = 1 − 691h/2730 entre h = 3 et h = 4, et son effet sur les zéros de Z_N à droite de 12.
- E3. σ*(N) = borne supérieure des parties réelles des zéros, pour A₁²⁴ et A₂¹², comme racine de
  Σ_p log g_p(−p^{−σ}) = log(1/κ) ; forme close ζ(σ)ζ(σ−11)L_λ(σ)/(ζ(2σ)ζ(2σ−22)) avec la torsion de Liouville de L(Δ).
- E4. Valeurs numériques 12,569… et 12,194….
- E5. Non-atteinte de σ* pour ces deux réseaux.

## Où chercher
- Zéros des fonctions zêta d'Epstein hors de la droite critique : Davenport–Heilbronn 1936, Voronin, Bombieri–Hejhal,
  Bombieri–Mueller 2008, Bombieri–Ghosh 2011, Righetti (arXiv:1412.6331, 1506.05716), Lee, Steuding, Nakamura–Pańkowski.
- Combinaisons linéaires de fonctions L à produit eulérien et valeurs de σ* : Saias–Weingartner 2009, Booker–Thorne 2014,
  Righetti, Sepulcre–Vidal.
- Fonctions zêta des réseaux de Niemeier et de Leech ; fonctions thêta en poids 12 : Conway–Sloane chap. 7 et 16, Elkies,
  Hejhal, Rankin, « zeros of Epstein zeta functions of even unimodular lattices ».
- Torsion de Liouville de L(Δ) et carré symétrique (ζ(2s−11) et L(Sym²Δ) apparaissent dans L_λ).
- Bases : zbMATH Open, MathSciNet si accès, arXiv (math.NT), Google Scholar ; déjà dans le dépôt :
  `experiments/LIT_REVIEW_2026-12/SIGMA_STAR_PRIOR_ART.md`, `EPSTEIN_ZEROS.md`, `experiments/F21_niemeier/`.

## Rendu
`experiments/NIEMEIER_SUP/LIT_agy/REPORT.md` : pour E1 à E5, verdict `connu` / `conséquence directe de <réf.>` / `non trouvé`,
avec requêtes exactes, bases, dates, nombre de résultats lus. Dire ce qui n'a pas été cherché. Pull request ne touchant que ce
dossier.
