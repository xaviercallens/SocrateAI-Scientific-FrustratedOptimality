# F1-rev — revue de littérature : zéros de la zêta d'Epstein de Leech dans Re s > 12

Date : 14 décembre 2026. Statut : **revue partielle, à confirmer par un humain** (règle 3 de
`AGENTS.md`). Rédigée par Claude ; aucun autre agent ni relecteur n'a encore rejoué les recherches.

## Question

Existe-t-il, dans la littérature, des résultats sur les zéros de
ζ_Λ(s) = Σ |x|^{-2s} (réseau de Leech, n = 24) dans son demi-plan de convergence absolue Re s > 12,
et le calcul de `experiments/F1_leech_zeros/` (trois zéros certifiés, 12,22 ≤ Re s ≤ 12,39,
0 < Im s ≤ 60) est-il nouveau ?

## Verdict

**Je n'ai trouvé aucun article qui traite ces zéros.** Le contexte théorique rend leur existence
attendue, mais je n'ai pas trouvé de calcul explicite ni de certificat pour le Leech.
« Non trouvé » n'est pas « inexistant » : voir Limites.

## Ce qui est connu (avec le niveau de lecture)

Niveaux : **T** = passage lu dans le texte téléchargé ; **R** = vu seulement dans un résumé de
moteur de recherche, à vérifier sur la source.

