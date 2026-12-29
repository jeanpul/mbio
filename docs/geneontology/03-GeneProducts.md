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

## Monter pour trouver les termes plus spécifiques : pourquoi c'est correct

Le parcours **monte** depuis les termes annotés sur chaque protéine, alors que la consigne parle des termes
**plus spécifiques** que `go_id`. Les deux sont équivalents grâce à l'orientation enfant → parent :

> `t` est plus spécifique que `go_id`  ⇔  il existe un chemin `t → … → go_id`

En montant depuis un terme `t` annoté sur une protéine :

- si on **arrive à `go_id`**, c'est que `t` est sous `go_id`, donc plus spécifique, et la protéine est retenue ;
- sinon, `t` est plus général que `go_id` ou dans une autre branche, et la protéine n'est pas retenue. En
  partant d'un terme plus général, on ne fait que monter : on ne peut jamais redescendre vers `go_id`.

Le `memo` suit la même logique. Les termes intermédiaires d'un chemin qui aboutit sont marqués `True`, car
ils sont eux aussi entre `t` et `go_id`. Les termes situés au-dessus de `go_id` ou à côté sont marqués `False`.

### Exemple : *viral capsid*

```
P0DTC9 ──annotation──▶ GO:0019013 viral nucleocapsid ──is a──▶ GO:0019028 viral capsid
```

```python
>>> GeneProducts(go, 'GO:0019028')                  # viral capsid
[]
>>> GeneProducts(go, 'GO:0019028', recursive=True)
['P0DTC9']
```

P0DTC9 n'est pas annotée « *viral capsid* », mais « *viral nucleocapsid* », un terme **plus spécifique**. En
mode direct, elle n'apparaît pas. En mode récursif, le parcours part de GO:0019013, monte en un arc jusqu'à
GO:0019028, et la protéine est retenue.

Autre exemple, plus marqué : pour GO:0110165 (*cellular anatomical entity*), le mode direct ne renvoie
rien, alors que le mode récursif renvoie les 12 protéines du génome. Toutes sont annotées par des termes
situés sous ce terme : *membrane*, *extracellular region*, *host cell ER-Golgi intermediate compartment*
(à 6 arcs de distance), etc.

Pour d'autres termes, comme GO:0016020 (*membrane*), le mode récursif n'ajoute rien. Ce n'est pas une erreur :
le fichier GAF annote déjà directement « *membrane* » toutes les protéines concernées.

## Vérifications dans les tests

Les tests du module (`python scripts/geneontology.py`) contrôlent `GeneProducts(..., recursive=True)` de
trois façons :

1. **Comparaison avec une descente explicite.** Le test construit à part la liste des enfants de chaque
   terme, puis **descend** depuis `go_id` vers les termes plus spécifiques et collecte les GeneProducts
   rencontrés. Cette méthode suit littéralement la consigne. Le résultat est identique à celui de
   `GeneProducts` pour les **252 GOTerms** concernés (termes annotés et leurs ancêtres).
2. **Dualité avec `GOTerms`.** Pour tout GeneProduct `p` et tout GOTerm `t` :
   ```
   p ∈ GeneProducts(t, recursive=True)   ⇔   t ∈ GOTerms(p, recursive=True)
   ```
   Elle est vérifiée pour plusieurs termes, dont les trois racines. Elle compare deux méthodes
   indépendantes : un parcours en largeur vers le haut d'un côté, la mémoïsation de l'autre.
3. **Exemple *viral capsid*** ci-dessus (uniquement avec `uniprot_sars-cov-2.gaf`) : liste vide en mode
   direct, `['P0DTC9']` en mode récursif.

## Utilisation

```bash
python scripts/go-query.py --obo data/go-basic.obo --goa data/uniprot_sars-cov-2.gaf --geneproducts GO:0044423      # directs
python scripts/go-query.py --obo data/go-basic.obo --goa data/uniprot_sars-cov-2.gaf --geneproducts GO:0044423 -r   # + descendants
```
