# PA — Leech : σ* est-il atteint par un zéro ?

28 déc. 2026. Producteur : Claude (Claude Code, machine de Xav). Lot PA du PREREG `prereg/PINCE` (sha256 ad87494ed4f984b3…).
Aucun palier n'est posé ; deux V2 faites par agy le 28 déc. : accept_with_notes toutes deux (section 7). `paper/` n'a pas été touché. Aucun calcul de certification n'a été lancé.

Notations de `experiments/F8_decisive/A3_leech_sup/CERTIFICATE.md` (ci-après A3) : l_p, c_{p,k}, m_p, A(σ) = l_2(σ, π),
M(σ) = Σ_{p≥3} m_p(σ), h = A − M, G_σ(z) = exp Σ_p l_p(p^{−σ} z_p) ; pour σ > 12 (domaine d'A3:17-19, 27, où ζ(s)ζ(s−11) ≠ 0
et Σ_p m_p(σ) < ∞), Z(σ+it) = 0 ⇔ G_σ((p^{−it})_p) = 1. Plus bas, l_p(z_p) abrège l_p(p^{−σ*} z_p). Tout ce qui suit a lieu à σ ≥ σ₀ > 12,8.

## 1. Verdict de PA1 : cas (b) à la lettre, mais (a) s'en déduit

- **A3 n'énonce pas l'unicité.** A3:82 : « Not claimed: that sigma* equals the root of h exactly […], nor whether sigma* is
  attained by a zero or only approached. » Il certifie un encadrement et utilise θ* = (z_2 = −1, z_p = +1) comme point
  extrémal. **PA1 (pari sur (b)) est tenue à la lettre.**
- **Citation à corriger** : `program/FRONTIER_DIRECTIONS_2026-12.md:121` dit « By F8-A3, σ* is uniquely attained on T^∞ ».
  A3 ne le dit pas. Non modifié ici. Le PREREG lui-même (§0.1, lignes 8-9) reprend la même affirmation ; il n'est pas
  modifié (règle du PREREG), la correction est notée ici (constat F-01 de la V2).
- **Mais les lemmes d'A3 contiennent déjà l'unicité.** Il suffit de lire leurs cas d'égalité (section 2). Le PREREG
  s'attendait à un recouvrement du tore en dimension infinie ; l'argument proposé n'en a pas besoin.

## 2. Preuve proposée de (a) (étage C, à relire ; elle utilise les entrées B et L d'A3)

**(i) σ* est exactement une racine de h.** h est continue, h(s_neg) < 0 < h(s_pos), et h > 0 au-delà de s_pos (A3, §3).
Soit σ₀ la plus grande racine de h ; σ₀ ∈ ]s_neg ; s_pos[, donc σ₀ > 12,8. Pour σ > σ₀, h(σ) > 0, donc aucun zéro
(corollaire X, A3:49) : σ* ≤ σ₀. En σ₀, Σ_p l_p(θ*) = A(σ₀) − M(σ₀) = 0, donc G_{σ₀}(θ*) = 1, et le théorème R(b) d'A3
donne σ* ≥ σ₀. Donc σ* = σ₀ et A(σ*) = M(σ*).

**(ii) Unicité.** Soit z sur le tore avec G_{σ*}(z) = 1. La preuve du lemme E (A3:41) donne Σ_p l_p = 0. Alors

    A(σ*) ≤ |l_2(z_2)| = |Σ_{p≥3} l_p(z_p)| ≤ Σ_{p≥3} m_p(σ*) = M(σ*) = A(σ*),

où la première inégalité est le lemme P2 (A3:43). Toutes sont donc des égalités.
- *Premier 2.* P2 prouve |l_2|² − A² ≥ 4y³ sin²(φ/2) B(y), avec z_2 = −e^{iφ} et B(y) > 0 dès σ ≥ 12,8 (certifié :
  B ≥ 1,3·10⁸). L'égalité force sin(φ/2) = 0, donc **z_2 = −1**, et l_2 = A(σ*).
- *Premiers p ≥ 3.* Écrivons z_p = e^{iθ_p}. Alors Σ_{p≥3} l_p = −A(σ*) = −M(σ*). En partie réelle :
  Σ_{p≥3} Σ_k c_{p,k} p^{−kσ*} (1 − cos kθ_p) = 0. Tous les termes sont ≥ 0 et c_{p,1} > 0 (A3:26), donc cos θ_p = 1,
  c'est-à-dire **z_p = 1 pour tout p ≥ 3**. ∎

La queue n'est pas tronquée : la positivité des c_{p,k} (Deligne) règle tous les premiers à la fois. C'était le « point dur » du PREREG.

**(iii) Conséquence.** Un zéro ρ avec Re ρ = σ* donnerait (p^{−i Im ρ})_p = θ*, donc 2^{−it} = −1 et 3^{−it} = 1,
ce que `no_real_time` exclut. **Donc, si (i) et (ii) sont validés, σ*(Λ₂₄) n'est atteint par aucun zéro.**

**Dépendances.** Lemmes E et P2 et théorème R d'A3 (écrits à la main ; A3 dit lui-même que sa seconde exécution n'a pas été
revérifiée), borne de Deligne, B(y) > 0 et signes de h (Arb). Rien ne dépend de la largeur 4,26·10⁻³¹.

