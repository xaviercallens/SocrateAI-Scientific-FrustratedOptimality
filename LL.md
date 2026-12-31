# LL.md — journal des leçons

## LL-1 (14 déc. 2026) — ordre des arguments de `gamma_upper` dans python-flint
Le premier certificat Arb donnait un enroulement nul, en contradiction avec deux calculs
mpmath. Cause : `acb.gamma_upper(s, x)` appelé comme fonction non liée calcule Γ(x, s),
pas Γ(s, x). Correct : `acb(x).gamma_upper(s)`. Détecté par comparaison point par
point avec `mpmath.gammainc`. Règle : tout appel de fonction spéciale dans un
certificat est d'abord comparé à une seconde implémentation.

## LL-2 (14 déc. 2026) — la forme complétée Λ(s) est inutilisable en boules
Près de Im s ≈ 23, Λ(s) ≈ 10⁻¹² est la somme de termes d'ordre 1 : l'arithmétique par
boules perd tout. Solution : dans Re s > 12, certifier Z(s) = (65520/691)(ζ(s)ζ(s−11) −
L(Δ,s)) directement, avec reste de L(Δ,s) borné par Deligne.

## LL-3 (14 déc. 2026) — marge de la borne de reste
La borne de reste supposait Re s ≥ centre − 1,01h, mais les boules du bord gauche
descendent à centre − h − h/K. Corrigé en 1,1h (valable pour K ≥ 32). Certificat
relancé, résultat inchangé.

## LL-4 (14 déc. 2026) — D6 et la convention de Mathlib en s = 1
`riemannZeta 1` a une valeur finie conventionnelle dans Mathlib ; 240 ζ(s) ζ(s−3)
définie naïvement s'annule donc en s = 1 alors que la vraie fonction y est finie non
nulle. L'énoncé D6 exclut s = 1.


## LL-5 (14 déc. 2026) — statut de A2 et antériorité de U2
Le README et le résumé présentaient A2 comme universellement optimal sans réserve, et le
brouillon revendiquait U2. Relecture avant publication : la preuve pour A2 est une
prépublication d'OpenAI, et l'unicité périodique est déjà dans Faulhuber–Petersen
(arXiv:2611.06278). Textes corrigés. Règle : chercher l'antériorité avant d'écrire
« prouvé ici ».

