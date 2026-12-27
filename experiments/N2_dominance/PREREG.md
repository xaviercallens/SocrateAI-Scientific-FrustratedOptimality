# PREREG N2 — copie mot pour mot de la section N2 de la consigne

Prédictions N2-a, N2-b, N2-c écrites le 25 déc. 2026 (consigne sha256 c477e9d6…), inchangées sauf le
compte « 18 valeurs » corrigé le 26 déc. après N1 (ne touche aucun seuil). Figé ici le 26 déc. avant calcul.

**Déclaration avant calcul (non aveugle en partie).** En préparant ce lot, j'ai refait de tête
l'estimation ζ(σ−11) ≈ 1 + 24h/A : pour h = 2 elle donne σ_dom ≈ 13,2, **au-dessus** du seuil 12,95 de
N2-c. Je m'attends donc à ce que **N2-c échoue**. Le seuil n'est pas modifié.

**Méthode fixée avant calcul.** Les coefficients a_c(n) = A·σ₁₁(n) + c·τ(n) sont ≥ 0 pour −A ≤ c
(|τ(n)| ≤ σ₁₁(n), à vérifier numériquement jusqu'à N). Donc Σ_{n≥2} a(n) n^(−σ) = Z_c(σ) − a(1), fonction
décroissante de σ, et σ_dom(h) est l'unique solution de A·ζ(σ)ζ(σ−11) + c·L(Δ,σ) = 48h pour h ≥ 2
(resp. = A + c + ... avec a(1) = 2A pour c = +A). Pour Leech (a(1) = 0) : Σ_{n≥2} a(n) n^(−σ) = 2·a(2)·2^(−σ).
Encadrement par bissection, signes certifiés en Arb ; L(Δ,σ) = Σ_{n≤N} τ(n) n^(−σ) + queue, queue bornée
par 2·N^(7−σ)/(σ−7) (Deligne et d(n) ≤ 2√n, †), N = 3000.
Non-vacuité : balayage étage X pour h = 2 seulement, 12,02 ≤ σ ≤ σ_dom, 0 < t ≤ 200, puis certificat
d'enroulement (même critère que Z0-d). Témoin négatif c = 0 : borne inférieure du produit eulérien à
σ = 12,05, valable à toute hauteur.

### N2 — Le « miroir de Leech » et la courbe σ_dom(h)

- Observation à tester : le seuil a(1) = 2A ≈ 189,64 de FD-M6 / F22 est c = +A, l'opposé de Leech.
- Estimation grossière faite avant de figer (à refaire) : pour c > −A, a(1) = 24h ≠ 0 et la
  dominance donne à peu près ζ(σ−11)·ζ(σ) − 1 ≈ 24h/A ; pour c = +A cela met σ_dom près de 12,4.
  Pour Leech, a(1) = 0 et σ_dom = 13,412 (F2), σ* = 12,926 (F8).
- Prédictions figées :
  - **N2-a (pas de miroir en σ*).** σ_dom(+A) ∈ [12,30 ; 12,55] et donc σ*(+A) < 12,60 < σ*(−A).
    L'hypothèse « miroir » (|σ*(+A) − σ*(−A)| ≤ 0,05) est prédite **fausse**.
  - **N2-b (monotonie).** Sur les 18 valeurs distinctes de h ≥ 2 des réseaux de Niemeier à racines (corrigé le 26 déc., voir N1),
    σ_dom(h) est strictement décroissante en h, et σ_dom(46) ∈ [12,03 ; 12,15].
  - **N2-c (Leech isolé).** σ_dom(h = 2) ≤ 12,95 : le saut entre Leech (13,412) et son plus proche
    voisin 24A₁ dépasse 0,4.
- Étage B : σ_dom(h) certifié en Arb pour les 18 h ≥ 2 et h = 0 (réutiliser `certify_dominance.py`, queue bornée
  par Deligne |τ(n)| ≤ d(n)·n^(11/2)).
- Témoins : positif = retrouver 13,412 pour h = 0 ; négatif = c = 0 (Eisenstein seul) ne doit
  donner **aucun** zéro avec Re s > 12 sur la fenêtre testée (dire la fenêtre) ; non-vacuité =
  au moins un zéro certifié pour un h ≥ 2.

