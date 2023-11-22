# mbioinfo.graph.project

# Téléchargement

Dans un shell, pour récupérer l'ensemble du projet vierge, se placer dane le répertoire où l'on veut récupérer le projet puis :
```bash
git clone https://src.koda.cnrs.fr/roland.barriot/mbioinfo.workstation.setup.git
```

# Premiers pas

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
python scripts/go-query.py --obo data/go-virion_component.obo --goa data/uniprot_sars-cov-2.gaf --goterms P0DTC2 
```