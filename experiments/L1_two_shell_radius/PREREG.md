# PREREG L1 — le lemme « deux couches » s'applique-t-il à nos séries ? (27 déc. 2026)

Producteur : Claude Code (rédigé avec l'assistance d'une IA). Figé avant tout calcul sur les objets ci-dessous.
Aucun palier posé.

## 0. Existant
- `lean/Harmonic/TwoLayer.lean` (19 déc.) : zéros exacts du jouet à deux couches ; son README dit déjà que le jouet
  « fixe l'espacement, pas la partie réelle » et qu'aucun théorème ne relie le jouet à la vraie série.
- `lean/Harmonic/TwoShell.lean` (27 déc., compilé, axiomes standard) : le chaînon manquant sous forme conditionnelle.
  Si P = a e^(−l₁s) + b e^(−l₂s) s'annule en c, si ‖f − P‖ ≤ ρ sur le demi-plan Re z ≥ Re c − r, (l₂−l₁) r ≤ 1 et
  2ρ < |a| e^(−l₁(Re c + r)) · (l₂−l₁) r (1 − (l₂−l₁) r), alors f a un zéro à moins de r de **chaque** point
  c + 2πik/(l₂−l₁). C'est l'argument de Rouché pour un binôme dominant : rien de nouveau comme mathématique.
- Littérature : non cherchée pour ce tour. Rien ne sera présenté comme nouveau.

## 1. Question
L'hypothèse de ce théorème est-elle satisfaite par une paire de couches de l'une de nos séries ?

## 2. Objets (figés) — séries Σ a(n) n^(−s), l = log n
1. sel gemme chargé : a(n) = (−1)^n r₃(n), convergence absolue σ > 3/2 ;
2. cubique simple non chargé : a(n) = r₃(n), σ > 3/2 ;
3. Leech : a(n) = K(σ₁₁(n) − τ(n)), K = 65520/691, σ > 12 ;
4. à 21. les 18 séries de Niemeier Z_h, a(n) = Kσ₁₁(n) + (24h − K)τ(n), h ∈ {2,3,4,5,6,7,8,9,10,12,13,14,16,18,22,25,30,46}.
Paires : toutes les paires (n₁ < n₂) parmi les 6 premières couches non nulles : 15 paires par objet, 315 en tout.

## 3. Grandeurs (définies avant calcul)
Pour une paire : σ₀ = log|a(n₂)/a(n₁)| / log(n₂/n₁) (partie réelle des zéros du binôme).
- Si σ₀ ≤ abscisse de convergence absolue : paire **hors domaine** (le reste n'est pas borné par la somme absolue ;
  on ne conclut rien).
- Sinon : **rapport au point d'équilibre** q = max_{n ≠ n₁,n₂, n ≤ 2000} |a(n)| n^(−σ₀) / (|a(n₁)| n₁^(−σ₀)).
  Sur une droite verticale, le sup d'une série de Dirichlet absolument convergente est au moins égal à chacun de ses
  termes (moyenne de Bohr) ; et (l₂−l₁) r (1 − (l₂−l₁) r) ≤ 1/4. Donc **8q ≥ 1 exclut rigoureusement l'hypothèse** du
  théorème, pour tout r. Si 8q < 1, on calcule en plus Q = min sur r de 2ρ(r)/borne, avec ρ(r) = somme absolue des
  autres termes en σ₀ − r (n ≤ 2000 plus une queue majorée) ; l'hypothèse est **satisfaite** si Q < 1.

## 4. Estimation du producteur avant calcul (expérience de pensée)
Quand deux couches s'équilibrent, les voisines sont du même ordre : pour Leech en s = 11 les trois premières couches
valent 95,97 ; 94,68 ; 94,9. Pour le cubique en dimension d, équilibrer les couches 1 et 2 donne une couche 3 plus
grande que les deux. J'attends donc q de l'ordre de 0,3 à 3 partout où σ₀ est dans le domaine.

## 5. Prédiction figée
**L1 : pour les 315 paires, aucune ne satisfait l'hypothèse** (hors domaine, ou 8q ≥ 1, ou Q ≥ 1).
Échec de la prédiction : au moins une paire avec Q < 1. Ce serait alors un résultat positif (des zéros prouvés sur un
réseau de battements), à vérifier par ailleurs. Si L1 tient, on écrit que l'image « deux couches » ne décrit aucune de
nos séries hors des cas factorisés exactement, et on s'arrête là pour cette piste.

## 6. Contrôles (tous exécutés, y compris au premier passage)
- T1 témoin positif : série synthétique a(1) = 1, a(2) = −4, a(n) = 10⁻³ pour 3 ≤ n ≤ 50. Doit donner Q < 1 pour la
  paire (1, 2), et un zéro numérique à moins de r de 5 points de battement (Newton, k = 1, 7, 50, 333, 1000).
- T2 témoin négatif : même série avec a(n) = 1 pour 3 ≤ n ≤ 50 : doit donner 8q ≥ 1.
- T3 transcription de l'inégalité Lean : 10⁴ tirages (a, b, l₁, l₂, r, point du cercle) : ‖P(z)‖ ≥ borne à chaque fois.
- T4 mutant de T3 : la borne sans le facteur (1 − (l₂−l₁) r) doit être violée au moins une fois.
- T5 coefficients : r₃(1..6) = 6, 12, 8, 6, 24, 24 ; Leech a(2) = 196560, a(3) = 16773120, a(4) = 398034000 ;
  Niemeier a(1) = 24h ; τ(2..5) = −24, 252, −1472, 4830.
