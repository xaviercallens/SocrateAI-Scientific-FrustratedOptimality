# Rapport pour Xavier — article 2, voisins de Kneser (25 déc. 2026)

Consigne du 22 déc. (archive v9). Travail local sur la branche `agora/claude/article2-kneser`, dossier
`research/article2-kneser/`. Rien n'est poussé. Assistance IA : Claude Code (rédaction, calcul), deux sous-agents de lecture
du même modèle. Aucune relecture par un second modèle.

## Étape 1 (littérature) : la décomposition existe déjà — arrêt des étapes 3 à 5
- La décomposition des 24 réseaux sur les directions propres des voisins, le produit scalaire pondéré par la masse et le
  projecteur sur la direction principale sont déjà publiés (Nebe–Venkov 2001, Chenevier–Lannes, et deux articles récents
  pour les genres généraux). Détail et pages dans `LITTERATURE.md`.
- Conséquence simple, que je n'ai lue nulle part mais qui tient en deux lignes : l'« harmonie » telle que la consigne la
  définit est exactement le poids de Minkowski–Siegel du réseau, c'est-à-dire sa part de la masse du genre. Classer par
  harmonie, c'est classer par taille du groupe de symétries. Le « plus harmonieux » est le réseau de plus grande masse, connu
  d'avance.
- Ce qui n'a pas été trouvé : l'usage des autres composantes comme mesure, et tout lien entre voisins de Kneser et zéros des
  zêtas d'Epstein.
- La consigne dit : si la décomposition existe déjà, s'arrêter et rendre compte. Je m'arrête donc avant le pré-enregistrement.

## Trois points de la consigne que la lecture ne confirme pas
- L'exposé de Banks ne contient ni le produit scalaire pondéré par la masse ni l'énoncé sur les directions propres communes
  à tous les premiers. Ces deux faits sont vrais, mais ils sont dans Chenevier–Lannes, pas là.
- « La direction liée à Δ » est ambiguë : deux directions propres portent Δ (la deuxième, de degré 1, et la dernière, de
  degré 12). Il faudrait choisir avant tout calcul.
- Greenberg–Voight ne dit rien pour les réseaux pairs en p = 2 : leur méthode est écrite pour p impair.
- L'article de Nebe–Venkov n'a pas pu être lu ; tout ce qui en est dit vient de Chenevier–Lannes.

## Étape 2 (dimension 16) : contrôle positif passé
Rejeu complet dans un dossier propre (`dim16/replay/`) : résultat identique au fichier de l'archive, hors durées.
Matrice (14 670, 18 225 ; 12 870, 20 025), valeurs propres 32 895 et 1 800, aucune anomalie sur 65 790 voisins.
Durée : 6 min 36 sur un cœur partagé. Le rejeu a tourné pendant la lecture de la littérature.

## Étape 3 : ce qui a été fait avant l'arrêt
- Outillage écrit et essayé (`dim24/`) : construction exacte d'un voisin, nom du système de racines.
- 21 des 24 réseaux de Niemeier trouvés par exploration de voisins en 32 secondes ; arrêté ensuite. Manquent D24, A24 et
  Leech. Aucun compte de voisins n'a été fait en dimension 24.
- Ce lancement a eu lieu pendant que la littérature se lisait, donc avant son verdict : écart à l'ordre de la consigne.
- Essai utile pour la suite : le groupe d'automorphismes de E8³ sort en 14 secondes avec le bon ordre.

## Volet « moyennes » (5 bis)
- Point 2 fait : l'argument de Lagarias–Suzuki ne couvre que le rang 2 ; il ne s'applique pas tel quel à nos moyennes de
  rang 3 (`moyennes/LITTERATURE_LS.md`).
- Points 1, 3, 3 bis, 4 : pas commencés.

