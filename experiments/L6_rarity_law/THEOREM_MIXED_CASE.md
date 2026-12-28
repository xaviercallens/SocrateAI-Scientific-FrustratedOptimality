# L6 — le cas mixte : la loi « c·T » pour la famille de Niemeier, par réduction à Borchsenius–Jessen (27 déc. 2026)

Rédigé avec l'assistance d'une IA (Claude). **Preuve à la main proposée (palier C proposé), non relue.** Aucun palier posé.
Elle ne contient pas d'idée nouvelle : elle vérifie les hypothèses d'un théorème général de 1948 pour une fonction que
les énoncés lus ne couvrent pas mot pour mot. Les deux lacunes sont nommées à la fin ; la première porte sur notre lecture
de la source, la seconde est un vrai pas manquant.

Source : V. Borchsenius, B. Jessen, *Mean motions and values of the Riemann zeta function*, Acta Math. 80 (1948), 97–166
(« BJ »). Pages lues : 97–105, 109–110, 114, 123, 138–139, 155, 161–164 (extraits) ; **le reste n'a pas été lu.**

## Notations

K = 65520/691, Z_h(s) = K ζ(s) ζ(s − 11) + (24h − K) L(Δ, s), w_h = 1 − 24h/K (w_h < 0 pour h ≥ 4).
H(s) = ζ(s)/L(Δ, s), G(s) = ζ(s − 11) H(s), de sorte que Z_h = K L(Δ, s) (G(s) − w_h).
Pour n ≥ 1, ζ_n, L_n, H_n, G_n désignent les mêmes objets avec les produits eulériens limités aux n premiers nombres premiers.
N_h(σ₁, σ₂ ; T) = nombre de zéros de Z_h avec σ₁ < Re s < σ₂ et 1 < Im s < T, avec multiplicité.

## Énoncé

**Proposition.** Soit h tel que w_h ≠ 1 (c'est-à-dire h ≠ 0). Alors :

1. La fonction de Jensen φ_h(σ) = lim_{T→∞} (1/T) ∫₁^T log |G(σ + it) − w_h| dt existe pour tout σ > 11,5, uniformément sur
   tout compact de ]11,5 ; +∞[ ; elle est convexe ; elle est la limite uniforme sur ces compacts des fonctions de Jensen
   φ_{h,n} des fonctions presque périodiques G_n − w_h.
2. Pour tous 11,5 < σ₁ < σ₂ hors d'un ensemble au plus dénombrable (les points où φ_h n'est pas dérivable),
   N_h(σ₁, σ₂ ; T)/T → c_h(σ₁, σ₂) = (φ_h′(σ₂) − φ_h′(σ₁))/2π quand T → ∞.
3. φ_h(σ) = log |1 − w_h| pour σ assez grand ; donc le nombre de zéros de Z_h à droite de σ₁ (point de dérivabilité),
   par unité de hauteur, tend vers −φ_h′(σ₁)/2π.

Le point 2 est la loi « c·T » de L6 pour notre combinaison, sans coupure : la constante est celle du produit complet.

## Preuve

**Étape 0 (zéros).** Par Deligne, |τ(p)| ≤ 2p^(11/2), donc le produit eulérien de L(Δ, s) converge absolument pour σ > 6,5 et
L(Δ, s) ≠ 0 là. Pour σ > 11,5 les zéros de Z_h sont donc exactement ceux de G − w_h, avec la même multiplicité.
G est holomorphe pour σ > 6,5 hors de s = 12 et s = 1 : en particulier dans la demi-bande σ > 11,5, t > 1.

**Étape 1 (presque-périodicité des approximants).** 1/L_n(Δ, s) = ∏_{k≤n} (1 − τ(p_k) p_k^(−s) + p_k^(11−2s)) est un polynôme
en les p_k^(−s) ; ζ_n(s) et ζ_n(s − 11) sont des produits finis de (1 − p^(−s))^(−1) et (1 − p^(11−s))^(−1), holomorphes et
bornés sur tout demi-plan σ ≥ σ₀ > 11. Donc G_n − w_h est presque périodique (au sens ordinaire) dans [11,5 ; +∞].
Quand σ → +∞, G_n → 1 uniformément ; comme w_h ≠ 1, aucune G_n − w_h n'est identiquement nulle, ni G − w_h.

**Étape 2 (convergence uniforme à droite).** Pour σ ≥ 12 + δ tous les produits convergent absolument et uniformément :
G_n → G uniformément dans toute bande [α₀, β₀] avec 12 < α₀ < β₀ < +∞.

