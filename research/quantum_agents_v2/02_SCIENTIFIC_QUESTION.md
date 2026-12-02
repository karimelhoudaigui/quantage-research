# Question scientifique et hypothèses concurrentes

## Question soumise à décision

Sur des candidats Rydberg produits par le toolkit Pasqal, à contrat explicite fourni, la vérification indépendante de la spécification, des commandes Pulser effectives et de l'observable réduit-elle la proportion de **programmes infidèles acceptés par demande** tout en conservant une couverture correcte utile, et à quel coût ?

L'unité est une demande et son candidat initial, avec les mêmes octets et les mêmes informations opérationnelles dans chaque bras. La comparaison principale est appariée : contrôles natifs complets vs contrôles natifs suivis du vérificateur. Le gain de filtrage est structurellement non négatif lorsque le bras ajouté ne peut qu'opposer un veto. L'intérêt empirique est l'ampleur du gain **avec** une limite de perte de couverture correcte et un plancher de service positif. Le rendement de la réparation et l'étude de pipelines complets auront leurs propres protocoles.

- **H_A** : la baisse de `E/N` dépasse un effet utile avec perte de `C/N` bornée, couverture correcte minimale atteinte et coûts documentés.
- **H_B** : le gain est en deçà du seuil d'usage ou le service correct diminue trop. Une information insuffisante donnera une conclusion indéterminée, distincte de ces hypothèses. Une stratégie de refus systématique échoue au plancher.
- Un compilateur déterministe peut déjà satisfaire le contrat fourni. Si son domaine couvre l'usage et son coût est moindre, la valeur d'un pipeline agentique sur ce domaine reste à établir. La question de l'audit de candidats externes peut subsister si de tels candidats sont effectivement utilisés.

Dalyac et al. rapportent déjà la chaîne jusqu'au QPU et des erreurs d'observable et de correspondance spatiale détectées en revue. C13 montre que Pulser peut modifier une durée et accepter un registre sans layout dans le chemin local. Ces cas motivent les contrôles. Les scores d'efficacité et la nouveauté restent ouverts. [Étude Pasqal, § III](https://arxiv.org/html/2607.25834v1#S3) · [C13](../../runs/20261113-c13-sdk-rydberg/summary.md) · [Antériorités](01_LITERATURE_AND_NOVELTY.md).

L'effet candidat, la couverture et l'incertitude sont spécifiés dans le [protocole proposé](09_EXPERIMENT_PROTOCOL.md). La question et le choix du critère primaire requièrent une décision humaine avant le prototype. Les seuils, la population et l'effectif sont fixés séparément avant l'évaluation.
