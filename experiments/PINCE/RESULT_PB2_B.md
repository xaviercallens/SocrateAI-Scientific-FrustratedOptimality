# PB2, étage B (certificat d'un zéro complexe de NaCl) : résultat (29 déc. 2026)

Producteur : Claude. Protocole figé avant tout calcul certifié : `ADDENDUM_PB2_B_2026-12-29.md`, tag `prereg/PINCE-PB2-B`
(commit 27d67c1). Arithmétique par boules (Arb, python-flint 0.9.0). V2 agy (VR-28) : **accept_with_notes** (§9).
**Palier B posé par Xav le 29 déc. 2026** (LL-52) ; la conséquence σ*(NaCl) ≥ 1,855 l'est sous Righetti Th. B.

PB2 (PREREG, pari 50/50) : « avec des angles complexes, Re s₀ ≥ 1,85 pour NaCl ».

## 1. Résultat : **certifié**

Sur T* = {3, 5, 11, 17, 29, 41}, à σ₀ = 1,855, Krawczyk 2D réussit au rayon r = 10⁻⁵ (le premier rayon, 10⁻⁶, échoue de peu).
Sortie : `PB/PB2_B/pb2_cert_1.855.json` et `_output.txt`.

**Énoncé certifié.** Avec φ₁₁ = 3,063003, φ₁₇ = 3,035994, φ₂₉ = 3,110900, φ₄₁ = 3,101266 fixés, il existe un unique
(φ₃, φ₅) dans la boîte

  φ₃ ∈ 2,2236327585565 ± 10⁻⁵,  φ₅ ∈ −3,1188028080534 ± 10⁻⁵,

tel que F_φ(1,855) = Σ_n (−1)ⁿ r₃(n) χ_φ(n) n^{−1,855} = 0, où χ_φ est complètement multiplicatif, χ_φ(p) = e^{iφ_p} sur T* et
χ_φ(p) = 1 ailleurs. Le caractère n'est pas réel : φ₃ est à 0,92 rad de π.

| quantité | valeur |
|---|---|
| F au départ flottant | (1,210·10⁻³ ; −1,78·10⁻⁴) ± 7·10⁻⁷ |
| bornes au départ | QERR 3,1·10⁻⁸ ; TAIL 6,9·10⁻⁵³ ; Wmax 1,071 ; SAW 233,1 |
| \|F\| au centre après Newton (majorant de la boule) | 3,9·10⁻⁷, dominé par le rayon de la boule (QERR), pas par le centre |
| r = 10⁻⁶ | refusé : ‖K − x₀‖ = (1,26·10⁻⁶ ; 5,9·10⁻⁷) |
| r = 10⁻⁵ | **accepté** : ‖K − x₀‖ = (1,27·10⁻⁶ ; 6,0·10⁻⁷) < 10⁻⁵ |
| det J sur la boîte r = 10⁻⁵ | −0,232 ± 7·10⁻⁴ (exclut 0) |

**Conséquence** (addendum §1, via Righetti Th. B, non formalisé, et la relation de Hecke, prouvée dans `PB/HECKE.md`, V2 VR-26) :
σ*(NaCl) ≥ 1,855, donc **PB2 est tranchée oui** si la V2 accepte, et la pince de NaCl passe de [1,79 ; 2,24] à **[1,855 ; 2,24]**.

## 2. Prédictions figées (§5) et bras concurrent

| prédiction | tenue ? |
|---|---|
| certificat avec r ≤ 10⁻⁵ (probabilité 75 %) | **oui**, r = 10⁻⁵ |
| centre certifié à moins de 0,01 rad du départ flottant | **oui** : Δφ₃ = 0,0052, Δφ₅ = 0,0013 |
| \|F\| au départ < 10⁻² | **oui** : 1,22·10⁻³ |
| bras concurrent (artefact de troncature ou de lissage) | **perd** : Newton converge et Krawczyk réussit |

Le départ flottant (N = 200 000, lissé) diffère du zéro certifié de 5·10⁻³ rad : c'est l'effet de la troncature et du lissage de F_N,
petit devant la marge.

## 3. Contrôles (§4) : tous verts, les deux mutants échouent

