# Consigne Claude Code — nouvelles pistes pour les articles 2 et 3

Rédigée par Claude (Fable 5.2, session mobile de Xav) le 25 déc. 2026. Dépôt :
`SocrateAI-Scientific-FrustratedOptimality`, à partir du tag `v3.16.3`.
Complète la consigne `CONSIGNE_CLAUDE_CODE_ARTICLE2_KNESER.md` (archive v9), ne la remplace pas.

**Statut de ce texte.** Aucun calcul n'a été fait pour l'écrire. Les estimations « grossières »
ci-dessous sont des calculs de tête à refaire en premier. Les faits de littérature marqués (†)
sont cités de mémoire : les relire à la source avant toute phrase d'article.

## 0. Règles (rappel, non négociables)

1. Lire `AGENTS.md`, `LL.md` (LL-13, LL-17 à LL-26), `RESULTS_LOG.md` (haut), puis
   `experiments/F21_niemeier/`, `F21b_mobius_twist/`, `F22_signed_mertens/`, `F44_temoins/`,
   `F45_alignement_cscl_zns/`, `F46`–`F48`. **Si une prédiction ci-dessous y est déjà testée,
   le tour devient une contre-vérification et on l'écrit.**
2. Chaque lot : fichier `PREREG.md` copié mot pour mot depuis la section correspondante,
   sha256, tag `prereg/<id>` **avant** le premier calcul. Un PREREG ne se modifie pas : addendum daté.
