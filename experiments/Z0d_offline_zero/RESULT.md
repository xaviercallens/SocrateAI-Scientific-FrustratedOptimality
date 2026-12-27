# RESULT Z0-d — zéros hors de la droite critique pour x² + 5y² (26 déc. 2026)

Producteur : Claude (Fable 5.2), hors dépôt. PREREG sha256 cfc5167c1b243801…, figé avant le calcul.
Aucun palier posé. V2 due. Rejeu : `python3 z0d.py` (4 minutes, python-flint 0.9.0).

| Critère figé | Verdict | Détail |
|---|---|---|
| **Z0-d1** au moins un zéro certifié, 0,53 ≤ Re s ≤ 1, t ≤ 200 | **tenue** | 35 candidats hors droite ; **30 certifiés** (enroulement 1,000000, toutes les boules du bord excluent 0, carré de demi-côté 0,005) ; 5 **non certifiés** (boules trop larges à 800 segments : t ≈ 46,76 ; 103,79 ; 135,01 et deux autres — voir le JSON) |
| **Z0-d2** partenaire en 1 − ρ̄ | **tenue** (flottant) | \|Z(1 − ρ̄)\| ≤ 2·10⁻¹² pour les 35 |
| Témoin positif (zéro de ζ, série à produit eulérien) | passe | enroulement 1,0 |
| Témoin négatif (carré décalé de 0,02) | passe | enroulement 0 partout (35/35 et le témoin) |
| Non-vacuité | passe | 19 zéros de la somme retrouvés sur σ = 1/2 pour t ≤ 30, dont 14,134725 |

Premier zéro hors droite certifié : **0,932970 + 15,668250 i**. Le plus à droite dans la fenêtre :
0,954868 + 170,131947 i — c'est lui qui produisait le creux de |Z| vers t ≈ 170,15 vu en Z0-c.
Le même balayage a rencontré 71 zéros sur la droite σ = 1/2.

## Limites

- **Pas de complétude** : la grille trouve des zéros, elle ne les compte pas. Ne pas écrire
  « 35 zéros hors droite pour t ≤ 200 ».
- Centres donnés en flottant ; le certificat dit « exactement un zéro dans le carré ».
- Le critère de certification demande rayon/|centre| < 0,5 par boule et le recouvrement des boules
  voisines ; à relire par le vérificateur (c'est mon code, pas celui du dépôt).
- Rien de nouveau : c'est un fait classique (†, Davenport–Heilbronn, Potter–Titchmarsh). L'apport est
  un exemple de poche certifié pour le texte, et une chaîne de certification maintenant validée
  sur un témoin positif.
- Les zéros de partie réelle > 1 restent **non trouvés** (Z0-c2 non concluant, inchangé).
