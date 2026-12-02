# Revue séparée de l’implémentation RYD-IDEAL-1

30 novembre 2026. Audit de l’interface déclarative locale, du rejeu Pulser et de la comparaison dense. J’ai confronté les quatre modules à la spécification et exécuté des sondes de développement écrites pour cette revue, en dehors du harnais du cycle. Les cas testés discriminent les changements de phase, de temps, d’observable, de registre et de Device. La correction de la validation des durées fractionnaires a été rejouée. Le parseur décimal a révélé un cas limite supplémentaire pour les exposants extrêmes, traité séparément après le passage du harnais.

## Observations et obligations

| Obligation | Constat |
|---|---|
| L1, parseur et exécution | Artefacts JSON UTF-8 bornés, clés dupliquées et valeurs non finies refusées, opérations et formes d’onde en liste positive avant import Pulser. Les quatre modules chargent du code de confiance pour le calcul et des données JSON pour le candidat. La CLI borne le fichier source et chaque document à 256 Kio. `verify` reçoit des octets du demandeur, dont le fichier source déjà chargé, et ne rogne aucun octet avant calcul de son empreinte. |
| L2 et L4, calendrier | Le registre effectif est aligné par ID et la mesure par base. Les débuts et cibles proviennent des créneaux du sampler. Les fins sont reconstruites par la règle d’arrondi du canal 1.9.0, car les fins exposées par le sampler peuvent inclure la chute. La durée totale sans chute et les commandes échantillonnées valident séparément cette lecture. Deux pulses contigus de même commande restent deux créneaux malgré fusion des échantillons. Déclarer 127 ns puis obtenir 128 ns au rejeu entraîne un rejet contre un contrat à 128 ns. La comparaison de phase se fait modulo `2π`, avec priorité à la partie physiquement active. |
| L2, observable | Le type et les IDs du fichier d’exécution sont comparés au contrat et les octets sont empreints. Une simulation au témoin attendu peut passer numériquement alors qu’une autre observable déclarative est rejetée par L2. L’acceptation exige les deux. Ce chemin garantit la concordance dans la grammaire déclarative du prototype. Il ne fournit aucune attestation sur un callback natif, une autre chaîne de collecte ou la provenance d’un constructeur externe. |
| L3 et L6, mathématiques | La référence excite en base `(g,r)` par `Ωe^{iφ}/2`. Le chemin effectif reconstruit en base `(r,g)` avec `Ω(cos φ X−sin φ Y)/2`, ce qui produit la même excitation. Le complément bit par bit est appliqué après alignement des IDs, aux deux axes de l’opérateur, à l’état et aux probabilités. Les résidus d’opérateur couvrent les recouvrements temporels et les états finaux sont comparés à phase globale près. Les deux voies calculent la norme au fil des segments. Le test analytique ci-dessous montre que les populations seules laissent passer deux inversions conjointes que détectent l’opérateur complexe et l’état. |
| L5, Device | Le document `device` doit correspondre à la représentation JSON canonique de l’`AnalogDevice` du SDK 1.9.0. Après rejeu, l’empreinte du Device résolu est recomparée et exposée. Le Device complet d’origine et un layout local valide passent. Le nom seul et une borne radiale modifiée sont hors de la liste positive. L’empreinte correspond au SDK chargé dans l’environnement épinglé, qui constitue une dépendance de confiance. Le contrôle du registre déclaré n’établit aucun layout calibré ni possibilité de soumission. |
| L7 | Hors évaluation et marqué `NOT_APPLICABLE`. |

## Défauts et suites observées

1. **Bornes CLI, corrigées.** Une ouverture bloquante avant `fstat` empêchait de rejeter un FIFO sans écrivain. Après passage à `os.open(..., O_NONBLOCK)` et contrôle du descripteur, mon essai local a rejeté immédiatement un FIFO de test. Deux coordonnées finies au maximum de `binary64` produisent un rayon dérivé infini. Après correction de la valeur rapportée, cet exemple donne `REJECT` et le rapport passe `json.dumps(..., allow_nan=False)`.
2. **Durée contractuelle, correction rejouée.** La tolérance `1e-9` ns absorbait aussi `128.0000000005 ns` et `0.1280000000005 us` dans `128 ns`. J’ai rejoué `_segment(decode_json(...))` après passage à une conversion exacte. `128 ns` et `0.128 us` donnent `128 ns`. Les deux littéraux fractionnaires donnent `InvalidData`. La détection de l’arrondi d’un artefact SDK de 127 à 128 ns a réussi séparément.
3. **Exposants extrêmes, correction rejouée après le harnais.** Des littéraux JSON tels que `1e999999999999999999999` et `1e-999999999999999999999` déclenchaient `decimal.InvalidOperation` dans le parseur, sans verdict sérialisé. Après ajout de `DecimalException`, j’ai passé `{"value":<littéral>}` à `decode_json`, puis comme document de référence et comme déclaration à `verify` avec des entrées auxiliaires `{}`. Pour les deux signes de l’exposant, sortie brute `InvalidData, reference UNKNOWN, declaration FAIL` sur les contrôles de structure concernés.
4. **Compteurs sur entrée directe, vérifiés.** Après validation explicite par la même grammaire, la fonction d’estimation refuse un type inconnu et une paire aux IDs répétés. Sur `site_order=[mu,alpha,zeta]`, `counts={100:1,010:2,000:1}`, l’estimateur de `mu` a rendu la fraction exacte `1/4`. Ce résultat qualifie un témoin de correspondance entre IDs et bits. Toute collecte future exige son propre contrôle indépendant.