3. Tous les contrôles tournent au dry run (témoin positif, témoin négatif, non-vacuité).
4. Boucle chaude > 20 s : Rust (`rust/frustopt`) ; évaluateur rapide validé contre Arb avant usage.
   Étage X (f64) = candidats ; étage B (Arb, principe de l'argument, Rouché) = certificats.
5. Aucun palier posé ; « proposé » seulement. Vérification V2 (agy) due pour chaque lot. Échecs
   écrits sous l'ancien texte, sans réajustement.
6. Pas de nouveau nom sans nouveau théorème. Aucun lien avec 691-comme-signal, chtoucas
   absolus, Riemann, K3 : hors sujet ici.
7. Identité de commit : adresse GitHub noreply. Une branche par lot (`agora/claude/<id>`).
   Xav pousse, ouvre et fusionne les PR. Aucun contact avec un tiers.
8. Ordre : **Z0 d'abord** (pare-feu Dedekind / Epstein, ajouté le 26 déc.), puis article 2 (N1, N2,
   WENG6 de l'archive v9, N3, N4), puis article 3. Pas de lots en parallèle.

---

## État au 26 déc. 2026 (soir) — lots déjà exécutés par Claude hors dépôt (archive `Z0_N1_lots.zip`)

À **rejouer et vérifier** dans le dépôt (producteur ≠ vérificateur), pas à refaire à l'aveugle :

| Lot | Verdict | À faire dans le dépôt |
|---|---|---|
| Z0-c1, Z0-c3 | tenues (exact ; borne Arb 0,061) | rejouer `z0c.py`, taguer `prereg/Z0`, entrée au journal |
| Z0-c2 | **non concluant** (aucun zéro Re s > 1 pour t ≤ 200 ; erreur de conception écrite) | ne pas relancer ; voir Z0-e ci-dessous |
| Z0-d | tenue : 30 zéros hors droite certifiés dans la bande, le premier en 0,932970 + 15,668250 i ; 5 candidats non certifiés | rejouer `z0d.py` ; affiner les 5 ; relire le critère d'enroulement |
| Z0-a | **partiel** : dépôt et manuscrit OpenAI non lus | lire l'énoncé à la source ; compléter `literature/Z0_dedekind_vs_epstein.md` |
| Z0-b | brouillon, cases « ? » | compléter `docs/EULER_PRODUCT_TABLE.md` avec les fichiers Lean exacts |
| N1 | **échec au premier passage** (table de mémoire fausse sur A₇²D₅²) ; exact après addendum 1, non aveugle | **confronter les 24 ordres à Conway–Sloane, table 16.1**, puis rejouer |

**Z0-e (optionnel, nouveau tour à pré-enregistrer, Rust).** Zéros de partie réelle > 1 de Z_{x²+5y²} :
chercher d'abord dans la littérature (†, Balanzario–Sánchez-Ortiz 2007, Bombieri–Ghosh 2011) une
hauteur tabulée pour la fonction de Davenport–Heilbronn, qui sert de témoin positif ; ne lancer le
balayage que si une fenêtre contenant un zéro connu est identifiée. Sinon, laisser.

| N2 | N2-a **tenue** (σ_dom(+A) = 12,4172 : pas de miroir) ; N2-b **tenue** (décroissante, 13,1779 → 12,0826) ; N2-c **FAUSSE** (σ_dom(2) = 13,1779 > 12,95 ; saut 0,233) | rejouer `n2.py` ; confronter 13,41107 au chiffre exact de F2 |

(Ligne N2 ajoutée le 26 déc. au soir ; elle prolonge le tableau ci-dessus.)

**Prochain lot : WENG6 (archive v9), puis N3.** Pour N3, la borne σ_dom du tableau `N2_dominance/RESULT.md`
fixe la fenêtre de recherche en σ pour chaque h ; pour h = 2 un zéro est déjà certifié en 12,366224 + 14,008193 i.

---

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

## ARTICLE 2 — la famille de Niemeier à un paramètre

**Cadre (†, classique).** Pour un réseau pair unimodulaire L de rang 24 et de nombre de Coxeter h,
θ_L = E₁₂ + c·Δ, avec A = 65520/691 et c = 24h − A (Leech : h = 0, c = −A). Donc, à un facteur
2^(−s) près,

    Z_c(s) = A·ζ(s)·ζ(s−11) + c·L(Δ, s),      a_c(n) = A·σ₁₁(n) + c·τ(n).

La zêta d'Epstein ne voit que h. Conséquence : **la prédiction D3 de la consigne v9 est retirée**
(elle répète D2) ; l'écrire en addendum, ne pas l'effacer.
On pose σ*(c) = sup{Re ρ : Z_c(ρ) = 0}, σ_dom(c) = la borne de dominance du premier terme non nul.

### N1 — Témoin positif exact (Siegel–Weil)

- Calcul : avec les 24 ordres |Aut(L)| de la littérature (†, Conway–Sloane, ch. 16, table 16.1 ;
  noter la source et la page), vérifier en rationnels exacts
  (i) Σ 1/|Aut(L)| = masse du genre (†, formule de Minkowski–Siegel, valeur à recalculer par les
  nombres de Bernoulli, pas à recopier) ; (ii) Σ (24·h_L)/|Aut(L)| = A · Σ 1/|Aut(L)|.
- Prédiction figée : (i) et (ii) tiennent **exactement** (écart 0 en `fractions`).
- Témoin négatif : remplacer un seul |Aut| par son double : (i) et (ii) doivent échouer.
- Si (i) ou (ii) échoue : arrêt, la table est mal transcrite ; ne rien conclure d'autre.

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

### N3 — σ*(h) aux 19 valeurs, et lien avec le changement de signe de F22

- Calcul : zéro le plus à droite trouvé (étage X, Rust, t ≤ 1000) puis certifié (Arb) pour chaque h ;
  encadrement [zéro certifié ; σ_dom certifié]. **Ne pas appeler σ* ce qui n'est qu'un zéro trouvé.**
- Prédictions figées :
  - **N3-a.** Le zéro certifié le plus à droite décroît avec h (Spearman ≤ −0,8 sur 18 points).
  - **N3-b.** Le nombre de changements de signe de M_L(x) sur [1 ; 10⁵] (F22) chute entre h = 7
    et h = 8 : rapport (h=7)/(h=8) ≥ 5. Critère d'échec de FD-M6 conservé (h = 8 > 50 changements).
- Si N3-b tient et N2-a aussi : le seuil 2A agit sur le **signe de m(pq)** (algèbre de F22), pas sur
  la position des zéros. L'écrire ainsi ; ne pas parler de « miroir ».

### N4 — Trous profonds (FD-L3) : littérature puis design, pas de calcul

- Lire (†) Conway–Parker–Sloane 1982 (23 orbites de trous profonds) et Conway–Sloane ch. 23–24
  (constructions « holy »), Borcherds (graphe des 2-voisins, Leech relié seulement à 24A₁),
  Chenevier–Lannes (p-voisin de Leech ssi p ≥ h). Écrire `literature/N4_revue.md` avec, pour chaque
  énoncé, la page.
- Question de design : la série décalée Σ |x + c_j|^(−2s) dépend-elle d'autre chose que de h_j ?
  Si la revue montre que non, **abandonner N4** et l'écrire (c'est le même piège que D3).
