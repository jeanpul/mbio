# 1. Structure du graphe (inchangée)

## Ce que construisent `load_OBO` et `load_GOA`

Le graphe est un dictionnaire `graphmaster` :

```python
go['nodes'][id]       # attributs du nœud : 'type' ('GOTerm' ou 'GeneProduct'), 'name', 'namespace', …
go['edges'][u][v]     # attributs de l'arc u → v : 'relationship' ('is a', 'part of', 'annotation'), …
go['alt_id'][id]      # identifiant secondaire → identifiant principal
```

Les arcs sont orientés ainsi :

```
GeneProduct ──annotation──▶ GOTerm spécifique ──is a / part of──▶ GOTerm général ──▶ … ──▶ racine
  P0DTC2                    GO:0055036                            GO:0044423                 GO:0005575
                            (virion membrane)                     (virion component)         (cellular_component)
```

- Un arc **enfant → parent** pour `is a` et `part of` : on va toujours vers le terme **plus général**.
- Un arc **GeneProduct → GOTerm** pour une annotation.
- Les trois racines n'ont aucun successeur : `GO:0008150` (biological_process), `GO:0003674`
  (molecular_function) et `GO:0005575` (cellular_component).

Vocabulaire employé dans la suite :

| Terme | Sens dans le graphe | Sens biologique |
|---|---|---|
| successeurs / **ancêtres** d'un terme | nœuds atteints en suivant les arcs | termes **plus généraux** |
| prédécesseurs / **descendants** d'un terme | nœuds qui mènent à ce terme | termes **plus spécifiques** et GeneProducts annotés |

## Conséquence : on ne peut suivre les arcs que dans un sens

`go['edges'][u]` donne les **successeurs** de `u` en O(1). Les fonctions y accèdent par les accesseurs de
`graphmaster` : `neighbors(go, u)` pour la liste triée des successeurs, `edge_exists(go, u, v)` pour tester un
arc. Rien ne donne directement les **prédécesseurs** : pour savoir qui pointe vers `v`, il faut regarder les
arcs sortants de tous les nœuds.

On garde cette structure. Chaque fonction est donc écrite pour **ne suivre les arcs que dans leur sens** :

| Fonction | Direction naturelle | Comment on fait |
|---|---|---|
| `GOTerms` | GeneProduct → ses termes → leurs ancêtres | on suit les arcs (successeurs) : **facile** |
| `GeneProducts` | GOTerm → ses descendants → leurs GeneProducts (**à contre-sens**) | on part de chaque GeneProduct et on teste s'il **mène** au terme |
| `max_depth` | plus long chemin qui **arrive** à la racine | on calcule pour chaque terme le plus long chemin qui en **part** vers le haut |

Dans les deux derniers cas, on retourne le problème pour n'utiliser que les successeurs. Le prix est que
`GeneProducts` parcourt tout le graphe, même pour une requête directe (voir
[03-GeneProducts.md](03-GeneProducts.md)).

## La GO est un DAG (sans cycle)

Un terme peut avoir **plusieurs parents** : la GO n'est pas un arbre, mais un graphe orienté **acyclique**.
On s'appuie sur ces deux propriétés :

- **plusieurs parents** : un même terme peut être atteint par plusieurs chemins. Il faut mémoriser les nœuds
  déjà vus (ensemble de visités ou `memo`), sinon on refait le même travail un grand nombre de fois ;
- **pas de cycle** : une fonction récursive qui remonte d'un terme vers ses parents atteint forcément une
  racine et **se termine**. La profondeur de récursion est au plus la profondeur de l'ontologie (18), loin
  de la limite de Python (1000).
