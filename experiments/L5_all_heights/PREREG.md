# PREREG L5 — toutes les hauteurs : un zéro à droite du zéro réel par le théorème d'universalité (27 déc. 2026)

Producteur : Claude Code (rédigé avec l'assistance d'une IA). Figé avant le calcul des constantes. Aucun palier posé.
But : trancher la question laissée ouverte par L3 et L4 (h ≥ 14) par une preuve, pas par un balayage.
Rien n'est présenté comme nouveau : la preuve assemble le théorème d'universalité de Voronin (1975), le théorème de
Rouché et le théorème de Landau (1905). Littérature : voir `../L4_high_h/PREREG.md`.

## Énoncé visé
Pour chacune des 18 hauteurs h (nombres de Coxeter des réseaux de Niemeier autres que Leech : 2, …, 46), la fonction
Z_h(s) = K ζ(s) ζ(s−11) + (24h − K) L(Δ, s) a une infinité de zéros de partie réelle > 11,92, et la somme
M_h(x) = Σ_{n ≤ x} m(n) des coefficients de 1/Z_h change de signe (au sens strict) une infinité de fois.

## Preuve proposée (à faire relire)
Notations : w = w_h = 1 − 24h/K (non nul pour ces h), H(s) = ζ(s)/L(Δ, s), de sorte que pour Re s > 11,
Z_h(s) = K L(Δ, s) [ζ(s−11) H(s) − w], et L(Δ, s) ≠ 0.
1. **Borne (à certifier, C1).** Pour Re s ≥ 11,5 : |H(s) − 1| ≤ ε₀ avec ε₀ < 0,0099.
2. **Voronin (1975), forme du disque.** Soit 0 < r < 1/4 et f continue sans zéro sur |z| ≤ r, holomorphe dans |z| < r.
   Pour tout δ > 0 il existe τ > 0 (et même un ensemble de τ de densité inférieure positive) tel que
   max_{|z| ≤ r} |ζ(z + 3/4 + iτ) − f(z)| < δ.
3. **Choix.** r = 0,24 ; z₁ = 0,2 (soit l'abscisse 0,95) ; f(z) = w (1 + 2 (z − z₁)). Sur |z| ≤ r on a
   |2 (z − z₁)| ≤ 2 · 0,44 = 0,88 < 1, donc f ne s'annule pas. Petit cercle : |z − z₁| = ρ = 0,03, contenu dans
   |z| ≤ r, et sur lequel 0,92 ≤ Re(z + 3/4) ≤ 0,98.
4. **Rouché.** Posons φ(z) = ζ(z + 3/4 + iτ) H(z + 3/4 + 11 + iτ) − w et g(z) = 2 w (z − z₁). Sur le petit cercle,
   φ − g = f (H − 1) + (ζ − f) H, donc |φ − g| ≤ |w| · 1,06 · ε₀ + δ (1 + ε₀) < |w| · 0,06 = |g| dès que
   δ < |w| (0,06 − 1,06 ε₀)/(1 + ε₀) (**C2** : ce nombre est > 0). Donc φ a exactement un zéro dans le petit disque :
   un zéro ρ de Z_h avec 11,92 < Re ρ < 11,98. Comme les τ admissibles ne sont pas bornés, il y en a une infinité.
5. **Landau.** Argument de L3 : si M_h gardait un signe (au sens large) à partir d'un rang, l'abscisse de convergence
   de ∫ M_h(x) x^(−s−1) dx serait un zéro réel de Z_h, à droite duquel Z_h n'aurait aucun zéro. Or Z_h n'a aucun zéro
   réel ≥ 11,92 : positif au-delà de 12 (coefficients positifs, L3), négatif sur [12 − 10⁻³ ; 12[ (L3), et
   **C3 (à certifier)** : Z_h < 0 sur [11,915 ; 12 − 10⁻³] pour les 18 hauteurs. Contradiction avec le zéro du point 4.

## Calculs figés
- **C1** : ε₀ = (A + B)/(1 − B) avec A = ζ(11,5) − 1 et B = Σ_{n ≥ 2} |τ(n)| n^(−11,5) (somme jusqu'à 4000 + queue de
  Deligne). Prédiction : ε₀ < 0,0099.
- **C2** : 0,06 − 1,06 ε₀ > 0,049.
- **C3** : boîtes de largeur 1/500 sur [11,915 ; 11,999], Z_h < 0 certifié, pour les 18 hauteurs. Prédiction : aucune
  boîte non décidée.
- Contrôles : (i) C3 lancé sur [11,90 ; 11,999] pour h = 46 doit **échouer** (zéro réel en 11,9103) ; (ii) le zéro
  certifié de L4 pour h = 10 vérifie bien ζ(s−11) H(s) = w à 10⁻⁸ ; (iii) |H − 1| mesuré en 200 points de la droite
  11,5 reste sous ε₀.

## Ce que cette preuve ne donne pas
Aucune hauteur explicite pour le zéro (le théorème de Voronin n'est pas effectif) ; aucune position du changement
de signe suivant ; rien sur le réseau de Leech (h = 0, où a(1) = 0).