**Étape 3 (convergence en moyenne d'indice 1 dans [11,5 ; +∞]).** Fixons 11,5 < α₁ < β₁. Pour σ ≥ α₁ :
|H(s)| ≤ ζ(α₁) ∏_p (1 + p^(5,5−α₁))² =: B < ∞ (car α₁ − 5,5 > 1), de même |H_n(s)| ≤ B, et
ε_n := sup_{σ ≥ α₁} |H − H_n| → 0 (convergence absolue). On écrit

G − G_n = (ζ(s − 11) − ζ_n(s − 11)) H(s) + ζ_n(s − 11) (H(s) − H_n(s)).

Par Cauchy–Schwarz, en notant M̄ la moyenne supérieure en t :
M̄ |G − G_n| ≤ B · (M̄ |ζ(σ′ + it) − ζ_n(σ′ + it)|²)^(1/2) + ε_n · (M |ζ_n(σ′ + it)|²)^(1/2), σ′ = σ − 11 ∈ [α₁ − 11, β₁ − 11] ⊂ ]½ ; +∞[.
Le premier terme tend vers 0 uniformément en σ′ : c'est la convergence en moyenne d'indice 2 de ζ_n vers ζ dans [½ ; +∞]
(BJ § 27, d'après Besicovitch ; c'est le fait de Bohr–Landau à la base de toute la théorie). Le second : par Parseval pour
le polynôme de Dirichlet généralisé ζ_n, M |ζ_n(σ′ + it)|² = ∏_{k≤n} (1 − p_k^(−2σ′))^(−1) ≤ ζ(2σ′) ≤ ζ(2α₁ − 22) < ∞.
Donc lim_n sup_σ M̄ |G(σ + it) − G_n(σ + it)| = 0 sur α₁ ≤ σ ≤ β₁ : convergence en moyenne d'indice p = 1.

**Étape 4 (application de BJ, théorème 1).** Hypothèses du théorème 1 de BJ (§ 11), avec α = 11,5, β = +∞, γ₀ = 1 et
f_n = G_n − w_h, f = G − w_h : f_n presque périodiques dans [α, β] (étape 1), convergeant uniformément dans [α₀, β₀] vers f
(étape 2), aucune identiquement nulle (étape 1), f prolongeable en fonction régulière dans la demi-bande (étape 0),
f_n → f en moyenne d'indice p > 0 dans [α, β] (étape 3). Conclusion : φ_h existe uniformément dans [11,5 ; +∞], est convexe,
et φ_{h,n} → φ_h uniformément ; les mouvements moyens et la fréquence relative des zéros dans une bande existent et valent
(φ_h′(σ₂) − φ_h′(σ₁))/2π aux points de dérivabilité. C'est exactement l'usage que BJ font de leur théorème 1 pour ζ(s) − x
(§ 27 et § 51). Une fonction convexe est dérivable hors d'un ensemble dénombrable : points 1 et 2.

**Étape 5 (point 3).** Pour σ ≥ σ* assez grand, |G(s) − 1| ≤ |1 − w_h|/2, donc
log |G − w_h| = log |1 − w_h| + Re log(1 + (G − 1)/(1 − w_h)), et le second terme est une série de Dirichlet absolument
convergente sans terme constant, de moyenne nulle. Donc φ_h = log |1 − w_h| et φ_h′ = 0 pour σ ≥ σ*. ∎

## Lacunes, écrites telles quelles

- **(i) Lecture de la source.** L'énoncé complet du théorème 1 de BJ (pages 110–111) n'a été lu qu'en partie : les
  hypothèses citées à l'étape 4 sont celles lues page 110 ; la partie de la conclusion sur la fréquence des zéros est
  inférée de l'introduction (p. 99) et de l'usage fait aux § 47 et § 51, pas d'une lecture de l'énoncé. À contrôler sur
  l'article avant tout usage.
- **(ii) Dérivabilité partout et formule de densité : non démontrées ici.** Pour ζ(s) − x, BJ prouvent en plus que la
  fonction de Jensen est deux fois dérivable, de dérivée seconde 2π G_σ(x), où G_σ est la densité de la loi de ζ(σ + it)
  pondérée par |ζ′(σ + it)|² (c'est la formule de Kac–Rice calculée dans `l6.py`). Cette partie repose sur leurs théorèmes
  5 à 12, écrits pour des sommes Σ l(r_k e^(2πiθ_k)) avec **une même** série entière l pour tous les k. Ici
  log G_n = Σ_p l_p(e^(2πiθ_p)) avec des séries l_p qui dépendent de p (coefficient de z : p^(−σ)(p^11 + 1 − τ(p)) ≠ 0).
  L'extension est vraisemblable (les estimations de transformées de Fourier sont dominées par le facteur ζ(s − 11)),
  mais elle n'est pas faite. Tant qu'elle ne l'est pas : le « hors d'un ensemble dénombrable » du point 2 ne peut pas
  être retiré, et l'égalité entre c_h et l'intégrale de la densité de `l6.py` reste une conjecture.
- **(iii) Pas de terme d'erreur.** Rien ici ne dit à quelle vitesse N/T rejoint c ; c'est la question du tour L6c, et
  celle que Lamzouri–Lester–Radziwiłł laissent ouverte pour ζ.
- **(iv) Positivité.** c_h(σ₁, σ₂) > 0 n'est pas démontré ici (pour ζ, BJ l'obtiennent pour σ ≤ 1 par leurs théorèmes de densité).
- Le cas h = 0 (w = 1) est exclu ; les h avec w_h > 0 (h ≤ 3) sont couverts par la même preuve.

## Recherche complémentaire sur la nouveauté (une seule requête, 27 déc.)

Une recherche d'études numériques comparant des comptes de zéros hors de la droite critique à la constante de
Bohr–Jessen n'a rien trouvé (elle a remonté des études numériques de la fonction de Davenport–Heilbronn qui comptent ces
zéros sans les comparer à la constante). **Une requête sans résultat n'est pas une preuve d'absence** : la question
« la mesure de l'écart à hauteur finie est-elle nouvelle ? » reste ouverte, à reprendre avec MathSciNet ou zbMATH.

