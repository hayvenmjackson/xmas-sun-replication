[[ABSTRACT]]
SADL (Sun et al., 2026a) soutient qu'un projecteur bien régularisé peut masquer un encodeur effondré, et qu'il faut contraindre l'encodeur quand ses différences sont inférieures à celles qu'exige la représentation projetée. Nous testons depuis zéro le gain conjoint à quatre tâches sur une époque, sur LeWorldModel (LeWM) et INTACT, avec le code et les données diffusés, trois graines, douze cellules et 48 évaluations. La version diffusée diffère de l'article : 256 contre 1 024 clips par lot, 22 782 contre 5 695 mises à jour de l'optimiseur, poids SIGReg 0,015 contre 0,03, prédicteur et acteur partagés contre spécifiques, prédicteur à deux couches contre six blocs. Nous testons celle-ci et documentons les écarts. LeWM se reproduit : le succès macro passe de 54,17 % à 72,22 % (+18,06 points de pourcentage ; test exact de McNemar p = 1,21e-9 sur 360 épisodes appariés ; les trois graines sont positives). INTACT non : sa référence est déjà à 92,50 %, SADL atteint 93,33 % (+0,83 point de pourcentage ; p = 0,728), et les deux valeurs avoisinent le résultat final publié de 94,8 % ; les lignes SIGReg comparables publiées donnent 28,2 à 95,6 % pour INTACT et 37,2 à 63,0 % pour LeWM. Le budget de mises à jour quadruplé est le premier candidat pour la référence forte d'INTACT. Les épisodes sont en grappes dans trois graines ; un test de permutation des signes sur LeWM donne p = 0,25, sans signification au niveau des graines. Les diagnostics montrent le pont actif et la capacité en hausse dans les deux modèles, les gains de planification n'apparaissant que pour LeWM. L'affirmation sur l'entraînement initial à quatre tâches est donc soutenue directionnellement pour LeWM dans la configuration diffusée ; INTACT est un résultat au plafond et la configuration de l'article reste non testée.

[[KEYWORDS]]
SADL ; architectures prédictives à plongements conjoints ; effondrement de la représentation ; modèles du monde ; LeWM ; INTACT ; réplication ; McNemar exact ; inférence au niveau des graines.

## 1. Introduction

Les architectures prédictives à plongements conjoints (JEPA) apprennent un modèle du monde en prédisant dans un espace latent appris plutôt qu'en reconstruisant les pixels (LeCun, 2022 ; Assran et al., 2023). La promesse est celle de représentations compactes et pertinentes pour l'action, qui servent la planification. Le mode de défaillance central est l'effondrement de la représentation : l'encodeur peut projeter des entrées différentes vers un vecteur presque identique, le prédicteur devient facile, et le latent perd les différences dont le contrôle a besoin. Une vaste famille de méthodes combat ce problème par des paires négatives, des cibles mobiles, des pénalités de variance et de covariance, ou l'appariement de distributions (Chen et al., 2020 ; Grill et al., 2020 ; Zbontar et al., 2021 ; Bardes et al., 2022). SADL (Sun et al., 2026a) ajoute un diagnostic différent : le régularisateur de sortie peut être satisfait alors que l'encodeur en amont reste effondré.

L'argument de SADL est géométrique. Soit h une représentation de l'encodeur et z un latent projeté. Un projecteur normalisé par lot peut retirer une composante partagée par toutes les entrées ; un régularisateur de demande appliqué à z peut alors sembler sain, alors que les différences entre échantillons dans h sont minuscules. SADL mesure la capacité canonique du canal de h vers z et compare l'offre à une cible dérivée du régularisateur de sortie. Lorsque l'offre est inférieure à la demande, un terme de pont est appliqué à l'encodeur ; lorsque l'offre est suffisante, le pont reste inactif. La méthode n'introduit aucun paramètre entraînable supplémentaire et un seul poids, la force du pont. Sur des modèles LeWM et INTACT entraînés conjointement sur quatre tâches, l'article rapporte qu'après une époque, SADL fait passer LeWM d'une plage de 23,8 à 47,7 % à une plage de 62,8 à 75,3 %, et INTACT d'une plage de 28,2 à 54,4 % à une plage de 95,4 à 95,6 %, en succès de contrôle moyen, avec un taux d'effondrement sur dix graines qui chute de 50 % à 0 % (Sun et al., 2026a). Le tableau final publié à quatre tâches rapporte 94,8 % pour INTACT Direct et 66,3 % pour LeWM CEM.

Ces chiffres constituent une affirmation forte sur la dynamique d'entraînement, non sur un nouveau planificateur. Ils s'inscrivent aussi à un point précis de la littérature. LeWM (Maes et al., 2026) entraîne un JEPA à partir des pixels avec deux pertes, la prédiction du plongement suivant et le régularisateur gaussien isotrope esquissé (SIGReg) de LeJEPA (Balestriero & LeCun, 2025). INTACT (Sun et al., 2026b) ajoute un opérateur partagé d'intention vers action, de sorte que les intentions de transition locale et les intentions de but terminal entraînent le même modèle d'action et que la planification puisse se passer de recherche. SADL conserve les deux objectifs et ne change que le lieu d'action du régularisateur : il ajoute un pont sur l'encodeur lorsque la sortie projetée demande plus que ce que l'encodeur fournit. Une réplication doit préserver le réglage conjoint à quatre tâches, le budget d'une époque, les familles de modèles et les planificateurs d'évaluation. Elle doit aussi préciser quelle configuration elle teste. L'article SADL et le code diffusé ne s'accordent pas sur chaque détail du protocole : l'article rapporte un lot conjoint de 1 024 clips, 5 695 mises à jour de l'optimiseur par époque et un poids SIGReg de 0,03, avec des modules de prédiction et de contrôle spécifiques à la tâche, des statistiques de capacité locales à la tâche et un prédicteur à six blocs ; la version diffusée utilise par défaut un lot de 256 clips, 22 782 mises à jour, un poids SIGReg de 0,015, des modules de prédiction et d'acteur partagés, des statistiques de capacité globales et un prédicteur à deux couches (Sun et al., 2026a, annexes B.5 et C.1 ; version diffusée au commit dc19e236). Une exécution sur la seule tâche PushT, une continuation à partir d'un ancien point de contrôle ou un modèle jouet ajusté ne testent pas le résultat principal ; une exécution qui mélange silencieusement les deux configurations non plus.

Nous avons mené l'expérience conjointe à quatre tâches depuis zéro : douze cellules (INTACT et LeWM, référence et SADL, graines 3072, 3073 et 3074), une époque du code diffusé, soit 22 782 pas d'optimisation par cellule, les données officielles des quatre tâches, les pertes et les poids diffusés, et 30 épisodes de contrôle par tâche pour chacune des trois graines d'évaluation. Nous n'avons pas initialisé à partir d'anciens points de contrôle, ajusté le poids SADL ni choisi les graines après avoir vu les résultats. L'exécution suit les valeurs par défaut du code diffusé : 256 clips par lot global, 22 782 mises à jour, poids SIGReg de 0,015, prédicteur et acteur partagés, statistiques de capacité globales et prédicteur à deux couches. La configuration rapportée par l'article diffère : 1 024 clips, 5 695 mises à jour, poids SIGReg de 0,03, modules de prédiction et de contrôle spécifiques à la tâche, statistiques de capacité locales à la tâche et prédicteur à six blocs. Les deux nombres de pas exposent le modèle à environ 5,83 millions de fenêtres ; la version diffusée effectue environ quatre fois plus de mises à jour de l'optimiseur. L'exécution a utilisé un A40 par cellule avec le chemin portable diffusé, car l'article rapporte quatre GPU, alors que nous disposions d'une capacité A40 sur un seul nœud. Ces écarts sont explicites et comptent pour l'interprétation.

Le résultat est plus étroit qu'une confirmation ou qu'une réfutation. LeWM montre le motif prédit : sa référence est faible, à 54,17 %, SADL atteint 72,22 %, chaque graine évolue dans le sens positif et trois tâches sur quatre s'améliorent avec des tests appariés par épisode inférieurs à 0,001. INTACT ne montre pas le motif prédit : sa référence est déjà à 92,50 %, bien au-dessus de la référence SIGReg publiée à configuration comparable (28,2 %) et proche du résultat final publié ; SADL atteint 93,33 % et la différence n'est pas distinguable du bruit. Le résultat LeWM soutient le mécanisme SADL au niveau rapporté dans l'article original, avec la réserve que sa référence est elle aussi supérieure à la valeur de 37,2 % à configuration comparable et que le point d'arrivée SADL est de 72,22 % plutôt que de 63,0 %. Le résultat INTACT n'est pas un test de SADL dans la configuration de l'article, car la référence n'est pas celle publiée et le protocole diffusé diffère de celui de l'article sur le budget de pas et le poids du régularisateur de sortie. Nous montrons aussi que les preuves LeWM au niveau des graines sont plus faibles que ne le suggère la valeur p au niveau des épisodes : avec seulement trois graines, la plus petite valeur p bilatérale atteignable pour le test de permutation des signes est de 0,25, et les trois graines sont positives. Le résumé fidèle est le suivant : le gain à quatre tâches est reproduit pour LeWM dans la configuration du code diffusé, la référence INTACT n'est pas reproduite et l'inférence au niveau des graines est limitée.

Cet article apporte six contributions.

1. Il fournit une réplication conjointe à quatre tâches, complète et entraînée depuis zéro, du résultat SADL après une époque dans la configuration du code diffusé, avec les douze cellules de référence et SADL, trois graines d'entraînement et 48 évaluations de tâches à 30 épisodes par tâche. Toutes les données, le code, les évaluations et les empreintes des poids sont archivés.
2. Il sépare les familles de modèles et trouve une forte asymétrie. La référence faible de LeWM progresse de +18,06 points de pourcentage ; la référence d'INTACT est déjà forte et progresse de +0,83 point de pourcentage. Cela constitue une preuve d'une condition limite, non d'un effet uniforme.
3. Il rapporte les diagnostics du côté de l'entraînement. SADL réduit l'écart de capacité et augmente la capacité canonique dans les deux modèles, et le pont est actif. Les gains de planification n'apparaissent que là où la référence laisse une marge de progression. Un bon état de la capacité ne suffit donc pas à produire des gains de contrôle, et le mécanisme de l'article comme ses résultats de contrôle doivent être rapportés séparément.
4. Il relie le résultat aux étapes antérieures : un essai négatif de continuation appariée sur des points de contrôle historiques antérieurs à SADL, un résultat nul à tâche unique, un résultat nul exploratoire sur TI-JEPA et un balayage distinct sur un modèle jouet. Aucun de ces tests ne porte sur le résultat conjoint à quatre tâches ; ensemble, ils expliquent pourquoi l'exécution à quatre tâches était nécessaire et pourquoi le présent résultat est celui qui s'adresse à l'article.
5. Il documente un décalage de protocole entre l'article SADL et le code diffusé sur la taille du lot, les mises à jour de l'optimiseur, le poids SIGReg, le partage du prédicteur et de l'acteur, la profondeur du prédicteur et la portée des statistiques de capacité. Le budget de mises à jour multiplié par quatre est le premier candidat pour expliquer la référence forte d'INTACT. Il s'agit d'une réplication du code diffusé, non d'une reproduction exacte de la configuration rapportée par l'article.
6. Il rend explicites les limites statistiques : tests exacts de McNemar par épisode, intervalles de Wilson, différences par graine, vérifications de sensibilité par permutation des signes au niveau des graines et par amorçage par grappes (cluster bootstrap), et statut de comparaisons multiples des quatre tests par tâche. La valeur p au niveau des épisodes ne remplace pas une réplication au niveau des graines.

## 2. Contexte et travaux connexes

### 2.1 JEPA, modèles du monde et banc d'essai à quatre tâches

Les JEPA comportent trois éléments appris : un encodeur qui fait correspondre les observations à un latent, un prédicteur qui prédit un latent futur conditionné par les actions et l'historique, et une représentation cible servant à définir la perte de prédiction (LeCun, 2022 ; Assran et al., 2023). I-JEPA (Assran et al., 2023) applique cette idée aux images avec une prédiction latente masquée et sans décodeur de pixels. V-JEPA (Bardes et al., 2024) étend l'approche à la vidéo, et V-JEPA 2 (Assran et al., 2025) ajoute un entraînement conditionné par l'action et la planification. Le constat commun est que le prédicteur n'a d'utilité que par les différences latentes qu'il est chargé de prédire : si la représentation perd la variation entre échantillons, la perte peut diminuer tandis que la planification demeure médiocre.

LeWM (Maes et al., 2026) est un JEPA sobre, entraîné de bout en bout à partir des pixels bruts. Il utilise une perte de prédiction du plongement suivant et un unique régularisateur, SIGReg, qui encourage la distribution latente à être gaussienne isotrope. L'article met de l'avant la stabilité sans cible EMA, sans encodeur préentraîné et sans recette à plusieurs termes, et rapporte environ 15 millions de paramètres entraînables sur un seul GPU. INTACT (Sun et al., 2026b) conserve le modèle de prédiction latente mais ajoute un opérateur d'action entraîné sur deux types d'intentions associées : une intention de transition locale ancrée physiquement et une intention de but terminal. En mode Direct, l'opérateur transforme un but en plan d'action sans recherche ; une vérification locale optionnelle améliore encore le taux de succès. Le banc d'essai partagé à quatre tâches comprend PushT, Cube, Reacher et TwoRoom ; PushT utilise un planificateur Direct ou Guarded A pour INTACT et CEM pour LeWM. Quatre tâches font de l'expérience un test d'entraînement conjoint ; PushT seul est une expérience différente et ne teste pas le résultat principal.

### 2.2 Effondrement, régularisateurs et angle mort du projecteur

