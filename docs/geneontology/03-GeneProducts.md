# 3. `GeneProducts(go, go_id, recursive=False)`

**Objectif** : obtenir les GeneProducts associés à un GOTerm.

- `recursive=False` : les GeneProducts **directement** annotés par `go_id` ;
- `recursive=True` : les GeneProducts annotés par `go_id` **ou par l'un de ses descendants**, c'est-à-dire
  les termes plus spécifiques reliés à `go_id` par un chemin de `is a` / `part of`.

Ce second mode traduit la règle de propagation de la GO (« *true path rule* ») : une protéine annotée
« *virion membrane* » est aussi, implicitement, un « *virion component* ».

## Le problème : la requête va à contre-sens des arcs

```
P0DTC2 ─┬─▶ GO:0055036 virion membrane ────┐
P0DTC5 ─┘                                  ├──▶ GO:0044423 virion component
P0DTC9 ───▶ GO:0019013 viral nucleocapsid ─┘
```

(Extrait réel : go-basic + `uniprot_sars-cov-2.gaf`.)

Les GeneProducts cherchés sont **avant** `go_id` dans le sens des arcs. Or le graphe ne stocke que les arcs
sortants (voir [01-modelisation.md](01-modelisation.md)). On retourne donc la question :

> Au lieu de « quels nœuds mènent à `go_id` ? », on se demande, **pour chaque GeneProduct**,
> « mène-t-il à `go_id` ? ».

## Mode direct

Un GeneProduct est directement annoté par `go_id` si l'arc `gp → go_id` existe, ce que teste
`edge_exists(go, gp, go_id)` de graphmaster en O(1) (recherche dans un dictionnaire).

On n'écrit pas `go_id in neighbors(go, gp)` : `neighbors` construit une liste **triée**, en O(d log d), puis la
recherche dans une liste coûte O(d). Pour un simple test d'existence, `edge_exists` est aussi lisible et
plus efficace.

```python
gene_products = [n for n, a in go['nodes'].items() if a.get('type') == 'GeneProduct']
return sorted(gp for gp in gene_products if edge_exists(go, gp, go_id))
```

**Complexité : O(V + n log n).** On parcourt tous les nœuds pour trouver les GeneProducts, puis on fait un
test O(1) pour chacun.

## Mode récursif : « ce terme mène-t-il à `go_id` ? »

Un GeneProduct est concerné si l'un de ses termes annotés **mène** à `go_id`. Un terme `t` mène à `go_id` si
c'est `go_id` lui-même, ou si l'un de ses parents mène à `go_id` :

```
mène(go_id) = Vrai
mène(t)     = mène(parent1) ou mène(parent2) ou …      (Faux si t est une racine différente de go_id)
```

```python
memo = { go_id: True }                     # memo[t] = True si le terme t mène à go_id
def leads_to_go_id(t):
    if t not in memo:                      # pas de cycle : la récursion remonte vers les racines et se termine
        memo[t] = any(leads_to_go_id(parent) for parent in neighbors(go, t))
    return memo[t]
return sorted(gp for gp in gene_products if any(leads_to_go_id(t) for t in neighbors(go, gp)))
```

- **Mémoïsation (`memo`)** : de nombreux GeneProducts partagent les mêmes termes et les mêmes ancêtres. Une
  fois la réponse connue pour un terme, on ne la recalcule plus. Chaque terme est donc évalué **une seule
  fois**, et chaque arc examiné **au plus une fois**.
- `any(...)` s'arrête au premier parent qui mène à `go_id` : inutile d'examiner les autres.
- La récursion n'explore que les **ancêtres des termes annotés**, pas toute l'ontologie.

- Les parents sont obtenus par `neighbors`, qui les trie à chaque appel. L'ordre ne sert à rien ici, mais
  le coût reste faible, car un terme a peu de parents.

**Complexité : O(V + E log d + n log n)** dans le pire cas. Le facteur `log d` vient du tri fait par
`neighbors`. En pratique, seuls les ancêtres des termes réellement
utilisés dans le fichier GAF sont visités.

## Alternative plus simple, mais moins efficace

On pourrait écrire `[gp for gp in gene_products if go_id in GOTerms(go, gp, recursive=True)]`. C'est
correct, mais les ancêtres communs seraient recalculés pour **chaque** GeneProduct, soit
O(nb_GeneProducts × (V' + E')). Sur un génome de 4 000 protéines, la différence se mesure. La mémoïsation
évite ce travail répété.

## Vérification de cohérence

Les deux fonctions récursives sont duales. Pour tout GeneProduct `p` et tout GOTerm `t` :

```
p ∈ GeneProducts(t, recursive=True)   ⇔   t ∈ GOTerms(p, recursive=True)
```

Cette propriété est vérifiée dans les tests du module (`python scripts/geneontology.py`) pour plusieurs
termes, dont les trois racines. Elle compare deux méthodes indépendantes : un parcours en largeur vers le
haut d'un côté, la mémoïsation de l'autre.

## Utilisation

```bash
python scripts/go-query.py --obo data/go-basic.obo --goa data/uniprot_sars-cov-2.gaf --geneproducts GO:0044423      # directs
python scripts/go-query.py --obo data/go-basic.obo --goa data/uniprot_sars-cov-2.gaf --geneproducts GO:0044423 -r   # + descendants
```
