# Module `geneontology` : fonctions ajoutées

Ce dossier explique les trois fonctions complétées dans [scripts/geneontology.py](../../scripts/geneontology.py)
(voir [INSTRUCTIONS.md](../../INSTRUCTIONS.md)) : `GOTerms`, `GeneProducts` et `max_depth`.

La structure du graphe et le code de chargement fournis en TP (`load_OBO`, `parseTerm`, `load_GOA`) ne sont
**pas modifiés**. Seul l'import a été complété : `neighbors`, déjà utilisé par `GOTerms`, n'était pas importé,
`edge_exists` sert au test d'arc et `bfs` au parcours en largeur. Les fonctions n'accèdent au graphe que
par ces accesseurs de `graphmaster`.

| Fichier | Contenu |
|---|---|
| [01-modelisation.md](01-modelisation.md) | Structure du graphe, sens des arcs, conséquences sur les requêtes |
| [02-GOTerms.md](02-GOTerms.md) | GOTerms d'un GeneProduct, directs et récursifs (ancêtres) |
| [03-GeneProducts.md](03-GeneProducts.md) | GeneProducts d'un GOTerm, directs et récursifs (descendants) |
| [04-max_depth.md](04-max_depth.md) | Profondeur maximale des 3 ontologies (récursion mémoïsée) |
| [05-tests-et-remarques.md](05-tests-et-remarques.md) | Tests, résultats obtenus, pistes d'amélioration |

## Récapitulatif des complexités

Notations :
- **V**, **E** : nombre de nœuds et d'arcs du graphe complet (GOTerms + GeneProducts, arcs `is a`, `part of` et `annotation`) ;
- **V'**, **E'** : nœuds et arcs atteignables depuis le nœud de départ ;
- **d** : nombre de successeurs d'un nœud ;
- **n** : taille du résultat renvoyé (trié, d'où un O(n log n)).

| Fonction | Temps | Espace supplémentaire |
|---|---|---|
| `GOTerms(go, gp)` | O(d log d) | O(d) |
| `GOTerms(go, gp, recursive=True)` | O(V' + E' log d) | O(V') |
| `GeneProducts(go, t)` | O(V + n log n) | O(V) |
| `GeneProducts(go, t, recursive=True)` | O(V + E log d + n log n) | O(V) |
| `max_depth(go)` | O(V + E log d) | O(V) |

Le facteur `log d` vient de `neighbors`, qui trie les successeurs à chaque appel. Un GOTerm a peu de parents
(1 à 5 environ) : ce facteur est négligeable en pratique.

`GeneProducts` doit examiner tout le graphe, même en mode direct : le graphe ne stocke que les **arcs sortants**
(voir [01-modelisation.md](01-modelisation.md)).
