# RESULT L1 — le lemme « deux couches » ne s'applique à aucune de nos séries, et pourquoi (27 déc. 2026)

Producteur : Claude Code (rédigé avec l'assistance d'une IA). Protocole : `PREREG.md` (étiquette `prereg/L1`) et deux
addenda datés. **Aucun palier posé. Vérification par une autre famille due.** Nombres copiés de `out/l1.txt` et
`out/l1_balance_ranges.txt`.

## Ce qui est prouvé (Lean, `lean/Harmonic/TwoShell.lean`, compilé, axiomes standard, aucun `sorry`)
1. `twoShell_zeros_on_beat_lattice` : si le binôme P = a e^(−l₁s) + b e^(−l₂s) s'annule en c et si le reste f − P est
   au plus ρ sur le demi-plan Re z ≥ Re c − r, avec 2ρ < |a| e^(−l₁(Re c + r)) · (l₂−l₁) r (1 − (l₂−l₁) r), alors f a
   un zéro à moins de r de chaque point c + 2πik/(l₂−l₁), pour tout entier k. Vaut pour toute fonction f dérivable sur
   ce demi-plan : c'est une classe, pas un cas. Le « rayon de stabilité » est la condition sur ρ.
2. `balance_near_exponent` (**ajouté après le calcul**, pour expliquer le résultat ; il ne faisait pas partie de la
   prédiction) : si les poids des couches vérifient c n^α ≤ a(n) ≤ C n^α, la hauteur où deux couches s'équilibrent
   est à moins de log(C/c)/log(n₂/n₁) de α, quelles que soient les deux couches.
Rien de cela n'est une mathématique nouvelle (argument de Rouché pour un binôme dominant ; arithmétique réelle).

## Verdict de la prédiction figée
**L1 TENUE** : sur 315 paires de couches (21 séries), aucune ne satisfait l'hypothèse du théorème 1.
| Catégorie | Paires |
|---|---|
| hors domaine (le point d'équilibre est à gauche de l'abscisse de convergence absolue) | 307 |
| exclues rigoureusement (8q ≥ 1) | 8 |
| satisfaites | 0 |
Les 8 paires du domaine sont les couches (3,5), (3,6), (4,5), (4,6) du sel gemme chargé et du cubique simple ; le
rapport q y vaut 4,28 ; 7,97 ; 114,4 ; 5 500 : c'est la première couche (n = 1) qui domine, de loin.

