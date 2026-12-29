# 5. Tests, résultats et remarques

## Lancer les tests

```bash
python scripts/geneontology.py
```

Le bloc `__main__` charge `data/go-basic.obo`, puis le fichier GAF `data/18.E_coli_MG1655.goa` s'il est
présent. Sinon, il utilise `data/uniprot_sars-cov-2.gaf`, fourni dans le dépôt. Il affiche ensuite les
profondeurs et le résultat de quelques requêtes, et vérifie par des `assert` :

- que les GOTerms directs sont inclus dans les GOTerms récursifs, et de même pour les GeneProducts ;
- la dualité `p ∈ GeneProducts(t, recursive=True) ⇔ t ∈ GOTerms(p, recursive=True)`, pour plusieurs termes
  (dont les 3 racines) et tous les GeneProducts.
- que `GeneProducts(t, recursive=True)` donne le même résultat qu'une descente explicite vers les termes plus
  spécifiques, pour tous les GOTerms annotés et leurs ancêtres (252 avec SARS-CoV-2) ;
- l'exemple *viral capsid* (SARS-CoV-2 seulement) : `[]` en direct, `['P0DTC9']` en récursif, via
  *viral nucleocapsid*. Voir [03-GeneProducts.md](03-GeneProducts.md).

Sortie obtenue (go-basic 2022-10-07 + SARS-CoV-2) :

```
## max_depth
{'biological_process': 18, 'molecular_function': 12, 'cellular_component': 14}
## GOTerms / GeneProducts
GOTerms(P0DTC1): 24 direct, 160 with ancestors
GeneProducts(GO:0003723 RNA binding): 3 direct, 3 with descendants
GeneProducts(GO:0008150 biological_process, recursive): 5
consistency checks: OK
## GeneProducts recursive = GeneProducts of the more specific terms
same result as an explicit descent for 252 GOTerms: OK
GeneProducts(GO:0019028 viral capsid): [] direct, ['P0DTC9'] recursive (via GO:0019013 viral nucleocapsid): OK
```

Durée totale, chargement de l'OBO compris : environ 3,5 s.

**Vérifications faites** :

- les profondeurs ont été recalculées par deux autres méthodes (tri topologique de Kahn, et récursion sur
  les prédécesseurs) et sont identiques ;
- 6 protéines ont une annotation « P » dans le GAF, mais seulement 5 sont sous `GO:0008150`. La sixième,
  P0DTC6, n'est annotée « P » que par `GO:0009405` (*obsolete pathogenesis*). Ce terme est obsolète, donc
  écarté par `load_OBO`. Le comportement est correct.

## Script `go-query.py`

L'option `-p/--geneproducts` existait sans être utilisée. Elle est maintenant prise en charge, ainsi qu'une
nouvelle option `-m/--depth` :

```bash
python scripts/go-query.py --obo data/go-basic.obo --goa data/uniprot_sars-cov-2.gaf --goterms P0DTC2 -r
python scripts/go-query.py --obo data/go-basic.obo --goa data/uniprot_sars-cov-2.gaf --geneproducts GO:0016020 -r
python scripts/go-query.py --obo data/go-basic.obo --depth
```

## Génome de votre choix

L'énoncé demande de charger les annotations d'un génome au choix. Le test prévoit celui d'*E. coli* K-12
MG1655, à télécharger dans `data/` :

```bash
wget -P data https://ftp.ebi.ac.uk/pub/databases/GO/goa/proteomes/18.E_coli_MG1655.goa
```

## Pistes d'amélioration (non faites)

- **Qualificateur `NOT`** (colonne 4 du GAF) : une ligne `NOT` signifie que le produit n'a **pas** la
  fonction. `load_GOA` l'ajoute pourtant comme une annotation normale. Il serait plus juste d'ignorer ces
  lignes, par exemple avec `if 'NOT' in cols[3].split('|'): continue`, ou de les stocker à part.
- **Filtrer par code d'évidence** : on pourrait ajouter un paramètre aux requêtes pour exclure les
  annotations électroniques (`IEA`), moins fiables. Les codes sont déjà stockés sur les arcs
  (`evidence-codes`).
- **Index des prédécesseurs** : stocker aussi les arcs entrants, par exemple dans `go['predecessors']`, rempli
  au chargement, permettrait à `GeneProducts` de partir directement du terme et de ne parcourir que ses
  descendants : O(d) en mode direct au lieu de O(V). Le coût serait O(E) de mémoire en plus et une
  modification de `load_OBO` / `load_GOA`. Ce choix n'a pas été retenu, pour garder la structure d'origine.
- **Mettre en cache `max_depth`** : le résultat ne change pas après le chargement de l'OBO, puisque les
  annotations ne modifient pas le sous-graphe des GOTerms. On pourrait donc le calculer une seule fois.