| Source | Contenu utile | Lu |
|---|---|---|
| Davenport–Heilbronn, *J. London Math. Soc.* 11 (1936) ; Voronin ; Bombieri–Müller | Formes binaires de nombre de classes > 1 : une infinité de zéros dans Re s > 1 (convergence absolue), par presque-périodicité de Bohr. | R |
| Saias–Weingartner, *Acta Arith.* 140 (2009), [arXiv:0807.0783](https://arxiv.org/abs/0807.0783) | Série de Dirichlet à coefficients périodiques : pas de zéro dans Re s > 1 seulement si c'est un polynôme de Dirichlet fois une fonction L. Ne s'applique pas telle quelle à Leech (coefficients non périodiques). | R |
| Strömbergsson–Södergren, [arXiv:1305.1333](https://arxiv.org/abs/1305.1333) | Pour **presque tout** réseau de covolume 1 de dimension n, E_n(L,s) a une infinité de zéros dans Re s > n/2 ; formule explicite de σ_L = sup Re ρ pour ces réseaux. Leur méthode exige que les |v|² soient linéairement indépendants sur Q, ce qui échoue pour un réseau à Gram entier comme Leech (exposants entiers) ; et « presque tout » ne dit rien d'un réseau précis, l'ensemble des réseaux rationnels étant de mesure nulle. | T (résumé, introduction, Prop. 1) |
| Steuding, *Publ. Mat.* (2007), vol. extra, [pdf](https://ddd.uab.cat/pub/pubmat/pubmat_a2007vEXTRA/pubmat_a2007vextrap221.pdf) | L'exemple (5) est ζ(s; L24), le Leech ; « Nothing definite is known about the distribution of zeros of the function (5) ». | T |
| Ribeiro–Yakubovich, [arXiv:2112.10561](https://arxiv.org/abs/2112.10561) | Zéros sur la droite critique de classes de séries de Dirichlet ; exemple octonaire Z_8 = 240·2^{-s}ζ(s)ζ(s−3) (E8), produit eulérien. | T (exemple Z_8 seulement) |
| Travěnec–Šamaj, [arXiv:1909.07112](https://arxiv.org/abs/1909.07112) | Zéros hors droite critique pour le réseau hypercubique Z^d. | T (résumé) |
| Bétermin, [arXiv:2110.09368](https://arxiv.org/abs/2110.09368) | Zéros critiques et non critiques en dimension 2. | T (résumé) |
| Lamzouri, [arXiv:1907.06387](https://arxiv.org/abs/1907.06387) ; Gonek–Lee ; Bombieri–Hejhal (Duke 1995) | Zéros dans la bande 1/2 < Re s < 1, formes binaires rationnelles. Autre région que la nôtre. | T (résumé) |
| Coulangeon, [arXiv:math/0611735](https://arxiv.org/abs/math/0611735) | D4, E8 et Leech sont des minima locaux stricts de la zêta d'Epstein **réelle** pour tout s > 0. Pas de zéros complexes. | R |
| Robles et al., [arXiv:2612.10574](https://arxiv.org/abs/2612.10574) (déc. 2026) | « La plupart des résultats rigoureux concernent les formes binaires » ; la distribution des zéros en dimension n reste « considérablement moins comprise ». | T (introduction) |
| Raveh, [arXiv:2509.06128](https://arxiv.org/abs/2509.06128) | Zéros de la fonction thêta des réseaux Γ_{4k} dans le plan de τ, pas de la zêta dans le plan de s. Autre objet. | T (résumé) |

Aucun de ces textes ne contient le mot Leech dans le contexte de zéros de la zêta, à l'exception de
Steuding (qui dit ne rien savoir). Aucune prépublication de 2024 à 2026 trouvée sur ce sujet précis.

## Ce que cela dit sur nos résultats

1. **Existence de zéros dans Re s > 12 : attendue.** Z(s) = (65520/691)(ζ(s)ζ(s−11) − L(Δ,s)) est
   une combinaison de deux séries qui ne sont pas proportionnelles à un produit eulérien ; c'est le
   cadre de Davenport–Heilbronn et de Bohr. Notre ton « ce n'est pas surprenant » dans le README est
   justifié.
2. **Valeurs explicites et certificat : rien de comparable trouvé** pour le Leech. C'est la seule
   chose que nous revendiquons, comme calcul, pas comme théorème nouveau de théorie des nombres.
3. **Borne supérieure (nouveau, numérique, non certifiée).** Comme a(n) = r_Λ(n) ≥ 0, le terme
   a(2)·2^{-s} domine la série dès que Σ_{n≥3} a(n)n^{-σ} < a(2)2^{-σ}. Le script
   `experiments/F1_leech_zeros/dominance.py` donne σ\* ≈ 13,411 (sortie archivée dans
   `dominance_output.txt`) : plus aucun zéro pour Re s > 13,411. Donc, **numériquement**,
   12,3840 ≤ sup Re ρ ≤ 13,411. C'est un argument élémentaire que nous n'avons trouvé écrit nulle
   part pour le Leech ; il est probablement connu en général. Il n'est pas encore en arithmétique
   d'intervalles. Il montre que la fenêtre de recherche (jusqu'à Re s = 16,1) dépassait largement
   ce qui était nécessaire en Re s.
4. **Comparaison avec Strömbergsson–Södergren.** Leur σ_L générique est de l'ordre de n. Nous
   n'avons pas calculé ce que donnerait leur formule pour le premier terme de Leech ; la comparaison
   (« Leech se comporte-t-il comme un réseau générique ? », `RESEARCH_DIRECTIONS.md` §6) reste à faire.

## Limites de cette revue

- Recherche web seulement (moteurs généraux, arXiv, résumés). **Pas d'accès à MathSciNet, zbMATH ni
  Google Scholar** : un article publié dans une revue sans prépublication peut m'avoir échappé.
- Aucun des articles n'a été lu en entier. Pour Davenport–Heilbronn, Voronin, Bombieri–Müller,
  Saias–Weingartner, Gonek–Lee, Coulangeon, je n'ai vu que des résumés de recherche (niveau R).
- Je n'ai pas cherché dans la littérature sur la classe de Selberg et les combinaisons linéaires de
  fonctions L (Kaczorowski–Perelli, Hejhal), qui pourrait contenir un énoncé général couvrant Leech.
- Le seul document de 2007 qui nomme le Leech est un survey ; une réponse dans un article de recherche
  entre 2007 et 2026 reste possible.

## À faire (par un humain, ou un second agent)

1. Recherche zbMATH / MathSciNet : « Epstein zeta » + « Leech » ; « Epstein zeta » + « unimodular » ;
   articles citant Steuding 2007.
2. Lire Steuding en entier et, si besoin, écrire à l'auteur.
3. Lire Saias–Weingartner et Bombieri–Hejhal pour voir si l'argument s'étend aux coefficients de Leech.
4. Calculer la prédiction de Strömbergsson–Södergren pour le Leech (premier terme a(2)2^{-s}).
5. Rendre la borne σ\* ≈ 13,411 rigoureuse (Arb) avant de l'écrire dans l'article.