## Pourquoi (le point utile)
Toutes les paires s'équilibrent à la même hauteur, une unité à gauche de la convergence :
- Leech : les 15 hauteurs d'équilibre sont entre 10,9666 et 11,0078 (convergence absolue : 12) ;
- 18 séries de Niemeier, 270 paires : entre 7,2672 et 11,9912, aucune au-dessus de 12.
À cette hauteur toutes les couches pèsent autant (c'est le théorème 2 avec α = 11) : il n'y a pas de régime où deux
d'entre elles l'emportent. **L'image « battement de deux couches » ne décrit donc aucune de nos séries**, hors les cas
factorisés exactement (damier, triangulaire à deux dimensions, déjà dans `TwoLayer.lean`). Les zéros à droite de la
convergence (Leech 12,38 ; Niemeier) viennent de la presque-périodicité de toute la série, ce que le dépôt prouve déjà
(`LeechM4`, `Harmonic/RelativeDensity`). Conformément au PREREG, **on s'arrête là pour cette piste**.

## Estimation du producteur : fausse sur deux points
- J'attendais q « de l'ordre de 0,3 à 3 partout où σ₀ est dans le domaine ». Mesuré : 4,28 à 5 500.
- Je n'avais pas prévu que 307 paires sur 315 seraient hors domaine. Mon exemple chiffré (Leech en s = 11) le montrait
  pourtant : s = 11 est à gauche de 12. La prédiction tient, mais pour une raison plus forte que celle que j'avais écrite.

## Contrôles
| Contrôle | Résultat |
|---|---|
| T1 témoin positif (série synthétique) | passe : Q = 0,0079 ; zéros trouvés à 1,0·10⁻⁴ – 3,8·10⁻⁴ de 5 points de battement (k = 1 à 1000), dans le rayon garanti 0,00144 |
| T2 témoin négatif (8q ≥ 1) | **ÉCHEC tel qu'écrit** : q = 0,111 ; erreur de conception (`ADDENDUM_1.md`) |
| T2′, T2″ (définis après coup) | passent (Q = 7,86 ; q = 0,444) ; plus faibles qu'un contrôle figé |
| T3 inégalité du théorème, 10⁴ tirages | passe (marge logarithmique minimale 1,2·10⁻³) ; **le script a planté deux fois** avant (dépassement de capacité, `ADDENDUM_1.md`, `ADDENDUM_2.md`) ; sorties conservées |
| T4 mutant (borne sans le facteur 1 − (l₂−l₁) r) | passe : 2 357 violations |
| T5 coefficients | passe |

## Limites
- « Exclue » est rigoureux (moyenne de Bohr) ; « hors domaine » veut dire seulement que notre majoration du reste ne
  s'applique pas : pour ces 307 paires on ne prouve pas que l'hypothèse est fausse, on constate qu'on ne peut pas la
  vérifier. Pour le cubique non chargé elle est fausse (pôle en s = 3/2 dans le demi-plan).
- 6 premières couches seulement ; coefficients jusqu'à n = 2000.
- Aucune recherche bibliographique ; rien n'est présenté comme nouveau.

## Palier proposé et demande de vérification
A proposé pour les six théorèmes Lean (à faire juger : adéquation des énoncés, au moins deux mutants) ; B pour le
tableau. **Demande** : recompiler, écrire deux mutants de l'énoncé 1 (par exemple ρ au lieu de 2ρ), recalculer q pour
les 8 paires avec un autre code.

## Corrections après vérification croisée (27 déc. 2026)
Vérificateur : agy (famille Gemini), rapport copié dans `verify_agy/REPORT.md` (chemins de machine remplacés par des
marqueurs, rien d'autre changé ; le rapport couvre aussi une pièce d'un autre dépôt). Verdict : **accepté avec
corrections**. Compilation refaite (axiomes standard), `l1.py` rejoué à l'identique, les 315 classements et les 8 valeurs
de q recalculés en arithmétique de boules, quatre mutants de l'énoncé tous refusés par Lean (deux sont faux, avec
contre-exemple). Le texte ci-dessus est laissé tel qu'écrit ; voici ce qu'il faut y corriger.
1. **Énoncé en prose incomplet** (« Ce qui est prouvé », point 1) : il manque les hypothèses 0 ≤ l₁ < l₂ et r > 0, qui
   sont dans le théorème Lean. Sans 0 ≤ l₁ l'énoncé en prose est faux (contre-exemple du vérificateur).
2. **Ordre permuté** : pour les couches (3,5), (3,6), (4,5), (4,6), q vaut **7,97 ; 4,28 ; 5 500 ; 114,4** dans cet
   ordre. J'avais rangé les valeurs par ordre croissant sans le dire.
3. **Palier** : la table du producteur est en flottant, donc X et non B ; c'est le calcul du vérificateur qui est en
   boules. Aucun palier n'est posé par une IA.
4. « 8q ≥ 1 exclut l'hypothèse » : confirmé pour le théorème du demi-plan (`twoShell_zeros_on_beat_lattice`) ; cela
   n'exclut pas à lui seul la version sur un seul disque (`twoShell_zero`).
5. Précisions du vérificateur : dans `twoShell_zero` l'hypothèse (l₂−l₁) r ≤ 1 est redondante et le facteur 2 vient de
   l'usage du module minimum plutôt que de Rouché (la condition est seulement un peu plus prudente) ; les disques autour
   des points de battement sont disjoints, donc le théorème donne bien une infinité de zéros distincts ; pour 296 des
   307 paires hors domaine l'hypothèse est fausse et non seulement invérifiable (pôle en s = 12 pour Leech et Niemeier,
   en s = 3/2 pour le cubique). Restent 11 paires du sel gemme chargé, non tranchées.
Non vérifié par agy : au-delà des 6 premières couches ; aucune recherche bibliographique.
