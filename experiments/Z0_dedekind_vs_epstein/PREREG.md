# PREREG Z0 — copie mot pour mot de la section Z0 de la consigne (sha256 de la consigne : 97f0d1c6afb19a7e907069f3ab8125fb7f854e43f3aaa98e2c3ca4e4457d69d3)

Figé le 26 déc. 2026 avant le calcul. **Non aveugle sur un point** : Z0-c1 avait été testée pour n ≤ 300 (vraie) en écrivant la consigne.
Méthode d'évaluation ajoutée avant calcul (ne change aucun critère) : Z_{Q1} = ζ(s)L(s,χ₋₂₀) + L(s,χ₋₄)L(s,χ₅) (théorie des genres, †), vérifiée coefficient par coefficient avant usage ; fonctions L évaluées en boules (python-flint).

## Z0 — Pare-feu : zêtas de Dedekind contre zêtas d'Epstein de réseaux (ajout du 26 déc. 2026)

**Origine.** Une note de suivi tierce (dépôt GitHub `etblink/math`, issue 8, ouverte le 13 déc. 2026,
rédigée avec un assistant IA, sans relecture indépendante) demande, dans une seule ligne de sa liste
de contrôle, de « distinguer les zêtas de Dedekind des zêtas d'Epstein de réseaux » en lisant les
manuscrits d'OpenAI (familles 379 et 382–384 du dépôt `openai/math`, instantané `0a7d702ba75d`).
La note ne contient **aucun résultat** sur ce point ; elle n'est pas une source. Nous faisons le
travail nous-mêmes, parce que c'est exactement notre terrain et qu'un lecteur pressé pourrait croire
que « hypothèse de Riemann étendue annoncée » et « zéros hors de la droite certifiés » se contredisent.

**Le fait à écrire proprement (†, classique, à relire à la source).** Pour un corps quadratique
imaginaire K de discriminant D, w·ζ_K(s) = Σ_Q Z_Q(s), la somme portant sur les h(D) classes de formes
quadratiques binaires réduites de discriminant D. Seule la **somme** a un produit eulérien. Dès que
h > 1, chaque Z_Q prise seule a des zéros de partie réelle > 1 (Davenport–Heilbronn 1936 ; voir aussi
Potter–Titchmarsh, Bombieri–Hejhal). Une hypothèse de Riemann pour les zêtas de Dedekind ne dit donc
rien d'une zêta d'Epstein isolée, et encore moins d'une somme de réseau chargée.

### Z0-a — Lecture des énoncés (aucun calcul)

- Lire **l'énoncé seul** (pas la preuve) du manuscrit OpenAI « The extended Riemann hypothesis for
  Dedekind zeta functions » et de ce que couvrent les familles 379, 382–384 ; lire la page de
  vérification indépendante (A. Sutherland) et noter ce qu'elle couvre et ne couvre pas. La note
  tierce signale que les bornes tensorielles générales sont hors du périmètre vérifié : le confirmer
  ou l'infirmer à la source.
- Livrable : `literature/Z0_dedekind_vs_epstein.md`, une page : objet exact de chaque annonce
  (quelles fonctions L, quelles hypothèses), statut (annoncé / noyau Lean / relu), et une phrase :
  « nos résultats portent sur des séries sans produit eulérien et ne sont ni impliqués ni contredits ».
- Aucune de ces annonces ne devient une hypothèse d'un de nos énoncés. Les corollaires conditionnels
  existants (D5, D6 sous RH/GRH) restent conditionnels ; ne pas les promouvoir.

### Z0-b — Tableau de classement de nos séries

- Livrable : `docs/EULER_PRODUCT_TABLE.md`, une ligne par série du dépôt (A2, réseau carré, damier,
  triangulaire, E8, Leech, les 23 Niemeier à racines, NaCl, CsCl, ZnS, diamant, pent2, cuprite,
  pérovskite, wurtzite, chaîne de Fibonacci) avec : produit eulérien oui/non ; factorisation exacte
  si elle existe (avec le fichier Lean qui la prouve : `Harmonic.Checkerboard`, `Harmonic.Triangular`…) ;
  « couverte par une hypothèse de type Riemann : oui / non / seulement la partie Eisenstein » ;
  zéros hors droite certifiés (référence F..).
- Contrôle : toute ligne « produit eulérien : oui » doit citer une identité prouvée ou une source ;
  toute ligne « zéros hors droite certifiés » doit être « produit eulérien : non ». Une ligne qui
  aurait les deux est une alerte : arrêt et entrée dans `LL.md`.

### Z0-c — Témoin exact en nombre de classes 2

- Objet : D = −20, formes Q₁ = x² + 5y² et Q₂ = 2x² + 2xy + 3y², K = ℚ(√−5), w = 2.
- Prédictions figées :
  - **Z0-c1 (exacte).** Pour tout n ≤ 10⁴, r_{Q₁}(n) + r_{Q₂}(n) = 2·Σ_{d|n} χ₋₂₀(d), en entiers.
  - **Z0-c2.** Z_{Q₁} a au moins un zéro certifié (Arb, principe de l'argument) avec Re s > 1 et
    0 < Im s ≤ 200. Si aucun n'est trouvé dans cette fenêtre : « non concluant », pas « négatif »
    (l'existence est un théorème, pas la hauteur).
  - **Z0-c3 (témoin négatif).** Sur la même fenêtre, la somme Z_{Q₁} + Z_{Q₂} n'a **aucun** zéro avec
    Re s ≥ 1,05 (dominance certifiée du produit eulérien), et x² + y² (h = 1) non plus.
- Mutant : remplacer Q₂ par 2x² + 3y² (discriminant −24) doit faire échouer Z0-c1.
- Coût attendu : quelques minutes ; Python + python-flint suffisent, pas de Rust.

### Ce que Z0 apporte aux articles

Un paragraphe « Rapport aux hypothèses de Riemann » pour l'article 2 (et, si Xav le décide, un
erratum de clarté pour l'article 1) : nos zéros au-delà de l'abscisse vivent dans la partie de la
série qui n'a pas de produit eulérien ; pour un Niemeier, Z_c = A·ζ(s)ζ(s−11) + c·L(Δ,s), seule la
somme pondérée du genre (N1) redonne un produit. Z0-c est l'exemple de poche de ce mécanisme.
Rien d'autre : pas de lien avec la « géométrie tensorielle arithmétique », que nous n'avons pas lue.

---