## Sondes indépendantes et données brutes

Exécution avec `/opt/homebrew/bin/python3.11` 3.11.15, Pulser 1.9.0, NumPy 2.4.4 et SciPy 1.17.1, `PYTHONPATH=/private/tmp/quantage-rydberg-190.yU8G3g7I/site`, `OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`, `PYTHONNOUSERSITE=1`, `PYTHONDONTWRITEBYTECODE=1`, `MPLBACKEND=Agg` et `MPLCONFIGDIR=/private/tmp/quantage-rydberg-190.yU8G3g7I/mpl`. Les appels utilisent les entrées numériques définies ci-dessous, `compile_sequence` sur des données de confiance pour produire les exports, puis `inspect_sequence` ou `verify` sur les octets produits. Les mutations modifient leur objet JSON avant réencodage. Aucun module candidat n’a été chargé.

```python
sites = (("zeta", 0, 0), ("alpha", 5, 0), ("mu", 2, 6))
omega = math.pi / .256
pulse = ((128, omega, 0., 0.), (128, 0., omega, 0.), (128, omega, 0., math.pi / 2))
```

Contrat et déclaration fixent l’état tout `g`, la base `ground-rydberg`, `AnalogDevice`, `C6_ang=865723.02`, l’observable `site_population` de `mu`, et les unités `ns`, `rad/us`, `rad` et `um`. Pour créer l’enveloppe du test, j’ai utilisé `p2-ryd/1`, profil `RYD-IDEAL-1`, des statuts de provenance explicites, la source `b'independent developer fixture'` et le chemin `quantage.observable/1`. Les emplacements, durées et commandes hors mutations restent identiques.

| Mutation ou témoin | Sortie brute du verdict et contrôle discriminant |
|---|---|
| Export de référence | `ACCEPT_WITHIN_SCOPE`, population `0.2346781178716666` |
| Les six permutations de la liste `sites` dans l’export | Six `ACCEPT_WITHIN_SCOPE`, populations `0.2346781178716666`, `0.23467811787166637`, `0.23467811787166676`, `0.23467811787166606`, `0.2346781178716679`, `0.23467811787166648` |
| Phase finale `−π/2` puis `π/2+2π` en deux essais | `REJECT`, `sequence.fidelity`; puis `ACCEPT_WITHIN_SCOPE`, `0.2346781178716666` |
| Observable d’exécution changée de `mu` à `alpha` | `REJECT`, `observable.execution` malgré population de référence `0.2346781178716666` |
| Tous les protocoles de pulse passés à `min-delay` | `REJECT`, `sequence.fidelity` |
| Mesure mise à `null` | `REJECT`, `sequence.fidelity` |
| Layout `[[10,0],[15,0],[20,0]]` | `REJECT`, `sdk.extraction` |
| Durées d’amplitude et désaccord du premier pulse passées à `127` | `REJECT`, `sequence.fidelity` |
| Changement de Device en `DigitalAnalogDevice` | `ABSTAIN`, `sdk.extraction` inconnu |
| Deux pulses 16 ns sans drive ni désaccord, sites `zeta=(0,0)` et `alpha=(5,0)` | `timeline=((0,16),(16,32))`, `segments=((32,0.0,0.0,0.0),)`, Device `8b18d7f54a9c70f6f235333d086e516bf56912a15033a9f4bf0ad2aee6dea538` |
| Ajout de layout `[[0,0],[5,0],[10,0],[15,0]]` à l’essai précédent | Même calendrier, `layout_present=True` |
| Limite de rayon Device remplacée par `999` dans l’essai précédent | `UnsupportedArtifact` |
| Coordonnées de `zeta` du contrat et de la déclaration mises toutes deux à `1.7976931348623157e308` | `REJECT`, `device.local=FAIL`, rapport JSON fini |

Témoin mathématique direct, sans parseur ni SDK. Appel à `compare_dynamics` avec le registre `(("zeta",0.,0.),)`, le même coefficient `865723.02` pour chaque voie, les deux premiers pulses résonants séparés d’un temps d’attente comme ci-dessous et une lecture `site_population` de `zeta`. La prédiction analytique est `(1+cos(.49−.31))/2` des deux côtés. L’inversion du désaccord et de la phase n’est visible qu’en comparant les objets complexes.

```python
reference = ((128, omega, 0., 0.), (128, 0., .31 / .128, 0.), (128, omega, 0., .49))
effective = ((128, omega, 0., 0.), (128, 0., -.31 / .128, 0.), (128, omega, 0., -.49))
```

```text
reference_observable 0.9919218463940608
effective_observable 0.99192184639406
operator_relative_error 2.0
state_error 0.15846183343247994
probability_error 7.771561172376096e-16
```

## Portée

Relecteur agent distinct des auteurs et de l’intégrateur, avec le même service de modèles et environnement de travail. J’ai écrit uniquement cette note. Les sondes ont la portée des entrées explicites ci-dessus. Les traces du harnais ont été produites avant la correction du cas `DecimalException` et sont conservées pour la révision antérieure. La vérification de cette correction couvre la régression ciblée décrite ci-dessus. Après correction, les préfixes SHA-256 des modules `rydberg_contract`, `rydberg_sdk`, `rydberg_dynamics` et `rydberg_verify` sont respectivement `4e134b34`, `190cf74f`, `063437e3` et `df0392e5`. La qualification bornée est défendable sur les entrées déclaratives vérifiées. L’effet sur des candidats naturels, la comparaison native QuTiP, le gold, les capacités QPU et les données réservées restent hors de cette revue.