## 3. Lean

| énoncé | fichier | statut |
|---|---|---|
| `no_real_time` : ¬ ∃ t : ℝ, 2^(−it) = −1 ∧ 3^(−it) = 1 | `lean/Harmonic/BohrPoint.lean` | compile, axiomes standard |
| `not_attained` : relèvement de Bohr + unicité sur le tore ⇒ aucun zéro de Z sur Re s = σ | idem | compile, axiomes standard ; **conditionnel**, les deux hypothèses sont dans l'énoncé |
| M1 (sans la condition sur 3), M2 (−1 → 1), M3 (3 → 4) | `experiments/PINCE/PA/BohrPointMutants.lean` | chaque énoncé mutant est **réfuté dans Lean** (t = π/log 2 ; t = 0 ; t = π/log 2) |

Aucun `sorry`. L'unicité (section 2) n'est **pas** formalisée. `not_attained` est énoncé pour Z et F quelconques, pas pour Leech.
Le lemme arithmétique n'est pas neuf dans le dépôt : `octave_periods_incommensurable` (`TwoLayer.lean`) en est très proche.

## 4. Plan de certification de l'unicité (proposé, non lancé)

1. **Relecture V2 de la section 2** par une autre famille, avec le lemme P2 redérivé, y compris son cas d'égalité.
2. **Recalcul indépendant de B(y) > 0 à σ = 12,8** et du signe de h aux deux bornes, autre code et autre bibliothèque.
   A3 mesure 815 s pour l'exclusion complète ; B(y) seul est un calcul court.
3. **Lean** : le cas d'égalité comme lemme abstrait (coefficients ≥ 0 sommables, premier coefficient > 0), puis P2.
   Cela remplacerait `huniq` par des hypothèses numériques. Budget non mesuré.
4. **Bras faux.** (1) Même argument à σ ≤ 12,6 : `lemma_min_pi_output.txt` donne seulement une borne inférieure négative de B(y), donc « B > 0 »
   n'y est pas certifié et l'argument doit s'arrêter ; B(y) < 0 lui-même est établi par l'encadrement bilatère de la V2
   (B(2^{−12,6}) = −899 178 834,32…, changement de signe en σ_B ≈ 12,7707 ; constat F-02).
   (2) Fonction plantée où le minimum de |l_2| est pris en deux points conjugués : le vérificateur doit refuser l'unicité.
   (3) Fonction dont σ* est atteint : (1 − 2^{−s})ζ(s) − (3/4)ζ(s), zéros sur Re s = 2 (Righetti, arXiv:1506.05716, p. 4) ;
   la chaîne ne doit pas y conclure « non atteint ».
   (4) Concurrente figée : « il existe un second zéro sur le tore à σ* ».

