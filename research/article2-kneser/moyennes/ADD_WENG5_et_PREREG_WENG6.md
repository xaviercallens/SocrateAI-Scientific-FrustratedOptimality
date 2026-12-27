# Addendum WENG5 et pré-enregistrement WENG6 (22 décembre 2026, 18 h 58)

WENG5 : **test invalide**. Le contrôle a échoué : 2·Re E change de signe 5 à 7 fois sur la droite au lieu de 19. Cause : sur la droite,
F = 2·Re E est exponentiellement petit alors que |E| ~ 1/|s| ; le signe de Re E est noyé dans l'arrondi dès Im s ≈ 15. Le comptage
« E n'a aucun zéro à droite » (vrai dans tous les cas) ne suffit d'ailleurs pas : le critère d'Hermite–Biehler porte sur |E(s)| > |E(3/2 − s)|,
qui demande la même précision. Rien n'est conclu sur ce mécanisme.

WENG6 (hypothèse concurrente, plus banale) : rien ne « choisit ». Quand a varie, les zéros de F glissent le long de la droite ; deux zéros
voisins peuvent se rencontrer et quitter la droite en paire, puis y revenir. Les « bonnes » largeurs sont les intervalles entre ces
événements, dans la fenêtre étudiée.
Prédictions :
C1 Balayage a = 0,50 à 1,20 au pas 0,01 (fenêtre Im s ≤ 40) : le nombre de zéros hors de la droite est toujours pair, et change par
   sauts de 2 ; chaque saut se produit près d'une hauteur T où deux zéros consécutifs sur la droite étaient très proches au pas précédent.
C2 Fenêtre élargie à Im s ≤ 60 : l'ensemble des « bonnes » valeurs de a est strictement plus petit qu'à Im s ≤ 40.
Si C1 et C2 tiennent, la réponse à « qu'est-ce qui choisit ? » est : rien de structurel dans cette fenêtre, des collisions de zéros.
