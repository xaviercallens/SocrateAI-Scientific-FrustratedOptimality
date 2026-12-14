# Préparer la publication : Zenodo et revue de mathématiques

Nom de code proposé : **Kal-Vénus** (titre de dépôt et de jeu de données). Pour une revue, garder un
titre descriptif : « Certified zeros of the Leech lattice Epstein zeta function beyond the abscissa
of absolute convergence ». Un nom propre dans un titre d'article de théorie des nombres est
rarement accepté ; le nom de code reste utile pour Zenodo et le dépôt.

## À confirmer par toi avant toute publication

- Nom d'auteur et affiliation dans `CITATION.cff` et `.zenodo.json` (déduits du compte GitHub, à corriger) ; ORCID à ajouter.
- Licence : MIT pour le code. Zenodo accepte une seule licence par dépôt ; pour le texte de l'article, CC-BY-4.0 est l'usage courant. Choix à faire.
- Mention de l'aide de Claude : un modèle ne peut pas être auteur (règles arXiv et Zenodo) ; elle figure dans les remerciements.

## Zenodo (DOI du dépôt, réversible en version, pas en contenu)

Un contenu déposé sur Zenodo ne se supprime pas ; seul l'auteur peut le remplacer par une nouvelle version.

1. Se connecter à Zenodo avec GitHub, puis activer le dépôt `SocrateAI-Scientific-FrustratedOptimality` (Settings, GitHub).
2. Vérifier `.zenodo.json` et `CITATION.cff`.
3. Créer sur GitHub une release `v0.1.0` : Zenodo archive alors le dépôt et attribue un DOI.
4. Mettre le DOI dans le README et le papier, puis publier une version `v0.1.1`.

Conditions que je recommande avant l'étape 3 : relecture du certificat par un second agent ou par
toi (règle 3 de `AGENTS.md`) ; revue de littérature confirmée sur zbMATH.

## Publication mathématique

| Étape | Contenu | État |
|---|---|---|
| Préprint | arXiv math.NT (secondaire cs.MS ou math.CA) ; demande d'endossement possible pour un premier dépôt | à faire |
| Revue visée | Experimental Mathematics, Mathematics of Computation, Journal of Number Theory (note) | choix à faire |
| Résultat principal | Théorème : trois carrés contenant chacun exactement un zéro ; corollaire de Bohr | certificat reproduit le 14 déc. 2026 |
| Reste à faire | zbMATH ; certifier la borne de dominance σ* ≈ 13,411 ; retirer l'annexe Lean non compilée ou la compiler ; relecture extérieure | ouvert |
| Hors sujet à retirer du papier | D5/D6 (conditionnels, RH disputée), U2 (déjà publié), « OpenAI corollaries » | recommandation |

Reproduction : `pip install -r requirements.txt`, puis les trois scripts de `experiments/F1_leech_zeros/`
(`python3 -I`), environ 10 minutes pour `scan.py`, 2 minutes pour `verify.py` et `certify_Z.py`.
