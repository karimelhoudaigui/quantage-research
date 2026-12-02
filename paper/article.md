# Contre-exemples pour réviser des formulations d'optimisation binaires

## Résumé

Un modèle de langage peut produire une formulation qui respecte le format demandé tout en décrivant un autre problème. Nous étudions une procédure de révision qui lui fournit des contre-exemples exacts pour corriger ce type d'erreur. Sur vingt problèmes synthétiques de sélection binaire, nous comparons, à partir de la même proposition initiale, une révision guidée par un vérificateur et une auto-révision générique. La fidélité exige l'accord avec une référence annotée sur les décisions faisables et sur les valeurs de l'objectif. Sur 20 cas, la révision guidée donne 13 formulations fidèles contre 12 pour l'auto-révision. Le gain de 1 cas reste en deçà du seuil fixé à 4. La génération directe à deux candidats en donne 15. Lors de la révision guidée, le modèle a ajouté une contrainte manquante et rendu infidèle une autre proposition, initialement correcte. Ce résultat porte sur un modèle et un corpus de convenance.

## Introduction

Pour résoudre une demande de sélection, il faut d'abord traduire ses règles en contraintes. Un solveur peut ensuite trouver la meilleure solution du modèle qu'il reçoit. Si, par exemple, une taille minimale de sélection a été omise, la meilleure solution de ce modèle peut violer la demande. L'évaluation doit donc porter sur la formulation elle-même.

Des systèmes tels qu'OptiMUS construisent et révisent des modèles d'optimisation à partir de descriptions textuelles [1]. La synthèse de programmes guidée par contre-exemples fournit un précédent pour la boucle proposition, vérification et révision [2]. Dans notre étude, un vérificateur déterministe produit les contre-exemples, puis un modèle de langage propose une révision complète. La procédure de génération stochastique peut ignorer le témoin ou altérer d'autres parties du modèle.

Nous posons une question précise. **À budget d'appels comparable, une révision guidée par un vérificateur produit-elle des formulations plus fidèles qu'une consigne de relecture générique ?** Le test porte sur de petites combinaisons de contraintes absentes du développement. Leur taille permet de vérifier chaque décision possible. Le cas d'une contrainte corrigée et celui d'une régression décrivent ce que ce retour a permis et ce qu'il a laissé subsister.

## Méthodes

### Problèmes et référence

Chaque demande associe un texte en français ou en anglais à des données structurées. Il faut choisir des éléments de poids $w_i$ et de coût $c_i$. La variable $x_i$ vaut 1 quand l'élément $i$ est retenu. La référence maximise
$$
f(x)=\sum_{i=0}^{n-1} w_i x_i,\qquad x\in\{0,1\}^n.
$$

Les exclusions d'éléments par paires figurent dans chaque problème. Le texte peut ajouter un budget, des bornes sur le nombre d'éléments, des éléments obligatoires ou interdits et des implications entre choix. Les contraintes effectivement demandées définissent l'ensemble faisable $D$. Une demande contradictoire a pour référence l'ensemble vide.

Le modèle de langage produit les variables, les coefficients de l'objectif et toutes les contraintes du candidat. Une grammaire fixe la famille de modèles et le sens de maximisation. Un compilateur traduit les expressions linéaires en coefficients entiers en respectant les coefficients et les indices écrits. Une clause absente du candidat reste absente du modèle compilé.

### Fidélité sur une instance

Nous notons $\widehat D$ et $\widehat f$ l'ensemble faisable et l'objectif du candidat. Une formulation est **fidèle** si les deux égalités suivantes sont satisfaites pour toute décision binaire.
$$
\forall x\in\{0,1\}^n,\qquad
[x\in\widehat D]=[x\in D],\qquad\widehat f(x)=f(x).
$$

Les crochets valent 1 si la décision appartient à l'ensemble indiqué et 0 sinon. Le protocole compare les objectifs sur toutes les décisions, y compris les décisions infaisables. Les calculs du vérificateur sont exacts pour ces petites instances. Cette définition accepte une autre écriture du même ensemble faisable. Elle peut aussi accepter deux formulations dont les ensembles faisables sont vides pour des raisons différentes. Nous rapportons donc séparément les résultats sur les références faisables.

Le vérificateur transmet au plus trois décisions témoins par cas. Pour chaque décision retenue, il indique le désaccord de faisabilité ou l'écart de valeur de l'objectif. Le message contient des exemples concrets d'erreur et laisse au modèle le choix de la correction.

### Comparaison appariée

Les trois méthodes commencent par la même proposition. Chaque méthode dispose d'un second appel, avec la même limite de 512 jetons de sortie par appel.