## Archive reçue
- Toutes les empreintes sha256 se vérifient, sauf deux : `ADD_WENG2_et_PREREG_WENG3.md` et `PREREG_WENG4.md.add` ne
  correspondent pas aux fichiers `PREREG_WENG2.sha256` et `PREREG_WENG4.sha256`. Elles correspondent en revanche à
  `SHA256.txt`. Ces deux fichiers ont donc changé après leur première empreinte.

## Écarts à la consigne
- « Ne rien commencer avant que Xavier confirme que le premier article est soumis » : j'ai pris votre message de ce jour
  (« suis-les ») et la publication sur alphaXiv comme cette confirmation.
- PARI installé dans un environnement à part (cypari2 2.2.4, PARI 2.17.2, Python 3.12.13).
- L'outillage de l'étape 3 a démarré avant la fin de l'étape 1.

## Suite du 25 décembre (après « formalise en Lean 4 et va plus loin », puis « fais 2 et aussi 3 »)

### Lean 4 (`lean/`)
- Neuf énoncés compilés, sans `sorry`, axiomes standard seulement (sortie dans `lean/audit.log`).
- Ce qui est prouvé : l'opérateur des voisins est symétrique pour le produit pondéré par la masse ; la fonction constante
  est un vecteur propre et son complément est stable ; **l'harmonie d'un réseau est son poids de Minkowski–Siegel** ; la
  matrice de dimension 16 et ses valeurs propres ; en dimension 24, la somme des poids vaut la masse et le nombre de
  Coxeter moyen vaut 2730/691.
- Ce qui n'est pas formalisé : les réseaux eux-mêmes, les voisins, les séries thêta. Non fait : `lake comparator`, second noyau.

### Point 2 : la question redéfinie (`NOTE_PLUS_LOIN.md`, `dim24/RESULT_HV.md`)
- La zêta d'Epstein d'un réseau de Niemeier ne voit qu'une seule des 23 directions de « frustration » : celle du nombre
  de Coxeter. Les 22 autres lui sont invisibles. C'est classique ; cela fixe de quelle direction on parle.
- Prédictions figées avant calcul (`PREREG_HV.md`), puis calcul exact de 23 groupes (celui de Leech est pris dans la littérature). Tous les contrôles passent, après
  deux échecs consignés (une formule mal recopiée dans mon code ; `qfauto` de PARI à court de mémoire, remplacé par une
  autre méthode exacte, recoupée sur 13 réseaux).
- Verdicts : A3^8 est le réseau le plus harmonieux (42,6 % du poids), tenu. Leech moins harmonieux que 24 A1, tenu mais
  presque vide (deux points). « Leech maximise la composante Δ » : réfuté, comme annoncé avant calcul. Mes trois
  prédictions chiffrées N1, N2, N3 : tenues.
- Lecture : en poids, le genre est concentré près du point où la composante Δ s'annule ; les deux réseaux où des zéros
  rebelles sont certifiés (Leech, 24 A1) pèsent 3,1 %. La moyenne sur le genre n'a plus de composante Δ (théorème de
  Siegel–Weil) : moyenner sur tout le genre supprime les zéros rebelles (à droite de 12), pas les autres.
- L'ordre du groupe de Leech est pris dans la littérature, pas calculé ici ; le contrôle de masse échouerait s'il était faux.
- Non fait : la matrice 24 × 24 des voisins (étape 3), donc D1, R1, D2, D3.

### Point 3 : le tour WENG6 (`moyennes/weng6_arb/RESULT.md`)
- Calcul en précision arbitraire jusqu'à la hauteur 320, 92 largeurs de fenêtre, deux réglages concordants.
- **La prédiction H6 de Xavier est réfutée** : la bande des fenêtres dont tous les zéros sont sur la droite existe encore
  à la hauteur 80 (de 0,706 à 0,774), mais elle a disparu à la hauteur 160 (au moins 6 zéros hors de la droite partout)
  et à 320 (au moins 52). Issue « fonte » ; le pari « bande » du 23 décembre est perdu.