## LL-6 (14 déc. 2026) — énoncés Lean : ce qui a dû changer pour typer
Première compilation de `D5D6Uniqueness.lean` (Mathlib `85e3a25e00`, Lean v4.34.0-rc2). Quatre changements, aucun
n'altère un énoncé D5 ou D6 :
1. `rA2` marquée `noncomputable` (dépend d'une instance non calculable de `ℤ`).
2. Commentaire de documentation `/-- -/` devant `variable` : interdit, remplacé par `/- -/`.
3. **À valider par Xav (changement de sens apparent).** `hχ : χ ≠ 1` n'apparaissait dans aucun énoncé : S1 et S2 étaient donc
   énoncés pour tout caractère modulo 3, y compris le trivial, pour lequel S1 est faux (Σ_{d∣n} 1 = nombre de diviseurs).
   Ajout de `include hχ in` devant S1 et S2 seulement. D5 n'a pas besoin de `hχ` et n'est pas modifié.
4. `lean-toolchain` aligné sur `v4.34.0-rc2` ; commit Mathlib épinglé dans `lakefile.lean`.
Règle : un énoncé jamais typé peut être faux ; compiler avant de figer.

## LL-7 (14 déc. 2026) — F1-bis : recherche étendue et fenêtre justifiée
`scan.py` (forme complétée) est inutilisable pour t grand : perte d'environ 0,68·t chiffres (LL-2). `scan_ext.py`
évalue Z directement avec Arb (N = 500). Fenêtre 12,1 ≤ σ ≤ 13,5, restreinte par la borne de dominance
(numérique, non certifiée) σ* ≈ 13,411. 14 zéros trouvés pour 0 < Im s ≤ 200, tous certifiés par `certify_ext.py`
(carrés de demi-côté 0,01, enroulement 1). **Aucune conclusion sur sup Re ρ** : la grille peut manquer des zéros.

## LL-8 (14 déc. 2026) — F2 : la borne de dominance est certifiée
`certify_dominance.py` (Arb, 200 bits, N = 500) : marge a(2)2^-σ₀ − R(σ₀) > 0 pour σ₀ = 13,412 (0,016025 ± 3e-7),
13,42 et 13,5. Donc aucun zéro dans Re s ≥ 13,412 (Tier B *proposé*). Accord avec la valeur flottante 13,4110697.
Hypothèse utilisée : a(n) = r_Λ(n) ≥ 0 (nombres de vecteurs). Rien n'est affirmé sur sup Re ρ dans [12,459 ; 13,412].

## LL-9 (14 déc. 2026) — F5 : 51 zéros jusqu'à Im s = 1000
Préenregistré (`prereg/F5`). `leech_scan 1000` (Rust, f64, ζ par Euler-Maclaurin N = 1000) : 51 zéros en 4 s, dont les
14 de F1-bis (écart 4,6e-14 avec Python). `certify_1000.py` : les 51 sont certifiés par Arb (enroulement 1). Difficulté :
`certify_Z.py` suppose un carré de demi-côté 0,01 ; pour un zéro à Re s = 12,0027 il sortait de Re s > 12 (assertion).
La variante essaie 10^-3 puis 10^-4 (7 zéros certifiés avec 10^-3 ou 10^-4). Plus grand Re ρ certifié : 12,696.
**Toujours aucune affirmation d'exhaustivité** : une grille peut manquer des zéros ; sup Re ρ ∈ [12,696 ; 13,412].

## LL-10 (14 déc. 2026) — F3 : ce que le Lemme 1 de Strömbergsson–Södergren permet et ne permet pas
Leur équation de dominance est exactement notre borne F2 (13,41107) mais n'est l'égalité sup Re ρ = σ_f que sous
indépendance des exposants sur ℚ : faux pour Leech. Ne pas écrire « sup Re ρ = 13,41 ». Dans la simulation de la loi
limite, la bissection plafonnée à σ = 6 tronque les quantiles ≥ 90 % (sortie `poisson_sigma_output.txt`) :
ne citer que les quantiles ≤ 75 %.

## LL-11 (14 déc. 2026) — F6x : un minimum numérique n'est pas une borne
Sur le tore de Kronecker, le minimum trouvé vaut ~1e-15 pour σ ≤ 12,9 (les 400 premiers termes s'annulent à la précision machine)
et dépasse le reste R_N dès σ = 13,0. L'échec d'un optimiseur local au-dessus de 13,0 ne prouve pas l'absence d'annulation ;
ne citer que « estimation heuristique σ_K ∈ ]12,9 ; 13,0[, Tier C ». Les bornes certifiées restent [12,696 ; 13,412].
Procédure : un `tee` vers fichier, pas `| tail` (tampon), pour lire les lignes partielles d'un calcul de 55 min.

## LL-12 (14 déc. 2026) — la borne certifiée est le bord du carré, pas son centre
Nous avons écrit « plus grand Re ρ certifié : 12,696 » (LL-8, LL-10, LL-11, README, brouillon Zenodo). Le certificat dit :
exactement un zéro dans le carré de centre 12,69635 et de demi-côté 0,01, donc **Re ρ > 12,6864**. La borne correcte est
sup Re ρ ∈ ]12,6864 ; 13,412[. Règle : citer la ligne du certificat (`certify_1000_output.txt`), jamais le centre arrondi.

## LL-13 (16 déc. 2026) — une revue de nouveauté limitée à arXiv et au mot « Epstein » manque les Zapiski POMI
La revue F1 (et les § I3/I4 de `experiments/LIT_REVIEW_2026-12/REPORT.md`) concluait qu'aucun article ne traitait des
zéros de Leech dans Re s > 12. La revue F4 (`literature/F4_revue.md`, vérifiée : `literature/F4_VERIFY.md`) a trouvé
deux sources manquées : **Proskurin 2012** (*Zap. Nauchn. Semin. POMI* 404, 214–221 ; *J. Math. Sci.* 193 (2013)
124–128), 3,2·10⁶ zéros calculés jusqu'à Im s ≤ 1 845 107, parties réelles dans [11,13 ; 12,85], non certifiés, sans
table ; et **Nakamura–Pańkowski 2016** (*J. Math. Anal. Appl.* 433, 566–577, cor. 1.6), qui **démontrent** l'existence
d'une infinité de zéros de ζ(s; L24) dans σ > 12. Proskurin n'a pas de version arXiv et son titre ne contient pas
« Epstein » : la requête zbMATH `Leech & Epstein` ne le trouve pas, `Leech & zeta` le trouve. NP16 ne cite pas
Steuding 2007 : les citations avant de Steuding n'y mènent pas ; celles de Proskurin (OpenAlex) y mènent.
Conséquence : le README (« Premier résultat ») et l'article (§ sec:zeros, item A1) revendiquaient à tort l'existence ;
corrigés le 16 déc. 2026. Ce qui reste à nous : des certificats (zéros explicites, σ₀ = 13,412, encadrement de sup Re ρ).
Règle : toute vérification de nouveauté passe par **zbMATH** (requête avec le nom de l'objet, sans le mot « Epstein »,
et variantes) **et par le suivi des citations** (avant et arrière, OpenAlex/Crossref) de chaque source trouvée, pas
seulement des surveys ; une recherche arXiv seule ne suffit pas.

## LL-14 (17 déc. 2026) — verdicts humains : tier A pour les jalons Lean de Leech, relecture de M5, raccord de F1
Décisions de Xav, données dans la session du 17 déc. 2026 (réponses « Oui » puis « Oui pour 1 et 2 aussi ») :
1. **Tier A** pour les jalons Lean vérifiés chacun par un second agent : M1, M1b, M1c, M2e, M2b, M2d, R1–R3, M3, M3′
   (forme disques, 51 zéros, et F6 : un zéro avec Re s > 12,6864) et M4. Route de compilation : `lean` simple à la
   version épinglée, un module à la fois, plus `leanchecker` (pas `lake build`, le disque racine est plein).
2. **M5** : Xav a relu les définitions `P`, `InB`, `s`, `Lam` en tête de `lean-m5/verify/Ground.lean` et les accepte
   comme la construction classique du réseau de Leech (code de Golay, construction B, translaté par
   (−3/2, 1/2, …, 1/2), norme Σxᵢ²/2). M5 passe en tier A, avec une base de confiance nommée : la bibliothèque tierce
   TauCeti (`d91980bd`, écrite par une IA, épinglée sur une seconde version de Lean, 4.36.0).
3. **Raccord de F1** : la fonction `a` de `lean/FrustratedOptimality/LeechZeros.lean` (jusqu'ici `sorry`) devient
   `leechCoeff`. Les trois énoncés figés restent mot pour mot ; ils deviennent des corollaires de M1, M3 et M4.
   Tier A seulement après la vérification indépendante de ce raccord (`lean/LEECH_F1_VERIFY.md`) : faite le même jour,
   accept_with_notes, sans défaut ; F1.0–F1.2 sont donc en tier A.
Ce que le tier A ne couvre pas : la complétude de la liste des 51 zéros sous la hauteur 985, la forme « un zéro par
carré » des certificats Arb, toute borne supérieure sur sup Re ρ autre que M2d (13,412), et l'encadrement F8 de
sup Re ρ (toujours tier B). Les articles Zenodo v3.8.0 et v1.0 ont été publiés avant ces décisions : ils écrivent
« tier A proposé » ; les corriger demande une nouvelle version, sur demande de Xav.

## LL-15 (17 déc. 2026) — une route de compilation non testée était cassée
Le README disait que `lake build` compilait les modules Leech. Premier essai réel depuis un clone neuf : les modules Leech
passent, mais `lake build` finit en **erreur**, car `LadderE1.lean`, importé par la racine et marqué « non compilé » depuis
le premier commit, ne typait pas : dans `MultiplicityEngine.divisible`, `∀ x m p` laissait Lean choisir `p : ℤ`.
Correction : `∀ x m p : ℕ` (sens inchangé : `p` est un nombre premier, converti en entier relatif dans la même ligne). De
plus `lake-manifest.json` n'était pas dans le dépôt ; il y est maintenant. Les preuves Leech elles-mêmes n'étaient pas touchées.
Règle : une commande écrite dans un README a été lancée telle quelle depuis un clone neuf, ou bien elle est marquée
« non testée ». `repro/lean.sh` et `repro/numeric.py` servent à cela.

## LL-16 (17–18 déc. 2026) — audit red team indépendant (Antigravity / Gemini, seconde machine) : 4 défauts de harnais et de documentation
Une seconde certification indépendante menée sur une autre machine (Ubuntu 24.04.5, Linux 6.18.65, 4× Intel Xeon 2,30 GHz)
et un autre modèle (Google Antigravity / Gemini, commit `1da4783`, rapport complet dans
`repro/RED_TEAM_REPORT_2026-12-17_ANTIGRAVITY.md`) a reproduit sans contre-exemple mathématique les niveaux 0–3 complets
en Lean (**39/39 modules** recompilés de zéro, axiomes **17/17**, `leanchecker` **39/39**, **39/39 `.olean` identiques au
bit près**, 2 h 39) ainsi que les certificats globaux d'optimisation frustrée (`rust/frustopt` `cert_c phi3` et
`cert_c s1`, contrôles `cert2.py`), et a relevé **4 défauts** dans les scripts de contrôle et la documentation (correctifs
laissés pour une PR dédiée après revue humaine ; aucun tier promu) :
1. **D1 — arrondi vers le haut sur une borne inférieure (`certify_1000.py:53`, `certify_Z.py:52`) :**
   `format(s0.real - h, '.4f')` arrondit vers le haut sur 24/51 carrés de `certificate_1000.json` (et 1/3 de
   `certificate.json`). Pour le carré #45, le bord gauche réel vaut `12,696350753612059 − 0,01 = 12,686350753612059 < 12,6864`,
   rendant fausse la ligne affichée `Re s > 12.6864` pour le carré Arb (reprise dans LL-12, `README.md:56` et les articles).
   Le théorème Lean `leech_LSeries_zero_re_gt_F6` reste valide (disque #45 de rayon `1/6150`, d'où `Re s > 12,6961 > 12,6864`).
2. **D2 — contournements de `repro/numeric.py` et `lean/leech_m3p_verify_krawczyk.py` :**
   4 falsifications simultanées passent `repro/numeric.py` avec `RESULT: ALL PASS` (`rc=0`) : `verdicts()` ignore
   `re_lower_bound`, `winding` et `margin` ; `prints("OK")` accepte `"NOT OK"` ; `leech_m3p_verify_krawczyk.py` ne vérifie ni
   la disjonction deux à deux, ni `Re s > 12` (seulement `> 7`), ni `d_list < r` (51 copies identiques du disque #0 renvoient
   `ALL OK 51 / 51`).
3. **D3 — contournements de `repro/lean.sh` et `repro/check_axioms.py` :**
   Un `axiom` et un théorème à `sorry` non référencés ajoutés à `LeechZeros.lean` passent toutes les étapes de `repro/lean.sh`
   avec `rc=0` (`Axioms.lean` ne vérifie que 13 théorèmes nommés) ; dans `check_axioms.py:9`, une compréhension de dictionnaire
   écrase une ligne `sorryAx` si une seconde ligne propre suit pour le même nom.
4. **D4 — workflow CI absent :**
   `REPRODUCE.md:117-121` documente `.github/workflows/lean.yml`, qui n'existe pas dans le dépôt (seul `reproduce.yml` existe).
Règle : toute borne inférieure imprimée doit être tronquée/arrondie par défaut (`floor`), et chaque script de contrôle doit
être testé contre des mutants de falsification couvrant tous les champs cités dans les articles.


## LL-17 (18 déc. 2026) — F20 : une extrapolation du producteur hors de la grille était fausse
F20 round 1 (préenregistré, `prereg/F20`) : H-meta vaut aux 120 points (a ≤ 30), confirmé au bit près par un vérificateur
indépendant (`experiments/F20_mcc_robustness/VERIFY.md`, accept_with_notes). Mais le RESULT du producteur laissait
entendre que la propriété s'étend à tout a (« la limite de g(a) est probablement sous g(1) ») et le titre du commit
`59856cc` disait « m.c.c. metastable before destabilised » sans qualification. Le vérificateur a montré en quelques minutes
que g(a) croît exponentiellement (BCC, présent dans T(FCC), a une norme minimale 1,1906 < 1,2071 pour m.c.c.) et que
H-meta échoue dès a ≈ 48,33. Règle : avant d'écrire une conjecture d'extrapolation hors de la grille, calculer
l'asymptotique des plus courts vecteurs (une ligne) ; un titre de commit ne décrit que la région préenregistrée.


## LL-18 (18 déc. 2026) — F21, F22b : un contrôle jamais exécuté avant le gel casse le premier run
Deux fois le même jour, le premier run préenregistré a échoué dans le code de contrôle du producteur et non sur la
question posée : F21 run 1 (échelle de certification qui réduisait le carré sans réduire le rapport boule/côté, contrôle
C1 en échec) et F22b run 1 (test `ball.contains(valeur publiée tronquée)` impossible pour une boule de rayon 1e-26, puis
assertion de domaine déclenchée par le contrôle C2). Chaque fois : run déclaré nul, addendum daté avant relance, second
script gelé. `py_compile` ne suffit pas. Règle : avant le tag `prereg/…`, exécuter une fois tout le code de contrôle sur
une entrée hors métrique (option `--dry`, comme `F21_niemeier/E2/f21_e2.py`) et l'écrire dans le PREREG. Second point
(F21, F22b) : ne pas écrire d'heures « à peu près » dans les addenda ; citer les horodatages de git et des fichiers
`start*.txt`.


## LL-19 (18 déc. 2026) — contribution externe (chtoucas, WC4) : un second modèle d'une autre famille trouve ce que la relecture maison manque
Contexte : contribution de vérification envoyée au dépôt amont `JoseBrox/Absolute-shtukas-reverse-engineering` (PR #60),
produite avec Claude Code, puis auditée par Gemini 4 Carbon via `agy` dans un worktree isolé (gestionnaire d'AgoraSwarmHermes).
Verdict `accept_with_notes` : tous les nombres reproduits, mais des erreurs réelles dans le texte du producteur.
1. **Deux phrases fausses dans le README**, déjà publiées dans la PR : « les deux dernières affirmations échouent » sous le
   contrôle négatif (en réalité trois sur quatre) ; et l'explication du mutant « 99 points » accepté par Lean (« une somme
   plus courte est plus petite ») alors que les termes s'annulent dès j = 89 et que les deux sommes sont égales : ce
   n'était pas un mutant. Règle : toute phrase qui décrit une sortie se compare à la sortie, ligne par ligne ; un mutant
   survivant s'explique par un calcul, pas par une phrase plausible.
2. **Un théorème Lean dont l'unique hypothèse est la conclusion pré-combinée de l'argument analytique n'est qu'un pas
   d'arithmétique linéaire.** Le mutant D du vérificateur (somme vide + borne au-dessus de π) passait. Règle : relier les
   pièces dans Lean (monotonie, support, π tiré de Mathlib) ou écrire en toutes lettres que ce n'est que de l'arithmétique.
3. **Scripts de vérification** : code de sortie non nul en cas d'échec ; identité rationnelle testée exactement (`fmpq`),
   pas par inclusion de boule ; ne pas écrire « chapitre 33 à L = log 3 » sans rouvrir le chapitre (c'était L = 1).
4. **Procédure** : un sous-agent de la même famille est un premier filtre, pas la vérification croisée ; la vérification ne
   couvre que le commit audité (les 13 déclarations Lean ajoutées ensuite ne sont pas couvertes) ; dans une description de
   PR, ne citer que les outils qui ont réellement tourné pour ce travail.
5. Lean : le fichier téléchargé « à compiler » ne compilait pas (`decide` bloqué sur de grands rationnels → `decide +kernel` ;
   cast ℚ → ℝ explicite). Un fichier Lean jamais compilé n'est pas une preuve, quel que soit son en-tête.
Recette réutilisable : skill partagé `cross-model-verification` (`~/.agents-shared/skills/`).

## LL-20 (18 déc. 2026) — vérification d'une PR tierce (F0.8, JoseBrox#60) : ancrer sur la tête exacte, et un jeton de VM n'écrit pas chez un tiers
Deux faits, pas de défaut de fond. (1) La PR tierce `JoseBrox/Absolute-shtukas-reverse-engineering#60` a changé de tête
trois fois en une journée (`9e3cd087` → `ad21d881` → `f90b6780`) ; les deux premiers commentaires rédigés auraient été
périmés à la publication. Règle : relire `headRefOid` juste avant de publier, rejouer sur la tête courante, et ancrer le
commentaire sur ce SHA (c'est aussi ce que demande leur `WORKFLOW.md`). (2) Le jeton de la VM distante n'a pas d'écriture
sur un dépôt tiers (`HTTP 403`, deux fois) ; la voie autorisée est le fork de l'organisation (commentaire posté sur
`xaviercallens/Absolute-shtukas-reverse-engineering#1`), sans contourner. Le commentaire destiné à l'amont reste à poster
depuis une session locale. Détails et sorties : `literature/F0_8_JOSEBROX_PR60_VERIFICATION_2026-12-18.md`.
Aucune promotion de tier ; la vérification n'est pas une relecture humaine et n'est pas passée par AgoraSwarmHermes.

## LL-20 — A control left out of the dry run, and a search grid on the wrong side (F18d, 18 Dec 2026)
**What happened.** Round F18d tested a support-function criterion. Run 1 stopped with "NO VERDICT": control C7
(non-vacuity at σ = 1.10) had been left out of the dry run because it took one minute, and it was too weak to pass.
This is LL-18 again, one day later, by the same producer. The new guard (`repro/prereg_guard.py`) did its job: exit
code 2, no verdict printed. Run 2, after an addendum, refuted both hypotheses. The reason was not the mathematics but
the grid of directions: it tilted to φ < π/2, the side where the extreme point of the set lies, and so could not
help. A float exploration after the run found the gain on the other side.
**Rules.**
1. The dry run executes every control. A slow control is not a reason to skip it; it is a reason to start earlier.
2. The direction, sign and range of every search grid are justified in the preregistration by a stated property of
   the object (here: the sign of Re Λ at the extreme point, known from the previous verification).
3. A negative result caused by a design error is reported as such, and the corrected round is a new preregistered
   round with its own falsifiable prediction, not a re-run.
4. Before opening a round, search the paper and the earlier rounds for the same quantity. F21, F21c and the draft
   F21d bounded sup Re ρ of the Niemeier zetas while item H1 of the paper already certified it to 2e-5.

## LL-21 (18 déc. 2026) — verdicts de tier pour F18 et F22b, par délégation explicite de Xav
Xav, dans la session du 18 déc. 2026 au soir : « décide pour moi F18 et F22b ». Il délègue la décision à Claude
(Opus 5.5). Elle est consignée ici comme un verdict humain par délégation, sur proposition de l'IA : ce n'est pas une
relecture humaine des preuves. Règle suivie : **B** seulement pour ce qui satisfait la définition d'AGENTS.md (script
reproductible, arithmétique exacte ou Arb, sortie archivée) **et** a été rejoué par un second agent ; les preuves à la
main restent **C** ; rien en **A**. Toutes les vérifications sont « même famille de modèles » (premier filtre) : si la
vérification par une autre famille, encore due, trouve un défaut, le tier concerné retombe en C.

**F18 (E1–E3)** — **tier B**, dans la couverture déclarée (H1 q ≤ 200, H2 q ≤ 16, E3 N(μ) ≤ 25). Arithmétique
rationnelle exacte, sorties identiques au rejeu sur un clone neuf, et accord avec le code propre du vérificateur
(`VERIFY.md`). Prédictions H3 (3/3) et H4(b) : B. Réserve consignée : les scripts ont été commités après les runs
(VERIFY N1–N2). Cela n'affecte aucun nombre, mais affaiblit la preuve de préenregistrement.
**E4** : résultat négatif, aucun énoncé, donc pas de tier.

**F18b, F18c, F18e (fonction q = 5)**
- **Tier B** pour les inégalités numériques. Ce sont des boules Arb, rejouées à l'identique et recalculées par une
  autre formule :
  - A(1.136) < π et A(1.135) > π (b) ;
  - A′(1.133) < π et A′(1.132) > π (c) ;
  - D(1.1323, π/2 + 0.035) > 0 et D(1.1322, ·) < 0 sur la grille (e).
- **Tier C** pour les demi-plans sans zéro qui s'en déduisent (Re s ≥ 1.136, 1.133, 1.1323). Les preuves à la main
  b.1, c.1, d.1 n'ont été relues que par des agents de la même famille, ni par un humain ni par le noyau.
- **Sans tier** : `lean/ArgCriterion.lean`. Il compile avec les axiomes standard, mais n'a pas été relu et ne contient
  pas l'énoncé du résultat (pas de factorisation, pas de bornes terme à terme). Ce n'est donc pas un A.
- **F18d** : hypothèses réfutées, aucun énoncé.
- La borne flottante 1.1733 du vérificateur de F18 (VERIFY N4) est dépassée, mais reste C.

**F22b (cristaux)**
- **Tier B** pour les trois zéros : 1.75209738616538 + 9.41645709877172 i (NaCl chargé), 1.73678582972512 +
  16.3484202187122 i et 1.77530332831049 + 22.2175771310805 i (diamant).
  - Chacun est seul dans un disque de rayon 1e-8, par le théorème de Rouché en Arb, et ce disque est entièrement dans
    Re s > 3/2.
  - Deux voies sans code commun ont été suivies (enumération par coquilles de l'autre session, constantes thêta et
    intégrale rigoureuse ici). Une troisième méthode du vérificateur concorde à 2.4e-14, et 7/7 mutants sont attrapés.
- La constante de Madelung de NaCl est **L** pour sa valeur (littérature) et **B** pour notre encadrement à 3.6e-26.
  C'est un contrôle, pas un résultat nouveau.
- Novelty: none claimed.

**Ce que cela ne change pas.** La v3.10.0 publiée sur Zenodo (25398193) dit « aucun tier promu » : c'était vrai à sa
date. La prochaine version reprendra ces tiers. La décision est révocable par Xav à tout moment.

## LL-27 (19 déc. 2026) — évaluer un évaluateur certifié sur une boule, pas seulement en un point (F37)
Un évaluateur Arb exact en un point peut devenir inutilisable sur une boule : Λ(s)=π^(-s)Γ(s)Z(s) est de l'ordre de e^(-πt/2) alors que ses termes sont O(1) ; une boule d'entrée de rayon 1e-6 gonfle |Z| de 7 à 4e5. Avant de préenregistrer une méthode « boîtes certifiées par évaluation en boule », mesurer l'enclosure et le temps sur des rayons 0, 1e-6, 1e-2, 1e-1 (E1/ball_timing_probe.py). La piste F37 a été arrêtée avant gel pour cette raison ; ne pas la relancer sans modèle de Taylor ou principe de l'argument 1-D.

## LL-28 (20 déc. 2026) — un comparateur de sorties doit être strict sur les types (PR amont #61)
Notre script de rejeu comparait les JSON par `json.loads(a) == json.loads(b)`. En Python, `True == 1` et `1 == 1.0` : un booléen devenu nombre passait. Ce n'est pas notre auto-test qui l'a trouvé (ses huit contrôles changeaient des valeurs, jamais des types), c'est le mainteneur amont en l'intégrant. Règles :
- comparer récursivement avec `type(x) is type(y)` avant `==` (ou comparer les textes JSON canoniques `json.dumps(sort_keys=True)`) ;
- la liste de mutants d'un comparateur contient toujours un **changement de type** (`true`→`1`, `1`→`1.0`, `"1"`→`1`), une sélection vide et une sélection mal orthographiée, qui doivent échouer ;
- la référence est lue en lecture seule, jamais réécrite par le rejeu.

## LL-29 (20 déc. 2026) — avant un long run, faire passer UN élément de bout en bout
Trois pannes évitables de la même famille, en deux jours :
- F37e et F39 : une ligne orpheline copiée d'un autre script (`tot = sum(...)`) a planté l'**assemblage final**, après des heures de calcul ; reprise sur checkpoint, signalée dans RESULT ;
- F40 : un `ctx.prec = 500` resté dans le code a fait échouer le contrôle C0 (3e-13 au lieu de 1e-90) ; vu au test à blanc, heureusement ;
- harnais de rejeu : `f"CP-{n}"` au lieu de `f"CP-{n:03d}"`, plantage après le lancement en tâche de fond.
Règles : (1) lancer d'abord un seul élément (`--only`, une bande, un σ) jusqu'à la **dernière ligne écrite** ; (2) `grep -n "prec\s*=" ` et chercher les variables non utilisées (`python -m pyflakes`) dans tout script copié ; (3) un checkpoint avant l'assemblage final, pour que l'assemblage seul puisse être rejoué.

## LL-30 (20 déc. 2026) — « DIFFÈRE » n'est pas un résultat tant que la disposition n'est pas comprise
Au premier rejeu des vérificateurs amont, 6 scripts sur 21 « différaient ». Aucun ne différait : un même `output.txt` concatène deux scripts (CP-113, CP-115), et CP-119 range chaque sortie dans son propre fichier. Règle : avant d'annoncer un écart, tester les concaténations et les autres fichiers de sortie, et inscrire la correspondance script → référence dans un **manifeste explicite**, jamais devinée par heuristique.

## LL-31 (20 déc. 2026) — F42 : lire la bonne métrique d'un branch-and-bound, et se méfier d'un minimum « vu »
- Le nombre de boîtes ouvertes en fin de parcours en profondeur (33, constant) ne mesure rien. Mesurer le **volume certifié** Σ 2^(−profondeur) : il était figé à 0,000248 entre 1e5 et 1e6 nœuds (M = 50), donc aucune progression ; il a atteint 1,0 pour M = 13.
- Le minimum de |Z| vu aux centres décroissait (0,119 → 0,096 → 0,084) : c'est une borne **supérieure** du vrai minimum, qui n'était pas atteint. Une descente multi-départs (Adam, 300 départs) a donné 0,073. Ne jamais calculer une marge avec un minimum vu par la recherche elle-même (rappel de LL-11).
- Une marge positive ne suffit pas : en dimension 15 la couverture est hors de portée (malédiction de la dimension), en dimension 6 elle se ferme en 90 s. Choisir M d'après la dimension, pas seulement d'après l'erreur de troncature.
- Une nouvelle borne se teste contre un échantillonnage dense (≥ 300 points par boîte) **et** par un mutant qui retire le terme de reste, qui doit échouer.
- L'exploration faite avant le préenregistrement est déclarée comme telle ; le σ qu'elle a choisi ne peut pas redevenir un paramètre libre du run préenregistré.

## LL-32 (20 déc. 2026) — contacts et dépôts tiers
- Les règles du dépôt amont interdisent tout « contact record » et détail personnel : le contenu d'un email se résume dans la description de la PR, sans nom, adresse, métier ni mention de l'email. L'email lui-même reste hors de tout dépôt (mémoire locale seulement).
- Un mainteneur peut intégrer une contribution par son propre commit et fermer la PR : c'est un succès, à consigner avec le commit amont, et ses corrections sont des leçons pour nous (LL-28).
- Une PR par jour au plus : la vérification de la date de la dernière PR passe avant toute préparation.

## LL-33 (20 déc. 2026) — un contrôle de complétude doit prouver la couverture, pas une condition nécessaire (F33, F42)
Le contrôle C1 des certificats du tore (préfixes libres + somme de Kraft = 1) ne prouve pas que les feuilles recouvrent le tore quand l'alphabet code (axe, côté) : `[[0],[2]]` passe et laisse un quart du tore à découvert. Le défaut était dans le vérificateur F33/F34 depuis le 19 déc. ; il a été trouvé par une vérification d'une autre famille de modèles (Gemini Carbon), pas par nos relectures ni par nos contrôles (le contrôle « feuille retirée » ne teste qu'un seul mode de panne). Les certificats réels étaient corrects (11/11 partitions exactes), mais rien ne le prouvait. Règles : (1) un contrôle de complétude démontre la propriété voulue (ici : arbre de coupes binaires, mêmes axes pour les deux fils, récursivement) ; (2) ses mutants incluent des certificats **construits par un adversaire**, pas seulement des certificats valides abîmés ; (3) la V2 inter-familles passe avant le premier run long d'un nouveau vérificateur.

## LL-34 (20 déc. 2026) — chaque terme d'une borne a son contrôle, et la porte de mutants s'exécute avant le run
La V2 (Gemini) du vérificateur F42 a montré que supprimer le reste quadratique ou le terme de bande E laissait passer **tous** nos contrôles : un contrôle qui échantillonne 10 points intérieurs ne voit pas un reste quadratique, et aucun contrôle ne regardait E. Règles : (1) pour chaque terme d'une borne, écrire le mutant qui le supprime et le contrôle qui l'attrape (C5 avec le coin adverse du gradient et des boîtes de plusieurs tailles ; C6 pour E et la décomposition de l'erreur) ; (2) les mutants tournent comme une **porte** au début du script de run, pas seulement une fois à la main ; (3) un contrôle compte les violations **certaines** (borne inférieure au-dessus d'une borne supérieure), jamais via une racine de boule qui peut rendre `nan`.

## LL-35 (20 déc. 2026) — un mutant n'est « non sûr » que si on l'a prouvé, et un énoncé Lean se cite avec ses hypothèses
F41 : (1) la porte de mutants attendait que « queue divisée par 2 » soit attrapé ; ce mutant était sûr (la queue utilisée vaut ~8× la vraie), donc l'échec 3/4 venait de la porte, pas du vérificateur. Avant de geler un mutant, borner la vraie quantité des deux côtés et vérifier que le mutant sort de l'intervalle. (2) RESULT.md appliquait `ZeroCountTwoSided` au diamant sans relire l'hypothèse `f 1 ≠ 0` ; toute phrase « couvert par le module X » doit citer les hypothèses de X et dire pourquoi chacune tient. (3) Un script gelé qui plante et qu'on réécrit exige un addendum, même pour un import.

## LL-36 (20 déc. 2026) — un témoin planté doit garantir son propre compte
F40 : le témoin g = Z + ε·1,3^(−s) annule g en s₀, mais rien n'empêchait un second zéro dans le rectangle ; l'enroulement certifié a donné 2 et le run de 16,5 h est resté sans verdict. Avant de geler un témoin planté, prouver le nombre de zéros attendu (Rouché : terme ajouté dominant sur le bord, ou facteur explicite) ; « il a donné 1 dans le pilote » n'est pas une preuve.

## LL-37 (21 déc. 2026) — la recherche non fiable doit viser la marge du vérificateur, pas la sienne
F42 : pour la blende, la recherche f64 a déclaré six bandes certifiées avec une marge ~1e-4, mais son « slack » omettait une partie de celui du vérificateur Arb (≈ 0,0878 contre 0,0882) ; les six ont échoué en Arb (≈ −2e-5 à −1e-4). Faire calculer à la recherche exactement le slack du vérificateur (même formule, évaluée en s1), et exiger une marge supérieure à l'écart f64/Arb mesuré sur une bande pilote.

## LL-38 (22 déc. 2026) — un certificat périmé qui porte le bon nom se fait contrôler à la place du bon
F44 W1 : une recherche qui n'aboutit pas n'écrit aucun certificat, mais le fichier du passage précédent, avec la même marge trop petite et le même nom, restait sur le disque. Le contrôleur rigoureux s'exécutait donc sur **l'ancien** arbre et le rejetait. Lu de l'extérieur, cela ressemblait exactement à « le vérificateur rigoureux contredit la recherche flottante » — un constat spectaculaire et faux. La vraie situation était banale : avec la bonne marge, la recherche ne finit pas dans le budget. Règle : ne contrôler qu'un certificat que la recherche courante vient de produire (tester sa sortie, pas seulement l'existence du fichier) ; ne pas effacer l'ancien, l'ignorer, pour qu'il reste consultable. Corollaire : tout nombre cité dans un verdict doit pouvoir être relié au run qui l'a produit (ici, 6 247 752 feuilles appartenaient visiblement à l'ancien arbre).

## LL-39 (22 déc. 2026) — un facteur qui multiplie les deux côtés d'un contrôle n'est gardé par rien
F44/F46/F47 : les sept matériaux ajoutés au contrôleur majorent leur queue par q_max × (queue de Z³), et q_max multiplie aussi la borne inférieure du contrôle C2. Il s'y **simplifie** : C2 passe à l'identique que q_max soit présent, absent ou faux. Or l'oublier rend la majoration fausse (pérovskite A : queue 0,0055 contre une somme partielle rigoureuse 0,0064). Le premier filtre l'a vu, pas moi. Règle : pour chaque facteur introduit dans une borne, se demander quel contrôle le verrait disparaître ; s'il n'y en a aucun, en écrire un, et le valider en retirant le facteur pour vérifier que le contrôle échoue. Ici il a fallu aussi remonter le seuil du test (200 → 2000) : en dessous, la queue domine encore toute somme partielle et l'oubli passait.

## LL-40 (22 déc. 2026) — un test de coefficients doit discriminer, pas seulement confirmer
F46/F47 : le test des premiers coefficients de `cs`, `fcc`, `bcc` les comparait aux valeurs attendues à des indices où les trois **coïncident** (fcc et bcc valent r₃(n) en n = 2, 4, 6, 8 et 3, 4, 8, 11). Remplacer la définition de charge de fcc ou de bcc par « 1 » passait toutes les assertions. Le contrôle de signe qui l'accompagnait était vide pour des charges dans {0, 1}. Règle : choisir les indices où les matériaux **diffèrent** (ici les n où l'un s'annule et l'autre non), et exclure les indices nuls pour tout le monde (n = 7, car r₃(7) = 0).

## LL-41 (22 déc. 2026) — l'identité d'un commit public se lit dans la config, jamais à la main
Rétro-PR #76 : j'ai écrit `-c user.email=<adresse personnelle>` sur un commit destiné à un dépôt public, alors que les PR précédentes utilisaient l'adresse noreply de GitHub. L'adresse est restée visible dans la PR, puis dans la référence interne `refs/pull/76/head` de l'amont, qu'un force-push sur notre fork ne touche pas : seule une demande à GitHub Support la purge. Règle : avant tout push vers un dépôt tiers, `git log -1 --format='%an <%ae>'` et comparer à l'identité déjà utilisée sur les PR précédentes ; ne jamais passer `-c user.email=` pour un commit public ; en cas de doute utiliser l'adresse noreply. Corollaire : un force-push répare notre branche, pas la copie que l'amont garde de la PR.

## LL-42 (23 déc. 2026) — un contrôle écrit après une faute doit être attaqué à son tour, par l'autre famille
F45 : après qu'agy a trouvé un mutant de queue qui passait `selftest`, j'ai écrit un contrôle. agy l'a percé deux fois de suite (4 fautes, puis 8, dont 5 donnaient un encadrement faux dans la fenêtre du calcul). Trois causes : le contrôle s'arrêtait à j = 3 alors que le calcul va à j = 24 ; il comparait le code à lui-même (deux coupures), ce qui annule toute faute indépendante de la coupure ; il ne testait que des points réels, donc ni la partie imaginaire ni le milieu de la boule. **Règle : un contrôle compare le résultat rendu à une référence indépendante, sur tout le domaine de paramètres que le calcul utilise (ordre maximal, points complexes, bords de fenêtre). Il n'est pas « fait » tant que l'autre famille n'a pas essayé de le percer.** Une prévision de table de mutants fausse (N5 annoncée attrapée, survivante) se consigne telle quelle.

## LL-43 (23 déc. 2026) — un mutant qui survit n'est pas forcément un trou : mesurer la marge avant de conclure
F45 : diviser la queue par 10 passait tous les contrôles. Calcul fait : la borne dépasse la vraie queue d'un facteur 47,7 (la majoration v^(1/2−σ) ≤ 1 est très lâche à la coupure). La division par 10 laisse donc une borne valide. **Règle : pour un mutant quantitatif (÷K), mesurer d'abord la marge de la borne ; le mutant est une faute seulement si K dépasse cette marge. Dire la marge, et tester un K au-dessus.** La seconde queue, elle, n'a que 5 % de marge : la même division y serait une vraie faute.

## LL-44 (23 déc. 2026) — « cible non atteinte » demande de calculer le seuil d'impossibilité
F47, cuprite : j'ai conclu « the 2.10 target is not met » après deux recherches indécises avec des marges 0,10 et 0,06, tirées d'un majorant grossier d'un seul des trois termes que le contrôleur déplace. Or toute marge au-dessus de 0,0139 rendait la certification impossible quel que soit le budget ; avec la marge mesurée (0,0016 à 0,0074) la bande se certifie. La même règle était trop petite pour le réseau cubique simple (0,0218 contre 0,0282). **Règle : une marge se mesure sur la quantité que le contrôleur calcule, pas sur un majorant d'une de ses parties ; avant d'écrire qu'une cible n'est pas atteinte, vérifier que l'essai pouvait réussir.** Script : `experiments/F46_F47_certify/certify_with_measured_pad.sh`.

## LL-45 (23 déc. 2026) — un compte produit par un arrondi n'est pas une mesure
CP-T03 (contribution amont en préparation) : j'ai mis en avant « l'assertion ne voit cette édition que sur 1 triplet sur 125 ». agy a montré que l'édition rendait une division non entière sur 100 triplets, et que l'assertion, exacte en arithmétique rationnelle quelle que soit l'édition, ne différait que là où le flottant arrondit. J'avais aussi écrit « aucun flottant » pour un script dont une moitié exécutait du code en `Number`. **Règle : avant d'interpréter un compte, vérifier que chaque division du chemin est exacte ; « arithmétique exacte » se dit partie par partie.**

## LL-46 (23 déc. 2026) — on ne copie jamais le dossier de sortie d'un agent par motif
V3c : `cp $OUT/*.log` aurait versionné `agy.log`, le journal interne de l'agent, qui contenait une adresse personnelle et des chemins de compte. Le garde-fou du mode auto l'a arrêté avant le push. **Règle : copier les fichiers un par un (ou par un motif qui ne peut pas attraper les journaux de l'outil), puis chercher adresses, chemins personnels et mots « token/secret/key » dans le dossier avant `git add`. Un blocage du garde-fou se lit comme un signal, pas comme un obstacle.**

## LL-47 (27 déc. 2026) — l'estimation grossière d'un pré-enregistrement sort de la ligne de commande enregistrée
F49 (témoin Z⁶) : la prédiction P4 (« le pipeline certifie jusqu'à 3,75 ou 3,80, pas 3,70 ») s'appuyait sur des essais lancés sans les options `smooth o2`, qui font pourtant partie des réglages enregistrés ; avec elles la marge est plus petite et le contrôleur certifie 3,70 puis 3,65. P4 est manquée par ma faute, pas par celle du pipeline. Dans le même tour, le script du premier passage n'avait jamais été exécuté de bout en bout : sous `LC_NUMERIC` français, `printf '%.4f'` échoue, le nom du certificat était vide et aucun verdict du contrôleur n'a été produit pendant 40 minutes. **Règle : l'estimation citée dans un pré-enregistrement vient de la commande exacte du passage enregistré, options comprises ; le script est exécuté une fois de bout en bout sur l'élément le moins cher avant le gel ; tout script qui formate des nombres commence par `export LC_ALL=C`.** Correction : `experiments/F49_z6_temoin/ADDENDUM_1.md` et `E3/run_torus2.sh`.

## LL-48 (27 déc. 2026) — la preuve qu'écrit un vérificateur se vérifie comme le reste
F49, lecture croisée par agy (Gemini) : le rapport signale à juste titre qu'un contrôle Python utilisait une constante non prouvée (2π² pour borner r₆(n)/n²), puis « démontre » que la borne est vraie quand même. Elle est fausse : r₆(n)/n² vaut 21,006 en n = 171 275 (la preuve majorait par 9/10 un facteur qui tend vers 1). Un calcul d'une minute l'a montré ; sans lui j'aurais retiré une réserve juste du pré-enregistrement. Le même rapport a trouvé quatre variantes fautives du code Rust que mes tests laissaient passer, dont une borne de queue fausse aux petits N, parce que je n'avais testé la matière qu'en un point où la marge de la constante cache l'erreur. **Règle : chaque constat d'un vérificateur, favorable ou non, est confirmé par une commande indépendante avant d'agir, et une borne « vraie d'après le vérificateur » est cherchée en défaut par le calcul ; un test de borne se fait aussi là où le premier terme omis domine, pas seulement là où le certificat sera utilisé ; une constante de preuve porte un nom unique, partagé par le code et par le test.**

## LL-49 (28 déc. 2026) — l'indice d'un théorème de quadrature se relit avec le nombre de nœuds, et le vérificateur durci est attaqué à nouveau
PINCE-PB étage B, V2 agy (VR-23) : la borne d'erreur de Gauss–Legendre utilisait ρ^{−2 GLn}, alors que Trefethen (ATAP, Th. 19.3) indexe la règle I_n à n + 1 nœuds : avec GLn nœuds, c'est ρ^{−2(GLn−1)}, 16 fois plus grand pour ρ = 4. Le vérificateur recopiait la même formule et n'a rien vu. Sur NaCl, ce terme dominait et dépassait les rayons publiés ; les signes restaient vrais. Après correction, la seconde passe a encore fait accepter quatre certificats faux au vérificateur durci (boules larges pour t₀ ou U qui rendent une comparaison indécise, précision de travail plus basse que celle du certificat, arguments non contrôlés, métadonnées contradictoires). **Règle : l'indice d'une borne citée se vérifie sur le plus petit cas (une règle à un nœud) avant usage ; un vérificateur ne partage pas une formule avec le producteur sans la redériver ; il refuse tout paramètre qui n'est pas un nombre simple, travaille à la précision du certificat, et chaque trou trouvé devient un mutant permanent. Après deux durcissements percés, on réécrit le vérificateur autour d'un schéma strict (clés, types exacts, chaînes ASCII, nombres finis, rayons lus dans la chaîne) au lieu de boucher un trou de plus ; `max()` de Python sur des boules n'est pas un majorant. ; dans un vérificateur, une comparaison est écrite pour qu'un NaN refuse (`not a >= b`), et toute quantité recalculée est déclarée finie avant usage.** Correction : `experiments/PINCE/PB/pb_stageB.py`, `pb_check.py`, `pb_mutants.py`, `RESULT_PB_B.md` §5–8.


## LL-50 (28 déc. 2026) — une référence flottante se calibre sur la convergence, et un bras faux peut ne pas mordre

PINCE-PB, ZnS avec 2 tordu : le contrôle C-direct figé (somme directe flottante à N = 3·10⁵, seuil 10⁻⁹) a échoué (2,7·10⁻⁹) alors
que l'évaluateur Arb était juste. χ₂ n'est pas périodique et casse les compensations qui rendaient la troncature petite dans les lots
précédents ; plus exactement (V2 agy, VR-25), la torsion par 2 crée un pôle en s = 3/2 et la queue vaut (4π/3) C(3/2) N^{−3/2}, ce qui rend le seuil figé impossible à tenir (une première version de cette leçon disait N^{−1/2}, à tort). Le même jour, le bras faux de C-bound (la borne écrite avec un exposant 4 fois trop
grand) n'a jamais échoué, parce que R(u) décroît bien plus vite que la borne ne le suppose. **Règle : un seuil de référence se fixe
après avoir mesuré sa convergence sur un cas déjà certifié de la même famille, pas en recopiant celui du lot précédent ; un échec
de contrôle figé se rapporte tel quel, et on ne le remplace que par un addendum daté avant le calcul de la prédiction ; un bras faux
qui ne mord pas se dit, sans changer la borne.** Fichiers : `experiments/PINCE/ADDENDUM_PB_ZNS2b_2026-12-28.md`, `RESULT_PB_ZNS.md` §6–7.

## LL-51 (29 déc. 2026) — un script figé se lance de bout en bout avant le tag

PINCE-PB2, étage B : `pb2_stageB.py` a été figé (tag `prereg/PINCE-PB2-B`) avec trois appels `acb.conj()`, méthode que python-flint 0.9.0 n'a pas (c'est `conjugate()`). Le script figé plantait donc dès C-conj et dans F ; les contrôles n'ont pu tourner qu'après correction. La correction a d'abord été faite sur une seule machine sans être poussée ; quand celle-ci est tombée, il a fallu la refaire. **Règle : avant de poser un tag `prereg/`, chaque mode du script figé (contrôles, table, certificat) se lance au moins une fois sur un cas minuscule, avec la version de bibliothèque de `repro/requirements.lock` ; toute correction après le gel est poussée tout de suite et déclarée dans le RESULT.** Correction : `experiments/PINCE/PB/pb2_stageB.py`, `RESULT_PB2_B.md` §4.

## LL-52 (29 déc. 2026) — verdict de palier pour PB2 étape B, donné par Xav

Xav, dans le fil du projet, 29 déc. 2026, 18 h 18 (heure de Paris), en réponse à la demande de fusionner la PR 80 et de poser le palier : « Oui fusionne j accepte le pallier ». C'est un verdict humain (AGENTS.md, règle 3), pas une relecture humaine des calculs.

**PB2 étape B** (`experiments/PINCE/RESULT_PB2_B.md`) — **tier B** : existence d'un zéro de F_φ(1,855) sur T* = {3, 5, 11, 17, 29, 41}, certifiée en Arb par Krawczyk 2D (r = 10⁻⁵), script et sorties archivés, recalculée par une autre famille (agy, VR-28, accept_with_notes). **Conséquence** σ*(NaCl) ≥ 1,855, donc PB2 tranchée **oui** et pince de NaCl [1,855 ; 2,24] : tier B **sous** le théorème B de Righetti (énoncé lu dans arXiv:1601.05212 ; Bohr 1918 non lu ; non formalisé en Lean) et la relation de Hecke (`PB/HECKE.md`, VR-26). Si l'un de ces deux appuis tombe, la conséquence retombe en C ; le certificat lui-même reste B.

## LL-53 (29 déc. 2026) — suivre le pli plutôt que balayer σ ; lire le statut de l'optimiseur ; ne pas rédiger avant la fin

SIGMA-PC étage 0 (`experiments/SIGMA_STAR_PC/RESULT_PC0.md`). (1) Chercher le plus grand σ où une somme tordue s'annule en maximisant σ sous la contrainte G = 0 (SLSQP depuis des zéros trouvés plus bas) a donné 1,8701 sur le tore des premiers ≤ 41, là où le balayage en σ avec Gauss–Newton (PB2-X) donnait 1,851 sur 12 premiers : la méthode compte autant que le tore. (2) La V2 (VR-30, D2) a trouvé que SLSQP s'arrêtait à 500 itérations (status 9) sur tous les départs à P = 797 et 1597, sans que le résultat le dise : tout optimiseur rapporte son statut de sortie dans le RESULT. (3) Le RESULT avait été rédigé pendant que quatre calculs tournaient encore (D1) : on rédige après la fin de tous les calculs, ou on marque chaque nombre non final. (4) Trois points ne fixent pas une extrapolation : les deux modèles figés ont surestimé les trois points suivants de 0,010 à 0,030.

## LL-54 (30 déc. 2026) — une porte des mutants doit exiger un échec nommé ; un plantage n'est pas une détection

SIGMA-PC étage 1A (`experiments/SIGMA_STAR_PC/RESULT_PC1A.md`, VR-31 D1). En copiant la porte des mutants de F42 dans un dossier d'un niveau plus profond, les mutants ne trouvaient plus `repro/` et plantaient à l'import ; la porte comptait tout code de sortie non nul comme une détection et a affiché « 9/9 » sans exécuter un seul mutant, à l'essai à blanc comme au calcul. Règle : un mutant n'est détecté que si un contrôle nommé échoue (code 2 et nom du contrôle) ; un plantage est rapporté comme plantage. Une porte copiée est rejouée avec un mutant dont on sait qu'il doit être détecté, et on lit la raison, pas seulement le compte.

## LL-55 (30 déc. 2026) — chercher l'existant dans le dépôt avant de figer, même en session de conversation

NIEMEIER-SUP (`experiments/NIEMEIER_SUP/`). Le producteur (Claude, session de conversation) a rédigé et gelé un pré-enregistrement sur le bord des zéros de A₁²⁴ et A₂¹² après avoir lu le dépôt Ramanujan, mais sans relire ce dépôt-ci : F21 (demi-plans U(h), zéros de h = 2) et N3 (zéros les plus à droite) recoupaient le lot. Conséquences : le pré-enregistrement ne cite pas F21 ; le « témoin » de P3 était plus faible que le zéro 12,4360 déjà certifié par F21 ; le tag `prereg/` a été posé après le calcul (gel par sha256 seulement). Rien de faux n'en est sorti, et U(2), U(3) ont servi de contrôle aveugle par accident. **Règle :** avant de figer, `grep` de l'objet dans `RESULTS_LOG.md` et `experiments/` de ce dépôt, et la liste de ce qui recoupe va dans le pré-enregistrement ; un lot produit hors du dépôt pose son tag `prereg/` avant le premier calcul certifié, ou déclare l'écart.

## LL-56 (30 déc. 2026) — verdict de palier pour la borne haute de σ*(NaCl) (SIGMA-PC étage 1A), donné par Xav

Xav, dans le fil du projet, 30 déc. 2026, en réponse à la question « Borne haute de la pince de NaCl (2,065) : veux-tu poser le palier B ? » : « Fusion, nouvelle version zenodo, oui pallier et terminé calcul ». C'est un verdict humain (AGENTS.md, règle 3), pas une relecture humaine des calculs.

**SIGMA-PC étage 1A** (`experiments/SIGMA_STAR_PC/RESULT_PC1A.md`) — **tier B** : aucun zéro de Z_NaCl dans la bande 2,065 ≤ Re s ≤ 2,24 (21 bandes contiguës, certificats Arb du vérificateur F42, refaits en partie par une autre famille, agy VR-31, accept_with_notes). **Conséquence** σ*(NaCl) ≤ 2,065 : tier B **sous** le demi-plan F33 sur [2,24 ; 2,29], dont la vérification croisée feuille par feuille reste due, et la dominance F32 au-delà. Si F33 tombe, la conséquence retombe à « aucun zéro dans [2,065 ; 2,24] » ; le certificat de la bande reste B. Avec LL-52, la pince de NaCl [1,855 ; 2,065] est au palier B, chaque bout sous ses appuis déclarés.

## LL-57 (30 déc. 2026) — le même doublon pour la troisième fois ; un témoin se vérifie avant le gel

NIEMEIER-SUP (`experiments/NIEMEIER_SUP/`), trouvé en traitant les défauts de VR-32. (1) Les deux valeurs du lot, 12,5690… et 12,1941…, et leur forme close étaient déjà dans H1 (`experiments/F9_frontier/H1/RESULT.md`, théorème B, 14 déc. 2026) et dans l'article, avec des encadrements plus fins. F21 et la note `crosscheck_h2` avaient déjà fait la même erreur, et leurs fichiers le disent. LL-55 a relevé le recoupement avec F21 et N3 sans suivre le renvoi de F21 vers H1. La recherche de littérature VR-33 a cherché au dehors et n'a pas vu H1 non plus : « non trouvé » y voulait dire « non trouvé hors du dépôt ». **Règle :** avant de figer, chercher la **valeur estimée** (ici `12.569` et `12{,}569`) dans tout le dépôt, article compris, et suivre les renvois des dossiers trouvés ; une consigne de littérature demande aussi de chercher dans le dépôt. (2) Le témoin positif du pré-enregistrement (κ = 1 doit redonner Leech) était impossible : l'équation n'a pas de racine pour κ = 1. Il a été remplacé en cours de route sans que le résultat le dise (VR-32 D2). **Règle :** chaque témoin d'un pré-enregistrement est exécuté ou démontré possible avant le gel ; tout remplacement est écrit dans le LOG et le RESULT.
