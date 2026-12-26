# PREREG N3 — zéro le plus à droite à hauteur ≤ 1000 pour les 18 valeurs h ≥ 2, et saut h = 7 / h = 8 de F22

26 décembre 2026. Rédigé avec l'assistance d'une IA (Claude Code, producteur de ce tour). Figé avant tout calcul de
N3 (étiquette `prereg/N3`). Aucun palier posé. Vérification par une autre famille due.

## 0. Existant (règle 0.1) — ce tour n'est neuf qu'en partie
- `experiments/F21_niemeier/RESULT.md` a déjà cherché les zéros de partie réelle > 12,003 pour t ≤ 1500, sur quatre
  droites, recherche flottante non exhaustive : 82 candidats pour h = 2 (le plus à droite certifié :
  12,436035 + 1083,4179 i, donc au-dessus de 1000), **aucun pour h = 3 à 46**. Il donne aussi des demi-plans sans zéro
  U(h) plus fins que σ_dom pour h = 2 à 5 (voir `../N2_dominance/rejeu/REJEU.md`).
- Conséquence : pour h ≥ 3, le zéro le plus à droite à t ≤ 1000 est attendu **à gauche de 12**, région que ni F21 ni
  N2 n'ont explorée. C'est la partie neuve. Pour h = 2 le tour est une contre-vérification de F21 dans t ≤ 1000.
- N3-b : `experiments/F22_signed_mertens/` a calculé M_L pour h = 2, 3, 4, 46 ; le balayage des 19 valeurs (FD-M6)
  n'a pas été fait. Neuf.

## 1. Objet
Z_h(s) = K ζ(s) ζ(s−11) + (24h − K) L(Δ, s), K = 65520/691. Ses zéros sont les solutions de
G(s) = ζ(s) ζ(s−11) / L(Δ, s) = w_h = 1 − 24h/K (L(Δ, s) ne s'annule pas pour Re s > 13/2, produit eulérien absolument
convergent). G ne dépend pas de h. 18 valeurs : h ∈ {2,3,4,5,6,7,8,9,10,12,13,14,16,18,22,25,30,46}.

## 2. Fenêtre (fixée ici)
σ ∈ [11 ; σ_dom(h)] avec σ_dom(h) de `../N2_dominance/RESULT.md` ; t ∈ [1 ; 1000]. Le bord gauche 11 est mon choix :
la consigne ne fixe que le bord droit. Un zéro à gauche de 11 n'est pas cherché. Si aucun zéro n'est trouvé dans la
fenêtre pour un h, on écrit « aucun dans la fenêtre », pas « aucun zéro ».

## 3. Méthode
- Étage X (Rust, flottant 64 bits) : G sur la grille σ = 11 + 0,01 i, t = 1 + 0,01 j (ζ(s−11) par Euler–Maclaurin,
  ζ(s) et L(Δ, s) par leurs séries). Pour chaque h, nombre de tours de G − w_h autour de chaque maille (phases aux
  quatre coins) ; mailles de tour non nul affinées par Newton. Liste de candidats par h.
- Contrôle de complétude (flottant, pas une preuve) : le nombre de tours de G − w_h sur le bord du rectangle entier,
  échantillonné au pas de la grille, doit égaler le nombre de candidats trouvés (les pôles : aucun dans la fenêtre).
- Certification (Arb, python-flint) du candidat le plus à droite de chaque h : carré de demi-côté 10⁻³ centré sur le
  candidat, principe de l'argument avec enveloppes Arb et subdivision adaptative (même critère que
  `../Z0d_offline_zero/rejeu/z0d_recert.py`) ; queue de L(Δ, s) bornée par 2 N^(7−σ)/(σ−7) (Deligne, comme `n2.py`).
  Si le candidat le plus à droite n'est pas certifié, on l'écrit et on ne prend pas le suivant à sa place sans le dire.
- Ce qui n'est **pas** certifié : qu'il n'existe aucun zéro plus à droite dans la fenêtre (complétude flottante seule).
  On n'écrit jamais « σ* » pour ces zéros.

## 4. Contrôles (tous exécutés, y compris au tour d'essai ; peuvent échouer)
- K1 : l'évaluateur Rust de G contre Arb en 12 points de la fenêtre (écart relatif < 10⁻⁹), dont σ = 11 et t = 999.
- K2 (témoin positif) : h = 2, les zéros certifiés de F21 12,366224 + 14,008193 i ; 12,048773 + 49,441283 i ;
  12,192355 + 95,014245 i doivent figurer parmi les candidats (à 10⁻⁵ près).
- K3 (témoin positif, autre fonction) : w = 1 (Leech, h = 0) : le zéro 12,3840149465 + 23,3299595748 i est retrouvé.
- K4 (témoin négatif) : carré décalé de 0,01 en σ autour de chaque zéro certifié : tour 0.
- K5 (mutant) : L(Δ, s) remplacé par la série de coefficients τ(n) avec τ(2) = +24 au lieu de −24 : K2 doit échouer.
- K6 : complétude flottante du §3 pour les 18 h.

## 5. Prédictions figées (texte de la consigne des pistes, inchangé)
- **N3-a.** Le zéro certifié le plus à droite décroît avec h : corrélation de rang de Spearman entre h et Re du zéro
  ≤ −0,8 sur 18 points. Règle ajoutée ici pour le cas non prévu : si un h n'a aucun zéro certifié dans la fenêtre,
  N3-a est « sans verdict » (on ne calcule pas la corrélation sur moins de 18 points).
- **N3-b.** Nombre de changements de signe stricts de M_L(x) sur [1 ; 10⁵] (définition de F22, sommes exactes en
  entiers) : rapport (h = 7)/(h = 8) ≥ 5. Critère d'échec de FD-M6 conservé : N3-b échoue si h = 8 a plus de 50
  changements. Contrôle : les comptes de F22 à X = 200 000 (130 ; 386 ; 1 831 ; 1 pour h = 2, 3, 4, 46) retrouvés.

## 6. Estimations du producteur, écrites avant le calcul (ne changent pas les critères)
- N3-a : **j'attends un échec.** Raison : pour h ≥ 3 les zéros à t ≤ 1000 se tiennent près de la droite Re s = 11,5
  (zéros de ζ(s−11)) déplacés d'une quantité qui croît avec |w_h| ; |w_h| est minimal à h = 4. J'attends donc h = 2
  en tête (au-dessus de 12), h = 4 parmi les plus bas, une remontée de h = 5 à environ h = 10, puis peut-être une
  baisse. Estimation : Spearman entre −0,6 et +0,3. Tous les zéros de h ≥ 3 dans [11,4 ; 12,0].
- N3-b : incertain ; a(1) = 192 pour h = 8 est à 1,2 % du seuil 2K = 189,64. J'attends plus de 50 changements pour
  h = 8, donc un échec ; rapport estimé entre 1 et 3.
- Si N3-b tient et N2-a aussi, lecture imposée par la consigne : le seuil 2K agit sur le signe de m(pq), pas sur la
  position des zéros ; ne pas parler de « miroir ».
