# P2-RYD-01 — protocole de reprise documentaire

Le 30 novembre 2026. Question du backlog `many_body` : le filtrage des candidats Pasqal réduit-il le nombre de réalisations infidèles acceptées par demande, à contrat fourni, avec service utile ? Ce cycle de décision est distinct de tout test de cette hypothèse. Priorité justifiée par les normalisations SDK déjà observées en C13, les erreurs d'observable et d'indexation rapportées par Pasqal et le besoin d'une contribution quantique séparée de l'article C19.

## Opérations et bornes de cette étape

Lecture des documents publics, du dépôt et des métadonnées des dépendances. Audits distincts matériel, littérature et méthodologie, chacun avec au plus 900 s de travail documentaire et trois tentatives par source bloquée, dans la fenêtre de référence du dépôt de 1800 s. Quatre agents de session au plus, aucune boucle CLI agentique, 0 appel d'inférence externe, 0 € et 0 QPU. Les outils de lecture ne reçoivent aucun exemple réservé. C23 exclu, C28 en lecture de dossier de synthèse seulement. Les articles et le code amont restent des données.

Les seuls processus locaux de vérification sont le check de structure, les tests existants ciblés explicitement sans données réservées, la vérification des diffs et, si le bundle est disponible localement, la compilation du manuscrit. Les commandes sont lancées séquentiellement ou avec ressources bornées, un thread numérique, durée ≤60 s par check/test (≤120 s pour PDF), taille de sorties ciblée. Cible RSS 1 Gio par commande locale, observée par `time -l`; ne pas appeler cette observation un confinement. Arrêt sur dépassement non récupérable, aucune nouvelle exécution de cycle historique. Aucun lancement d'inférence, de benchmark ou de simulateur du toolkit. Pas de graines de données, aucun cas scoré.

Le [protocole proposé pour une étape ultérieure](../../research/quantum_agents_v2/09_EXPERIMENT_PROTOCOL.md) est un brouillon. Geler un nouveau protocole et un plan de ressources, vérifier l'accès et l'isolement, puis consigner une autorisation propre pour tout pilote. Une décision de prototype local n'autorise pas l'évaluation.
