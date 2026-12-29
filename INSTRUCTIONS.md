La deuxième partie du projet consiste à étendre la bibliothèque python (geneontology.py) afin de fournir des utilitaires pour la Gene Ontology. Ses principales fonctionnalités seront :

    le chargement du graphe représentant la Gene Ontology (fonction load_OBO fournie en TP) disponible sur https://geneontology.org : https://purl.obolibrary.org/obo/go/go-basic.obo
    le chargement des associations GeneProduct - GOTerm (fonction load_GOA fournie en TP) concernant un génome de votre choix

Une fois ces étapes réalisées, les fonctions à implémenter sont :

    détermination de la profondeur maximale de chacune des trois ontologies (biological process, molecular function et cellular component). Pour cela, il vous faut déterminer le plus long chemin menant à un sommet donné (depuis n'importe quel autre sommet du graphe). Dans la figure ci-dessous, le plus long chemin menant à GO:0008150 est de longueur 3 (arcs de plus grosse épaisseur).

    obtention des GeneProducts directement associés à un GOTerm
    obtention des GOTerms directement associés à un GeneProduct
    obtention des GeneProducts associés à un GOTerm ou à un de ses descendants (ou ancêtres selon le choix sur l'orientation des arcs lors du chargement du graphe) correspondant à des termes GO plus spécifiques (via les relations is a et/ou part of)
    pour un GeneProduct, l'obtention des GOTerms associés en incluant les termes ancêtres (ou descendants ...) correspondant à des termes GO plus généraux

Les fichiers de départ, notamment graphmaster.py et geneontology.py, sont fournis sur le gitlab https://src.koda.cnrs.fr/roland.barriot/mbioinfo.graph.project

Les fichiers contiennent la plupart des fonctions à réaliser pour le projet et à compléter. Vous trouverez également sur ce projet gitlab un exemple de script utilisant le module geneontology utilisable en ligne commande pour récupérer les GOTerms associés (lien direct) à un GeneProduct.

Remarque : Vous êtes libres d'apporter toutes les modifications que vous voulez aux modules commencés en TP ainsi qu'au code fourni pour le chargement de la Gene Ontology et des annotations d'un génome (ex: orientation des arcs, représentation interne du graphe, ...), mais la pertinence et l'efficacité (complexité en temps/espace) seront prises en compte.

Pour le chargement des annotations, le format à prendre en charge s'appelle GAF (version 2.1). Vous pourrez travailler sur le(s) fichier(s) de votre choix. Un ensemble de protéomes est disponible sur le FTP de l'EBI : https://ftp.ebi.ac.uk/pub/databases/GO/goa, notamment le répertoire proteomes, avec le README qui vous indique à quoi correspondent les colonnes des fichiers. Celles (au minimum) à conserver sont :

    2) DB_Object_ID = identifiant unique (id)
    3) DB_Object_Symbol = nom du produit du gène (name)
    7) Evidence Code = qualité de l'annotation (evidence-code)
    11) DB_Object_Synonym = autres identifiants pour ce produit de gène (aliases).