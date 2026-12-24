# RAPPORT — CP-T03, couverture et diversité de l'échantillon (23 déc. 2026)

Hors dépôt. Rien n'est commité ni poussé : les fichiers sont dans le clone amont, branche locale
`research/cp-t03-sample-coverage`, dossier `research/independent/cp-t03-sample-coverage/`.

## 1. Base
- `main` amont constaté : `d743baabc9bc9ad42b7d261fa29a8ff34f6f3d8e` (la consigne annonçait `cbeef23d…`, qui en est un ancêtre).
- `computations/CP-T03/check.js` : blob `0935298812f95424d2de3211532bff439eba15a7`, inchangé. Non modifié.

## 2. Nombres rejoués contre le tableau du §1 de la consigne

| | consigne | rejoué (M = 125) | rejoué (M = 625) |
|---|---|---|---|
| tirages | 3 200 | 3 200 | 3 200 |
| triplets distincts | 125 / 625 | 125 sur 1 953 125 | 625 sur 244 140 625 |
| multiplicité | 25–26 / 5–6 | 25 à 26 | 5 à 6 |
| classes par coordonnée | 53, 53, 125 / 261, 261, 625 | 53, 53, 125 | 261, 261, 625 |
| images de `top(t, M)` | 125 / 625 | 125 sur 15 625 | 625 sur 390 625 |
| périodicité t_j = t_{j mod M} | oui | vérifiée | vérifiée |
| triplet nul tiré | non | non | non |

Tout concorde. Constat en plus : la deuxième coordonnée n'est jamais divisible par 5.

## 3. Contrôles
- Positif (M = 25, même échantillon) : 25 triplets distincts, toutes les assertions vraies.
- Négatif (3 200 triplets nuls) : toutes les assertions vraies, nombres d'appels identiques au passage d'origine.
- Sensibilité aux éditions de l'audit de mutation : 8 dans le bloc échantillonné, 7 hors du bloc ; 5 des 8 ont un compte
  par triplet. Pour `top()` avec a et b échangés, « monic target » ne change que sur 1 triplet sur 125 à M = 125, et
  ce chiffre est un effet d'arrondi : `carry()` divise alors des non-multiples de M (100 triplets sur 125), et
  « monic target » ne dépend pas de ce que rend `top()`. Constat d'agy, rejoué par moi.
- Échantillons de comparaison (générateur de période pleine, grille stratifiée) : toutes les assertions vraies.

## 4. Énumération complète (Rust, i128 vérifié, sans dépendance)
- Port validé sur M = 5, 25 (complet) et sur l'échantillon à M = 125, 625 : compteurs identiques à `check.js`.
- Trois témoins négatifs du port détectés à M = 25 (15 000, 15 000, 15 625 triplets en échec, code de sortie 1).
- M = 125 complet : 1 953 125 triplets, 0 échec, environ 20 s sur 1 thread.
- M = 625 complet : 244 140 625 triplets, 0 échec, environ 28 min sur 2 threads (2 cœurs sur 8).
- Empreintes des sources et des sorties : `SHA256SUMS` du dossier. Binaire non versionné (`rust/target/` ignoré).

## 5. Durée
`coverage.mjs` : environ 1 min sur un cœur (Node v22.22.1). Rust : voir ci-dessus. Travail total : environ 2 h.

## 6. Écarts à la consigne
1. **Plafond de deux PR atteint.** La consigne suppose une seule PR ouverte (#67). La #78 (CP-T01) a été ouverte le matin
   même : #67 et #78 sont ouvertes. Cette contribution ne peut partir qu'après la fermeture de l'une des deux.
2. **Aucun commit.** L'identité git du clone n'est pas l'adresse noreply de Xavier ; je n'ai rien commité pour ne pas la
   fixer à la main. À faire par Xavier, puis `git log --format='%an <%ae>'` avant le push.
3. Un `.gitignore` d'une ligne (`rust/target/`) est ajouté dans le dossier, pour ne pas versionner le binaire.
4. Le dossier contient un sous-dossier `rust/` (trois fichiers) et `rust_runs.txt`, en plus des livrables listés.
5. Les deux programmes rendent un code de sortie non nul si un résultat attendu manque (ajout par rapport à la consigne).
6. Relecture par agy (Gemini) faite le 23 déc. : sorties rejouées à l'identique, tableau et énumération M = 125 recalculés
   par son propre code Python, quatre inexactitudes trouvées dans le README (arithmétique de la partie B, effet
   d'arrondi ci-dessus, tailles des échantillons de comparaison, limites incomplètes), toutes corrigées (second commit
   local). L'énumération M = 625 n'a pas été refaite par agy.
7. Le README fait 115 lignes après correction, un peu plus que deux pages.
8. Les deux commits locaux portent l'adresse personnelle de Xavier, sur sa demande du 23 déc. (« pour l'instant ») :
   à remplacer par l'adresse noreply avant tout push, car la consigne l'interdit sur un commit public.

## 7. Texte proposé pour l'issue (à ouvrir par Xavier)

**Title:** Claim · CP-T03: coverage of the sample used for M = 125 and 625 (supporting verification)

I would like to claim a small supporting verification on `computations/CP-T03/check.js` (blob `09352988`, base
`d743baab`). It measures which triples `t` line 23 draws for M = 125 and 625, and adds a complete enumeration of the
loop over `t` as a separate program. Everything stays in `research/independent/cp-t03-sample-coverage/`;
`check.js` and `output.json` are not touched, nothing is added to CI. Branch: `research/cp-t03-sample-coverage`.
Written with AI assistance (Claude, Anthropic). CC BY 4.0.

## 8. Texte proposé pour la PR (à ouvrir par Xavier)

**Title:** Support · CP-T03: coverage of the sample for M = 125 and 625, and a complete enumeration of the t-loop

Supporting verification, not a theorem. One directory, no existing file changed, nothing in CI.

- The 3 200 draws of line 23 are M distinct triples (125 of 1 953 125; 625 of 244 140 625), each repeated, because
  `t_j` depends only on `j mod M`. The second coordinate is never divisible by 5.
- A run on 3 200 copies of (0, 0, 0) gives the same call counts with every assertion true, so the call counts do not
  distinguish the samples; distinct-case counts do.
- Sensitivity to the in-block edits of the mutation audit is given per distinct triple. One observation: with `top()`
  using `a` and `b` exchanged, "monic target" changes on 1 of 125 distinct triples at M = 125, and only through
  rounding of a non-integral division; in exact arithmetic that assertion does not depend on what `top()` returns.
  "grade" sees the same edit on 100 of 125 triples.
- A dependency-free Rust port of lines 15–40 (checked `i128`) enumerates all triples: 0 failed calls for M = 125
  (1 953 125 triples) and M = 625 (244 140 625 triples). The port is validated against `check.js` and against three
  declared edits.

A model of another family (Gemini) replayed the outputs and recomputed the table and the M = 125 enumeration with
its own code; its four remarks on the note are applied.

Not established: anything about the mathematics; the fibre assertions and the code after line 57 are outside the
Rust port; no review by a person. Base `d743baab`, `check.js` blob `09352988`. Written with AI assistance
(Claude, Anthropic). Author: Xavier Callens (SocrateAI Lab). CC BY 4.0.
