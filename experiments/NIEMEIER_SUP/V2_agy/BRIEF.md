# VR-32 — vérification indépendante du lot NIEMEIER-SUP (bord des zéros de A₁²⁴ et A₂¹²)

Vous êtes le vérificateur (producteur ≠ vérificateur ; producteur : Claude, famille Anthropic). Dépôt
`SocrateAI-Scientific-FrustratedOptimality`, branche `main`, commit `f98176a` ou plus récent. Le gel du pré-enregistrement est le
commit `7ed1f6b` (le tag `prereg/NIEMEIER_SUP` n'a pas pu être poussé ; voir `LOG.md`).

**Ordre de lecture imposé (aveugle autant que possible).** Lisez `AGENTS.md`, puis `experiments/NIEMEIER_SUP/PREREG_NIEMEIER_SUP.md`
seulement. Ne lisez ni `RESULT_NIEMEIER_SUP.md`, ni `RESULT_NIEMEIER_SUP.json`, ni `ZERO_h2.json`, ni `certify.py` avant d'avoir
fini les tâches 1 à 3 et écrit vos nombres dans votre rapport. Le PREREG contient des estimations flottantes à 4 chiffres : c'est
inévitable, dites-le.

Travaillez uniquement dans `experiments/NIEMEIER_SUP/V2_agy/`. N'éditez aucun autre fichier. Écrivez votre propre code, sans importer
les modules du producteur. Ne posez aucun palier.

## Objet
Pour un réseau de Niemeier N de nombre de Coxeter h et Re s > 12 : Z_N(s) = Z_Leech(s) + 24h·L(Δ, s), donc
Z_N(s) = 0 ⟺ G(s) = 1/κ(h), avec G = L(Δ,s)/(ζ(s)ζ(s−11)), κ(h) = 1 − 691h/2730,
G = Π_p g_p(p^{-s}), g_p(x) = (1−x)(1−p¹¹x)/(1 − τ(p)x + p¹¹x²). Le producteur affirme, pour h = 2 et h = 3 (κ > 0) :
σ*(N) est l'unique racine σ > 12 de S(σ) = log(1/κ), où S(σ) = Σ_p log g_p(−p^{−σ}).

## Tâches
1. **Lemme 1 (maximum en θ = π).** Pour chaque premier p et chaque σ > 12, montrer ou réfuter : θ ↦ |g_p(p^{−σ}e^{iθ})| atteint
   son maximum global en θ = π, et seulement là. Relire l'argument du PREREG (perte y(1+cos θ)/(1+y)² contre gain
   (1+cos θ)·2u/(1−u)², rapport y/u = p^{5,5} ≥ 45). Vérifier chaque inégalité, en particulier pour p = 2, 3 et σ proche de 12,
   et le rôle de la borne de Deligne |τ(p)| ≤ 2p^{5,5}. Contrôle numérique à soi : grille en θ pour p ≤ 100 et σ ∈ {12,01 ; 12,2 ;
   12,57 ; 13}.
2. **Lemmes 2 et 3.** S strictement décroissante sur σ > 12 ; forme close
   e^{S(σ)} = ζ(σ)ζ(σ−11)L_λ(σ)/(ζ(2σ)ζ(2σ−22)), L_λ(s) = Σ λ(n)τ(n)n^{−s} (λ de Liouville). Redériver à la main, signes compris.
   Tester la forme close contre le produit eulérien tronqué avec votre code, erreur de troncature annoncée.
3. **Racines.** Calculer avec un autre outil que python-flint si possible (PARI/GP, Mathematica, mpmath avec bornes de queue à
   vous) les racines de S(σ) = log(2730/(2730 − 691h)) pour h = 2 et h = 3, à 20 chiffres au moins, avec une borne d'erreur
   justifiée. Écrire les nombres avant de lire le résultat du producteur, puis comparer.
4. **Passage de « sup sur le tore » à σ*.** C'est le point le plus fragile. Le producteur passe du maximum terme à terme à
   « G prend la valeur 1/κ sur Re s = σ pour tout σ sous la racine, et jamais au-dessus ». Vérifier : (a) au-dessus de la racine,
   |G| < 1/κ, donc aucun zéro ; (b) en dessous, existence de zéros arbitrairement proches (indépendance de log p sur Q, Kronecker,
   argument de Bohr, passage du tore à la droite verticale, Rouché). Dire si l'argument écrit est complet ou s'il manque une étape.
5. **Non-atteinte (N3) et ordre (N4).** Relire : σ* n'est pas atteint (irrationalité de log 3/log 2) ; σ*(A₂¹²) < σ*(A₁²⁴) <
   σ*(Leech).
6. **Zéro certifié.** Refaire avec votre code le zéro de Z_{A₁²⁴} annoncé près de t ≈ 231 499 (lire `ZERO_h2.json` à ce stade) :
   évaluation certifiée de G − 1/κ, test d'existence et d'unicité dans une boîte à vous (Krawczyk ou Newton d'intervalles).
   Tester qu'un zéro faux (boîte déplacée de 10⁻³) est refusé.
7. **Cohérence avec l'existant.** Comparer avec `experiments/F21_niemeier/` (demi-plans sans zéro U(2), U(3)) et N3 : contradiction
   ou non ? L'écart entre U(h) et la racine est-il expliqué ?
8. **Audit du rapport.** Lire `RESULT_NIEMEIER_SUP.md` et `LOG.md` : scores des prédictions, contrôles, écarts déclarés (tag après
   le calcul, existant recoupé après coup, tour non aveugle), P5 « non concluant » (fenêtre t ≤ 10⁶), préfiltre à 10⁹ non exploité.
   Lister les défauts D1, D2, … avec gravité.

## Rendu
`experiments/NIEMEIER_SUP/V2_agy/REPORT.md` : modèle, version, machine, date ; verdict `accept` / `accept_with_notes` / `reject` ;
pour chaque tâche : commandes, sorties, nombres ; défauts classés ; ce que vous n'avez **pas** vérifié. Scripts et sorties dans le
même dossier. Envoi par pull request ne touchant que ce dossier.
