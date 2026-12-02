# Supplément de reproductibilité de l'étude C19

Ce supplément accompagne [Contre-exemples pour réviser des formulations d'optimisation binaires](article.md). Il rassemble les réglages, les diagnostics secondaires et les sources des résultats. L'expérience principale est le test C19 sur vingt problèmes binaires.

## S1. Définition des problèmes et du critère

Pour les paires incompatibles `E`, les éléments obligatoires `M`, les éléments interdits `Z` et les implications `I`, une instance applique les contraintes indiquées par la demande. Les bornes minimale et maximale sur le nombre d'éléments sont optionnelles et peuvent être spécifiées séparément.

$$
\begin{aligned}
x_i+x_j &\leq 1 && ((i,j)\in E),\qquad
\sum_i c_i x_i \leq B && (\text{budget}),\\
L &\leq \sum_i x_i\leq U && (\text{bornes de cardinalité}),\\
x_i &=1 && (i\in M),\qquad x_i=0 && (i\in Z),\\
x_i-x_j &\leq 0 && ((i,j)\in I).
\end{aligned}
$$

Le candidat produit les champs `formulation`, `variables`, `sense`, `objective` et `constraints`. La grammaire fixe `binary_ilp` et `max`. Le compilateur restreint les expressions aux entiers, variables, additions, soustractions et multiplications par une constante. La compilation laisse les clauses manquantes en l'état. Le vérificateur compare le modèle compilé à la référence par énumération exacte de toutes les décisions binaires.

Le score principal exige l'égalité de l'ensemble faisable et de la valeur de l'objectif sur chaque décision binaire. L'équivalence d'optimisation, mesurée séparément, exige l'égalité de l'ensemble faisable et de l'ensemble complet des solutions optimales. L'ensemble des solutions optimales d'une référence infaisable est vide. Une proposition est déclarée utilisable pour la demande si elle est fidèle et que les deux solveurs concordent sur le candidat, y compris sur le statut d'infaisabilité.

La référence complète demeure dans le processus de vérification. La révision guidée reçoit une consigne propre qui demande de vérifier la demande entière, ainsi qu'un message dérivé de la référence avec au plus trois décisions témoins dans l'ordre lexicographique. Pour chaque décision, le témoin de faisabilité a priorité sur un témoin d'objectif. Cette séparation concerne les entrées de l'inférence. Le protocole ne prévoit pas de confinement du système d'exploitation autour des annotations.

## S2. Gel du corpus et budget

Les six familles optionnelles sont le budget (B), les cardinalités minimale (L) et maximale (U), les obligations (M), les interdictions (F) et les implications (I). Les huit signatures de développement sont B, L, U, M, F, I, BI et LM. Les dix signatures de test sont BFILM, BFIM, BFIMU, BFIU, FILM, FILMU, FILU, FIMU, FLMU et ILMU. Elles sont inédites au regard des labels C15 et C16. Elles regroupent des primitives déjà expliquées dans les instructions.

Cinq cas ont chacune des tailles quatre, cinq, six et sept. Les graphes étiquetés sont distincts dans le test et par rapport aux historiques C15 et C16 consultés pour le gel. L'unicité à isomorphisme près n'a pas été établie. Les textes en français et en anglais correspondent à des instances différentes. L'annotation par lecture des entrées publiques a obtenu un accord de 20/20 avec l'auteur avant la génération. En développement, deux réponses ont été obtenues sous une grammaire de chaînes libres et six sous la grammaire linéaire. Sur ces huit réponses, sept ont un schéma valide et cinq sont fidèles.

Chaque bras disposait de deux appels par cas, avec au plus 512 jetons de sortie par appel et une fenêtre de contexte de 4096 jetons. La réserve d'entrée était de 3583 jetons avec la sortie maximale. L'appel initial est partagé. Chaque second appel utilise la graine initiale décalée de 1. La graine initiale est dérivée du SHA-256 de l'identifiant du cas. Les réponses et leurs paramètres sont conservés dans les manifestes des phases.

Pour la génération directe, le départage utilise la moyenne des log-probabilités rapportées pour les jetons effectivement traités, fin de séquence comprise. Les traitements de la grammaire peuvent modifier la normalisation. À égalité, la première proposition est conservée. Si les deux propositions sont invalides, le choix reste invalide. Pour l'auto-révision et le guidage, une seconde proposition valide remplace la première. Si seule la première est valide, elle est conservée. Si les deux sont invalides, la seconde est conservée comme sortie invalide.

### Identité des artefacts

| Élément | Valeur enregistrée |
|---|---|
| Modèle de base | Qwen3-4B-Instruct-2507, mode sans raisonnement explicite |
| Conversion distribuée | bartowski Q4_K_M, conversion utilisée telle que publiée |
| Révision de la conversion | `ae44f08e1392f39c0e474af10c3ff8355c8b6688` |
| SHA-256 du fichier de poids | `2fde00ce69dd4899c70d020845e2638353015bba0fdf161b3eb965f2bca4464e` |
| Moteur d'inférence | llama.cpp, version b12359 |
| Commit du moteur | `b1b770d90d94cad9e9ea5b993bdbc383a522fb28` |
| Plateforme observée | Apple M2, Metal MTL0, quatre threads CPU |
| Échantillonnage | Température 0,7, top-p 0,8, top-k 20 |
| Limites | 1800 s par phase et 180 s par réponse |

Les journaux documentent les couches placées sur Metal et un tampon Metal non vide. La part de calcul exclusivement effectuée sur le GPU n'est pas mesurée. La conversion des poids n'a pas été reproduite. [Carte du modèle](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507) · [Conversion](https://huggingface.co/bartowski/Qwen_Qwen3-4B-Instruct-2507-GGUF) · [Version du moteur](https://github.com/ggml-org/llama.cpp/releases/tag/b12359).

## S3. Diagnostics et exemple complet

| Méthode | Fidélité stricte sur 20 | Équiv. d'optimisation sur 20 | Utilisable sur 20 |
|---|---:|---:|---:|
| Initiale | 13 | 13 | 13 |
| Directe, deux candidats | 15 | 15 | 15 |
| Auto-révision | 12 | 13 | 12 |
| Guidée | 13 | 14 | 13 |

Les résultats appariés de l'auto-révision et de la révision guidée comprennent douze cas fidèles dans les deux bras, un cas fidèle avec guidage seul et sept cas infidèles dans les deux bras. Les références infaisables passent le critère de fidélité dans les quatre conditions. Les dix textes français donnent 9, 7 et 8 formulations fidèles, respectivement pour la génération directe, l'auto-révision et le guidage. Les dix textes anglais donnent 6, 5 et 5. Les groupes diffèrent par leurs instances.

Les écarts de faisabilité portent sur 17, 9, 17 et 16 décisions, respectivement pour l'initiale, la directe, l'auto-révision et la guidée, sur 1200 décisions comparées par méthode. Les écarts d'objectif correspondants sont 0, 0, 64 et 64. Les sept formulations initiales infidèles comprennent deux budgets omis, une implication omise, une implication appliquée au mauvais indice, une cardinalité minimale omise, une maximale omise et une implication inversée accompagnée d'une exclusion ajoutée. Ces catégories sont descriptives. Sur l'instance de régression commune, le poids de 46 devient 48 dans les deux révisions. Le guidage avait reçu un message signalant l'absence de contre-exemple à la proposition initiale.

### Trace de la contrainte ajoutée

L'exemple `66f7838312e1` est le premier identifiant satisfaisant le filtre descriptif de caractérisation après le calcul des scores. La demande impose au moins deux éléments, oblige l'élément 2, interdit l'élément 3 et impose que la sélection de 0 entraîne celle de 1. Les poids sont `[24,33,24,21]`, les coûts `[38,13,29,32]` et les exclusions `[[0,3],[1,3]]`.

La proposition initiale contient `x0+x3<=1`, `x1+x3<=1`, `x2==1`, `x3==0` et `x0-x1<=0`. La révision préserve l'objectif et ces cinq contraintes et ajoute `x0+x1+x2+x3>=2`. La comparaison exhaustive juge la révision fidèle.

Le message exact enregistré est le suivant.

```json
{"kind":"counterexamples","witnesses":[{"expected_feasible":false,"kind":"feasibility","proposed_feasible":true,"x":[0,0,1,0]}]}
```

[Rapport C19](../runs/20261115-c19-instruct-repair/summary.md) · [Résultats agrégés](../runs/20261115-c19-instruct-repair/test-score-v2/metrics.json) · [Analyse des erreurs](../research/c19-observed-review.md).

## S4. Temps, solveurs et interruptions

| Périmètre | Appels | Jetons d'entrée | Jetons de sortie | Durée cumulée des réponses (s) |
|---|---:|---:|---:|---:|
| Direct, deux candidats | 40 | 27 274 | 4 667 | 371,18 |
| Auto-révision | 40 | 30 325 | 4 582 | 373,77 |
| Guidée | 40 | 31 438 | 4 593 | 382,08 |
| Appels distincts effectivement exécutés | 80 | 61 763 | 9 260 | 748,06 |

Les lignes par méthode réattribuent les premiers appels partagés. Les temps de réponse englobent la requête et le traitement serveur, hors chargement. Les cinq processus d'inférence totalisent 907,255 s, dont 102,438 s de chargement, et 241,568 s de CPU client et serveur. Ces coûts excluent le CPU du nettoyage parent. L'énergie GPU et le coût complet de l'annotation, du développement et de la session restent inconnus.

Les 80 profils candidats déclenchent 160 résolutions, une par recherche exhaustive DFS et une par HiGHS via SciPy 1.13.1. La limite de deux secondes s'applique à HiGHS. La validation entière recontrôle les solutions arrondies. Les 80 profils concordent. Les mêmes formulations peuvent apparaître dans plusieurs bras. Le choix du plus rapide est effectué après les deux résolutions. Les choix observés sont 71 pour DFS et 9 pour HiGHS, pour 1,221463 s de profilage total et 0,012508 s au titre des seuls temps sélectionnés. Les imports différés de NumPy et SciPy sont comptés dans le premier profil. Ce contraste n'évalue pas une politique prédictive. Pour le problème général de sélection d'algorithmes, voir [SATzilla](https://doi.org/10.1613/jair.2490).

Un premier lancement s'est arrêté avant toute inférence faute d'espace disque. L'auto-révision a ensuite été interrompue après treize réponses puis poursuivie pour les sept cas jamais appelés. Les sources et graines sont inchangées. Le contrôle final retrouve vingt paires HTTP distinctes pour le bras. Les 80 réponses attendues de C19 ont été mesurées, sans imputation.

## S5. Expériences distinctes et périmètre Rydberg

Les cycles C11 et C15 à C18 motivent le choix du protocole. C11 a réduit les mauvaises acceptations de 44 à 12 mais aussi les bonnes de 55 à 23. Le critère de rétention n'a pas été atteint. C15 a conservé seize réponses de développement, aucune fidèle, et un test interrompu après une réponse. C16 a conservé 63 réponses sur 64 tentatives. Le guidage restait inférieur à son seuil, même en créditant l'observation inconnue. C17 et C18 ont exposé respectivement des formulations non fidèles malgré le schéma et des sorties sans réponse finale admissible. C14 a conservé 31 observations absentes à la suite de contraintes numériques et de ressources. Ces cycles ne constituent pas une ablation des choix de C19. [État et historique](../research/state.md).

Le cycle C27 illustre une seconde révision sur un cas déjà exploré. Le calcul exact des seize affectations retrouve un désaccord avant le dernier patch et aucun après. DFS et HiGHS concordent sur l'optimum 78. Les durées, jetons et conditions locales concernent un seul appel. C28 est un test de viabilité séparé sur un cas de développement. Une requête de 740 jetons a expiré après 180 s sans réponse complète. Le nombre de jetons générés mais non transmis reste inconnu. Le corpus C23 est resté hors de ces exécutions. [Vérification C27](../runs/20261117-c27-quantized-kv-v2/verification.json) · [Rapport C28](../runs/20261118-c28-c23-config-probe/summary.md).

Les expériences idéales C12 et C13 portent respectivement sur 486 évaluations photoniques et 162 séquences Pulser à deux atomes. En C13, l'écart de probabilité maximal entre l'oracle et le simulateur SDK est de $4,73\times 10^{-4}$, sous le seuil fixé de 0,005. Une commande de 101 ns est arrondie à 104 ns. La construction locale accepte aussi un registre sans disposition physique spécifiée alors que l'exécution backend impose des conditions distinctes. [C12](../runs/20261113-c12-sdk-photon/summary.md) · [C13](../runs/20261113-c13-sdk-rydberg/summary.md).

Le cadrage Rydberg P2-RYD-00 a constaté l'antériorité des workflows d'atomes neutres. Après le dossier et les revues de P2-RYD-01, la reprise humaine a autorisé P2-RYD-02 comme qualification locale. Le prototype Pulser 1.9.0 vérifie les commandes idéales et une observable déclarative sur 1 à 4 atomes. Les 18 cas déterministes donnent les verdicts prévus, dont 6 acceptations, 8 rejets et 4 abstentions. Une révision déclarative de l'observable a repassé tous les contrôles. Sur les cas acceptés, l'écart de probabilité maximal entre deux calculs idéaux est de $1,33\times 10^{-15}$. Une comparaison distincte de l'émulation QuTiP à deux témoins analytiques donne des écarts absolus de population de $2,78\times 10^{-6}$ et $4,35\times 10^{-6}$. La borne entière compilée dans Lean concerne le numérateur de l'estimateur de densité sous hypothèses sur les comptages. Le pilote comparatif du toolkit reste à conduire et requiert un chemin d'observation commun, un export inspectable et des annotations indépendantes. [Blocage initial](../runs/20261119-p2-rydberg-gate/summary.md) · [Qualification](../runs/20261130-p2-ryd-02-prototype/summary.md) · [Protocole prospectif](../research/quantum_agents_v2/09_EXPERIMENT_PROTOCOL.md).

L'optimisation C19 est classique. Le passage à des interactions physiques sur atomes neutres exigerait un encodage, des pénalités et un dispositif compatibles avec les contraintes étudiées. Les validations logicielles ci-dessus portent sur des modèles et versions identifiés, sans soumission à un processeur quantique.

## S6. Traces et reconstruction

| Ressource | Contenu |
|---|---|
| [Protocole de test C19](../runs/20261115-c19-instruct-repair/protocol-test.md) | Question, budget, critère H19 et comparaison figée |
| [Rapport C19](../runs/20261115-c19-instruct-repair/summary.md) | Déroulement, mesures et restrictions |
| [Demandes du test C19](../runs/20261115-c19-instruct-repair/test_cases.json) | Demande et données du cas illustratif, indexées par identifiant |
| [Réponses guidées C19](../runs/20261115-c19-instruct-repair/test-guided-v2/driver/raw.jsonl) | Trace du retour et sortie brute du bras guidé |
| [Métriques C19](../runs/20261115-c19-instruct-repair/test-score-v2/metrics.json) | Comptes et coûts agrégés utilisés pour reconstruire le manuscrit |
| [Audit final C19](../research/c19-observed-review.md) | Portée des recalculs et interprétation |
| [Dossier de qualification Rydberg](../runs/20261130-p2-ryd-02-prototype/summary.md) | Versions, diagnostic, manifeste, revue et preuve Lean |
| [Source du manuscrit](template-c19.md) | Texte de référence et emplacements des tableaux calculés |
| [Commande de rendu](../scripts/build_c19_paper.py) | Reconstruction locale du Markdown et du TeX à partir des agrégats |

Le réexamen des réponses a compté 23 506 contrôles, 80 échanges HTTP et 160 sorties solveurs. Le rôle qui a recalculé le test a aussi construit le corpus. Une autre revue a annoté les demandes à partir de leurs seules entrées publiques avant l'évaluation. L'auteur du compilateur a relu sa propre partie. Ces rôles n'établissent ni une validation humaine aveugle de l'ensemble ni une indépendance de modèle.

La reconstruction de l'article se fait par `python3 scripts/build_c19_paper.py`. Elle ne relance aucun appel, aucune simulation et ne lit que les résultats agrégés pour les chiffres du corps. Les reproductions historiques utilisent les manifestes propres à chaque phase et des destinations neuves. Pour la reprise d'auto-révision, `scripts/continue_c19_comparison.py` conserve les treize réponses initiales et les sept restantes dans l'union déjà évaluée. Les traces historiques du rendu mathématique sont conservées dans [l'archive](archive/c11-c14-corrected-before-repair.md).
