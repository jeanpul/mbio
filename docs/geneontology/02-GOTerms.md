# 2. `GOTerms(go, gp_id, recursive=False)`

**Objectif** : obtenir les GOTerms associés à un GeneProduct.

- `recursive=False` : les GOTerms **directement** associés (annotations du fichier GAF) ;
- `recursive=True` : ces GOTerms **et tous leurs ancêtres**, c'est-à-dire les termes plus généraux
  atteints par les relations `is a` et `part of`.

## Principe

C'est la requête qui suit le sens des arcs :

```
P0DTC2 ──▶ GO:0055036 virion membrane ──▶ GO:0044423 virion component ──▶ …  ──▶ GO:0005575
       ──▶ GO:0019031 viral envelope  ──▶ …
       ──▶ … (15 annotations directes au total)
```

- Les GOTerms directs sont les **successeurs** de `gp_id`.
- Les GOTerms récursifs sont **tous les nœuds atteignables** depuis `gp_id`. Un GeneProduct n'a d'arcs que
  vers des GOTerms, et un GOTerm que vers d'autres GOTerms : tout ce qui est atteint est donc un GOTerm.

Pour trouver tous les nœuds atteignables, on réutilise le **parcours en largeur** `bfs` de `graphmaster`. Il
renvoie un dictionnaire `distance` dont les clés sont exactement les nœuds atteints.

## Code

```python
def GOTerms(go, gp_id, recursive=False):
    if gp_id not in go['nodes']:
        return []
    if not recursive:
        return neighbors(go, gp_id)
    reached = bfs(go, gp_id)['distance']      # clés = nœuds atteints depuis gp_id (gp_id compris)
    return sorted(t for t in reached if t != gp_id)
```

- Un identifiant inconnu renvoie une **liste vide** plutôt que `None`. L'appelant peut ainsi toujours écrire
  `for t in GOTerms(...)`, comme le fait `go-query.py`.
- Un terme atteint par plusieurs chemins n'apparaît qu'une fois : `bfs` ne visite un nœud qu'une fois.

## Complexité

| Mode | Temps | Espace |
|---|---|---|
| direct | O(d log d), d = nombre d'annotations de `gp_id` (accès O(1) puis tri par `neighbors`) | O(d) |
| récursif | O(V' + E' log d) pour le BFS, V' et E' étant les nœuds et arcs atteignables depuis `gp_id` | O(V') |

Le facteur `log d` vient de `graphmaster.neighbors`, qui **trie** les voisins de chaque nœud visité par
`bfs`. En pratique, un GOTerm a très peu de parents (d ≤ 5 environ) et ce coût est négligeable.

En pratique, V' est très petit devant V. Sur les données de test, P0DTC1 a **24** termes directs et
**160** avec leurs ancêtres, sur environ 43 000 GOTerms. La remontée jusqu'aux racines ne touche qu'une
petite partie du graphe.

## Utilisation

```bash
python scripts/go-query.py --obo data/go-basic.obo --goa data/uniprot_sars-cov-2.gaf --goterms P0DTC2      # directs
python scripts/go-query.py --obo data/go-basic.obo --goa data/uniprot_sars-cov-2.gaf --goterms P0DTC2 -r   # + ancêtres
```