- Livrable : un PREREG proposé, non lancé. Porte humaine avant tout calcul.

### Ce que l'article 2 peut dire si tout tient

Un tableau de 24 lignes (h, c, |Aut|, σ_dom certifié, zéro certifié le plus à droite, changements de
signe), le témoin Siegel–Weil exact, et WENG6. Rien de plus. La « distance à Leech » se lit sur h ;
la dire comme un fait classique, pas comme une découverte.

---

## ARTICLE 3 — ce qui choisit les cristaux alignés

### C1 — Lemme à deux termes (papier, puis Lean)

- Énoncé : pour f(s) = a₁n₁^(−s) + a₂n₂^(−s), a₁a₂ ≠ 0 réels, n₁ < n₂, T = 2π/log(n₂/n₁), les zéros
  sont sur la droite σ₀ = log|a₂/a₁| / log(n₂/n₁), aux ordonnées kT si a₁a₂ < 0 et (k+½)T si a₁a₂ > 0.
- Livrable : preuve de cinq lignes dans `paper/`, puis `lean/Harmonic/TwoTermZeros.lean` compilé
  (`repro/lean_certify.sh`, axiomes standard). Vérifier d'abord `Harmonic.TwoLayer` : s'il le
  contient déjà, ne rien ajouter.
- Ce lemme est élémentaire : le présenter comme tel (LL sur la règle des intervalles musicaux).

### C2 — Indice de stabilité et séparation ZnS / CsCl

- Définition figée : I(X) = Σ_{n ≥ n₃} |a(n)| n^(−σ₀) / (|a(n₁)| n₁^(−σ₀)), les couches étant celles
  de l'article 1, σ₀ celui du lemme C1. I < 1 est la condition de Rouché la plus simple.
- Prédictions figées :
  - **C2-a.** I(ZnS) < I(CsCl).
  - **C2-b.** I(NaCl) < I(CsCl).
  - **C2-c (faible, n petit).** Sur les structures de F44–F48 ayant un compte d'alignement,
    la fraction alignée (±0,1·T) décroît avec I : Spearman ≤ −0,6. Avec moins de 6 structures,
    rapporter « non concluant » quel que soit le signe.
- Témoin négatif : NaCl à signes brouillés (F44 W4) — la règle de phase de C1 doit prédire le
  décalage d'un demi-battement observé (17/19 et 10/10) ; sinon C1 n'explique pas F44.
- Non aveugle : ZnS 11/11 et CsCl 6/9 sont déjà connus. C2-a est donc une **explication à tester**,
  pas une prédiction ; le dire dans le rapport.

### C3 — Hors échantillon : cuprite, pérovskite, wurtzite

- Ces structures n'ont pas servi à trouver la règle. Calculer I d'abord, écrire le classement,
  tag `prereg/C3`, **puis** compter les zéros alignés (fenêtre t et tolérance identiques à F45).
- Prédiction figée : la structure de plus petit I a la plus grande fraction alignée, celle de plus
  grand I la plus petite.
- Étage B obligatoire avant toute phrase d'article (complétude par principe de l'argument, comme F45).

### C4 — Polytypes (3C, 2H, 4H, 6H)

- Objet : SiC idéal (rapports c/a idéaux, charges ±1), hexagonalité 0 ; 1 ; 0,5 ; 1/3.
- Rappel : F48 (wurtzite) a raté sa prédiction ; lire son RESULT avant de commencer.
- Prédiction figée : le demi-plan sans zéro certifiable σ_c est monotone en hexagonalité, et
  |σ_c(2H) − σ_c(3C)| ≤ 0,08.
- Coût : estimer le nombre de nœuds comme dans `experiments/COST_P1.md` avant de lancer ; si
  > 24 h-cœur par polytype, s'arrêter à 3C et 2H et le dire.

---

## Rapport attendu (un par lot)

`experiments/<id>/RESULT.md` : prédiction (recopiée), verdict par critère figé, témoins, fenêtre,
erreur de troncature, ce qui n'est pas aveugle, palier **proposé**, commande de rejeu ; entrée dans
`RESULTS_LOG.md` dans le même commit ; ligne dans `VERIFICATION_REQUESTS.md`. Puis arrêt et
attente de Xav.