- H6b et H6c (mes prédictions) : non concluantes selon leurs propres règles.
- Les comptages anciens à la hauteur 80 sont retrouvés exactement, et le témoin de Lagarias–Suzuki passe.
- Limites : comptages par échantillonnage, non certifiés ; une tranche à un paramètre, pas la zêta de Weng.
- Écarts à la consigne : le contrôle « équation fonctionnelle » est vrai par construction dans cette écriture et a été
  remplacé par deux contrôles qui peuvent échouer ; le relevé de la « marge » du troisième addendum n'est pas fait.

### Vérification croisée faite (agy, Gemini ; `verify_agy/REPORT.md`)
- Lean : recompilé, mêmes axiomes ; six énoncés volontairement faussés échouent tous. Quatre limites d'adéquation notées
  dans `lean/README.md`.
- Les 24 ordres de groupes, la masse, les poids et les trois quantités chiffrées : retrouvés à l'identique par une autre
  route (tables de Conway–Sloane et codes de recollement). L'ordre du groupe de Leech est confirmé.
- WENG6 : recomptage indépendant à la hauteur 160 pour trois largeurs, mêmes comptages ; deux zéros hors de la droite
  exhibés pour la fenêtre 1/√2.
- **Une erreur de fond dans ma note**, corrigée : j'avais écrit que moyenner sur le genre remet les zéros sur la droite.
  C'est faux : cela supprime seulement les zéros rebelles. Trois chiffres mal recopiés dans le résultat WENG6, corrigés.
- Non revérifié : la hauteur 320, les 89 autres largeurs, la lecture humaine des énoncés Lean. Aucun palier posé.

### Étape 3 : la matrice 24 × 24 des voisins (`dim24/RESULT_STEP3.md`), faite après votre « continue »
- Prédictions et contrôles figés avant calcul (`PREREG_STEP3.md`). Calcul exact en 9 minutes (budget : 6 heures).
- **Les 24 valeurs propres sont exactement celles publiées par Chenevier et Lannes.** Sommes de lignes, symétrie des
  masses, graphe (Leech voisin de 24 A1 seulement, diamètre 5) : tout passe. C'est une reproduction, rien de nouveau.
- La ligne de Leech n'est pas énumérée : elle est déduite de la symétrie des masses.
- Vos prédictions : D1 (distance à A3^8 monotone en frustration) réfutée de peu (trois paires fautives, dues à 4 D6 et à 2 D12) ;
  D2 (distance à Leech corrélée au nombre de Coxeter) tenue, 0,85, sans nouveauté ; D3 (profondeur des zéros monotone en
  distance à Leech) réfutée. J'avais annoncé ces trois issues avant le calcul.
- Lecture : la profondeur des zéros suit l'écart signé du nombre de Coxeter à 2730/691, pas la distance à Leech dans le graphe.
- Non fait : R1 (je ne sais pas lui donner une définition défendable) et le contrôle avec T_3.
- Refait une seconde fois en Rust seul, sans PARI (`dim24/kneser_rs/`) : 23 lignes, aucune différence, 4 minutes.
- Vérifié par agy (`verify_agy_step3/REPORT.md`) avec son propre programme en C : cinq lignes recalculées, dont celle de
  Leech obtenue directement ; tout concorde. Il a corrigé une phrase de mon résultat (la troisième paire fautive de D1).

## Ce qui demande votre décision
1. Continuer malgré tout l'étape 3 comme simple reproduction de la matrice de Nebe–Venkov (contrôle de notre outil), ou non.
2. Si un article 2 reste visé : redéfinir la question. L'harmonie étant la masse, seule la répartition de la « frustration »
   entre les 23 autres directions pourrait porter une information nouvelle, et il faut dire laquelle des deux directions
   liées à Δ on regarde.
3. Poursuivre le volet des moyennes (tour WENG6 en précision arbitraire), qui ne dépend pas de ce qui précède.

Mise à jour du 25 décembre : les points 2 et 3 sont faits (section ci-dessus). L'étape 3 est faite aussi. Restent à décider : les pousses, les paliers, et si une note courte (Lean + table exacte) mérite d'être écrite.
