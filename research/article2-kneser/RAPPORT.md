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

## Ce qui demande votre décision
1. Continuer malgré tout l'étape 3 comme simple reproduction de la matrice de Nebe–Venkov (contrôle de notre outil), ou non.
2. Si un article 2 reste visé : redéfinir la question. L'harmonie étant la masse, seule la répartition de la « frustration »
   entre les 23 autres directions pourrait porter une information nouvelle, et il faut dire laquelle des deux directions
   liées à Δ on regarde.
3. Poursuivre le volet des moyennes (tour WENG6 en précision arbitraire), qui ne dépend pas de ce qui précède.