**Recouvrement du tore par la méthode de `F42`** : à garder seulement comme repli si la relecture casse la section 2. Un tel recouvrement
échouerait de toute façon près de θ*, où |F| tend vers 0 : il faudrait là un argument local comme celui de la section 2.
Je n'en estime pas le coût, faute de mesure.

## 5. Verdicts des prédictions

- **PA1** : tenue à la lettre ((b)) ; (a) se déduit d'A3 par cas d'égalité.
- **PA2** : « (a) est vrai » est soutenu par la preuve proposée. « Se certifie avec la méthode de `F42` en moins de 48 h-cœur » n'est **pas testé**.
- **PA3** : **manquée sur la longueur**. Le lemme compile avec les axiomes standard, mais prend 43 lignes non vides, pas moins de 40.

## 6. Littérature (recherche courte, pas une preuve de nouveauté)

Righetti (arXiv:1506.05716v2, texte relu en ligne) définit σ* comme borne supérieure ; sa preuve du corollaire 1.1 traite
séparément « σ* est la partie réelle d'un zéro » et « ne l'est pas », sans trancher en général. Deux recherches (alphaXiv, web) n'ont
pas trouvé d'énoncé sur l'atteinte de σ* pour Leech. **Non lus** : Bombieri–Ghosh 2011, Bombieri–Mueller 2008, thèse de Righetti.
La non-atteinte par cas d'égalité est un argument court ; il peut être connu pour des fonctions voisines. Ne pas écrire « nouveau » avant ces lectures.

## 7. Contre-vérification V2 (agy, autre famille, 28 déc.)

Deux V2 indépendantes existent. L'une, faite sur une machine distante, est entrée dans `main` par la PR 65 (`PA/V2_agy/`,
accept_with_notes, mpmath 60 chiffres, deux mutants Lean). L'autre, locale, est décrite ci-dessous.


Rapport : `PA/V2_agy_local/REPORT.md` (chemins machine masqués par `$REPO`, `$PY`, `$LOCK`, `$PATH_MASKED`), brief `BRIEF.md` et
`BRIEF_continuation.md` (la première session a atteint sa limite de 40 min avant d'écrire le rapport ; une session courte l'a écrit
à partir de ses sorties). **Verdict : accept_with_notes.** La V2 ne trouve aucune faille dans la section 2 :
- recalcul indépendant (mpmath.iv, N = 300 000) de h(s_neg) < 0 < h(s_pos) ; m₂ + M = 0,6358 < 2π à σ = 12,8 ;
- 2^σ h(σ) strictement croissante sur [12,8 ; ∞) : la racine de h y est unique ;
- recouvrement de θ₂ ∈ [0 ; π − 10⁻⁵] : |l₂| − M ≥ 1,6·10⁻¹⁴ ; aucune seconde configuration réelle, 200 départs aléatoires
  sur T¹⁰ sans second zéro ; près de σ*, les zéros approchent θ* par paires conjuguées en √ε (repli d'un col, pas de zéro à σ*) ;
- B(y) par quatre méthodes (Fraction, mpmath.iv, forme close, Arb) ; c_{2,k} recalculés ;
- Lean : `BohrPoint.lean` et les mutants recompilés ; `V2_BohrPointAudit.lean` ajoute le lemme d'égalité abstrait en dimension
  infinie (`infinite_prime_real_part_uniqueness`), la satisfiabilité conjointe de `hlift` et `huniq`, et trois mutants (M4 à M6)
  réfutés, axiomes standard.
Constats : F-01 (PREREG §0.1, noté en section 1), F-02 (borne unilatérale, corrigé en section 4), F-03 (domaine σ > 12, corrigé
dans les notations), F-04 (positif : `not_attained` non vide, et l'unicité aux premiers impairs y est indispensable).
La preuve de la section 2 reste **proposée** : une V2 ne pose pas de palier. Le palier est à poser par Xav.
