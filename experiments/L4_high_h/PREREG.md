# PREREG L4 — hauteurs h ≥ 10 : la somme M_h garde-t-elle son signe ? (27 déc. 2026)

Producteur : Claude Code (rédigé avec l'assistance d'une IA). Figé avant le calcul. Aucun palier posé.
Question laissée ouverte par L3 : pour h ≥ 10, le zéro réel de Z_h est à droite de tous les zéros complexes connus
(t ≤ 2000), donc l'argument de Landau ne conclut pas.

## Littérature cherchée d'abord (27 déc. 2026, recherche web ; résumés lus, pas les articles entiers)
- Borchsenius et Jessen (1948) : pour a ≠ 0 fixé, le nombre de solutions de ζ(s) = a dans une bande
  1/2 < σ₁ < Re s < σ₂ < 1, 0 < t < T, est équivalent à c·T avec c > 0. Repris par Baluyot et Gonek.
- Lee (Forum Math. 26, 2014), Gonek et Lee, Lamzouri (Math. Proc. Cambridge Philos. Soc. 171, 2021, arXiv:1907.06387) :
  pour les fonctions zêta d'Epstein **binaires** à nombre de classes > 1, le nombre de zéros dans toute bande
  1/2 < σ₁ < Re s < σ₂ ≤ 1 est c·T + o(T) avec c > 0 : des zéros à droite de la droite critique, jusqu'au bord, avec
  une densité positive.
- Non trouvé : un énoncé pour K ζ(s) ζ(s−11) + c L(Δ, s) (rang 24), ni pour les changements de signe de la somme de
  l'inverse de Dirichlet de ces séries.
- Lecture pour notre cas (heuristique, **pas un théorème cité**) : Z_h(s) = 0 équivaut à
  ζ(s−11) = (w_h) · L(Δ, s)/ζ(s), où le membre de droite est proche de la constante w_h = 1 − 24h/K < 0 pour Re s > 11,5.
  Par analogie avec Borchsenius–Jessen, on attend des solutions dans **toute** bande 11,5 < σ₁ < Re s < σ₂ < 12, donc
  à droite du zéro réel (qui est < 12) pour **toute** hauteur h. Si c'est vrai, Landau donne une infinité de changements
  de signe pour tout h, et « M_h garde son signe » est faux partout. Ces zéros sont rares : il faut |ζ(u + it)| ≈ |w_h|
  avec u = Re s − 11 > (zéro réel − 11), soit 1,53 à u > 0,515 pour h = 10 mais 10,6 à u > 0,910 pour h = 46.

## Méthode (deux étages, séparés)
1. Balayage flottant (Rust, palier X, **sert seulement à trouver des candidats**) : sur la droite Re s = σ_réel(h) + 0,002,
   pour t de 2000 à T, pas 0,02, suivre l'argument de G(s) − w_h ; un tour perdu signale un zéro à droite.
   ζ(u + it) par l'équation fonctionnelle approchée (deux sommes de longueur √(t/2π), sans terme correctif).
2. Certification (Arb, palier B proposé) : Newton, puis nombre de tours certifié sur un petit carré directement sur Z_h ;
   puis boîtes certifiées Z_h < 0 de (Re ρ − rayon) à 12 − 10⁻³, comme dans L3. Conclusion par l'argument de L3.
Aucune complétude n'est revendiquée : un candidat manqué ne coûte rien, seule l'existence compte.

## Estimation avant calcul
Écart-type de log|ζ(u + it)| ≈ (½ Σ_p p^(−2u))^(1/2) : environ 0,9 à u = 0,52 ; 0,56 à u = 0,86 ; 0,52 à u = 0,91.
Cibles log|w_h| : 0,43 (h = 10) ; 0,71 ; 0,83 ; 0,93 ; 1,11 ; 1,27 ; 1,52 ; 1,67 ; 1,89 (h = 30) ; 2,36 (h = 46), soit
0,5 ; … ; 3,4 ; 4,5 écarts-types, avec en plus une contrainte d'argument. Environ 2,5·10⁶ valeurs indépendantes jusqu'à 10⁶.

## Prédictions figées (balayage jusqu'à T = 10⁶)
- **L4-a** : un zéro certifié à droite du zéro réel, et le certificat réel complet, pour h = 10, 12, 13, 14, 16, 18.
  Échec : l'un de ces six h sans certificat.
- **L4-b** : aucun zéro trouvé à droite du zéro réel pour h = 46 jusqu'à 10⁶. Échec : on en trouve un.
- h = 22, 25, 30 : pas de prédiction (trop incertain) ; on rapporte ce qu'on trouve.
- Si L4-a tient, un second balayage jusqu'à 10⁷ pourra être lancé pour les h restants ; ce serait un addendum daté.

## Contrôles
- K1 : l'évaluateur Rust de G contre Arb en 6 points (t = 2·10³, 10⁴, 10⁵, 5·10⁵, 10⁶ et un point proche d'un zéro connu) ;
  on rapporte l'écart ; seuil 0,1 en valeur absolue (l'étage 1 n'a pas besoin de mieux).
- K2 témoin positif : sur la droite Re s = 11,48 (à gauche du zéro complexe connu de h = 10, 11,4939 + 1379,405 i) et
  t de 1000 à 2000, le balayage doit signaler un tour perdu près de t = 1379,4.
- K3 témoin négatif : sur Re s = 12,5 (aucun zéro possible à droite pour h ≥ 10 : coefficients positifs), aucun tour.
- K4 : le certificateur de zéros retrouve le zéro connu de h = 10 ; mutant : carré décalé de 0,01 → nombre de tours 0.
- K5 : mutant du certificat réel comme en L3 (zéro complexe fictif à gauche du zéro réel → échec).
