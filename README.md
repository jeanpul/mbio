# mbioinfo.graph.project

# Téléchargement et premiers pas

Dans un shell, pour récupérer l'ensemble du projet vierge, se placer dane le répertoire où l'on veut récupérer le projet puis :
```bash
git clone https://src.koda.cnrs.fr/roland.barriot/mbioinfo.graph.project.git
```

Tous les fichiers et répertoires du projet sont téléchargés dans le répertoire `mbioinfo.graph.project`. Il vous faudra donc vous placer dans ce répertoire.

```bash
cd mbioinfo.graph.project
```

Le module `graphmaster` peut-être testé :
```bash
python scripts/graphmaster.py
```

Le module `geneontology` :
```bash
python scripts/geneontology.py
```

Un script montrant l'utilisation du module `geneontology`. Il prend en paramètre les noms des fichiers OBO (la Gene Ontology) et GOA (un fichier d'annotation) ainsi que l'identifiant d'une protéine, et renvoie la liste des GOTerms directement associés à cette protéine :
```bash
python scripts/go-query.py -h
python scripts/go-query.py --obo data/go-virion_component.obo --goa data/uniprot_sars-cov-2.gaf --goterms P0DTC2 
```