L'apprentissage autosupervisé a une longue histoire de prévention de l'effondrement. Les méthodes contrastives utilisent des paires négatives et de grands lots (Chen et al., 2020). BYOL utilise un prédicteur et une cible mobile (Grill et al., 2020). Barlow Twins réduit la redondance entre dimensions des caractéristiques (Zbontar et al., 2021). VICReg pénalise des termes de variance, d'invariance et de covariance (Bardes et al., 2022). Ces méthodes placent la plupart de leurs contraintes sur la représentation projetée ou sur la cible prédite. Le projecteur est généralement normalisé par lot ou standardisé d'une autre manière, ce qui donne à la distribution de sortie une apparence bien conditionnée même lorsque l'encodeur ne l'est pas.

Le diagnostic de SADL (Sun et al., 2026a) est que cela crée un angle mort. Si une composante est partagée par toutes les entrées, un projecteur normalisé par lot la retire ; déplacer l'encodeur le long de cette direction partagée laisse z inchangé. Un régularisateur sur z voit une marginale saine, et la perte de tâche voit la cible projetée ; ni l'un ni l'autre ne produit un gradient qui restaure la variation propre aux échantillons dans h. SADL mesure le canal de h vers z, pas seulement la marginale de z, et ajoute un pont lorsque l'encodeur ne peut pas fournir les différences demandées. Il s'agit d'une correction du côté de l'offre pour un objectif formulé du côté de la demande. L'article soutient que la correction n'est nécessaire que lorsque l'offre est insuffisante, qu'elle devrait donc être inactive dans un modèle sain, et qu'elle ne requiert aucune modification architecturale.

### 2.3 Appariement de distributions et SIGReg

SIGReg est le régularisateur de sortie utilisé par LeWM et par les expériences SADL (Maes et al., 2026 ; Sun et al., 2026a ; Balestriero & LeCun, 2025). Il s'agit d'un test d'homogénéité esquissé. SIGReg tire J directions unitaires aléatoires u_j dans R^{d_z}, avec u_j = g_j / ||g_j||_2 et g_j ~ Normal(0, I), projette chaque latent z_i vers s_ij = <u_j, z_i>, et compare la fonction caractéristique empirique de chaque projection à la fonction caractéristique de la loi normale standard. Si chaque projection unidimensionnelle est gaussienne, la distribution est gaussienne par le théorème de Cramér-Wold. Le test utilise une grille finie de fréquences et une statistique d'Epps-Pulley (Epps & Pulley, 1983), un test d'ajustement de la fonction caractéristique qui ne requiert aucune estimation de densité. Parmi les objectifs d'appariement de distributions apparentés figurent la maximum mean discrepancy (Gretton et al., 2012), qui compare elle aussi des fonctions caractéristiques au moyen d'un noyau, et la théorie de LeJEPA qui motive SIGReg (Balestriero & LeCun, 2025). La statistique empirique est peu coûteuse, différentiable et invariante aux rotations orthogonales du latent ; ce n'est pas un test complet de normalité et ses projections aléatoires ajoutent une variance de Monte-Carlo.

### 2.4 Corrélation canonique, capacité et énergie libre

La mesure d'offre de SADL découle de l'analyse de corrélation canonique (CCA) (Hotelling, 1936 ; Hardoon et al., 2004). La CCA recherche des projections linéaires de deux vecteurs aléatoires qui maximisent la corrélation ; la CCA ridge ajoute une pénalité aux estimations de covariance (Hoerl & Kennard, 1970), ce qui stabilise le blanchiment et rend la mesure utilisable sur des lots finis. La forme particulière retenue par SADL est une capacité de type log-déterminant à rapport signal/bruit (SNR) fini : elle blanchit h et z, forme la covariance croisée, calcule les corrélations canoniques et évalue un log-déterminant normalisé avec un SNR fixé à 9,0. Il s'agit d'un substitut de second ordre pour la part de variation de l'encodeur qui peut être transmise au latent projeté, non d'une information mutuelle de Shannon pour le réseau non linéaire. Le goulot d'étranglement informationnel (Tishby et al., 1999) en est le parent conceptuel plus large : une représentation doit conserver l'information pertinente pour la tâche tout en écartant la variation non pertinente. Le pont de SADL compare une demande issue du régularisateur de sortie à une offre issue du canal de l'encodeur ; l'expression « énergie libre » désigne l'écart de log-partition entre la demande et l'offre, et non un système thermodynamique.

### 2.5 Réplication, graines et statistique en apprentissage profond

La réplication n'est pas un événement unique. Un résultat peut se reproduire en direction mais pas en amplitude, se reproduire pour une famille de modèles mais pas pour une autre, ou dépendre d'un choix d'implémentation non déclaré. Les travaux de réplication à grande échelle en psychologie ont montré à quel point les tailles d'effet peuvent diminuer sous préenregistrement et exécution indépendante (Open Science Collaboration, 2015), et la littérature plus vaste sur les degrés de liberté du chercheur explique pourquoi de petits choix analytiques peuvent créer une signification apparente (Simmons et al., 2011). Les programmes de préenregistrement et de reproductibilité en apprentissage automatique font le même constat du côté de l'ingénierie : le protocole, la version du code et le budget d'évaluation font partie de l'affirmation (Nosek et al., 2018 ; Pineau et al., 2021 ; Raff, 2019). L'apprentissage par renforcement profond a une littérature parallèle sur la variance entre graines et le bruit d'évaluation : les résultats peuvent changer avec le nombre de graines, le budget d'évaluation et le choix de l'agrégat (Henderson et al., 2018 ; Colas et al., 2019 ; Agarwal et al., 2021). Pour l'évaluation des JEPA, les unités pertinentes sont imbriquées : les épisodes sont imbriqués dans les graines d'évaluation, les graines d'évaluation dans les graines d'entraînement, et les tâches forment un ensemble fixe de quatre. Traiter tous les épisodes comme indépendants surestime la précision. Les tests exacts de McNemar (McNemar, 1947) et les intervalles de Wilson (Wilson, 1927) sont utiles pour décrire des résultats appariés au niveau des épisodes, mais ils ne suppriment pas la mise en grappes. Les tests de permutation des signes au niveau des graines et l'amorçage par grappes (cluster bootstrap) constituent des vérifications de sensibilité honnêtes lorsque le nombre de graines d'entraînement est petit ; avec trois graines, la résolution atteignable est limitée.

### 2.6 La lacune que comble cet article

L'article SADL rapporte plusieurs expériences : entraînement de LeWM et d'INTACT sur une tâche et sur quatre tâches, récupération à partir de points de contrôle effondrés, résultats sur ImageNet-100 et en classification d'images. Le résultat le plus souvent repris est le gain à quatre tâches après une époque. Aucune réplication indépendante, entraînée depuis zéro et conjointe à quatre tâches, avec le code diffusé, les données officielles, les poids officiels et les mêmes trois graines, n'était disponible au moment de la rédaction. Les étapes antérieures de ce projet ont testé la mauvaise unité : une continuation appariée à partir de points de contrôle historiques d'INTACT et de LeWM, des cellules PushT à tâche unique et un modèle jouet doté d'une architecture et de données différentes. Aucun de ces tests ne peut confirmer ni réfuter l'affirmation conjointe à quatre tâches après une époque. La présente étude comble cette lacune précise pour la configuration du code diffusé. Elle n'est pas une réplication de l'article complet, ni une reproduction exacte de la configuration d'entraînement rapportée par l'article, et elle ne teste pas SADL sur ImageNet ni sur le protocole de récupération.

## 3. L'objectif SADL : algèbre, calcul différentiel et statistique

### 3.1 Notation et famille de modèles

Pour une fenêtre de T trames, soit x_t l'image au temps t et a_t l'action. L'encodeur f_theta fait correspondre x_t à une représentation h_t dans R^{d_h} ; le projecteur p_psi fait correspondre h_t à un latent z_t dans R^{d_z}. Le prédicteur g_phi fait correspondre un contexte de latents et d'actions à une estimation du latent suivant z_hat_{t+1}. Nous notons H la matrice des sorties de l'encodeur, avec N = B T lignes et d_h colonnes, et Z la matrice des latents projetés, avec N lignes et d_z colonnes. Dans le code diffusé, le même prédicteur et le même acteur sont partagés entre les tâches ; l'annexe C.1 de l'article décrit des modules de prédiction et de contrôle spécifiques à la tâche. Les modèles à quatre tâches utilisent une fenêtre de 8 trames, un saut de 5 trames, une image de 224 pixels, un latent de 192 dimensions, un encodeur ViT-tiny, un cœur Transformer partagé à deux couches et 8 990 716 paramètres ; le tableau d'entraînement de l'article indique un prédicteur à six blocs. La configuration diffusée s'entraîne pendant une époque, soit 22 782 pas d'optimisation avec un lot global de 256 ; l'article rapporte 5 695 mises à jour à 1 024 clips. Nous suivons la configuration diffusée et signalons l'écart ici et à la section 6.

### 3.2 Pertes de tâche

La perte de prédiction latente est l'erreur quadratique moyenne entre le latent suivant prédit et le latent suivant observé. Avec un lot de B fenêtres et T-1 transitions par fenêtre,

$$L_pred = (1 / (B (T - 1))) * sum_{b=1}^{B} sum_{t=1}^{T-1} || z_hat_{b,t+1} - z_{b,t+1} ||_2^2.$$

Pour INTACT, le modèle contient aussi un acteur d'intention A_phi qui reçoit le latent courant, une intention et l'action précédente, et produit une moyenne gaussienne mu et un écart-type logarithmique log sigma pour chaque dimension d'action. Deux intentions sont construites à partir de la séquence latente. L'intention locale est la différence latente à un pas u_t = z_{t+1} - z_t. L'intention de but est le déplacement du latent courant vers le latent terminal, g_t = stopgrad(z_T) - z_t, où stopgrad (arrêt du gradient, stop-gradient) bloque le gradient à travers la cible. Le même acteur est appliqué aux deux. Pour une cible d'action a_t de dimension d_a et un masque sur les dimensions valides, la log-vraisemblance négative gaussienne est

$$L_NLL = (1 / d_a) * sum_{j=1}^{d_a} (1/2) * [ (a_j - mu_j)^2 * exp(-2 log sigma_j) + 2 log sigma_j ].$$

Les pertes locale et de but sont les moyennes de cette expression sur les dimensions valides et le lot. La perte de tâche INTACT est

$$L_task = L_pred + 0.1 * L_local + 0.05 * L_goal.$$

La perte de tâche LeWM omet les termes de l'acteur : L_task = L_pred. Les poids 0,1 et 0,05 sont les valeurs par défaut officielles d'INTACT ; les bras de référence et SADL utilisent les mêmes pertes de tâche. La NLL gaussienne a les dérivées usuelles

$$dL_NLL / d mu_j = (mu_j - a_j) * exp(-2 log sigma_j),$$

$$dL_NLL / d(log sigma_j) = (a_j - mu_j)^2 * exp(-2 log sigma_j) - 1.$$

La première rapproche la moyenne de la cible en proportion inverse de la variance prédite ; la seconde augmente la variance prédite lorsque l'erreur quadratique dépasse la variance courante et la diminue sinon. L'acteur est entraîné par ces dérivées et par la règle de la chaîne, la cible et la représentation de but étant traitées comme des constantes là où le code les détache.

Le prédicteur comporte une option résiduelle dans le code ; la configuration officielle d'INTACT la désactive, et nous conservons les réglages officiels. L'encodeur d'action est partagé, et le contexte de l'action précédente fait partie de l'historique d'INTACT. La disposition exacte des matrices et le masquage se trouvent dans le code public ; les équations ci-dessus décrivent l'objectif, non une réimplémentation.

### 3.3 SIGReg comme test de fonction caractéristique

Soit Z le tenseur T × B × d_z des latents projetés, dans la disposition du régularisateur où le lot vient en deuxième ; la matrice des sorties de l'encodeur H est de dimensions B × T × d_h. SIGReg tire J = 1 024 directions unitaires aléatoires u_j dans R^{d_z}, avec u_j = g_j / ||g_j||_2 et g_j ~ Normal(0, I). Il projette chaque latent z_{t,b} vers s_{t,b,j} = <u_j, z_{t,b}>. Pour une grille t_k = 3 (k - 1) / (K - 1), k = 1, ..., K avec K = 17, la fonction caractéristique de la loi normale standard est phi(t) = exp(-t^2 / 2). La fonction caractéristique empirique de la projection j à la trame t, sur les B fenêtres, est

$$phi_hat_{t,j}(t_k) = (1/B) * sum_{b=1}^{B} [ cos(t_k s_{t,b,j}) + i sin(t_k s_{t,b,j}) ].$$

Les erreurs réelle et imaginaire à la fréquence t_k sont

$$e_{t,j}(t_k) = ( Re phi_hat_{t,j}(t_k) - phi(t_k) )^2 + ( Im phi_hat_{t,j}(t_k) )^2.$$

La statistique de type Epps-Pulley utilisée dans le code est

$$D(Z) = T_SIG(Z) = (B/(T J)) * sum_{t=1}^{T} sum_{j=1}^{J} sum_{k=1}^{K} w_k * e_{t,j}(t_k),$$

avec des poids de quadrature w_k = Delta t * exp(-t_k^2 / 2), où Delta t = 3 / (K - 1) = 0,1875, et les extrémités sont pondérées de moitié dans la règle des trapèzes, de sorte que les poids correspondent à deux fois l'approximation trapézoïdale de l'intégrale sur [-3, 3]. La fenêtre exp(-t^2 / 2) atténue les hautes fréquences ; le facteur B apparaît parce que le code multiplie par le nombre de fenêtres dans le lot par trame. À chaque trame, la fonction caractéristique empirique est calculée sur les B fenêtres, et non sur les B T échantillons. L'implémentation diffusée procède ainsi : x_{t,b,j,k} = (Z u_j)_{t,b} t_k, l'erreur vaut (moyenne sur b de cos - phi)^2 + (moyenne sur b de sin)^2, puis l'erreur est multipliée par les poids et par B, et moyennée sur les trames T et les projections J. La cible est la loi normale standard pour chaque projection, de sorte que la perte encourage une gaussienne standard isotrope en z. Le test est un test d'ajustement unidimensionnel répété sur des directions aléatoires. Il est invariant aux rotations orthogonales, mais pas à un changement d'échelle arbitraire ; les choix de ridge et de normalisation dans le pont fixent l'échelle. SIGReg ne standardise pas chaque coordonnée avant le test, de sorte qu'il encourage une moyenne nulle et une variance unitaire, ainsi qu'une forme gaussienne et la décorrélation.

