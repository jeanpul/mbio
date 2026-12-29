# 4. `max_depth(go)`

**Objectif** (énoncé) : déterminer la profondeur maximale de chacune des trois ontologies (biological
process, molecular function, cellular component), c'est-à-dire la longueur du **plus long chemin menant à**
la racine de l'ontologie, depuis n'importe quel autre sommet.

## Retourner le problème

Le plus long chemin **arrive** à la racine. Pour le calculer « à l'arrivée », il faudrait connaître les
prédécesseurs de chaque terme, que le graphe ne stocke pas (voir [01-modelisation.md](01-modelisation.md)).

On regarde donc le chemin dans l'autre sens. Le plus long chemin menant à la racine **part** d'un terme
spécifique et monte jusqu'à elle. Pour chaque terme `t`, on calcule `H(t)`, la longueur du plus long chemin
qui part de `t` et monte en suivant les arcs :

```
H(t) = 0                         si t n'a pas de parent (t est une racine)
H(t) = 1 + max( H(parent) )      sinon
```

La profondeur d'une ontologie est alors le **maximum de H** sur ses termes.

Exemple : `H(GO:0005575) = 0` pour la racine, `H(GO:0110165) = 1` pour son enfant direct, et ainsi de suite.
Le terme le plus profond de cellular_component, `GO:0044203`, a `H = 14`.

## Code

```python
def max_depth(go):
    memo = {}
    def height(t):
        if t not in memo:      # pas de cycle : la récursion remonte vers les racines et se termine
            memo[t] = max((1 + height(parent) for parent in neighbors(go, t)), default=0)
        return memo[t]
    depths = {}
    for t, a in go['nodes'].items():
        if a.get('type') == 'GOTerm':          # on ignore les GeneProducts (pas de namespace)
            ns = a['namespace']
            depths[ns] = max(depths.get(ns, 0), height(t))
    return depths
```

- `max(..., default=0)` traite les racines : sans parent, le `max` d'une séquence vide vaut 0.
- **Pas de filtre sur le type dans `height`** : les successeurs d'un GOTerm sont toujours des GOTerms, car
  les arcs `annotation` **partent** des GeneProducts. La récursion ne peut donc pas rencontrer de
  GeneProduct, et les annotations ne faussent pas les profondeurs.
- **Filtre `type == 'GOTerm'` dans la boucle** : après `load_GOA`, `go['nodes']` contient aussi les
  GeneProducts. Ils n'ont pas de `namespace` : `a['namespace']` lèverait une `KeyError`, et `a.get('namespace')`
  ajouterait une clé `None` au résultat.

## Le rôle du `memo` (mémoïsation)

Un terme peut avoir plusieurs parents, et de nombreux termes partagent les mêmes ancêtres. Sans mémoire, on
recalculerait `H` des ancêtres communs pour chaque terme, ce qui ferait un nombre de calculs exponentiel
dans le pire cas. Avec le `memo`, partagé par tous les termes de la boucle :

- chaque terme est calculé **une seule fois** ;
- chaque arc n'est examiné **qu'une fois**, lors du calcul de son terme de départ.

**Complexité : O(V + E log d) en temps et O(V) en espace.** Le facteur `log d` vient de `neighbors`, qui
trie les d parents d'un terme à chaque appel. Comme d est petit (1 à 5 environ), on est quasi linéaire en
pratique. En itérant directement sur `go['edges'][t]`, on obtiendrait exactement O(V + E), mais au prix d'un
accès direct à la structure interne du graphe.

## Pas de cycle : la récursion se termine

La GO est un graphe **sans cycle** : en remontant de parent en parent, on atteint forcément une racine. La
récursion se termine donc toujours, et sa profondeur est au plus la profondeur de l'ontologie (18 ici),
très loin de la limite de Python (1000 appels). Avec un cycle, elle tournerait en rond jusqu'à une
`RecursionError`, mais ce cas ne se présente pas pour la GO.

## Résultat

```python
>>> max_depth(go)
{'biological_process': 18, 'molecular_function': 12, 'cellular_component': 14}
```

(Valeurs pour `data/go-basic.obo`, version `releases/2022-10-07`.)

Les relations `is a` et `part of` de go-basic ne traversent pas d'une ontologie à l'autre, et chaque
ontologie a une seule racine. Le maximum de `H` par `namespace` est donc bien le plus long chemin menant à
chacune des racines GO:0008150, GO:0003674 et GO:0005575.