`PB/PB2_B/pb2_controls_output.txt` : C-chain 3,8·10⁻³⁷ ; C-fourier 2,1·10⁻³⁴ ; C-direct s = 6 écart 1,7·10⁻¹⁸ < queue 1,0·10⁻¹¹,
s = 3,5 écart 1,1·10⁻¹² < queue 1,4·10⁻³ ; C-deriv ≤ 3·10⁻¹⁸ ; C-t₀ boules identiques à 12 chiffres ; C-conj 7,8·10⁻³² ;
C-pos certifié (r = 10⁻⁶, sur T = {3, 5, 11}, σ = 1,70) ; C-false refusé. **ALL CONTROLS OK.**

Mutants (`pb2_mutant_realD_output.txt`, `pb2_mutant_conj_output.txt`) : `realD` échoue à C-chain (1,7·10⁻³) et aux deux C-direct
(8,1·10⁻⁵ et 1,7·10⁻²) ; `conj` échoue à C-chain (2,5·10⁻²) et aux deux C-direct (1,6·10⁻² et 0,11). Comme prévu.
(Erratum : la première version de ce paragraphe intervertissait les chiffres des deux mutants ; relevé par la V2, D1.)

À noter pour la V2 : C-deriv, C-t₀, C-pos et C-false passent aussi sous mutant (ils ne testent pas le poids contre une référence
extérieure) ; seuls C-chain et C-direct discriminent, ce qui est conforme au protocole (§4, dernière ligne).

## 4. Écarts au protocole (déclarés)

1. **`.conj()` → `.conjugate()`** (trois appels de `pb2_stageB.py`). python-flint 0.9.0 n'a pas de méthode `acb.conj`. Le script
   figé ne pouvait donc exécuter ni C-conj, ni la somme du côté thêta de F : il plantait. Correction purement syntaxique, la même
   que celle faite sur xavkal-svr2 juste après le gel ; elle n'était pas poussée, et svr2 est hors ligne, donc tout a été refait ici
   depuis zéro (aucune table partielle de svr2 n'est utilisée). Les contrôles n'ont jamais tourné sur la version figée.
   Leçon : LL-51.
2. **`spawn` au lieu de `fork`** sous Windows (`multiprocessing`), qui n'a pas `fork`. Sous Linux le code reste en `fork`. Aucun
   effet sur le calcul : chaque bloc est indépendant et écrit dans son fichier.
3. **Machine** : XAVGAMSRV (Windows 11, Intel i5-10400F, 6 cœurs / 12 threads), Python 3.11.9, python-flint 0.9.0 (FLINT 3.6.0)
   installé depuis la roue PyPI à la version de `repro/requirements.lock`, mais sans `--require-hashes`. `NUMPY_PYTHON=python`
   pour le calcul exact des r₃ (numpy du Python système).
4. **Priorité et cœurs** : priorité Windows « BelowNormal » au lieu de `nice 19`, et **5 workers** au lieu d'au plus 4. La limite
   de 4 visait la machine partagée svr2 ; ici, 5 sur 12 threads.
5. `--gl=20` passé en option : le défaut du script est 22, le protocole fixe 20 nœuds par segment (36 segments, 720 nœuds), ce que
   la sortie confirme.
6. Le départ (`pb2_start.py … 200000`) a été recalculé ici ; il redonne les valeurs de svr2 (paire (3, 5), ‖J⁻¹‖_∞ = 4,59).

## 5. Coût mesuré

| étape | mesure |
|---|---|
| table Ψ_a, 1 667 573 entrées, 84 blocs | 8,4 ms par a ; ≈ 3,9 h-cœur ; 50 min sur 5 workers |
| chargement + côté direct (N = 4 589 368) | 152 s |
| Newton + Krawczyk | 560 s |
| **total** | **≈ 4,1 h-cœur** (estimation figée 23 h, plafond 40) |

Le premier bloc de svr2 avait été mesuré à 80 ms par a ; ici, 8 ms, sur tous les blocs. La différence tient à la machine (ou à sa
charge) ; je ne l'ai pas analysée.

La table (150 Mo) n'est pas versionnée (§8) ; ses empreintes sont dans `PB/PB2_B/table_SHA256SUMS.txt` (SHA-256 de ce fichier :
60346ba931f8505a735142b2a15e5f9f3fe3e5c5c906d92a6c4547c03d50bff1). Elle se régénère par la commande du §7.

## 6. Ce qui n'est pas certifié, et ce que la V2 doit attaquer