La référence à entrée nulle admet une forme fermée. À Z = 0, la fonction caractéristique empirique vaut 1 + 0i à toute fréquence, donc e_{t,j}(t_k) = (1 - phi(t_k))^2. Par conséquent,

$$D_0 = D(0) = B * sum_{k=1}^{K} w_k * (1 - phi(t_k))^2.$$

Pour B = 256 et la quadrature diffusée, D_0 = 102,924180411306. Les valeurs SIGReg enregistrées pour l'étape 4 sont autour de 1,0, de sorte que D / D_0 est proche de 0,01 et que le terme de demande 1 - D / D_0 est proche de 0,99. La référence D_0 ne constitue donc pas une valeur proche d'une borne dans cette exécution ; il s'agit d'un calibrage de l'échelle de sortie ajusté à la forme.

Le gradient à travers la statistique est la règle de la chaîne ordinaire. Pour une valeur de projection s_{t,b,j},

$$d e_{t,j}(t_k) / d s_{t,b,j} = (2/B) * [ (Re phi_hat_{t,j} - phi) * (-sin(t_k s_{t,b,j})) + (Im phi_hat_{t,j}) * cos(t_k s_{t,b,j}) ] * t_k.$$

La fonction caractéristique empirique est différentiable en s_{t,b,j} ; les directions aléatoires sont échantillonnées une fois par appel au régularisateur et ne sont pas optimisées. La moyenne sur les directions est une esquisse de Monte-Carlo du principe de Cramér-Wold, non un maximum sur les directions. La variance de Monte-Carlo due aux J projections diminue avec J, mais ajoute une composante non lisse au signal d'entraînement ; l'implémentation officielle utilise un décalage de graine fixe par pas pour que les groupes logiques partagent les directions. SIGReg est appliqué à z seulement ; le pont est appliqué du côté de l'encodeur. Une cible gaussienne est un choix, non un théorème sur les modèles du monde : il s'agit d'une distribution traitable à covariance isotrope, et les expériences de l'article font varier le régularisateur de demande. Les plages publiées après une époque portent sur différents régularisateurs de demande ; notre exécution utilise le SIGReg gaussien officiel.

### 3.4 Correspondance de capacité canonique

La correspondance de capacité canonique (CCM) compare la variation que la sortie demande à la variation que l'encodeur peut fournir. Soit H la matrice centrée des sorties de l'encodeur et Z la matrice centrée des latents projetés, toutes deux à N lignes. Définissons les covariances de population

$$Sigma_h = H^T H / N,  Sigma_z = Z^T Z / N,  Sigma_hz = H^T Z / N.$$

Les échelles s_h = tr(Sigma_h) / d_h et s_z = tr(Sigma_z) / d_z fixent un ridge relatif. Avec rho = 1e-3, formons

$$Sigma_h^rho = Sigma_h + rho s_h I,  Sigma_z^rho = Sigma_z + rho s_z I,$$

et les facteurs de Cholesky L_h = chol(Sigma_h^rho), L_z = chol(Sigma_z^rho). La covariance croisée blanche et ses corrélations canoniques sont

$$R = L_h^{-1} Sigma_hz L_z^{-T},  sigma_i = singular values of R,  lambda_i = sigma_i^2.$$

Le code calcule R par deux résolutions triangulaires, puis évalue une matrice de Gram, R R^T ou R^T R, selon la dimension la plus petite. Soit r = min(d_h, d_z), et soit gamma = 9,0 le SNR fini. La capacité canonique retenue par le canal de h vers z est

$$C_hz = (1 / (r log(1 + gamma))) * log det(I_r + gamma R R^T).$$

De façon équivalente, en termes de corrélations canoniques au carré, C_hz = (1 / (r log(1 + gamma))) * sum_{i=1}^{r} log(1 + gamma lambda_i). Le facteur log(1 + gamma) est la capacité maximale par mode à ce SNR, de sorte que C_hz appartient à [0, 1] ; un canal parfait de rang r approche 1 lorsque rho tend vers 0, et un effondrement complet approche 0. Il s'agit d'un substitut à SNR fini, non d'une capacité de Shannon du canal non linéaire. Les commentaires du code font la même remarque.

Le pont a aussi besoin d'une mesure marginale et d'une mesure d'excitation. La capacité marginale normalise la covariance par sa diagonale moyenne et est utilisée par certains modes du code ; notre mode utilise la forme d'excitation. La capacité d'excitation relative est

$$C_exc(X) = (1 / (d log(1 + gamma))) * log det(I_d + gamma * Sigma_X / E||X||^2),$$

où E||X||^2 est la norme quadratique moyenne des caractéristiques, Sigma_X est la covariance de population et d est la dimension des caractéristiques. La matrice Sigma_X / E||X||^2 a une valeur propre moyenne égale à la fraction de l'énergie des caractéristiques qui correspond à une variation centrée. Une moyenne partagée consomme de l'énergie sans contribuer aux différences entre échantillons ; cette normalisation détecte donc un effondrement dominé par la moyenne qu'une pénalité de covariance pure peut manquer. La même formule est appliquée à H, ce qui donne C_in, et à Z, ce qui donne C_exc(Z).

La demande est dérivée du régularisateur de sortie. Soit D(Z) la statistique SIGReg, et soit D_0 = D(Z = 0) la référence d'effondrement complet pour la même forme de lot. Définissons le rapport détaché f = D(Z) / D_0, la demande externe d = max(0, 1 - f) et la demande atteignable a = C_exc(Z), toutes deux détachées. Le niveau de santé cible est le mélange géométrique

$$tau = d^{1 - alpha} * a^{alpha},  alpha = 0.5.$$

L'offre du pont est la plus faible de l'excitation de l'encodeur et du canal de h vers z,

$$C_cut = min(C_in, C_hz).$$

L'écart et la perte du pont sont

$$g = max(0, log((tau + eps) / (C_cut + eps))),  L_bridge = g^2,$$

avec eps = 1e-6. L'objectif complet est

$$L = L_task + lambda_SIG * D(Z) + lambda_SADL * L_bridge,$$

avec lambda_SIG = 0,015 et lambda_SADL = 0,01. Les bras de référence fixent lambda_SADL = 0 et utilisent le même poids SIGReg. Le mode du code officiel s'appelle reference_excitation_free_energy ; le vocabulaire de l'« énergie libre » désigne l'écart de log-capacité, et ce mode est l'une de plusieurs variantes du dépôt. Notre exécution ne modifie ni le mode ni les poids.

Le pont est unilatéral. Si C_cut est au moins égal à tau, g = 0 et le pont ne contribue ni perte ni gradient. Si l'offre est insuffisante, g est positif ; le gradient par rapport à l'offre est

$$dL_bridge / dC_cut = -2 g / (C_cut + eps)$$

dans la région active, et le gradient par rapport à la cible (qui est détachée dans le code) serait 2 g / (tau + eps). La cible est construite à partir d'une sortie détachée et d'une capacité d'excitation détachée ; il s'agit donc d'une cible mobile plutôt que d'une perte anti-effondrement directe sur z. L'encodeur reçoit des gradients par C_in et par C_hz ; le latent projeté z est détaché dans le calcul de capacité, de sorte que le pont ne remodèle pas directement la sortie du projecteur. Ce cheminement de l'arrêt du gradient (stop-gradient) est la différence algébrique clé par rapport à l'ajout d'un autre régularisateur sur z. La capacité du canal est différentiable à travers le blanchiment et le log-déterminant. Pour un gamma scalaire et une matrice R, les identités de calcul matriciel sont

$$d log det(I + gamma R R^T) / dR = 2 gamma (I + gamma R R^T)^{-1} R,$$

et la règle de la chaîne à travers L_h et L_z donne le gradient de l'encodeur. Le code s'appuie sur la différenciation automatique ; l'identité sert de vérification de la direction, non de mise à jour codée à la main. Le ridge rho maintient Sigma_h^rho et Sigma_z^rho définies positives ; sans lui, les facteurs de Cholesky peuvent échouer sur un petit lot. Les corrélations canoniques sont les valeurs singulières de la covariance croisée blanche. Le log-déterminant est concave par rapport aux valeurs propres, de sorte que la capacité récompense l'étalement du spectre canonique plutôt qu'un seul mode dominant. La normalisation par la trace dans C_exc rend la mesure sensible à une moyenne partagée, ce qui est le mode de défaillance que SADL est conçu pour détecter.

### 3.5 Optimisation

Toutes les cellules utilisent AdamW avec un taux d'apprentissage de 5e-4, une décroissance des poids de 1e-3, un programme en cosinus avec 1 % de préchauffage, un écrêtage du gradient à une norme de 1,0 et une précision mixte bf16. Si theta est le vecteur des paramètres, la mise à jour AdamW est

$$theta_{t+1} = theta_t - eta_t * ( m_hat_t / (sqrt(v_hat_t) + eps_opt) + lambda_w * theta_t ),$$

où m_hat_t et v_hat_t sont les estimations des premier et second moments corrigées du biais, eta_t est le taux d'apprentissage planifié et lambda_w est la décroissance des poids. Le programme en cosinus fait passer eta_t de son maximum à zéro sur les 22 782 pas. Le code diffusé utilise un lot global de 256 dans chaque cellule, un poids SIGReg de 0,015, un prédicteur et un acteur partagés, des statistiques de capacité globales et un prédicteur à deux couches. La configuration rapportée par l'article utilise 1 024 clips, 5 695 mises à jour, un poids SIGReg de 0,03, des modules de prédiction et de contrôle spécifiques à la tâche, des statistiques de capacité locales à la tâche et un prédicteur à six blocs (Sun et al., 2026a, annexes B.5 et C.1). Les deux budgets de pas correspondent à peu près au même nombre de fenêtres d'entraînement (5 695 × 1 024 et 22 782 × 256 donnent tous deux environ 5,83 millions), mais la version diffusée effectue environ quatre fois plus de mises à jour de l'optimiseur. Nos cellules suivent les valeurs par défaut diffusées avec un A40 au lieu de quatre GPU, un micro-lot de 256 par GPU au lieu de 64 et le chemin d'attention portable au lieu du chemin FlashAttention-4. L'A40 ne prend pas en charge FlashAttention-4, et nous n'avons pas testé l'équivalence numérique avec ce chemin. Avec un seul GPU, il n'y a pas de synchronisation de la normalisation par lot entre appareils. L'exécution comporte donc deux niveaux d'écart : les différences entre l'article et la version diffusée, et nos écarts par rapport à la version diffusée (un seul GPU et 30 épisodes). Les deux font partie du résultat.

### 3.6 Termes et tests statistiques

Le résultat principal est le taux de succès macro : la moyenne des quatre taux de succès par tâche. Pour la tâche k, la graine d'entraînement s, la graine d'évaluation e et l'épisode i, soit Y_{k,s,e,i} égal à 1 en cas de succès et à 0 en cas d'échec. Le taux de succès par tâche est la moyenne sur 3 graines d'entraînement, 3 graines d'évaluation et 10 épisodes, soit 90 épisodes par tâche pour chaque bras. Le macro est la moyenne sur les quatre tâches, soit 360 épisodes par bras. La différence SADL moins référence est rapportée en points de pourcentage. Le test exact de McNemar apparié utilise les 360 épisodes appariés. Soit b le nombre d'épisodes où la référence réussit et SADL échoue, et c le nombre où la référence échoue et SADL réussit. Sous l'hypothèse nulle d'égalité des probabilités marginales de succès, b et c suivent une loi binomiale de paramètres n = b + c et de probabilité 1/2. La valeur p bilatérale exacte est

$$p = min(1, 2 * sum_{k=0}^{min(b,c)} C(b+c, k) * (1/2)^{b+c}).$$

Les intervalles de Wilson (Wilson, 1927) pour une proportion p_hat avec n essais sont

$$[ (p_hat + z^2/(2n) +- z sqrt(p_hat(1-p_hat)/n + z^2/(4n^2))) / (1 + z^2/n) ],  z = 1.95996.$$

Nous les rapportons à titre descriptif pour les bras de 360 épisodes ; ils traitent les épisodes comme indépendants et sous-estiment donc l'incertitude liée aux trois graines d'entraînement. La vérification au niveau des graines utilise les trois différences macro appariées. Un test de permutation des signes bilatéral énumère les 2^3 affectations de signes et calcule la part des affectations dont la moyenne absolue des différences est au moins aussi grande que la moyenne observée. La plus petite valeur p bilatérale atteignable avec trois graines est 2/8 = 0,25 ; il s'agit d'une limite de résolution, non d'un échec du test. Nous calculons aussi un amorçage par grappes (cluster bootstrap) (Efron, 1979), qui rééchantillonne les trois graines d'entraînement avec remise et rapporte les 2,5e et 97,5e centiles de la différence moyenne. Avec trois grappes, cet intervalle est une vérification de sensibilité, non un intervalle de confiance définitif. Les quatre valeurs p par tâche sont secondaires ; nous n'appliquons pas de correction pour comparaisons multiples et les qualifions d'exploratoires. Les tests principaux sont les deux tests macro au niveau des modèles. La taille d'échantillon est fixée par les trois graines publiées ; une analyse de puissance serait trompeuse à n = 3. L'unité de réplication est la graine d'entraînement, non l'épisode. Cette distinction est centrale pour la lecture des résultats.

## 4. Protocole expérimental

### 4.1 Plan et données

