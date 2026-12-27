# PREREG L7 — où se trouve le deuxième changement de signe pour la hauteur 9 ? (27 déc. 2026)

Producteur : Claude Code (rédigé avec l'assistance d'une IA). Figé avant tout recensement et toute somme. Aucun palier
posé. Demande de Xav : une estimation de l'endroit du deuxième changement de signe de M_9.
**Tour d'estimation (palier X). Aucune borne n'est prouvée.** La méthode est celle du nombre de Skewes (Lehman 1966,
te Riele 1987, Bays–Hudson 2000 pour π(x) − li(x)) ; elle n'est pas nouvelle. Son application à ces séries n'a pas été
trouvée (recherche du 27 déc., voir `../L4_high_h/PREREG.md`).

## Faits acquis
M_9(x) = Σ_{n ≤ x} m(n), où 1/Z_9 = Σ m(n) n^(−s). M_9(1) > 0, puis M_9 < 0 de n = 2 à 10⁶ (exact, pari B7 de L2).
Z_9 a un zéro réel σ_r = 11,445335562 et un zéro complexe certifié 11,507378269 + 1379,431978 i à sa droite (L3) ;
donc M_9 change encore de signe une infinité de fois. Le « deuxième changement » est le premier x > 2 où M_9(x) > 0.

## Méthode
Formule de Perron, somme des résidus : M_9(x) x^(−σ_r) ≈ S(y) = A_r + Σ_ρ 2 Re[ c_ρ e^((ρ − σ_r) y) ], y = ln x,
c_ρ = 1/(ρ Z_9'(ρ)), A_r = 1/(σ_r Z_9'(σ_r)) ≈ −2,91·10⁻⁴ (calculé le 27 déc. : résidu du zéro réel).
Version lissée (moyenne gaussienne d'écart ε en y) : chaque terme est multiplié par exp((ρ − σ_r)² ε²/2).
1. **Recensement.** Zéros de Z_9 avec Re ρ ≥ 11,30 et 300 < Im ρ ≤ T : balayeur Rust de L4 (même évaluateur),
   neuf droites verticales de 11,30 à 11,70, Newton en flottant à chaque tour perdu, T = 10⁵ puis 10⁶.
   Zéros avec Re ρ ≥ 10,5 et 0 < Im ρ ≤ 600 : Newton multi-départs en arithmétique de boules (point milieu).
   Le bord gauche 11,30 peut être déplacé vers la droite après un pilote de comptage sur [300 ; 20 000] si le nombre de
   zéros est ingérable ; le pilote ne calcule aucune somme.
2. **Somme.** S_ε(y) sur une grille de pas ε/5, à partir du premier y où l'enveloppe Σ 2|c_ρ| e^((β−σ_r) y − γ²ε²/2)
   atteint |A_r|, jusqu'à y = 120. ε = 5/T. Les zéros dont le terme reste sous 10⁻⁴ |A_r| jusqu'à y = 120 sont écartés
   (leur somme d'enveloppe est rapportée).
3. **Résultat annoncé** : x₂(T) = exp du premier y où S_ε(y) > 0, pour T = 10⁵ et T = 10⁶.

## Estimation avant calcul
Avec le seul zéro certifié : |c_ρ| e^(0,0620 y) · 2 = |A_r| pour log₁₀ x = 35,0 (calcul du 27 déc.). D'autres zéros, plus
à droite mais plus hauts, donnent des estimations voisines (entre 27 et 40 à la main).
- **L7-a** : log₁₀ x₂(10⁶) est entre 22 et 36.
- **L7-b** : |log₁₀ x₂(10⁶) − log₁₀ x₂(10⁵)| < 3 (l'estimation est stable quand on décuple la hauteur du recensement).
  Je donne une chance sur deux à L7-b.

## Contrôles (tous exécutés ; tout échec est écrit)
- K-a complétude : sur chaque droite, nombre de zéros trouvés à droite = nombre de tours perdus, à 1 % près ;
  pour le recensement bas, nombre de zéros trouvés = variation d'argument sur le bord du rectangle.
- K-b : 30 zéros du Rust (dont le plus haut et le plus à droite) refaits en boules : écart < 10⁻⁴ sur ρ, < 1 % sur c_ρ ;
  recouvrement Rust / boules sur 300 < Im ρ ≤ 600 : mêmes zéros.
- K-c **témoin positif d'assemblage** : M_9 exact jusqu'à 10⁶ (entiers), lissé avec ε = 0,01, comparé à S_ε en 40
  points de ln 10⁴ à ln(9·10⁵) : écart quadratique moyen / |A_r| < 0,02, et au moins 3 fois plus petit que celui du
  seul terme A_r.
- K-d mutants : sans le facteur 2 des paires ; avec la phase conjuguée : K-c doit échouer pour chacun.
- K-e : la somme Rust contre une somme Python directe en 5 points (écart relatif < 10⁻⁹).

## Ce que le résultat ne sera pas
Ni une borne ni une observation : à 10²⁰ ou plus, la somme ne se calcule pas terme à terme. S_ε > 0 en y dit seulement
que la moyenne lissée de la formule tronquée est positive ; les zéros au-delà de T, ou à gauche de 11,30, ne sont pas
comptés. Une borne prouvée demanderait un théorème de type Lehman avec ses termes d'erreur : non fait.