**Tableau 1. Comparaison des trois procédures à deux appels.**

| Méthode | Second appel | Proposition retenue |
|---|---|---|
| Génération directe | Nouvelle proposition à partir de la demande | Priorité au format valide, puis score moyen des jetons |
| Auto-révision | Demande, première proposition et consigne générique de relecture | Seconde proposition si son format est valide, sinon première valide |
| Révision guidée | Demande, première proposition, message du vérificateur et consigne propre au guidage | Même règle que pour l'auto-révision |

Le contraste principal porte sur les procédures de révision guidée et d'auto-révision telles qu'elles sont définies ici. Les deux procédures diffèrent à la fois par leur consigne de révision et par la présence du message de vérification. Elles appliquent la même règle de sélection, y compris quand la révision est moins fidèle que la première proposition. La génération directe à deux candidats sert de comparaison secondaire. Pour départager les deux candidats de la génération directe, la règle utilise la moyenne des log-probabilités des jetons choisis, telle que rapportée par le moteur de génération. Cette règle de sélection fait partie de la comparaison. L'auto-révision générique teste un second appel de relecture. Self-Refine étudie une procédure itérative qui produit son propre retour de révision [3].

### Corpus, gel et critère de décision

Le développement utilise huit cas. Le test comprend vingt instances de quatre à sept variables, réparties en dix combinaisons de familles de contraintes, à raison de deux instances par combinaison. Les familles élémentaires étaient connues au développement. Dix textes sont en français et dix en anglais. Dix-sept références sont faisables. Un second rôle a annoté les demandes sans voir les annotations de l'auteur du corpus. L'accord a porté sur les vingt références avant la génération. La séparation concerne les entrées des deux rôles. Une annotation humaine et indépendante des modèles reste à établir.

Le même modèle de 4 milliards de paramètres, Qwen3-4B-Instruct-2507, est utilisé dans tous les bras. Les réglages, invites et règles de sélection sont fixés avant le test. Le critère principal, désigné H19 dans le protocole, exige au moins quatre cas fidèles de plus avec guidage qu'en auto-révision et au plus une régression parmi les propositions initialement fidèles. Cette règle s'applique aux vingt cas fixés. Le détail des réglages et des coûts figure dans le supplément.

## Résultats

### Fidélité des formulations

**Tableau 2. Nombre de formulations fidèles selon la procédure et la faisabilité de la référence.**

| Condition | Fidèles sur 20 | Fidèles sur 17 cas faisables | Fidèles sur 3 cas infaisables |
|---|---|---|---|
| Proposition initiale | 13 | 10 | 3 |
| Génération directe | 15 | 12 | 3 |
| Auto-révision | 12 | 9 | 3 |
| Révision guidée | 13 | 10 | 3 |

Le critère H19 échoue. La révision guidée gagne 1 cas par rapport à l'auto-révision, pour un seuil fixé à 4. Elle produit 1 régression parmi les 13 propositions initialement fidèles. Le nombre de régressions reste dans la limite prévue. Les 80 appels distincts du test ont fourni une proposition au format valide. L'accord de format permettait d'examiner les erreurs de formulation dans tous les bras. Les trois références infaisables satisfont le critère de fidélité dans les quatre conditions. La qualification des contraintes individuelles sur ces trois cas demeure indéterminée.

### Une contrainte retrouvée, une régression

Dans un cas à quatre éléments, la demande imposait d'en retenir au moins deux. La proposition initiale admettait $x=(0,0,1,0)$. Le vérificateur a signalé que cette décision satisfait le candidat alors que la référence l'exclut. La révision guidée a ajouté la contrainte
$$
x_0+x_1+x_2+x_3\geq 2.
$$
L'énumération a ensuite confirmé l'accord complet sur cette instance. Ce cas illustratif a été choisi après le test. Les six autres propositions initiales infidèles sont restées inchangées avec le guidage.

Sur une autre instance, les deux procédures de révision ont remplacé un poids correct de 46 par 48. Le vérificateur avait indiqué au bras guidé que sa proposition initiale ne présentait aucun contre-exemple. Les solutions optimales sont restées les mêmes, malgré l'écart entre les valeurs d'objectif du candidat et de la référence. Un contrôle limité à l'identité des solutions optimales aurait laissé passer cette erreur.

### Accord entre solveurs

Deux méthodes classiques, une recherche exhaustive et le solveur de programmation linéaire en nombres entiers HiGHS, ont traité les formulations initiales et finales. Elles concordent sur les 80 évaluations, dont 27 portent sur une formulation infidèle. L'accord des solveurs porte sur le modèle qui leur est transmis. Une formulation identique peut être comptée dans plusieurs conditions. Les temps et les coûts par méthode figurent dans le supplément.