Le plan est factoriel 2 × 2 × 3 : famille de modèles (INTACT ou LeWM), bras (référence ou SADL) et graine d'entraînement (3072, 3073 ou 3074), pour douze cellules. La référence fixe le poids du pont SADL à 0 et conserve SIGReg à 0,015. SADL fixe le poids du pont à 0,01 et conserve SIGReg à 0,015. Les deux bras utilisent le même ordre de données, la même distribution initiale, le même optimiseur et les mêmes pertes de tâche. Le seul traitement est le poids du pont. Chaque cellule s'entraîne pendant une époque du code diffusé sur les données conjointes des quatre tâches : PushT, Cube, Reacher et TwoRoom. Les données sont les fichiers HDF5 officiels ; leurs tailles sont 46,3 Go, 101,9 Go, 98,9 Go et 12,8 Go, pour 243 Gio sur disque. Les empreintes SHA-256 des quatre fichiers correspondent aux métadonnées LFS de Hugging Face ; elles sont listées à l'annexe A. Le modèle comporte 8 990 716 paramètres et un modèle de prédiction partagé ; l'identité de la tâche passe par les données et par l'opérateur d'action partagé.

Nous suivons le code diffusé au commit dc19e236 : world_size = 1, micro-lot de 256, lot global de 256, 22 782 mises à jour, SIGReg 0,015, prédicteur et acteur partagés, statistiques de capacité globales et prédicteur à deux couches. L'article rapporte 1 024 clips, 5 695 mises à jour, SIGReg 0,03, modules de prédiction et de contrôle spécifiques à la tâche, statistiques de capacité locales à la tâche et prédicteur à six blocs. La version diffusée et notre exécution diffèrent de l'article sur tous ces points. Nos cellules utilisent aussi un seul A40 plutôt que quatre GPU, de sorte que la composition des lots en parallélisme de données et la synchronisation de la normalisation par lot entre GPU diffèrent. Le nombre de trames, le saut de trames, la taille de l'image, la largeur du latent, l'encodeur, les poids des pertes, le poids SADL, l'optimiseur et le programme en cosinus suivent les valeurs par défaut diffusées. Le chemin d'attention portable est le repli diffusé pour l'A40 ; il est plus lent que le chemin FlashAttention-4, et nous n'avons pas testé l'équivalence numérique avec ce chemin. Les douze cellules ont toutes été menées à terme et ont écrit COMPLETE.json, les poids finaux et quatre exports de tâche. Le tableau A1 liste les cellules ; le tableau A3 liste les différences entre l'article et la version diffusée.

### 4.2 Évaluation

Nous évaluons chaque tête de tâche exportée avec le script officiel evaluate.py et les planificateurs officiels : Direct pour INTACT, CEM pour LeWM. Chaque tâche est évaluée aux graines d'évaluation 0, 1 et 42, avec 10 épisodes par graine, ce qui donne 30 épisodes par tâche et par graine d'entraînement, 90 par tâche sur les trois graines d'entraînement, et 120 par bras de modèle pour chaque graine d'entraînement. Cela représente un dixième des 100 épisodes publiés par graine d'évaluation, ou 30 par tâche au lieu de 300. Cette réduction est un écart budgétaire déclaré à l'avance ; elle abaisse la précision de chaque estimation par tâche et explique en partie pourquoi nous rapportons les intervalles de Wilson et les effectifs bruts. L'ordre d'évaluation, les états initiaux et les buts sont les valeurs par défaut officielles. Les résultats à quatre tâches du tableau final de l'article utilisent les mêmes planificateurs. Nous n'avons pas utilisé Guarded A, qui est un planificateur optionnel d'INTACT, et nous n'avons ni ajusté le budget CEM ni modifié le planificateur Direct. La métrique est le succès de contrôle : la fraction des épisodes qui atteignent le but. Le macro est la moyenne non pondérée des quatre taux de succès par tâche.

Cube et Reacher ont nécessité une modification de l'environnement. L'image ne contenait pas libegl1 et EGL se bloquait sur ces tâches ; importer MuJoCo ne suffisait pas. Nous avons installé libegl1 et mené les 48 évaluations avec MUJOCO_GL=osmesa. OSMesa est un moteur de rendu OpenGL logiciel ; il a changé le moteur de rendu, non le modèle, les données, le planificateur ou la métrique. Nous avons utilisé OSMesa pour les quatre tâches dans la passe finale afin que les quatre tâches partagent un même moteur de rendu. Les 48 JSON d'évaluation et 144 fichiers annexes par épisode sont archivés. Ce changement de moteur de rendu est un écart par rapport à l'environnement publié et est consigné à l'annexe A.

### 4.3 Ce qui n'a pas été testé