- Les bornes QERR (Trefethen, à ρ = 4, avec la majoration écrite à la main sur l'ellipse de Bernstein), TAIL_D et TAIL_U sont
  celles de `pb_stageB.py`, acceptées en V2 pour le cas réel. Leur passage aux poids complexes (Wmax, SAW sur les modules) est à
  relire. QERR est le terme qui limite le rayon.
- La symétrie Ψ_{q−a} = conj(Ψ_a) est contrôlée sur 12 valeurs (C-conj), et justifiée par θ₃(−τ̄) = conj θ₃(τ).
- Krawczyk ne fait varier que (φ₃, φ₅) ; les quatre autres phases sont des nombres exacts. C'est un énoncé d'existence en un point
  du tore, ce qui suffit pour Righetti Th. B.
- Le pont de Righetti (Th. B) est un théorème publié, ni refait ni formalisé ici.
- V2 faite par agy (VR-28) : accept_with_notes (§9).

## 7. Reproduire

```
python -I PB/pb2_start.py 3,5,11,17,29,41 1.855 start.json 200000
python -I PB/pb2_stageB.py controls controls.json                         # et PB2_MUTANT=realD, PB2_MUTANT=conj
python -I PB/pb2_stageB.py table 3,5,11,17,29,41 1.855 table --gl=20 --jobs=5
python -I PB/pb2_stageB.py cert 3,5,11,17,29,41 1.855 table start.json cert.json --gl=20
```

## 8. Ce qui ne sera pas dit

- Aucun « σ_C = 1,86 » : le certificat porte sur σ₀ = 1,855 et sur T* seulement.
- Rien sur le tore entier, ni sur CsCl ou ZnS.
- Rien dans `paper/`.

## 9. V2 agy (VR-28) : accept_with_notes

Rapport : `PB/V2_agy_PB2_B/REPORT.md` (Gemini, autre famille ; worktree séparé, son propre code, sans importer `pb2_stageB.py`).

- **Recalculé indépendamment, tout concorde.** Facteur local et identité des chaînes (300/300 identités rationnelles exactes, sommes
  Arb ≤ 7·10⁻⁵⁹) ; empreintes et structure des 84 fichiers de la table ; 502 Ψ_a recalculés à 160 bits (graine 2026122901, dont
  a = 0 et a = (q − 1)/2) : 502/502 boules qui se recouvrent ; côté direct (r₃ par `fmpz_poly`, N = 4 589 368) : F au départ et
  bornes identiques à tous les chiffres imprimés ; **Krawczyk refait : échoue à 10⁻⁶, réussit à 10⁻⁵**, au centre publié comme au
  centre arrondi à 13 chiffres du §1 (‖I − R J(X)‖_∞ ≤ 0,030). QERR, TAIL_D, TAIL_U et la symétrie sur les 720 nœuds jugés sains.
- **D1 (moyen)** : chiffres des deux mutants intervertis au §3. **Corrigé** (erratum au §3).
- **D2 (moyen)** : angles morts des contrôles. C-deriv ne teste que φ₃ et les milieux ; C-false ne teste qu'un point à 50 r ; un
  mutant qui met QERR = TAIL = 0 passe tous les contrôles ; C-conj ne couvre que 40 nœuds à GLn = 8. Le certificat n'en dépend pas,
  puisque la V2 a recalculé les bornes et la symétrie complète. **Retenu** pour le prochain protocole : un mutant « bornes nulles »
  et un C-false à quelques r du zéro, comme contrôles permanents.
- **D3 (mineur)** : durcissements de `pb2_stageB.py` (assertions s réel et GLn ≥ 2, `amax` sûr face aux NaN, `min` sur des boules).
  Non appliqués ici, le script étant figé ; à reprendre au prochain gel. **D3.1 contesté** : la V2 dit que `--prec` serait ignoré
  par les workers sous `spawn`. Vérifié ici : `spawn` transmet `sys.argv` ; avec `--prec=64`, les workers sortent `nan`
  (64 bits ne suffisent pas), avec 128 des boules finies. L'option est donc bien appliquée.
- **D4 (mineur)** : déjà déclarés (§4), et arrondis du centre sans effet (vérifié par la V2).
- **Non vérifié par la V2** : les 1 667 071 autres entrées de la table (seulement empreintes, indexation et finitude), Righetti
  Th. B, FLINT lui-même et les empreintes de la roue PyPI, l'exploration d'avant le gel.

Palier B posé ensuite par Xav (LL-52).