## Discussion

Une correction en révision guidée est vérifiable. Le bilan tient aussi compte des régressions et des erreurs laissées inchangées. Dans ce test, le faible écart face à l'auto-révision générique et le résultat de la génération directe justifient d'évaluer séparément le choix du message, la capacité du modèle à le traduire en modification et la règle de sélection de la proposition finale. Les données actuelles décrivent une seule configuration de ces choix.

L'énumération complète donne une référence exacte sur les petites instances à condition que l'annotation soit correcte. Son coût augmente comme le nombre de décisions binaires, soit $2^n$. Les observations proviennent d'un corpus synthétique de convenance, d'un seul modèle et d'une réalisation par cas et condition, avec une graine fixée pour chaque appel. Elles décrivent le corpus étudié. Une estimation de la variabilité exigerait de nouvelles instances et des répétitions de génération. Les écarts entre langues restent descriptifs, car les mêmes instances n'ont pas été traduites et appariées. Le coût humain de préparation des références reste à mesurer.

Le point de comparaison avec les travaux existants dépend de l'objet vérifié. Opt-Verifier contrôle la structure du modèle et la validité de ses solutions [4]. SOVER vérifie, pour des reformulations linéaires mixtes mises en correspondance, l'accord des ensembles faisables et la préservation de l'ordre des valeurs de l'objectif [5]. Ici, l'égalité numérique de l'objectif sur chaque décision sert à évaluer une révision guidée après une première formulation.

La même distinction entre conformité de l'artefact et fidélité à une référence motive une application aux séquences Rydberg. Dalyac et ses coauteurs documentent des erreurs d'observable et d'association des bits aux atomes dans une chaîne agentique [6]. Nous avons qualifié séparément un prototype local de vérification des commandes Pulser et d'observables déclaratives sur des cas déterministes. L'effet du filtre sur des candidats effectivement générés et le coût de la couverture correcte restent des questions pour une étude prospective. Le supplément donne le périmètre et les résultats de la qualification.

## Conclusion

Sur les vingt problèmes étudiés, la révision guidée obtient un cas fidèle de plus que l'auto-révision générique, en deçà du seuil fixé à quatre. L'évaluation exhaustive met en évidence une réparation et une régression. Ces observations motivent la mesure conjointe des corrections et de la conservation des formulations déjà fidèles.

## Disponibilité des données et du code

Le supplément rassemble le protocole détaillé, les réglages, le cas illustratif complet et les liens vers les résultats agrégés et les traces. Le texte de l'article et ses tableaux sont reconstruits à partir d'une source versionnée et des résultats agrégés. [Supplément de reproductibilité](supplement-c19.md).

## Références

[1] A. AhmadiTeshnizi, W. Gao, H. Brunborg et al. « OptiMUS-0.3: Using Large Language Models to Model and Solve Optimization Problems at Scale ». Prépublication, 2026, version 4. [arXiv:2407.19633v4](https://arxiv.org/abs/2407.19633v4).

[2] A. Solar-Lezama, L. Tancau, R. Bodik, V. Saraswat et S. Seshia. « Combinatorial Sketching for Finite Programs ». ASPLOS, 2006. [Texte de l'article](https://people.csail.mit.edu/asolar/papers/Solar-LezamaTBSS06.pdf).

[3] A. Madaan, N. Tandon, P. Gupta et al. « Self-Refine: Iterative Refinement with Self-Feedback ». Advances in Neural Information Processing Systems 36, 2023. [Actes de NeurIPS](https://proceedings.neurips.cc/paper_files/paper/2023/hash/91edff07232fb1b55a505a9e9f6c0ff3-Abstract-Conference.html).

[4] H. Liu, J. Wang, B. Niu et al. « Opt-Verifier: Unleashing the Power of LLMs for Optimization Modeling via Dual-Side Verification ». ICML, 2026. [Actes de l'ICML](https://proceedings.mlr.press/v306/liu26el.html).

[5] S. Bhattacharyya et M. Baranwal. « SOVER: Formal Certification of Optimization Reformulations via LLM-Assisted SMT Verification ». Findings of EMNLP, 2026, p. 40213–40230. [Actes de la conférence](https://aclanthology.org/2026.findings-emnlp.1886/).

[6] C. Dalyac, A. Dauphin, L. Henriet et C. Jurczak. « Lowering the implementation barrier of neutral-atom quantum computing with agentic workflows ». Prépublication, 2026, version 1. [arXiv:2607.25834v1](https://arxiv.org/abs/2607.25834v1).