Il ne s'agit pas d'une réplication de l'article SADL complet. Nous n'avons pas mené l'expérience de taux d'effondrement sur dix graines, les expériences ImageNet-100, les expériences de classification d'images, l'expérience de récupération à partir de points de contrôle effondrés, les cellules à tâche unique ni Guarded A. Nous n'avons pas mené la configuration à quatre tâches rapportée par l'article (1 024 clips, 5 695 mises à jour, SIGReg 0,03, modules de prédiction et de contrôle spécifiques à la tâche, statistiques de capacité locales à la tâche, prédicteur à six blocs, quatre GPU, 300 épisodes d'évaluation) ; nous avons mené la configuration du code diffusé avec un A40 et 30 épisodes par tâche. Nous n'avons pas entraîné de modèle TI-JEPA à quatre tâches, car aucune cellule TI-JEPA officielle à quatre tâches n'existe dans le dépôt SADL et TI-JEPA est une architecture différente ; une adaptation TI-JEPA à quatre tâches serait exploratoire et ne serait pas une cellule de Sun et al. Nous n'avons pas intégré le balayage sur modèle jouet à cet article ; il s'agit d'un projet distinct, avec un modèle, des données et une question de recherche différents.

Les étapes antérieures sont rapportées à la section 5.6 à titre de contexte seulement. L'essai de continuation appariée utilisait des points de contrôle historiques antérieurs à SADL et 128 pas d'optimisation ; il teste un ajout, non un entraînement depuis zéro. L'étude à tâche unique utilisait PushT seulement et constitue une cellule différente. L'étude TI-JEPA utilisait CartPole et une sonde de vitesse. Aucun de ces travaux ne remplace l'exécution à quatre tâches. L'affirmation principale de cet article se limite à la configuration conjointe à quatre tâches, sur une époque, entraînée depuis zéro avec le code diffusé, un A40 et 30 épisodes par tâche.

### 4.4 Reproductibilité et artefacts

Le code officiel se trouve au commit dc19e23622091251d84ce31cf69b6f8c9e5c493c. La matrice de l'étape 4, le protocole, les scripts d'exécution, les scripts d'évaluation, les fichiers annexes par épisode, les journaux et le résumé sont conservés dans le dépôt de réplication et dans la version archivée. Les fichiers annexes par épisode complets permettent de recalculer les tests appariés sans relancer les expériences. Les 12 jeux de poids font 35 Mo chacun et sont stockés sur un volume réseau ; leurs empreintes SHA-256 sont listées. Les données des quatre tâches sont publiques dans le dépôt Hugging Face de SADL. Les données d'évaluation des quatre tâches et les poids des modèles sont disponibles auprès de l'auteur selon les conditions de la version d'origine. L'annexe A liste les empreintes et le budget de calcul ; l'annexe B donne les détails statistiques.

## 5. Résultats

### 5.1 Le résultat principal : LeWM se reproduit, INTACT non

Le Tableau 1 donne le résultat principal. LeWM passe de 54,17 % à 72,22 % de succès macro, un gain de 18,06 points de pourcentage. Le nombre de succès passe de 195 à 260 sur 360 épisodes ; 91 épisodes ne réussissent que sous SADL et 26 ne réussissent que dans le bras de référence, de sorte que la valeur p exacte de McNemar est de 1,21e-9. INTACT passe de 92,50 % à 93,33 %, un gain de 0,83 point de pourcentage ; 18 épisodes ne réussissent que sous SADL et 15 ne réussissent que dans le bras de référence, de sorte que p = 0,728. Les deux modèles ne se comportent pas comme deux échantillons d'un même effet. LeWM part dans le régime faible que SADL est conçu pour réparer, et il s'améliore. INTACT part près du plafond, et il ne s'améliore pas.

[[TABLE:Tableau 1. Résultat principal conjoint sur les quatre tâches après une époque. Le macro est la moyenne des quatre taux de succès par tâche. Chaque bras comporte 360 épisodes d'évaluation (4 tâches × 3 graines d'entraînement × 3 graines d'évaluation × 10 épisodes). La valeur p est le test exact de McNemar bilatéral sur les épisodes appariés.]]
| Modèle | Macro référence (%) | Macro SADL (%) | Écart (pp) | Succès réf. seule / SADL seul | p McNemar exact |
| INTACT | 92,50 | 93,33 | +0,83 | 15 / 18 | 0,728 |
| LeWM | 54,17 | 72,22 | +18,06 | 26 / 91 | 1,21e-9 |

La Figure 1 montre le même résultat graphiquement. Le panneau de gauche donne le succès macro et les moyennes des trois graines d'entraînement ; le panneau de droite donne les quatre taux par tâche. Les cercles ouverts du panneau de gauche sont les valeurs par graine, non des intervalles de confiance. Ils montrent que la moyenne de LeWM n'est pas portée par une seule valeur aberrante : les trois différences par graine sont de +2,50, +30,83 et +20,83 points de pourcentage, toutes positives. Ils montrent aussi que la moyenne d'INTACT cache un motif mitigé : les différences par graine sont de 0,00, +8,33 et -5,83 point de pourcentage. Une seule moyenne masquerait ces deux faits.

[[FIGURE:fig1_fr.png|Figure 1. Succès de contrôle conjoint sur les quatre tâches. (a) Succès macro pour les bras de référence et SADL, avec des cercles ouverts aux moyennes des trois graines d'entraînement. (b) Succès par tâche ; dans chaque tâche, les deux premières barres sont INTACT (référence, SADL) et les deux dernières sont LeWM (référence, SADL). Les valeurs sont des pourcentages. Le Tableau 2 donne les tests appariés par tâche.]]

### 5.2 Résultats par tâche

Le Tableau 2 rapporte les taux par tâche et les tests appariés. Pour LeWM, les quatre tâches s'améliorent : PushT de 52,22 à 75,56 % (+23,33 points de pourcentage), Cube de 41,11 à 63,33 % (+22,22 points de pourcentage), Reacher de 43,33 à 53,33 % (+10,00 points de pourcentage) et TwoRoom de 80,00 à 96,67 % (+16,67 points de pourcentage). Trois des quatre tests appariés donnent de petites valeurs p : PushT p = 0,00075, Cube p = 1,10e-5, TwoRoom p = 6,10e-5. Reacher est l'exception : +10,00 points de pourcentage, mais 17 épisodes ne réussissant que dans le bras de référence et 26 ne réussissant que sous SADL donnent p = 0,222. Reacher est la tâche la plus faible pour les deux bras LeWM et la seule où les preuves au niveau de la tâche ne se distinguent pas clairement du bruit. Cela n'efface pas le résultat macro ; cela tempère l'affirmation que chaque tâche s'améliore significativement. Les tests par tâche sont secondaires et non ajustés.

Pour INTACT, les taux par tâche sont déjà élevés : PushT de 85,56 à 88,89 % (+3,33 points de pourcentage), Cube de 100,00 à 100,00 % (0,00 point de pourcentage), Reacher de 85,56 à 84,44 % (-1,11 point de pourcentage) et TwoRoom de 98,89 à 100,00 % (+1,11 point de pourcentage). Aucun de ces écarts n'est significatif : p = 0,581, 1,000, 1,000 et 1,000. Cube est au plafond dans les deux bras. Reacher évolue légèrement dans la mauvaise direction. TwoRoom gagne un épisode. La différence macro d'INTACT est une moyenne pondérée de ces petits changements mitigés.

[[TABLE:Tableau 2. Succès de contrôle par tâche et tests exacts de McNemar appariés. Chaque cellule comporte 90 épisodes par bras (3 graines d'entraînement × 3 graines d'évaluation × 10 épisodes). Les valeurs p sont bilatérales et non ajustées.]]
| Modèle | Tâche | Référence (%) | SADL (%) | Écart (pp) | Succès réf. seule / SADL seul | p McNemar exact |
| INTACT | PushT | 85,56 | 88,89 | +3,33 | 5 / 8 | 0,581 |
| INTACT | Cube | 100,00 | 100,00 | 0,00 | 0 / 0 | 1,000 |
| INTACT | Reacher | 85,56 | 84,44 | -1,11 | 10 / 9 | 1,000 |
| INTACT | TwoRoom | 98,89 | 100,00 | +1,11 | 0 / 1 | 1,000 |
| LeWM | PushT | 52,22 | 75,56 | +23,33 | 8 / 29 | 0,00075 |
| LeWM | Cube | 41,11 | 63,33 | +22,22 | 1 / 21 | 1,10e-5 |
| LeWM | Reacher | 43,33 | 53,33 | +10,00 | 17 / 26 | 0,222 |
| LeWM | TwoRoom | 80,00 | 96,67 | +16,67 | 0 / 15 | 6,10e-5 |

### 5.3 Différences par graine et vérifications au niveau des graines

Le Tableau 3 donne les valeurs macro par graine. Pour LeWM, la graine 3072 passe de 60,83 % à 63,33 %, une différence de +2,50 points de pourcentage, la plus petite des trois. La graine 3073 passe de 50,83 % à 81,67 % (+30,83 points de pourcentage), et la graine 3074 de 50,83 % à 71,67 % (+20,83 points de pourcentage). La direction est cohérente, mais l'amplitude ne l'est pas : le gain va de 2,5 à 30,8 points de pourcentage. Une affirmation d'un effet précis de +18 points de pourcentage surestimerait la précision.

Pour INTACT, la graine 3072 est identique dans les deux bras (93,33 %), la graine 3073 s'améliore de 8,33 points de pourcentage et la graine 3074 baisse de 5,83 points de pourcentage. La moyenne est de +0,83 point de pourcentage. Une absence d'effet, avec trois graines et des budgets d'épisodes modestes, donne ce profil : de petits signes dans les deux directions. Les moyennes par graine montrent aussi pourquoi le test INTACT au niveau des épisodes ne constitue pas une preuve d'un petit effet positif. Deux graines sur trois sont à 93,33 % ou en dessous, et la valeur de référence la plus élevée d'INTACT (97,50 % à la graine 3074) dépasse les valeurs SADL de cette même graine.

Les intervalles de Wilson du Tableau 1 sont descriptifs. Le bras de référence LeWM a un intervalle de Wilson au niveau des épisodes de 49,00 à 59,24 et le bras SADL de 67,38 à 76,60 ; les intervalles ne se chevauchent pas. Les intervalles d'INTACT sont de 89,31 à 94,79 et de 90,27 à 95,48 et se chevauchent fortement. Ces intervalles traitent 360 épisodes comme indépendants et sous-estiment donc l'incertitude liée aux graines d'entraînement. Ils ne sont pas la base de notre affirmation au niveau des graines.

La vérification au niveau des graines est moins favorable que la valeur p au niveau des épisodes. Avec trois graines, un test de permutation des signes bilatéral ne peut retourner que p = 0,25, 0,50, 0,75 ou 1,00. Les trois différences LeWM sont positives, de sorte que la plus petite valeur atteignable est p = 0,25. Pour INTACT, la valeur p bilatérale du test de permutation des signes est de 1,00. L'amorçage par grappes, qui rééchantillonne les trois graines avec remise, donne un intervalle de centiles à 95 % de 2,50 à 30,83 points de pourcentage pour LeWM et de -5,83 à 8,33 points de pourcentage pour INTACT. Ces résultats sont des vérifications de sensibilité, non des intervalles définitifs. La lecture correcte est que LeWM est cohérent en direction au niveau des graines et que l'étude manque de puissance pour une affirmation de signification à ce niveau. Une étude confirmatoire devrait utiliser plus de trois graines ; l'article original utilisait trois graines pour le tableau principal et dix pour l'expérience de taux d'effondrement, et ces niveaux de preuve ne sont pas les mêmes.

[[TABLE:Tableau 3. Succès macro par graine d'entraînement et différences appariées. Chaque valeur est une moyenne sur quatre tâches et 30 épisodes d'évaluation par tâche (120 épisodes par graine).]]
| Modèle | Graine | Macro référence (%) | Macro SADL (%) | Écart (pp) |
| INTACT | 3072 | 93,33 | 93,33 | 0,00 |
| INTACT | 3073 | 86,67 | 95,00 | +8,33 |
| INTACT | 3074 | 97,50 | 91,67 | -5,83 |
| LeWM | 3072 | 60,83 | 63,33 | +2,50 |
| LeWM | 3073 | 50,83 | 81,67 | +30,83 |
| LeWM | 3074 | 50,83 | 71,67 | +20,83 |

### 5.4 Diagnostics du côté de l'entraînement

Le Tableau 4 rapporte les diagnostics finaux d'entraînement. Dans les deux familles de modèles, le bras SADL présente un écart de capacité plus petit et une capacité canonique plus élevée que la référence. Pour INTACT, l'écart de capacité baisse de 0,869 à 0,143 et la capacité canonique monte de 0,491 à 0,649 ; la perte SIGReg baisse de 1,102 à 1,043 et la perte de tâche de -0,0352 à -0,0366. Pour LeWM, l'écart baisse de 0,891 à 0,166 et la capacité canonique monte de 0,385 à 0,605 ; la perte SIGReg baisse de 1,266 à 1,072 et la perte de tâche de 0,00811 à 0,00752. Le diagnostic « pont actif » rapporté vaut 1,0 pour les bras SADL. Les bras de référence n'ont pas de poids de pont ; leur champ de pont actif est un diagnostic de l'écart de capacité, non un terme de perte.

Les diagnostics établissent que le traitement a eu un effet sur l'objectif d'entraînement. Ils n'établissent pas que ce changement a causé la différence de planification. Le déplacement du côté de l'entraînement est semblable dans les deux familles de modèles, alors que le déplacement de la planification est très différent. L'écart de capacité d'INTACT s'améliore à peu près autant que celui de LeWM, mais son succès de planification reste plat. L'écart de capacité et le succès de planification de LeWM s'améliorent tous deux. Cela concorde avec une explication par la marge de progression : le pont répare un problème de représentation dans les deux modèles, mais seul le modèle dont la référence est faible dispose d'une marge pour convertir cette réparation en meilleur contrôle. Il ne s'agit pas d'une preuve de cette explication, car les diagnostics sont un instantané final, les deux architectures diffèrent par plus que la capacité et le nombre de graines est faible. Cela signifie toutefois que « le pont était actif et la capacité s'est améliorée » ne peut pas être présenté comme un résultat de planification en soi.

[[TABLE:Tableau 4. Diagnostics finaux d'entraînement, moyenne sur les trois graines d'entraînement. L'écart de capacité et la capacité canonique sont calculés sur h et z par le module CCM officiel. La perte de tâche est l'objectif de la tâche ; la perte SIGReg est le régularisateur de sortie. La valeur « pont actif » de la référence est purement diagnostique, car le poids du pont y est nul.]]
| Modèle | Bras | Perte de tâche | Perte SIGReg | Écart de capacité | Capacité canonique | Pont actif |
| INTACT | Référence | -0,0352 | 1,102 | 0,869 | 0,491 | diagnostique |
| INTACT | SADL | -0,0366 | 1,043 | 0,143 | 0,649 | 1,0 |
| LeWM | Référence | 0,00811 | 1,266 | 0,891 | 0,385 | diagnostique |
| LeWM | SADL | 0,00752 | 1,072 | 0,166 | 0,605 | 1,0 |

### 5.5 Comparaison avec les chiffres publiés

Le Tableau 5 compare la ligne SIGReg gaussienne à configuration comparable de l'article, la plage couvrant les différents régularisateurs de demande, nos résultats avec le code diffusé et le tableau final publié à quatre tâches. La référence LeWM est supérieure à la référence SIGReg publiée à configuration comparable (54,17 % contre 37,2 ± 8,3 %) et à la plage publiée sur les régularisateurs de demande (23,8 à 47,7 %). Notre point d'arrivée SADL de 72,22 % est au-dessus du point d'arrivée SIGReg publié à configuration comparable (63,0 ± 1,3 %) et à l'intérieur de la plage publiée (62,8 à 75,3 %). Le gain va dans la bonne direction et le point d'arrivée se trouve dans la plage publiée ; la référence n'est pas la référence faible publiée. Une lecture prudente serait : « LeWM reproduit le motif qualitatif et l'ampleur dans la configuration du code diffusé, avec une référence plus forte que dans l'article. » Une affirmation plus forte exigerait une référence qui corresponde au point de départ faible de l'article.

Le motif d'INTACT est différent. Notre référence est de 92,50 %, bien au-dessus de la référence SIGReg publiée à configuration comparable (28,2 ± 6,4 %) et de la plage de 28,2 à 54,4 %, et proche du résultat final publié de 94,8 %. Notre résultat SADL est de 93,33 %, sous le point d'arrivée SIGReg à configuration comparable (95,6 ± 0,2 %), sous la plage de 95,4 à 95,6 % et inférieur de 1,5 point de pourcentage à la valeur finale publiée de 94,8 %. Le fait que notre référence atteigne presque le chiffre final publié est l'obstacle central à l'interprétation du résultat nul d'INTACT.

La plus grande différence documentée entre l'article et la version diffusée est le budget de pas de l'optimiseur. L'article rapporte 5 695 mises à jour à 1 024 clips ; la version diffusée et notre exécution utilisent 22 782 mises à jour à 256 clips. Les deux réglages exposent le modèle à environ 5,83 millions de fenêtres, mais la version diffusée effectue environ quatre fois plus de mises à jour de l'optimiseur. Les autres différences documentées sont le poids SIGReg (0,03 dans l'article, 0,015 dans la version diffusée), des modules de prédiction et d'acteur partagés plutôt que spécifiques à la tâche, un prédicteur à deux couches plutôt qu'à six blocs, des statistiques de capacité globales plutôt que locales à la tâche, un A40 plutôt que quatre GPU, le chemin d'attention portable plutôt que le chemin Flash, et 30 plutôt que 300 épisodes d'évaluation. Nous ne pouvons pas isoler laquelle de ces différences produit la référence forte d'INTACT ; le budget de mises à jour multiplié par quatre est le premier candidat isolé, et le décalage entre l'article et la version diffusée est en soi un résultat. Le bras INTACT est donc un résultat de plafond pour la configuration du code diffusé, non un test de la configuration rapportée par l'article.

[[TABLE:Tableau 5. Résultats publiés et observés sur les quatre tâches. Les colonnes SIGReg publiées correspondent à la ligne SIGReg gaussienne à configuration comparable du tableau conjoint de l'article ; les plages indiquées dans le README pour les différents régularisateurs de demande sont 28,2 à 54,4 (référence INTACT), 95,4 à 95,6 (SADL INTACT), 23,8 à 47,7 (référence LeWM) et 62,8 à 75,3 (SADL LeWM). Nos valeurs utilisent les valeurs par défaut du code diffusé et 30 épisodes par tâche. Les colonnes finales publiées proviennent du tableau final à quatre tâches de l'article.]]
| Modèle | SIGReg publiée, référence | SIGReg publiée, SADL | Notre référence | Notre SADL | Final publié 4T |
| INTACT | 28,2 ± 6,4 | 95,6 ± 0,2 | 92,50 | 93,33 | 94,8 |
| LeWM | 37,2 ± 8,3 | 63,0 ± 1,3 | 54,17 | 72,22 | 66,3 |

### 5.6 Étapes antérieures et éléments exploratoires

Le Tableau 6 rassemble les tests antérieurs. L'essai de continuation appariée partait de points de contrôle historiques d'INTACT et de LeWM antérieurs à SADL, entraînait 128 pas appariés avec ou sans le pont, et évaluait PushT (Jackson, 2026a). Les anciens points de contrôle étaient forts (90,00 % et 83,33 %), la continuation de référence a donné 83,33 % et 86,67 %, et la continuation SADL 80,00 % et 73,33 %. Les tests appariés ne sont pas significatifs (p = 1,0 et 0,125), mais les estimations ponctuelles ne favorisent pas SADL. Il s'agit d'un résultat négatif pour un ajout à des points de contrôle anciens et forts, non d'un test d'entraînement depuis zéro.

L'étude à tâche unique entraînée depuis zéro utilisait PushT seulement, sept graines et les cellules officielles à tâche unique (Jackson, 2026b). INTACT est passé de 91,43 % à 92,38 % (+0,95 point de pourcentage, p = 0,754) ; LeWM est passé de 86,19 % à 84,29 % (-1,90 point de pourcentage, p = 0,644). Les deux références étaient élevées, ce qui concorde avec les valeurs publiées pour une tâche unique. Le résultat est nul. Il ne tranche pas le résultat principal à quatre tâches, car le résultat publié porte sur un entraînement conjoint à quatre tâches et la référence à tâche unique est déjà forte.

L'étude exploratoire TI-JEPA utilisait un TI-JEPA entraîné depuis zéro sur CartPole, trois graines, 512 mises à jour et une sonde de vitesse ridge gelée. SADL n'a pas amélioré la sonde préspécifiée v_t : l'erreur quadratique moyenne (MSE) est passée de 0,522744 à 0,528681, soit environ 1,14 % pire, avec deux graines sur trois en amélioration et une valeur p de permutation des signes de 1,0. Il s'agit d'un résultat nul à forte variance. Il ne montre pas que SADL nuit à TI-JEPA, et il ne s'agit pas d'une cellule officielle INTACT ou LeWM. TI-JEPA n'a pas de cellule officielle à quatre tâches dans le dépôt SADL ; nous n'avons pas mené d'adaptation TI-JEPA à quatre tâches.

Le balayage sur modèle jouet est un projet distinct et ne fait pas partie de cet article ; ses résultats sont rapportés dans sa propre note. Il ne constitue pas une preuve pour ou contre l'affirmation à quatre tâches, et nous ne l'utilisons pas dans l'argument.

[[TABLE:Tableau 6. Étapes antérieures et éléments exploratoires, à titre de contexte uniquement. Aucune de ces lignes n'est un test conjoint à quatre tâches entraîné depuis zéro. Les lignes de continuation utilisent 30 épisodes PushT ; les lignes à tâche unique utilisent 210 épisodes PushT (7 graines × 30) ; la ligne TI-JEPA est une MSE de sonde de vitesse (plus bas est mieux).]]
| Étape / réglage | Modèle | Référence | SADL | Variation | p | Notes |
| Continuation appariée, 128 pas | INTACT | 83,33 | 80,00 | -3,33 pp | 1,000 | Ancien point de contrôle 90,00 ; PushT, 30 épisodes |
| Continuation appariée, 128 pas | LeWM | 86,67 | 73,33 | -13,33 pp | 0,125 | Ancien point de contrôle 83,33 ; PushT, 30 épisodes |
| PushT à tâche unique, 7 graines | INTACT | 91,43 | 92,38 | +0,95 pp | 0,754 | 210 épisodes ; 5 654 pas |
| PushT à tâche unique, 7 graines | LeWM | 86,19 | 84,29 | -1,90 pp | 0,644 | 210 épisodes ; 5 654 pas |
| TI-JEPA CartPole, 3 graines | TI-JEPA | 0,522744 | 0,528681 | +1,14 % pire | 1,000 | MSE de la sonde v_t, et non la planification |

### 5.7 Synthèse des preuves

Trois constats résistent aux vérifications que nous pouvons mener. Premièrement, la référence faible de LeWM s'améliore sous SADL, avec toutes les graines positives et trois tâches sur quatre séparées du bruit au niveau des épisodes. Deuxièmement, la référence d'INTACT est déjà forte dans cette configuration, et SADL ne la déplace pas ; la référence INTACT publiée n'est pas reproduite. Troisièmement, les mesures de capacité du côté de l'entraînement s'améliorent dans les deux modèles, de sorte que le traitement n'est pas inerte même lorsque la planification reste plate. L'inférence au niveau des graines est plus faible que les valeurs p au niveau des épisodes. Le résultat Reacher par tâche pour LeWM n'est pas significatif. Le décalage de référence d'INTACT est la plus grande menace pour la conclusion INTACT. Le résultat LeWM est la partie de l'article qui s'adresse le plus directement à l'affirmation de SADL.

## 6. Discussion

### 6.1 Ce qui se reproduit

Le résultat LeWM est une réplication nuancée du motif conjoint à quatre tâches, après une époque et depuis zéro, dans la configuration du code diffusé. La référence est faible, SADL est nettement plus élevé, la direction tient pour les trois graines et la valeur SADL se situe à l'intérieur de la plage SADL publiée après une époque. Le gain est assez grand pour que le test au niveau des épisodes ne soit pas proche du seuil ; les effets LeWM par tâche sont positifs et trois d'entre eux se distinguent individuellement du bruit. Les diagnostics d'entraînement évoluent dans la direction attendue : l'écart de capacité baisse, la capacité canonique monte, la perte SIGReg baisse et la perte de tâche baisse. Le pont est actif. Le résultat concorde avec l'affirmation de l'article selon laquelle un encodeur faible peut être réparé en faisant correspondre la demande et l'offre, et que cette réparation peut se traduire par des gains de contrôle.

Il vaut la peine de préciser ce que « reproduit » signifie ici. Notre référence LeWM est de 54,17 %, au-dessus à la fois de la plage publiée de 23,8 à 47,7 % et de la référence SIGReg à configuration comparable de 37,2 ± 8,3 %. Notre valeur SADL est de 72,22 %, à l'intérieur de la plage publiée de 62,8 à 75,3 % et au-dessus du point d'arrivée SIGReg à configuration comparable de 63,0 ± 1,3 %. Notre gain est de +18,06 points de pourcentage, contre une différence publiée à configuration comparable de +25,8 points de pourcentage. La direction et le niveau après traitement sont reproduits ; la référence est plus forte et le gain est plus petit. Les différences entre l'article et la version diffusée (budget de mises à jour multiplié par quatre, poids SIGReg de 0,03 contre 0,015, modules partagés plutôt que spécifiques à la tâche, profondeur du prédicteur) et nos propres écarts (un GPU, 30 épisodes) sont toutes des explications plausibles. Nous ne les avons pas isolées. Le test au niveau des graines ne peut pas atteindre p < 0,05 avec trois graines ; l'affirmation la plus forte est que les trois graines évoluent dans la même direction et que l'intervalle d'amorçage par grappes exclut zéro. Un lecteur qui exige une signification au niveau des graines devrait considérer ce résultat comme suggestif, non confirmatoire.

### 6.2 Ce qui ne se reproduit pas, et pourquoi cela compte

Le résultat INTACT n'est pas une réplication ratée de SADL au sens habituel. Une réplication ratée partirait de la référence faible publiée et finirait sans le gain. Notre référence INTACT part de 92,50 %, environ 38 à 64 points de pourcentage au-dessus de la plage publiée des références après une époque et 64 points de pourcentage au-dessus de la référence SIGReg à configuration comparable, et finit à 93,33 %, 2,3 points de pourcentage sous le point d'arrivée SIGReg à configuration comparable et 1,5 point de pourcentage sous le chiffre final publié. La référence est l'anomalie. La principale explication isolée est le budget de l'optimiseur dans le code diffusé : l'article rapporte 5 695 mises à jour à 1 024 clips, tandis que la version diffusée et notre exécution utilisent 22 782 mises à jour à 256 clips. Les deux réglages exposent le modèle à environ 5,83 millions de fenêtres, mais la version diffusée effectue environ quatre fois plus de mises à jour de l'optimiseur. Les autres différences documentées sont le poids SIGReg (0,03 dans l'article, 0,015 dans la version diffusée), des modules de prédiction et d'acteur partagés plutôt que spécifiques à la tâche, un prédicteur à deux couches plutôt qu'à six blocs, des statistiques de capacité globales plutôt que locales à la tâche, un A40 plutôt que quatre GPU, le chemin d'attention portable plutôt que le chemin Flash, et 30 plutôt que 300 épisodes d'évaluation. Chacune de ces différences pourrait changer la référence sans changer le bras SADL du même montant. Sans une exécution dans la configuration de l'article, nous ne pouvons pas attribuer l'écart.

La conséquence pratique est que le bras INTACT de cette étude ne teste pas si SADL aide INTACT dans la configuration rapportée par l'article. Il teste une référence plus forte dans la configuration du code diffusé. Nous rapportons le résultat nul parce qu'il correspond au résultat que nous avons observé, et parce qu'il est important de ne pas présenter le succès de LeWM comme un résultat universel de SADL. La conclusion correcte sur INTACT est « non établi dans la configuration du code diffusé, et la configuration rapportée par l'article reste non testée », et non « SADL n'aide pas INTACT » ni « SADL aide INTACT ». La distinction compte pour la manière de citer l'affirmation de l'article.

### 6.3 Dépendance au modèle et marge de progression

Les deux modèles diffèrent par la force de leur référence et par le fait que SADL change ou non la planification. LeWM part de 54,17 % et passe à 72,22 % ; INTACT part de 92,50 % et passe à 93,33 %. La capacité du côté de l'entraînement s'améliore dans les deux. L'interprétation la plus simple est que SADL répare une représentation faible et que son effet sur le contrôle dépend de la marge de progression de la référence. Les valeurs à tâche unique de l'article SADL sont élevées (INTACT autour de 95 %, LeWM autour de 78 à 83 %), et les cellules à tâche unique de notre étape 3a étaient aussi élevées ; la référence à quatre tâches est le cas où LeWM est faible et où SADL aide. Cela concorde avec une explication par la marge de progression, mais ce n'est pas la seule explication possible. Le code diffusé donne aux deux modèles quatre fois plus de mises à jour de l'optimiseur que l'article à exposition aux données égale, ce qui pourrait élever les deux références ; INTACT pourrait simplement atteindre le plafond plus tôt. L'architecture d'INTACT comprend aussi un acteur qui pourrait stabiliser l'encodeur sans SADL, tandis que LeWM ne compte que sur le prédicteur et la géométrie du latent. Les modèles diffèrent par le partage des paramètres, le conditionnement par l'action et le planificateur ; la marge de progression, l'architecture et le protocole sont confondus. Un test propre croiserait les familles de modèles avec plusieurs forces de référence et inclurait un bras INTACT dans la configuration de l'article.

Le résultat nuance aussi l'expression « SADL empêche l'effondrement ». Les diagnostics montrent que la capacité s'améliore dans les deux modèles. Les résultats de contrôle montrent qu'empêcher l'effondrement n'est pas la même chose qu'améliorer la planification. Un modèle peut avoir un encodeur en meilleure santé sans que cet état se traduise par un meilleur contrôle, soit parce que sa référence est déjà près du plafond, soit parce que le planificateur n'utilise pas la variation récupérée. L'affirmation de SADL devrait être lue comme une affirmation sur la dynamique d'entraînement, dont le bénéfice en aval dépend de la tâche, de la référence et de l'architecture.

### 6.4 Les preuves d'entraînement et de planification doivent être présentées ensemble

Un article qui ne rapporterait que le gain de planification de LeWM surestimerait la généralité de SADL. Un article qui ne rapporterait que le résultat nul d'INTACT sous-estimerait les preuves du mécanisme. Rapporter les deux, avec les diagnostics, constitue la contribution la plus utile. Les diagnostics sont aussi un avertissement pour les lecteurs d'articles sur l'apprentissage de représentations : un écart de capacité plus faible, un rang effectif plus élevé ou une meilleure sonde n'établit pas en soi un gain de contrôle. L'article SADL original rapporte à la fois des résultats d'entraînement et des résultats de contrôle ; notre réplication retrouve la même séparation. Le domaine gagnerait à disposer d'un tableau standard qui présente au même endroit la force de la référence, la capacité, la performance de la sonde et le succès de planification.

### 6.5 Pratique statistique et problème du niveau des graines

Le test exact de McNemar est le bon test pour des résultats binaires appariés si les épisodes sont indépendants. Ils ne le sont pas. Chaque graine d'entraînement produit un modèle, et les 120 épisodes issus de ce modèle sont corrélés ; les trois graines d'entraînement sont les unités de réplication effectives. Avec trois graines, le test de permutation des signes au niveau des graines a un plancher de 0,25. Notre résultat LeWM a ses trois différences par graine positives et atteint donc ce plancher, non une valeur p significative. La valeur p au niveau des épisodes de 1,21e-9 est une affirmation sur les 360 épisodes appariés sous une hypothèse d'indépendance ; ce n'est pas une affirmation sur trois réplications indépendantes. Nous rapportons les deux et qualifions le test au niveau des épisodes de descriptif de la performance conditionnelle.

Cela ne justifie pas d'ignorer le résultat. L'effet est grand, chaque graine est positive et les trois effets par tâche concordent avec l'effet macro. Cela justifie plutôt d'éviter la phrase « SADL améliore LeWM à quatre tâches avec p = 1,2e-9 » sans la précision « au niveau des épisodes ». Une étude confirmatoire devrait préenregistrer un test au niveau des graines avec au moins cinq ou six graines, rapporter la valeur p à ce niveau et n'utiliser le test au niveau des épisodes que comme mesure secondaire de précision. L'expérience d'effondrement sur dix graines de l'article original constitue un meilleur modèle à cet égard que le tableau principal à trois graines.

Les quatre tests par tâche ne sont pas ajustés non plus. Nous les qualifions d'exploratoires et ne les utilisons pas pour soutenir que chaque tâche s'améliore. Reacher est le contre-exemple clair : +10 points de pourcentage, p = 0,222. Une correction de Holm sur les huit tests par tâche laisserait les trois tâches solides de LeWM significatives et Reacher non significatif, mais la correction ne changerait pas la conclusion macro. Le macro est le résultat principal ; le tableau par tâche est descriptif.

### 6.6 Conséquences pour SADL et pour l'évaluation des JEPA

Pour SADL, les preuves dépendent du modèle et méritent un suivi. Le cas le plus solide est LeWM : référence faible, gain important, direction cohérente entre les graines et amélioration du côté de l'entraînement. Le cas le plus faible est INTACT dans la configuration du code diffusé : référence forte, aucun gain et une référence qui ne correspond pas à l'article. Le résultat principal de l'article devrait être cité comme « SADL relève les références faibles de LeWM et d'INTACT à quatre tâches dans le réglage des auteurs », et non comme « SADL améliore le contrôle des JEPA en général ». Notre exécution ajoute une condition limite : lorsque la référence du code diffusé est déjà forte, le gain d'entraînement initial peut ne pas apparaître. La configuration rapportée par l'article reste le test manquant.

Pour l'évaluation des JEPA, la réplication suggère quatre éléments à rapporter. Rapporter le niveau de la référence, pas seulement le niveau du traitement. Rapporter le nombre de graines d'entraînement et une mesure d'incertitude au niveau des graines. Rapporter le budget d'épisodes et les planificateurs. Rapporter la configuration de calcul et le chemin du code. Ces éléments ne sont pas des détails bureaucratiques : dans notre exécution, ils font la différence entre un résultat LeWM reproduit et une référence INTACT ininterprétable. L'article original rapporte plusieurs de ces éléments ; la littérature plus vaste ne le fait pas souvent. Un résultat principal à quatre tâches et trois graines, avec 30 épisodes par tâche, est un pilote utile, mais ce n'est pas un test confirmatoire. La première exécution à quatre tâches dans une nouvelle configuration devrait être traitée comme une étape de calibrage, non comme un verdict.

### 6.7 Ce qui modifierait notre conclusion

Une exécution INTACT à quatre tâches dans la configuration de l'article est le test le plus direct du décalage de référence d'INTACT : quatre GPU, 1 024 clips, 5 695 mises à jour, SIGReg 0,03, modules de prédiction et de contrôle spécifiques à la tâche, statistiques de capacité locales à la tâche, prédicteur à six blocs et 300 épisodes d'évaluation. Si cette référence tombe dans la plage publiée de 28 à 54 % et que SADL la relève, le résultat nul d'INTACT est un effet de protocole. Une ablation du budget de pas à exposition aux données fixe isolerait la différence de mises à jour multipliée par quatre ; un bras SIGReg 0,015 contre 0,03 isolerait le poids du régularisateur de sortie. Une exécution LeWM à cinq ou six graines, avec 100 épisodes par graine d'évaluation et un test préenregistré au niveau des graines, transformerait le résultat suggestif de LeWM en résultat confirmatoire. Une version de l'expérience avec un planificateur CEM pour INTACT, ou avec Guarded A, testerait si le résultat nul est un effet du planificateur. Une exécution avec un autre régularisateur de demande testerait si le résultat LeWM dépend de la cible gaussienne. Une expérience de récupération à partir d'un point de contrôle effondré testerait l'autre moitié de l'affirmation de SADL. Nous modifierions notre lecture d'INTACT si une référence dans la configuration de l'article tombait dans la plage publiée de 28 à 54 % et que SADL la relevait ; nous modifierions notre lecture de LeWM si une exécution à plusieurs graines et 300 épisodes ne reproduisait pas la direction. D'ici là, l'affirmation honnête est celle du résumé.

## 7. Limites

1. **L'article et la version diffusée sont deux protocoles différents.** L'article rapporte un lot de 1 024 clips, 5 695 mises à jour, SIGReg 0,03, des modules de prédiction et de contrôle spécifiques à la tâche, des statistiques de capacité locales à la tâche et un prédicteur à six blocs. La version diffusée et notre exécution utilisent 256 clips, 22 782 mises à jour, SIGReg 0,015, des modules partagés, des statistiques de capacité globales et un prédicteur à deux couches. La version diffusée effectue environ quatre fois plus de mises à jour de l'optimiseur à exposition aux données égale. Il s'agit du premier candidat pour expliquer la référence forte d'INTACT. Nous testons la configuration diffusée, non la configuration rapportée par l'article.
2. **Trois graines d'entraînement.** Le test de permutation des signes au niveau des graines ne peut pas atteindre p < 0,05 ; LeWM atteint le plancher de 0,25. Le résultat LeWM est cohérent en direction, non significatif au niveau des graines. Le test au niveau des épisodes ne le remplace pas.
3. **Trente épisodes par tâche.** Le protocole publié en utilise 300 ; le nôtre en utilise 30. Cela augmente la variance de chaque estimation par tâche et affaiblit le test Reacher. Les effectifs bruts et les intervalles de Wilson sont rapportés ; l'effet macro est grand, mais les valeurs absolues sont moins précises que les chiffres publiés.
4. **Un GPU par cellule.** L'article rapporte quatre GPU. La valeur par défaut du code diffusé est aussi de quatre GPU. Nos cellules utilisent un A40, de sorte que la composition des lots en parallélisme de données et la synchronisation de la normalisation par lot entre GPU diffèrent. Nous ne pouvons pas séparer l'effet d'un seul GPU des différences de protocole entre l'article et la version diffusée.
5. **Une taille d'architecture et une époque.** Les modèles comptent 8 990 716 paramètres et une époque du code diffusé. Nous ne pouvons pas dire si le motif tient à plus grande échelle ou sur un entraînement plus long. Le résultat de taux d'effondrement de l'article utilise dix graines et un diagnostic différent ; nous ne l'avons pas reproduit.
6. **Un banc d'essai et un régularisateur de demande.** L'ensemble des quatre tâches est le banc d'essai principal publié ; notre bras SADL utilise le SIGReg gaussien diffusé avec un poids de 0,015, et non le poids de 0,03 rapporté par l'article. Les plages publiées après une époque couvrent différents régularisateurs de demande ; nous ne savons pas si le résultat LeWM est propre à SIGReg ou au poids.
7. **Couverture des planificateurs.** Nous avons utilisé Direct pour INTACT et CEM pour LeWM, les planificateurs publiés. Nous n'avons pas mené Guarded A et nous n'avons pas évalué INTACT avec CEM ni LeWM avec Direct. Le planificateur fait partie du traitement ; le résultat nul pourrait être propre au planificateur.
8. **Environnement d'évaluation.** Cube et Reacher ont été évalués avec OSMesa parce qu'EGL se bloquait. Le moteur de rendu est logiciel ; la métrique et les planificateurs sont inchangés, mais l'environnement n'est pas celui de l'article.
9. **Pas de preuve TI-JEPA à quatre tâches ni de preuve sur modèle jouet.** TI-JEPA n'a pas de cellule officielle à quatre tâches ; le modèle jouet est un projet distinct. Ni l'un ni l'autre ne constitue une preuve pour ou contre l'affirmation à quatre tâches.
10. **Pas de médiation causale.** Les diagnostics de capacité sont un instantané final et ne sont pas manipulés. L'explication par la marge de progression est une interprétation, non un mécanisme causal identifié.
11. **Pas de correction pour comparaisons multiples dans le tableau par tâche.** Les tests macro sont principaux ; les tests par tâche sont exploratoires. Le résultat Reacher n'est pas significatif, et nous ne prétendons pas qu'il le soit.
12. **Artefacts privés.** Le dépôt de réplication est privé au moment de la rédaction. L'article rapporte des empreintes et des effectifs ; l'auteur peut partager l'ensemble des artefacts. Les poids des quatre tâches se trouvent sur un volume, non dans un dépôt public.
13. **Portée.** Il s'agit d'une réplication de l'affirmation sur l'entraînement initial à quatre tâches dans la configuration du code diffusé, non de l'article SADL complet ni de la configuration rapportée par l'article. Elle ne dit rien sur ImageNet-100, la classification d'images, l'expérience de récupération ou les autres régularisateurs.

La plus grande limite est le décalage de protocole entre l'article et la version diffusée, qui laisse le décalage de référence d'INTACT non résolu. Sans ce décalage, le bras INTACT serait un test plus propre ; avec lui, le bras INTACT est un avertissement de reproductibilité. La deuxième limite est le nombre de graines. La troisième est le budget d'épisodes. Toutes sont corrigibles, et les corrections consistent en une exécution dans la configuration de l'article, davantage de graines et le protocole complet à 300 épisodes, non en une nouvelle méthode.

## 8. Conclusion

Nous avons mené depuis zéro l'expérience SADL conjointe à quatre tâches et sur une époque, sur douze cellules, avec le code, les données, les pertes et les planificateurs diffusés. LeWM montre le motif prédit dans la configuration du code diffusé : de 54,17 % à 72,22 %, +18,06 points de pourcentage, les quatre tâches améliorées, dont trois séparées du bruit au niveau des épisodes, avec toutes les graines positives. INTACT ne montre pas le motif dans cette configuration : la référence est déjà à 92,50 %, SADL est à 93,33 % et la différence est de 0,83 point de pourcentage. Les diagnostics de capacité du côté de l'entraînement s'améliorent dans les deux modèles, de sorte que le pont est actif et que le traitement n'est pas inerte. La différence entre les familles de modèles tient à l'existence d'une référence faible à réparer et à la capacité du planificateur à utiliser la représentation réparée.

L'affirmation sur l'entraînement initial à quatre tâches est donc soutenue directionnellement pour LeWM au niveau des épisodes dans la configuration du code diffusé, et elle n'est pas établie pour INTACT, qui reste un résultat au plafond. Le résultat LeWM n'est pas significatif au niveau des graines : avec trois graines, le test de permutation des signes bilatéral atteint p = 0,25, la plus petite valeur atteignable. L'affirmation n'est pas non plus une propriété générale de SADL qui pourrait être supposée sans la référence, la configuration du code, le nombre de graines et le budget d'épisodes. Le code diffusé et l'article diffèrent sur la taille du lot, les mises à jour de l'optimiseur, le poids SIGReg, le partage des modules et la profondeur du prédicteur ; le budget de mises à jour multiplié par quatre est le premier candidat pour expliquer la référence forte d'INTACT. La prochaine expérience appropriée est une exécution INTACT à quatre tâches dans la configuration de l'article (quatre GPU, 1 024 clips, 5 695 mises à jour, SIGReg 0,03, modules spécifiques à la tâche, 300 épisodes d'évaluation), une ablation du budget de pas et une exécution LeWM à cinq ou six graines avec un test préenregistré au niveau des graines. D'ici là, le domaine devrait citer le résultat principal de SADL avec son modèle, sa configuration et son réglage.

## Déclarations

**Note sur l'auteur.** Krummholz AI est une entreprise d'une seule personne. Dans cet article, « nous » désigne l'auteur et la capacité de calcul de l'entreprise ; « je » marque le jugement et la responsabilité de l'auteur. J'assume la responsabilité des affirmations et des erreurs qui subsistent.

**Disponibilité des données et du code.** Le code et les données officiels de SADL sont disponibles dans le dépôt SADL et dans la version Hugging Face (Sun et al., 2026a). Le protocole de réplication, la matrice, les scripts, les JSON d'évaluation, les fichiers annexes par épisode, les journaux, le résumé et les empreintes des poids sont archivés dans le dépôt de réplication et dans le lot d'artefacts associé. Les poids des quatre tâches (12 fichiers de 35 Mo chacun) sont stockés sur un volume réseau et sont disponibles auprès de l'auteur. Le dépôt est privé au moment de la rédaction ; une publication publique est prévue avec la version arXiv.

**Financement.** Ces travaux ont été financés par Krummholz AI. Le matériel a été loué auprès de RunPod.

**Conflits d'intérêts.** L'auteur est le fondateur de Krummholz AI. L'auteur n'a aucun intérêt financier dans SADL, LeWM, INTACT ni dans les établissements des auteurs de SADL.

**Contributions de l'auteur.** Hayven Jackson a conçu la réplication, dirigé le déroulement des expériences, vérifié l'analyse et révisé le manuscrit.

**Recours à l'assistance par IA.** J'ai utilisé un assistant de programmation et de rédaction fondé sur l'IA pour l'orchestration des expériences, le calcul statistique, la préparation des figures et une première ébauche. J'ai examiné l'analyse et j'assume la responsabilité de toutes les affirmations.

**Remerciements.** Nous remercions les auteurs de SADL, de LeWM et d'INTACT d'avoir rendu publics le code, les données et les points de contrôle. [Remerciements à compléter.]

**Statut de l'ébauche.** Il s'agit d'une ébauche datée du 17 décembre 2026. Elle n'a pas été évaluée par les pairs. Les commentaires et corrections sont bienvenus.

## Références

Agarwal, R., Schwarzer, M., Castro, P. S., Courville, A. C., & Bellemare, M. G. (2021). Deep reinforcement learning at the edge of the statistical precipice. In Advances in Neural Information Processing Systems 34.

Assran, M., Duval, Q., Misra, I., Bojanowski, P., Vincent, P., Rabbat, M., LeCun, Y., & Ballas, N. (2023). Self-supervised learning from images with a joint-embedding predictive architecture. In Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR), 15619 à 15629.

Assran, M., Bardes, A., Fan, D., Garrido, Q., Howes, R., Komeili, M., Muckley, M., et al. (2025). V-JEPA 2: Self-supervised video models enable understanding, prediction and planning. arXiv:2506.09985.

Balestriero, R., & LeCun, Y. (2025). LeJEPA: Provable and scalable self-supervised learning without the heuristics. arXiv:2511.08544.

Bardes, A., Ponce, J., & LeCun, Y. (2022). VICReg: Variance-invariance-covariance regularization for self-supervised learning. In International Conference on Learning Representations (ICLR).

Bardes, A., Garrido, Q., Ponce, J., Chen, X., Rabbat, M., LeCun, Y., Assran, M., & Ballas, N. (2024). Revisiting feature prediction for learning visual representations from video. Transactions on Machine Learning Research, 2024. arXiv:2404.08471.

Chen, T., Kornblith, S., Norouzi, M., & Hinton, G. (2020). A simple framework for contrastive learning of visual representations. In International Conference on Machine Learning (ICML).

Colas, C., Sigaud, O., & Oudeyer, P.-Y. (2019). How many random seeds? Statistical power analysis in deep reinforcement learning experiments. arXiv:1806.08295.

Efron, B. (1979). Bootstrap methods: Another look at the jackknife. Annals of Statistics, 7(1), 1 à 26.

Epps, T. W., & Pulley, L. B. (1983). A test for normality based on the empirical characteristic function. Biometrika, 70(3), 723 à 726.

Gretton, A., Borgwardt, K. M., Rasch, M. J., Schölkopf, B., & Smola, A. (2012). A kernel two-sample test. Journal of Machine Learning Research, 13, 723 à 773.

Grill, J.-B., Strub, F., Altché, F., Tallec, C., Richemond, P. H., Buchatskaya, E., Doersch, C., Avila Pires, B., Guo, Z., Gheshlaghi Azar, M., Piot, B., Kavukcuoglu, K., Munos, R., & Valko, M. (2020). Bootstrap your own latent: A new approach to self-supervised learning. In Advances in Neural Information Processing Systems 33.

Hardoon, D. R., Szedmak, S., & Shawe-Taylor, J. (2004). Canonical correlation analysis: An overview with application to learning methods. Neural Computation, 16(12), 2639 à 2664.

Hoerl, A. E., & Kennard, R. W. (1970). Ridge regression: Biased estimation for nonorthogonal problems. Technometrics, 12(1), 55 à 67.

Henderson, P., Islam, R., Bachman, P., Pineau, J., Precup, D., & Meger, D. (2018). Deep reinforcement learning that matters. In Proceedings of the AAAI Conference on Artificial Intelligence.

Hotelling, H. (1936). Relations between two sets of variates. Biometrika, 28(3/4), 321 à 377.

Jackson, H. (2026a). Stage 2b: matched SADL continuation from historical INTACT and LeWM checkpoints. Krummholz AI technical report, unpublished.

Jackson, H. (2026b). Stage 3: from-scratch single-task INTACT/LeWM, toy tuning, and TI-JEPA exploratory. Krummholz AI technical report, unpublished.

LeCun, Y. (2022). A path towards autonomous machine intelligence. Version 0.9.2. OpenReview.

Maes, L., Le Lidec, Q., Scieur, D., LeCun, Y., & Balestriero, R. (2026). LeWorldModel: Stable end-to-end joint-embedding predictive architecture from pixels. In Advances in Neural Information Processing Systems 39 (NeurIPS), 2026. arXiv:2603.19312.

McNemar, Q. (1947). Note on the sampling error of the difference between correlated proportions or percentages. Psychometrika, 12(2), 153 à 157.

Nosek, B. A., Ebersole, C. R., DeHaven, A. C., & Mellor, D. T. (2018). The preregistration revolution. Proceedings of the National Academy of Sciences, 115(11), 2600 à 2606.

Open Science Collaboration. (2015). Estimating the reproducibility of psychological science. Science, 349(6251), aac4716.

Pineau, J., Vincent-Lamarre, P., Sinha, K., Larivière, V., Beygelzimer, A., d'Alché-Buc, F., Fox, E., & Larochelle, H. (2021). Improving reproducibility in machine learning research: A report from the NeurIPS 2019 reproducibility program. Journal of Machine Learning Research, 22(164), 1 à 20.

Raff, E. (2019). A step toward quantifying independently reproducible machine learning research. In Advances in Neural Information Processing Systems 32 (NeurIPS), 5485 à 5495.

Simmons, J. P., Nelson, L. D., & Simonsohn, U. (2011). False-positive psychology: Undisclosed flexibility in data collection and analysis allows presenting anything as significant. Psychological Science, 22(11), 1359 à 1366.

Sun, J., Feng, Y., Liu, M., Xu, H., Ye, L., Han, Z., Bai, H., Zhang, Y., Zhao, H., & Zhang, G. (2026a). SADL: On the demand-supply geometry of representation collapse. arXiv:2611.21596.

Sun, J., Geng, Q., Du, J., Xu, H., Wang, Y., Liu, M., et al. (2026b). INTACT: Isomorphic intent-to-action learning for search-free world models. arXiv:2607.26056.

Tishby, N., Pereira, F. C., & Bialek, W. (1999). The information bottleneck method. In Proceedings of the 37th Annual Allerton Conference on Communication, Control and Computing.

Wilson, E. B. (1927). Probable inference, the law of succession, and statistical inference. Journal of the American Statistical Association, 22(158), 209 à 212.

Zbontar, J., Jing, L., Misra, I., LeCun, Y., & Deny, S. (2021). Barlow Twins: Self-supervised learning via redundancy reduction. In International Conference on Machine Learning (ICML).

## Annexe A. Cellules, données et artefacts

[[TABLE:Tableau A1. Les douze cellules de l'étape 4. Chaque cellule entraîne un modèle partagé sur les quatre tâches pendant une époque du code diffusé (22 782 pas d'optimisation avec un lot global de 256), puis exporte quatre têtes de tâche pour l'évaluation. La seule différence de traitement est le poids du pont lambda_SADL.]]
| Cellule | Modèle | Bras | Graine | lambda_SIG | lambda_SADL | Pas | Paramètres |
| INTACT_4T_S3072_1G | INTACT | SADL | 3072 | 0,015 | 0,010 | 22 782 | 8 990 716 |
| INTACT_4T_S3072_1G_BASE | INTACT | Référence | 3072 | 0,015 | 0,000 | 22 782 | 8 990 716 |
| INTACT_4T_S3073_1G | INTACT | SADL | 3073 | 0,015 | 0,010 | 22 782 | 8 990 716 |
| INTACT_4T_S3073_1G_BASE | INTACT | Référence | 3073 | 0,015 | 0,000 | 22 782 | 8 990 716 |
| INTACT_4T_S3074_1G | INTACT | SADL | 3074 | 0,015 | 0,010 | 22 782 | 8 990 716 |
| INTACT_4T_S3074_1G_BASE | INTACT | Référence | 3074 | 0,015 | 0,000 | 22 782 | 8 990 716 |
| LEWM_4T_S3072_1G | LeWM | SADL | 3072 | 0,015 | 0,010 | 22 782 | 8 990 716 |
| LEWM_4T_S3072_1G_BASE | LeWM | Référence | 3072 | 0,015 | 0,000 | 22 782 | 8 990 716 |
| LEWM_4T_S3073_1G | LeWM | SADL | 3073 | 0,015 | 0,010 | 22 782 | 8 990 716 |
| LEWM_4T_S3073_1G_BASE | LeWM | Référence | 3073 | 0,015 | 0,000 | 22 782 | 8 990 716 |
| LEWM_4T_S3074_1G | LeWM | SADL | 3074 | 0,015 | 0,010 | 22 782 | 8 990 716 |
| LEWM_4T_S3074_1G_BASE | LeWM | Référence | 3074 | 0,015 | 0,000 | 22 782 | 8 990 716 |

[[TABLE:Tableau A2. Données officielles des quatre tâches et empreintes SHA-256. Toutes les empreintes correspondent aux métadonnées LFS de Hugging Face pour DavidSunok/SADL au moment du téléchargement. Les tailles sont en Go décimaux.]]
| Fichier | Taille (Go) | SHA-256 |
| cube_single_expert.h5 | 101,94 | 0664d507c4ff12009010644c9ae950836f954e700c172ccf22e7423af1a55625 |
| pusht_expert_train.h5 | 46,30 | b6ebd9ac94bbe9e383f6e7a9cd92d74e9aa665ea57b758ed3717b0ee7df8d4fb |
| reacher.h5 | 98,91 | 85a7dddfa1801302abcb175a80a23bb69c78291dd977ce40d69aedcb9123da06 |
| tworoom.h5 | 12,78 | 129a36aa93ea0de488d2bcc876e396de9e3907bf66c6aae6394e542ef6a6d623 |

Les douze fichiers de poids ont des préfixes SHA-256 dans `weights_sha256.txt` : 12 entrées, une par cellule. Les 48 JSON d'évaluation et 144 fichiers annexes se trouvent dans `artifacts/evals/`. Les journaux d'évaluation se trouvent dans `artifacts/logs/`. Le résumé est `stage4_summary.json`. Le calcul d'entraînement a représenté 12 cellules sur A40, environ 12 à 14 heures par cellule, plus l'évaluation sur un H100 ; le solde RunPod à la fin était de 41,91 $. Les journaux détaillés de coûts et de temps se trouvent dans le dépôt de réplication.

L'adaptation à un seul GPU est visible dans la configuration d'exécution : world_size=1, micro_batch=256, global_batch=256, accumulation=1, un A40 par cellule. La valeur par défaut diffusée est de quatre GPU avec un micro-lot de 64 par GPU et un lot global de 256. La configuration rapportée par l'article est différente : 1 024 clips et 5 695 mises à jour par époque, SIGReg 0,03, modules de prédiction et de contrôle spécifiques à la tâche, statistiques de capacité locales à la tâche et prédicteur à six blocs. Le Tableau A3 consigne les valeurs de l'article, de la version diffusée et de l'étape 4. Le chemin d'exécution portable est sélectionné automatiquement sur l'A40 parce que le chemin FlashAttention-4 n'est pas disponible. Le reste de la configuration, y compris SIGReg, CCM, les pertes de tâche, l'optimiseur et le programme en cosinus, suit les valeurs par défaut diffusées.

[[TABLE:Tableau A3. Audit du protocole : configuration à quatre tâches rapportée par l'article, code diffusé au commit dc19e236 et exécution de l'étape 4. La version diffusée et l'article diffèrent sur plusieurs réglages ; l'étape 4 suit la version diffusée, avec un A40 et 30 épisodes d'évaluation par tâche.]]
| Élément | Article | Version diffusée | Étape 4 |
| Lot conjoint | 1 024 clips (256 par tâche) | 256 clips (64 par tâche) | 256 clips (64 par tâche) |
| Mises à jour de l'optimiseur par époque | 5 695 | 22 782 | 22 782 |
| Poids SIGReg | 0,03 | 0,015 | 0,015 |
| Poids SADL | 0,01 | 0,01 | 0,01 ; référence 0 |
| Prédicteur et acteur | spécifiques à la tâche | partagés | partagés |
| Statistiques de capacité | locales à la tâche | lot mixte global | lot mixte global |
| Profondeur du prédicteur | six blocs | cœur à deux couches | cœur à deux couches |
| Matériel | quatre GPU | quatre GPU par défaut | un A40 par cellule |
| Attention | chemins Flash et MATH | Flash ou portable | portable, sans FlashAttention-4 |
| Épisodes d'évaluation | 300 par tâche | 300 par tâche par défaut | 30 par tâche |
| Rendu de l'évaluation | EGL | EGL par défaut | OSMesa pour les 48 évaluations |

Les nombres de mises à jour 5 695 et 22 782 correspondent au même nombre approximatif de fenêtres d'entraînement (5 695 × 1 024 = 5 831 680 et 22 782 × 256 = 5 832 192, une différence de 512 fenêtres, soit environ 0,01 %). La version diffusée effectue environ quatre fois plus de mises à jour de l'optimiseur pour la même exposition aux données. Les deux réglages ne sont donc pas appariés sur les pas d'optimisation, et la différence de référence d'INTACT doit être lue en tenant compte de cet écart. La configuration rapportée par l'article reste le test propre des chiffres publiés ; notre exécution teste le code diffusé tel que publié.

## Annexe B. Détails statistiques et mise en garde sur les grappes

Les tests exacts de McNemar au niveau des épisodes sont calculés sur les 360 épisodes appariés par modèle. Pour INTACT, b = 15 et c = 18 ; la valeur p exacte bilatérale est 0,728. Pour LeWM, b = 26 et c = 91 ; la valeur p exacte bilatérale est 1,21e-9. Les effectifs par tâche se trouvent dans le Tableau 2. Le macro est la moyenne des quatre taux par tâche, ce qui équivaut à la moyenne des 360 résultats d'épisode parce que les cellules par tâche sont équilibrées (90 épisodes par tâche). Le macro par graine est la moyenne des quatre taux par tâche pour cette graine. Le test de permutation des signes au niveau des graines utilise les trois différences macro appariées ; la moyenne observée pour LeWM est de +18,06 et les trois différences sont positives, de sorte que 2 des 8 motifs de signes sont au moins aussi extrêmes en valeur absolue (p = 0,25). La moyenne d'INTACT est de +0,83, avec deux différences de signes opposés et une nulle ; la valeur p bilatérale du test de permutation des signes est de 1,00.

L'amorçage par grappes tire trois graines avec remise 20 000 fois et enregistre la moyenne des différences appariées. Les 2,5e et 97,5e centiles sont 2,50 et 30,83 pour LeWM, et -5,83 et 8,33 pour INTACT. L'intervalle ne remplace pas un test préenregistré au niveau des graines ; avec trois grappes, il ne peut être qu'une vérification de sensibilité. Les intervalles de Wilson utilisent z = 1,95996 et traitent les 360 épisodes comme indépendants. Ils sont rapportés parce que les effectifs bruts sont plus utiles qu'un seul pourcentage. Les quatre tests par tâche ne sont pas ajustés et sont exploratoires. Aucune correction ne change la conclusion macro : le test macro de LeWM a p = 1,21e-9 et le test macro d'INTACT a p = 0,728 avant toute correction.

Un lecteur pourrait se demander pourquoi le résultat LeWM au niveau des graines n'est pas rapporté comme p = 0,25 dans le résumé ; le résumé rapporte pourtant bien cette valeur. Nous énonçons séparément la valeur p au niveau des épisodes et la valeur p au niveau des graines. La valeur p au niveau des épisodes est un test valide de la probabilité de succès conditionnelle étant donné les trois modèles entraînés, si les épisodes sont indépendants. La valeur p au niveau des graines est le test de la réplication entre exécutions d'entraînement. Les deux sont utiles ; elles répondent à des questions différentes. L'affirmation de l'article porte sur des exécutions d'entraînement, de sorte que le test au niveau des graines est celui qui devrait être préenregistré dans une étude confirmatoire. La présente étude rapporte les deux pour que les lecteurs puissent peser les preuves eux-mêmes.

## Annexe C. Valeurs par graine et par tâche

[[TABLE:Tableau C1. Succès d'INTACT par graine et par tâche (%). Chaque cellule correspond à 10 épisodes par graine d'évaluation, regroupés sur les trois graines d'évaluation (30 épisodes).]]
| Graine | Bras | PushT | Cube | Reacher | TwoRoom | Macro |
| 3072 | Référence | 86,67 | 100,00 | 86,67 | 100,00 | 93,33 |
| 3072 | SADL | 86,67 | 100,00 | 86,67 | 100,00 | 93,33 |
| 3073 | Référence | 80,00 | 100,00 | 70,00 | 96,67 | 86,67 |
| 3073 | SADL | 93,33 | 100,00 | 86,67 | 100,00 | 95,00 |
| 3074 | Référence | 90,00 | 100,00 | 100,00 | 100,00 | 97,50 |
| 3074 | SADL | 86,67 | 100,00 | 80,00 | 100,00 | 91,67 |

[[TABLE:Tableau C2. Succès de LeWM par graine et par tâche (%). Chaque cellule correspond à 10 épisodes par graine d'évaluation, regroupés sur les trois graines d'évaluation (30 épisodes).]]
| Graine | Bras | PushT | Cube | Reacher | TwoRoom | Macro |
| 3072 | Référence | 60,00 | 40,00 | 46,67 | 96,67 | 60,83 |
| 3072 | SADL | 56,67 | 56,67 | 40,00 | 100,00 | 63,33 |
| 3073 | Référence | 70,00 | 46,67 | 33,33 | 53,33 | 50,83 |
| 3073 | SADL | 80,00 | 66,67 | 83,33 | 96,67 | 81,67 |
| 3074 | Référence | 26,67 | 36,67 | 50,00 | 90,00 | 50,83 |
| 3074 | SADL | 90,00 | 66,67 | 36,67 | 93,33 | 71,67 |

Le tableau par graine montre l'hétérogénéité derrière les moyennes. La graine 3072 de LeWM est presque stable (+2,50), avec PushT et Reacher légèrement plus bas et Cube et TwoRoom plus hauts. La graine 3073 est la plus forte (+30,83), avec toutes les tâches en hausse. La graine 3074 présente de gains importants sur PushT et Cube, une perte sur Reacher et un petit gain sur TwoRoom. La tâche Reacher est la moins cohérente entre les graines. La graine 3072 d'INTACT est identique dans les deux bras ; la graine 3073 favorise SADL sur PushT, Reacher et TwoRoom et donne l'égalité sur Cube ; la graine 3074 est identique sur Cube et TwoRoom et perd sur PushT et Reacher. Ce motif ne soutient pas un petit effet positif d'INTACT.

## Annexe D. Liste de contrôle pour la reproduction

1. Cloner le dépôt SADL au commit dc19e23622091251d84ce31cf69b6f8c9e5c493c et installer les dépendances pour le chemin A40.
2. Télécharger les quatre fichiers HDF5 et vérifier les empreintes du Tableau A2.
3. Construire la matrice de l'étape 4 avec les douze cellules du Tableau A1. Les cellules de référence fixent le poids du pont à 0 ; les cellules SADL le fixent à 0,01.
4. Entraîner chaque cellule pendant une époque (22 782 pas) avec un A40, world_size=1, micro_batch=256, global_batch=256. Les cellules de référence et SADL doivent utiliser la même graine et le même ordre de données.
5. Évaluer chaque tâche avec evaluate.py : Direct pour INTACT, CEM pour LeWM, graines 0, 1 et 42, 10 épisodes par graine. Utiliser MUJOCO_GL=osmesa si EGL se bloque sur Cube ou Reacher.
6. Agréger les 48 JSON et les 144 fichiers annexes avec le script d'analyse. Confirmer le macro, les tests appariés et les valeurs par graine des Tableaux 1 à 4 et C1 à C2.
7. Vérifier les 12 empreintes de poids et les empreintes des données. Rapporter le niveau de la référence, le nombre de graines, le budget d'épisodes et la configuration dans toute citation du résultat.

Le dépôt de réplication est privé au moment de la rédaction. L'auteur partagera l'ensemble des artefacts avec les chercheurs qui en feront la demande et prévoit une publication publique avec la version arXiv.
