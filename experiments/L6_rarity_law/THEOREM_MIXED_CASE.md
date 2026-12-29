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

## Addendum 2 (29 déc. 2026) : esquisse pour la lacune (ii) — les théorèmes 5, 6 et 9 de BJ avec des séries qui dépendent de p

Rédigé avec l'assistance d'une IA (Claude). **Esquisse, non relue** ; les deux addenda précédents ne sont pas modifiés.
Pages de BJ lues pour cet addendum : 139–147 (théorème 5 et sa preuve, théorème 6), 150, 153–155 (théorèmes 9 à 11), 160.

**La structure.** Pour σ > 11 et un premier p, posons z = p^(11−σ) e^(2πiθ_p) (rayon r_p = p^(11−σ) < 1, phases θ_p
indépendantes). Le facteur local de log G est
l_p(z) = −log(1 − z) − log(1 − p^(−11) z) + log(1 − τ(p) p^(−11) z + p^(−11) z²),
car p^(−s) = p^(−11) · p^(11−s) et p^(11−2s) = p^(−11) (p^(11−s))². Donc
log G_n(σ + it) = Σ_{k≤n} l_{p_k}(r_{p_k} e^(2πiθ_k)) avec θ_k = −t log p_k / 2π, et les fréquences λ_k = −log p_k/2π
sont celles de BJ pour ζ. Par Deligne |τ(p)| p^(−11) ≤ 2 p^(−1/2), donc **l_p → l := −log(1 − z) uniformément sur
|z| ≤ ρ₀ < 1, avec toutes les dérivées**, et l_p(z) = a_p z + q_p(z) avec a_p = 1 + p^(−11)(1 − τ(p)) → 1 et
|q_p(z)| ≤ A₁ |z|² sur |z| ≤ ρ₀, A₁ indépendant de p. Les séries S₀ = Σ r_k², S₁, S₂ de BJ sont celles de ζ(s − 11),
convergentes pour σ > 11,5, avec majorants convergents sur σ ≥ σ₀ > 11,5 ; r_k → 0 uniformément en σ ≥ σ₀.

