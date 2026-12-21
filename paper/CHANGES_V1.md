# CHANGES_V1 — corrections V1 de l'article (21 décembre 2026)

Article : `paper/article_charged_lattice_zeros.tex` (anglais, 12 pages après corrections).
Branche : `agora/claude/article-v1-corrections`. Producteur : Claude (Opus 5.5). **Aucun tier n'est posé ni promu** ;
la pose revient à Xav. Vérification due : V2 (autre famille) sur le texte corrigé, puis relecture humaine.

| Tâche | Commit | Changement | Où |
|---|---|---|---|
| T1 | c7e5d8f | Lemme de Mellin : « Λ is meromorphic on C with a single simple pole at s = 0, of residue −1 » ; le pôle vient de Γ(s), Z(0) = −1 (q(0) exclu) ; Λ holomorphe aux points utilisés (Re c ≥ 1/2). Plus aucun « is entire » (`grep -n "is entire"` vide). Contrôle indépendant mpmath : s·Λ(s) → −1, Z(1e-10) = −1,00000000014, Z(3) par Mellin −4,78844371 contre somme directe n ≤ 400 −4,78844201, −Z(1/2) = 1,74756459463318. | lem:mellin ; `repro/check_mellin_lemma.py`, `repro/check_mellin_lemma_output.txt` |
| T2 | 92b644d | Résumé : tout est rejoué par l'autre famille sauf le zéro NaCl du théorème 2 ; la fenêtre dans l'échantillon (t ≤ 11,1·T₂) seulement sur un ensemble réduit de pièces ; « can vanish ». Renvoi au tableau 3. Introduction relue : aucune « confirmed » qui contredise le tableau 3. | abstract |
| T3 | ce81aec | État réel des versions/DOI établi sans rien publier. L'article ne cite plus 3.15.0 (brouillon non publié, ne contient pas l'article) : DOI de concept + dernière version publiée 3.14.0 (25466128), et « [version of reference to be fixed before submission] ». | `paper/RELEASE_CHECK.md` ; sec:disclosure |
| T4 | 44af541 | Théorème Lean (c) : c₂ > 0 (déduit : c₂ ≥ c₁ > 0, l'énoncé Lean dit 0 ≤ c₂) ; remarque « hypothèse volontairement plus forte » sur rδ (rδ < 2·10⁻²⁴) ; queue de Mellin : (log τ)^j/j! ≤ τ, τ^{Re c−1} ≤ τ^{3/2}, τ^{1/2−Re c} ≤ 1 ; tableau 1 : marges = bornes inférieures rigoureuses en boules (Arb). | thm:lean ; lem:rouche ; lem:mellin ; tab:strips |
| T5 | d4f40d1, 3887d1a | Paragraphe « How much evidence is this? » : 0,2⁷ ≈ 1,3·10⁻⁵ ; 0,2⁶ ≈ 6,4·10⁻⁵ (descriptif, la prédiction dans l'échantillon a été écrite à partir d'un scan) ; hors échantillon p = 0,2 ; hypothèse nulle uniforme discutable (couches 2^j en phase en kT₂) ; ±0,05·T₂ a posteriori, écarts flottants ≤ 0,048 ; seules les bandes ±0,1·T₂ sont certifiées. **Constat négatif** : la position flottante du zéro k = 14 était dans le dépôt (`F22c_crystals_why/scan_nacl.txt`, b3ccd76, 18 déc.) avant le PREREG F40 (60b503e, 20 déc.) ; test aveugle par déclaration seulement. Addendum daté, PREREG inchangé. Le mot « law » a disparu. | sec:results, sec:limits ; `experiments/F40_beat_outofsample/ADDENDUM_2026-12-21_provenance.md` |
| T6 | dbc0868 | Sept références L vérifiées sur arXiv / Crossref : PT35†, BG64†, McP16 (A), ST22 (A), BST22 (A), RY24 (A, réf. JMAA confirmée par Crossref), RS26 (lu en partie ; ne traite que les zéros triviaux). « What we did not find » réécrit : six requêtes alphaXiv du 21 déc. (lancées et consignées), zbMATH/MathSciNet/Scholar non consultés, Fujii 1996, Stark 1967, Voronin 1976, Davenport–Heilbronn non lus. Nouveauté au sens faible. | sec:lit, bibliographie ; `experiments/LIT_REVIEW_2026-12/EPSTEIN_ZEROS.md` |
| T7 | 3268c78 | Résumé : méthode certifiée (tore de Bohr + boules) puis demi-plans, zéros, et l'alignement comme « observation » ; conséquences Lean « classiques sur le fond ». Introduction alignée. Titre inchangé ; deux variantes proposées dans la PR. | abstract, sec:intro |
| T8 | (ce commit) | xelatex ×2 : 0 erreur, 0 Overfull, 0 référence ou citation indéfinie ; PDF régénéré (12 p.) ; ligne en tête de `RESULTS_LOG.md` (aucune ancienne ligne modifiée) ; ce fichier. | `paper/article_charged_lattice_zeros.pdf` |

## Non touchés (vérifié par `git diff main --stat`)

- Aucun fichier PREREG ; aucune ancienne ligne de `RESULTS_LOG.md` ; `v2_gemini_2026-12-21/article_review/` intact.
- Aucune release, aucun tag, aucune publication Zenodo.
- T9 (F43) non lancé : attend l'accord de Xav.

## Désynchronisé, à décider

- La traduction `paper/article_charged_lattice_zeros_fr.tex` et le compagnon `paper/cristaux_a_la_main_fr.tex` ne reflètent pas encore ces corrections (Mellin méromorphe, statistique, références, cadrage). À reporter après relecture V2 du texte anglais, qui fait foi.