## Addendum 1 (28 déc. 2026) : lacune (i) fermée par lecture ; ce que donne le théorème sans dérivabilité

Rédigé avec l'assistance d'une IA (Claude). Le texte au-dessus n'est pas modifié.

**Lecture faite.** L'énoncé complet du théorème 1 de BJ (pages 110–112) et le § 9 (pages 107–109) ont été lus.
- Hypothèses, mot pour mot dans l'ordre de BJ : −∞ ≤ α < α₀ < β₀ < β ≤ +∞ et γ₀ réel ; f_n presque périodiques dans
  [α, β], convergeant uniformément dans [α₀, β₀] vers f ; aucune identiquement nulle ; f prolongeable en fonction régulière
  dans la demi-bande α < σ < β, t > γ₀ ; f_n → f en moyenne d'indice p > 0 dans [α, β]. Ce sont exactement les cinq
  vérifications de l'étape 4 (avec α = 11,5, 12 < α₀ < β₀ < β = +∞, γ₀ = 1). BJ font le même choix β = +∞ pour ζ (§ 27).
- Conclusions : φ_f existe uniformément et φ_{f_n} → φ_f ; φ_f est convexe ; les mouvements moyens vérifient
  φ_f′(σ − 0) ≤ c⁻, c⁺ ≤ φ_f′(σ + 0) ; **et, pour toute bande α < σ₁ < σ₂ < β, les fréquences relatives inférieure et
  supérieure des zéros vérifient (inégalités (10) de BJ)**
  (φ_f′(σ₂ − 0) − φ_f′(σ₁ + 0))/2π ≤ H̲ ≤ H̄ ≤ (φ_f′(σ₂ + 0) − φ_f′(σ₁ − 0))/2π ;
  la formule de Jensen H = (φ_f′(σ₂) − φ_f′(σ₁))/2π vaut aux points de dérivabilité. La lacune (i) est donc fermée :
  la conclusion citée à l'étape 4 est dans l'énoncé.

**Conséquence, pour toute bande et sans rien de plus.** Par les inégalités (10), pour **toutes** 11,5 < σ₁ < σ₂ (pas seulement
hors d'un ensemble dénombrable), liminf et limsup de N_h(σ₁, σ₂ ; T)/T sont encadrés par les dérivées à gauche et à droite
de φ_h. En particulier, avec le point 3 : la densité des zéros de Z_h à droite de σ₁ est comprise entre
−φ_h′(σ₁ + 0)/2π et −φ_h′(σ₁ − 0)/2π.

**Lacune (ii), précisée.** Le § 9 montre que φ_f est deux fois dérivable, de dérivée seconde 2π G_σ(x) (pour f − x), dès que la
loi ν_σ de f(σ + it) pondérée par |f′(σ + it)|² est absolument continue, de densité G_σ(x) **continue en (x, σ) ensemble**.
Pour ζ, BJ obtiennent cela pour les produits partiels (théorème 12, à partir des théorèmes 5 et 6) puis passent à la limite.
Les théorèmes 5 et 6 supposent bien **une seule** paire de séries entières l, m pour tous les k (lu, page 139). Le pas qui
manque est donc identifié exactement : refaire les théorèmes 5–6 (pages 139–154, **non lues**) avec des séries l_p, m_p
dépendant de p, sous des bornes uniformes en p. Ce n'est pas fait ici.
