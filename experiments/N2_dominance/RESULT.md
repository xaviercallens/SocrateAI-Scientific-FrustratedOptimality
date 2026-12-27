# RESULT N2 — borne de dominance σ_dom(h) et « miroir de Leech » (26 déc. 2026)

Producteur : Claude (Fable 5.2), hors dépôt. PREREG sha256 3804291ad396900a…, figé avant calcul.
Aucun palier posé. V2 due. Rejeu : `python3 n2.py` (4 s après le calcul de τ), `python3 n2_nonvac.py` (30 s).

## Verdicts

| Critère figé | Verdict | Détail |
|---|---|---|
| **N2-a** σ_dom(+A) ∈ [12,30 ; 12,55], donc pas de miroir en σ* | **tenue** | σ_dom(+A) = 12.417215 ; or Leech a un zéro certifié en Re s = 12,926 (F8). L'hypothèse « miroir » est **réfutée**, comme prédit |
| **N2-b** σ_dom(h) strictement décroissante sur les 18 h ≥ 2 ; σ_dom(46) ∈ [12,03 ; 12,15] | **tenue** | de 13.1779 (h = 2) à 12.0826 (h = 46) |
| **N2-c** σ_dom(2) ≤ 12,95 (saut > 0,4 entre Leech et 24A₁) | **FAUSSE** | σ_dom(2) = 13.177901 ; saut = 0.233. Raté annoncé dans le PREREG (estimation refaite avant calcul) ; seuil non modifié |

## Table (borne haute de l'encadrement ; largeur ≤ 1.8e-12)

| h | racines 24h | σ_dom |
|---|---|---|
| 0 (Leech) | 0 | 13.411070 |
| 2 | 48 | 13.177901 |
| 3 | 72 | 12.892685 |
| 4 | 96 | 12.722002 |
| 5 | 120 | 12.607319 |
| 6 | 144 | 12.524603 |
| 7 | 168 | 12.461979 |
| 8 | 192 | 12.412854 |
| 9 | 216 | 12.373256 |
| 10 | 240 | 12.340639 |
| 12 | 288 | 12.290041 |
| 13 | 312 | 12.270014 |
| 14 | 336 | 12.252584 |
| 16 | 384 | 12.223722 |
| 18 | 432 | 12.200796 |
| 22 | 528 | 12.166663 |
| 25 | 600 | 12.147827 |
| 30 | 720 | 12.124403 |
| 46 | 1104 | 12.082562 |
| (c = +A, h = 7,90, pas un réseau) | 189,64 | 12.417215 |

## Contrôles

- **Témoin positif** : Leech, σ_dom ∈ [13.411069706 ; 13.411069706], compatible avec la
  borne certifiée 13,412 du dépôt (F2), qui est un arrondi par excès. **À confronter au chiffre exact de F2.**
- **Témoin négatif** (c = 0, Eisenstein seul) : |ζ(s)ζ(s−11)| ≥ 0,0758 pour Re s ≥ 12,05, à toute hauteur
  (borne Arb par le produit eulérien) : aucun zéro.
- **Non-vacuité** : pour h = 2, 13 candidats trouvés (étage X, 12,02 ≤ σ ≤ 13,18, t ≤ 200) ; les trois
  plus à droite certifiés (enroulement 1, carré de demi-côté 0,002, carré décalé à 0). Le plus à droite
  trouvé : **12.366224 + 14.008193 i**.
- Positivité des coefficients (|τ(n)| ≤ σ₁₁(n)) vérifiée pour n ≤ 3000 ; au-delà elle repose sur Deligne (†).

## Lecture

1. **Leech n'est pas « isolé » par la dominance** autant que je le croyais : son voisin 24A₁ est à 0,23, pas à 0,4.
   Mais l'ordre est bien celui de h : plus il y a de racines, plus la borne se rapproche de 12.
2. **Le seuil 2A ≈ 189,64 ne se voit pas sur σ_dom** : la courbe passe continûment par h = 7 (12,4612),
   c = +A (12,4172) et h = 8 (12,4129). S'il agit, c'est sur les signes de F22, pas ici. N3-b le dira.
3. Pour h = 2, le zéro le plus à droite trouvé (12,366) est loin sous la borne (13,178). **Ne pas appeler
   12,366 « σ* »** : c'est un zéro trouvé, sur une fenêtre t ≤ 200, sans complétude.

## Limites

σ_dom est une borne **supérieure** de σ*, pas σ*. La monotonie de σ_dom en h est presque une évidence
une fois la formule écrite (ζ(σ−11) ≈ 1 + 24h/A) : c'est un fait élémentaire, à présenter comme tel.
Table |Aut| non utilisée ici. Code de certification propre à cette session, à relire.