**Où la preuve de BJ utilise « une seule série ».** Dans le théorème 5 : (50) à (53) n'utilisent que |l(z)| ≤ A|z|,
|m(z)| ≤ A|z|, l(0) = m(0) = 0 et une borne inférieure de |l₁| ; tout cela vaut uniformément pour les l_p (pour p assez
grand ; un nombre fini de facteurs ne change pas les majorants, puisque la preuve n'utilise (54) que pour 11 + 2p
facteurs pris **au-delà** d'un rang h). Le seul point non uniforme est **(54)**, |K₀(y, r)| ≤ B r^(−1/2) |y|^(−1/2)
pour r ≤ ρ₁, que BJ citent de Jessen–Wintner (théorème 13) pour une série fixe. Dans le théorème 6 (§ 35), seules
|l(z) − l₁ z| ≤ A₁ |z|² et |m(z) − m₁ z| ≤ A₁ |z|² servent : uniformes. Le théorème 9 suit des mêmes majorants.

**(54) uniforme, par van der Corput.** K₀(y, r) = ∫₀¹ exp(i φ(θ)) dθ avec φ(θ) = Re(l_p(r e^(2πiθ)) ȳ)
= R cos(2πθ + c) + ψ(θ), R = r |a_p| |y|. Par les inégalités de Cauchy sur |z| ≤ ρ₀, pour r ≤ ρ₀/2 et j = 1, 2, 3 :
|ψ^(j)(θ)| ≤ C r² |y| ≤ 2C r R (car |a_p| ≥ ½ pour p ≥ p₀), C indépendant de p. Soit ρ₁ ≤ ρ₀/2 tel que 2Cρ₁ ≤ 1/10.
- Sur les deux arcs où |cos(2πθ + c)| ≥ ½ : |φ″| ≥ 2π²R − R/10 ≥ π²R ; le lemme de van der Corput d'ordre 2 donne
  au plus 8 (π²R)^(−1/2) par arc.
- Sur les deux arcs restants, |sin| ≥ √3/2 : |φ′| ≥ π√3 R − R/10 ≥ πR et |φ‴| ≥ 4√3 π³ R − R/10 > 0, donc φ″ est
  monotone et s'annule au plus une fois : chaque arc se coupe en au plus deux morceaux où φ′ est monotone ; le lemme
  d'ordre 1 donne au plus 2/(πR) par morceau.
Donc |K₀(y, r)| ≤ B R^(−1/2) ≤ B √2 r^(−1/2) |y|^(−1/2) pour R ≥ 1, et la borne triviale 1 suffit pour R < 1 :
**(54) vaut avec B et ρ₁ indépendants de p ≥ p₀.**

**Ce qui en découle (si l'esquisse est juste).** Les théorèmes 5, 6, 9 de BJ valent pour log G_n et log G, et, comme
leur théorème 12 pour ζ (passage de log ζ_n à ζ_n), pour la loi de G(σ + it) pondérée par |G′(σ + it)|² : densité
G_σ(x) continue en (x, σ) pour σ > 11,5. Par le § 9 de BJ, φ_h est alors deux fois dérivable sur ]11,5 ; +∞[ et
**c_h(σ₁, σ₂) = ∫_{σ₁}^{σ₂} G_σ(w_h) dσ** pour toutes 11,5 < σ₁ < σ₂ : c'est exactement la formule de densité calculée
par `l6.py` (Kac–Rice), sans coupure P. Le « hors d'un ensemble dénombrable » de la proposition peut alors être retiré.

**Reste à vérifier, écrit tel quel.**
- Le passage de la loi de log G_n à celle de G_n pondérée par |G_n′|² : chez BJ c'est le théorème 12, **non lu** (page
  156–158) ; je suppose qu'il ne dépend que des densités du théorème 11.
- La positivité (lacune (iv)) : le théorème 7 de BJ (densité > 0 partout si Σ r_k diverge, ici pour σ ≤ 12) donnerait
  c_h(σ₁, σ₂) > 0 pour 11,5 < σ₁ < σ₂ ≤ 12 ; sa preuve (§ 39–40) utilise une proposition élémentaire écrite pour une
  seule série. **Non étendue ici.**
- Les inégalités de Cauchy pour ψ‴ et la constante C sont à écrire en détail ; le lemme de van der Corput est cité
  sous sa forme standard (ordre 1 avec φ′ monotone : 2/λ ; ordre 2 : 8/√λ).

## Addendum 3 (29 déc. 2026) : le passage de log G_n à G_n (théorème 12 de BJ) est lu

Rédigé avec l'assistance d'une IA (Claude). Les addenda précédents ne sont pas modifiés.
Pages 156–158 lues. Le théorème 12 de BJ passe de la loi de log ζ_n à celle de ζ_n par la seule application x ↦ eˣ :
μ(E) = μ_log(log E), ν(E) = ∫_{log E} e^(2 Re x) ν_log(dx), densités F(x) = |x|^(−2) Σ_{log x} F_log(log x) et
G(x) = Σ_{log x} G_log(log x), sommes convergentes grâce aux majorants K e^(−λ|x|²) du théorème 6. La preuve n'utilise que
les densités, leur continuité en (x, σ) et ces majorants : **elle s'applique telle quelle à G_n**, dès que les théorèmes 5,
6, 9 valent pour log G_n (addendum 2). L'identification des lois sur le tore avec les lois asymptotiques de G_n(σ + it)
(§ 45 et § 50 de BJ) n'utilise que l'indépendance linéaire des log p, la même ici.
Il reste donc, pour la lacune (ii) : la relecture de l'esquisse de l'addendum 2 (estimation (54) uniforme). La positivité
(lacune (iv)) reste ouverte : la preuve du théorème 7 (§ 38–40) utilise la convexité des courbes θ ↦ l(r e^(2πiθ)) et une
proposition sur deux facteurs ; l'extension à des l_p distincts n'est pas faite.
