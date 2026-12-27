# RESULT Z0 — pare-feu Dedekind / Epstein (26 déc. 2026)

Producteur : Claude (Fable 5.2), dans son espace de travail, **hors du dépôt** : rien n'est poussé,
aucun tag créé (le sha256 du PREREG en tient lieu ; à taguer `prereg/Z0` par Xav ou Claude Code).
PREREG : `PREREG.md`, sha256 1394d137ce3ef815…, figé avant le calcul.
Non aveugle : Z0-c1 avait été testée pour n ≤ 300 en rédigeant la consigne.

## Verdicts, critère par critère

| Critère figé | Verdict | Détail |
|---|---|---|
| **Z0-c1** identité exacte, n ≤ 10⁴ | **tenue** | r_{Q₁}(n) + r_{Q₂}(n) = 2·Σ_{d\|n} χ₋₂₀(d) pour les 10 000 valeurs, en entiers |
| Mutant (Q₂ → 2x² + 3y²) | **échoue comme prévu** | l'identité est violée |
| **Z0-c2** un zéro certifié de Z_{Q₁}, Re s > 1, 0 < Im s ≤ 200 | **non concluant** | aucun candidat ; règle du PREREG : pas « négatif » |
| **Z0-c3** aucun zéro de la somme pour Re s ≥ 1,05 ; idem x² + y² | **tenue** | bornes inférieures certifiées (Arb) : \|ζ_K(s)\| ≥ ζ_K(2,1)/ζ_K(1,05) = 0,0610… ; pour ℚ(i) : 0,0881… ; valables pour **tout** t, pas seulement la fenêtre |

## Contrôles

- Évaluateur validé avant usage : décomposition Z_{Q₁} = ζ·L(χ₋₂₀) + L(χ₋₄)·L(χ₅) et son pendant
  pour Q₂ vérifiés coefficient par coefficient jusqu'à 10⁴ (exact) ; écart à la série directe en
  s = 3 + 7i : 1,9·10⁻⁹, de l'ordre de la queue tronquée à 10⁴ (borne heuristique, non rigoureuse).
- Témoin négatif (mutant) : passe. Témoin Z0-c3 : passe.
- **Témoin positif de Z0-c2 : absent.** Faute de zéro trouvé, la chaîne de certification
  (principe de l'argument en boules) n'a tourné sur aucun cas. Elle n'est donc **pas validée**.

## Fenêtre et sens de l'absence (Z0-c2)

Balayage étage X : σ ∈ {1,02 ; 1,04 ; … ; 1,60}, t ∈ ]0 ; 200] au pas 0,05, 64 bits.
Exploratoire, après verdict : le plus petit |Z_{Q₁}| rencontré vaut 0,173 (σ = 1,02), 0,367 (σ = 1,10),
0,593 (σ = 1,20), les trois vers t ≈ 170,15. La fonction ne s'approche pas de zéro dans la fenêtre.
Lecture : les zéros de partie réelle > 1, dont l'existence est un théorème (†), sont soit plus haut
que t = 200, soit dans 1 < σ < 1,02, bande non balayée. **Erreur de conception de ma part** : le
PREREG ne fixait ni la grille en σ ni un témoin positif garanti dans la fenêtre. Une suite serait un
nouveau tour pré-enregistré (fenêtre plus haute, Rust, ou une forme où un zéro est tabulé dans la
littérature), pas une relance.

## Livrables

- `literature/Z0_dedekind_vs_epstein.md` (Z0-a) — **partiel** : l'énoncé OpenAI et le dépôt
  `openai/math` n'ont pas pu être ouverts ; la page de Sutherland a été lue par résumé.
- `docs/EULER_PRODUCT_TABLE.md` (Z0-b) — brouillon, cases « ? » à compléter dans le dépôt ; pas d'alerte.
- `z0c.py`, `RESULT_Z0c.json`, `z0c_explo.py`, `EXPLO_min.json`.

## Palier proposé

B proposé pour Z0-c1 et Z0-c3 (exact / Arb) ; rien pour Z0-c2 ; L pour les énoncés classiques, à
relire. Vérification V2 due. Rejeu : `python3 z0c.py` (3 minutes, python-flint 0.9.0).

## Entrée proposée pour RESULTS_LOG.md

| 2026-12-26 | Z0 | Pare-feu Dedekind/Epstein : identité exacte D = −20 tenue (n ≤ 10⁴), mutant rejeté ; somme sans zéro pour Re s ≥ 1,05 (borne Arb 0,061) ; **zéro de Z_{x²+5y²} à Re s > 1 non trouvé pour t ≤ 200 : non concluant** ; tableau produit eulérien sans alerte ; lecture des énoncés partielle | B proposé (c1, c3) | V2 due | `prereg/Z0` à créer | `experiments/Z0_dedekind_vs_epstein/` |
