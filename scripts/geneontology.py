#!/bin/env python

import re
from graphmaster import create_graph, add_node, add_edge, nb_nodes, nb_edges, filter_nodes, filter_edges, neighbors, edge_exists, bfs

def load_OBO(filename='go-basic.obo'):
    """
    parse the OBO file and returns the graph
    obsolete terms are discarded
    only is_a and part_of relationships are loaded

    Extract of a file to be parsed:
    [Term]
    id: GO:0000028
    name: ribosomal small subunit assembly
    namespace: biological_process
    def: "The aggregation, arrangement and bonding together of constituent RNAs and proteins to form the small ribosomal subunit." [GOC:jl]
    subset: gosubset_prok
    synonym: "30S ribosomal subunit assembly" NARROW [GOC:mah]
    synonym: "40S ribosomal subunit assembly" NARROW [GOC:mah]
    is_a: GO:0022618 ! ribonucleoprotein complex assembly
    relationship: part_of GO:0042255 ! ribosome assembly
    relationship: part_of GO:0042274 ! ribosomal small subunit biogenesis
    """
    def parseTerm(lines):
        # search for obsolete
        for l in lines:
            if l.startswith('is_obsolete: true'):
                return
        # otherwise create node
        go_id = re_go_id.match(lines.pop(0)).group(1)
        go_attr = add_node(go_graph, go_id) # add node to graph and get the node attribute dict
        go_attr['type'] = 'GOTerm'
        for line in lines:
            if re_go_name.match(line): go_attr['name'] = re_go_name.match(line).group(1)
            elif re_go_namespace.match(line): go_attr['namespace'] = re_go_namespace.match(line).group(1)
            elif re_go_def.match(line): go_attr['def'] = re_go_def.match(line).group(1)
            elif re_go_alt_id.match(line): go_graph['alt_id'][ re_go_alt_id.match(line).group(1) ] = go_id  # alt_id → go_id
            elif re_go_is_a.match(line): 
                parent_id = re_go_is_a.match(line).group(1)
                add_edge(go_graph, go_id, parent_id, { 'relationship': 'is a' })
            elif re_go_part_of.match(line): 
                parent_id = re_go_part_of.match(line).group(1)
                add_edge(go_graph, go_id, parent_id, { 'relationship': 'part of' })
    # method main
    go_graph          = create_graph(directed=True, weighted=False)
    go_graph['alt_id'] = {} # alternate GO ids
    # regexp to parse term lines
    re_go_id          = re.compile(r'^id:\s+(GO:\d+)\s*$')
    re_go_name        = re.compile(r'^name:\s+(.+)\s*$')
    re_go_namespace   = re.compile(r'^namespace:\s+(.+)\s*$')
    re_go_def         = re.compile(r'^def:\s+(.+)\s*$')
    re_go_alt_id      = re.compile(r'^alt_id:\s+(GO:\d+)\s*$')
    re_go_is_a        = re.compile(r'^is_a:\s+(GO:\d+)\s')
    re_go_xref        = re.compile(r'^xref:\s+(\S+)\s*$')
    re_go_part_of      = re.compile(r'^relationship:\s+part_of\s+(GO:\d+)\s')
    # buffer each term lines, then parse lines to create GOTerm node
    with open(filename) as f:
        line = f.readline().rstrip()
        # skip header until first [Term] is reached
        while not line.startswith('[Term]'): 
            line = f.readline().rstrip()
        buff = []  
        line = f.readline()
        stop = False
        while line and not stop:
            line = line.rstrip()
            # new Term
            if line.startswith('[Term]'):
                parseTerm(buff)
                buff=[]
            # last Term
            elif line.startswith('[Typedef]'):
                parseTerm(buff)
                stop=True
            # or append to buffer
            else:
                buff.append(line)
            line = f.readline()
    return go_graph

def load_GOA(go, filename, warnings=True):
    """
    parse GOA file and add annotated gene products to previsouly loaded graph go

    Extract of a file to be parsed:
    gaf-version: 2.1
    !GO-version: http://purl.obolibrary.org/obo/go/releases/2020-11-28/extensions/go-plus.owl
    UniProtKB       O05154  tagX            GO:0008360      GO_REF:0000043  IEA     UniProtKB-KW:KW-0133    P       Putative glycosyltransferase TagX       tagX|SAOUHSC_00644      protein 93061   20201128        UniProt 
            
    UniProtKB       O05154  tagX            GO:0016740      GO_REF:0000043  IEA     UniProtKB-KW:KW-0808    F       Putative glycosyltransferase TagX       tagX|SAOUHSC_00644      protein 93061   20201128        UniProt 
            
    UniProtKB       O05204  ahpF            GO:0000302      GO_REF:0000002  IEA     InterPro:IPR012081      P       Alkyl hydroperoxide reductase subunit F ahpF|SAOUHSC_00364      protein 93061   20201128        InterPro
            
        0        1       2   3       4             5          6        7      8             9                              10
                id    name        go_id               evidence-codes                     desc                           aliases

    GAF spec: http://geneontology.org/docs/go-annotation-file-gaf-format-2.1/
    Column 	Content 						Required? 	Cardinality 	Example
    1 		DB 								required 	1 				UniProtKB
    2 		DB Object ID 					required 	1 				P12345
    3 		DB Object Symbol 				required 	1 				PHO3
    4 		Qualifier 						optional 	0 or greater 	NOT
    5 		GO ID 							required 	1 				GO:0003993
    6 		DB:Reference (|DB:Reference) 	required 	1 or greater 	PMID:2676709
    7 		Evidence Code 					required 	1 				IMP
    8 		With (or) From 					optional 	0 or greater 	GO:0000346
    9 		Aspect 							required 	1 				F
    10 		DB Object Name 					optional 	0 or 1 			Toll-like receptor 4
    11 		DB Object Synonym (|Synonym) 	optional 	0 or greater 	hToll 	Tollbooth
    12 		DB Object Type 					required 	1 				protein
    13 		Taxon(|taxon) 					required 	1 or 2 			taxon:9606
    14 		Date 							required 	1 				20090118
    15 		Assigned By 					required 	1 				SGD
    16 		Annotation Extension 			optional 	0 or greater 	part_of(CL:0000576)
    17 		Gene Product Form ID 			optional 	0 or 1 			UniProtKB:P12345-2
    """
    with open(filename) as f: 
        line = f.readline()
        while line:
            if not line.startswith('!'): # skip comments
                cols = line.rstrip().split('\t')
                gp_id = cols[1]
                gt_id = cols[4]
                if gt_id not in go['nodes']: # GOTerm not found search alternate ids
                    while gt_id not in go['nodes'] and gt_id in go['alt_id']:
                        gt_id = go['alt_id'][gt_id] # replace term by alternate
                if gt_id not in go['nodes']: # failure: warn user
                    if warnings:
                        print(f'Warning: could not attach a gene product ({gp_id}) to a non existing GO Term ({gt_id})')
                else: # success: GOTerm to attach to was found
                    # create node for gene product if not already present
                    if gp_id not in go['nodes']:
                        gp_attr = add_node(go, gp_id, { 'id': gp_id, 'type': 'GeneProduct'})
                    # create or update gene product attributes
                    gp_attr = go['nodes'][gp_id]
                    gp_attr['name'] = cols[2]
                    gp_attr['desc'] = cols[9]
                    gp_attr['aliases'] = cols[10].split('|')
                    # attach gene product to GOTerm
                    gt_attr = go['nodes'][gt_id]
                    e_attr = add_edge(go, gp_id, gt_id)
                    e_attr['relationship'] = 'annotation'
                    if 'evidence-codes' not in e_attr:
                        e_attr['evidence-codes'] = []
                    e_attr['evidence-codes'].append( cols[6] )
            line = f.readline()

def GOTerms(go, gp_id, recursive=False):
    """
    GOTerms associés au GeneProduct gp_id (liste triée, vide si gp_id est inconnu).
    - recursive=False : GOTerms directement annotés = successeurs de gp_id.
    - recursive=True  : GOTerms directement annotés ET leurs ancêtres (termes plus généraux) = tous les
                        nœuds atteignables depuis gp_id en suivant les arcs (parcours en largeur, graphmaster.bfs).
    Complexité (d = nb d'annotations de gp_id, V'/E' = nœuds/arcs atteignables depuis gp_id) :
    - directe   : O(d log d)                (tri fait par neighbors)
    - récursive : O((V' + E') log d_max)    (bfs, qui trie les voisins de chaque nœud visité)
    """
    if gp_id not in go['nodes']:
        return []
    if not recursive:
        return neighbors(go, gp_id)
    reached = bfs(go, gp_id)['distance'] # clés = nœuds atteints depuis gp_id (gp_id compris)
    return sorted(t for t in reached if t != gp_id)

def GeneProducts(go, go_id, recursive=False):
    """
    GeneProducts associés au GOTerm go_id (liste triée, vide si go_id est inconnu).
    - recursive=False : GeneProducts ayant un arc direct vers go_id.
    - recursive=True  : GeneProducts annotés par go_id OU par un de ses descendants (termes plus spécifiques),
                        c.-à-d. ceux qui ont un chemin vers go_id.
    Le graphe ne stocke que les arcs sortants : on part donc des GeneProducts et on regarde s'ils mènent à go_id.
    Complexité (V/E = nœuds/arcs du graphe) :
    - directe   : O(V)            (un test edge_exists en O(1) par GeneProduct)
    - récursive : O(V + E log d)  (mémoïsation : chaque terme et chaque arc examinés une fois ;
                                   log d = tri des d parents d'un terme par neighbors)
    """
    if go_id not in go['nodes']:
        return []
    gene_products = [n for n, a in go['nodes'].items() if a.get('type') == 'GeneProduct']
    if not recursive:
        return sorted(gp for gp in gene_products if edge_exists(go, gp, go_id))
    memo = { go_id: True } # memo[t] = True si le terme t mène à go_id (t == go_id ou t descend de go_id)
    def leads_to_go_id(t):
        if t not in memo:  # pas de cycle dans la GO : la récursion remonte vers les racines et se termine
            memo[t] = any(leads_to_go_id(parent) for parent in neighbors(go, t))
        return memo[t]
    return sorted(gp for gp in gene_products if any(leads_to_go_id(t) for t in neighbors(go, gp)))

def max_depth(go):
    """
    Profondeur maximale de chacune des ontologies (biological_process, molecular_function, cellular_component) :
    longueur (en arcs) du plus long chemin menant à la racine de l'ontologie.
    On calcule, pour chaque GOTerm t, la longueur du plus long chemin qui part de t et remonte vers la racine :
        H(t) = 0                       si t n'a pas de parent (t est une racine)
        H(t) = 1 + max(H(parent))      sinon
    Le plus long chemin menant à la racine part du terme qui a le plus grand H : profondeur = max(H(t)).
    Les successeurs d'un GOTerm sont toujours des GOTerms (les arcs 'annotation' partent des GeneProducts),
    la récursion ne rencontre donc jamais de GeneProduct.
    Retourne un dict { namespace: profondeur }.
    Complexité : O(V + E log d) en temps, O(V) en espace (mémoïsation : chaque terme calculé une seule fois ;
    log d = tri des d parents d'un terme par neighbors).
    """
    memo = {}
    def height(t):
        if t not in memo:  # pas de cycle dans la GO : la récursion remonte vers les racines et se termine
            memo[t] = max((1 + height(parent) for parent in neighbors(go, t)), default=0)
        return memo[t]
    depths = {}
    for t, a in go['nodes'].items():
        if a.get('type') == 'GOTerm': # on ignore les GeneProducts (pas de namespace)
            ns = a['namespace']
            depths[ns] = max(depths.get(ns, 0), height(t))
    return depths

##### main → tests #####
if __name__ == "__main__":
    print("# Gene Ontology module tests")
    print("## Load OBO data/go-basic.obo")
    g = load_OBO("data/go-basic.obo")
    print(f"nb_nodes: {nb_nodes(g)}")
    print(f"BP: {len(filter_nodes(g, 'namespace', 'biological_process'))}")
    print(f"MF: {len(filter_nodes(g, 'namespace', 'molecular_function'))}")
    print(f"CC: {len(filter_nodes(g, 'namespace', 'cellular_component'))}")
    print(f"nb_edges: {nb_edges(g)}")
    print(f"is a: {len(filter_edges(g, 'relationship', 'is a'))}")
    print(f"part of: {len(filter_edges(g, 'relationship', 'part of'))}")
    import os
    goa_file = "data/18.E_coli_MG1655.goa"
    if not os.path.exists(goa_file): # à télécharger sur https://ftp.ebi.ac.uk/pub/databases/GO/goa/proteomes/
        goa_file = "data/uniprot_sars-cov-2.gaf"
    print(f"## Load GOA {goa_file}")
    load_GOA(g, goa_file, warnings=False)
    print(f"nb_nodes: {nb_nodes(g)}")
    print(f"nb_edges: {nb_edges(g)}")
    print(f"GeneProducts: {len(filter_nodes(g, 'type', 'GeneProduct'))}")
    print(f"Annotations: {len(filter_edges(g, 'relationship', 'annotation'))}")

    print("## max_depth")
    print(max_depth(g))

    print("## GOTerms / GeneProducts")
    gp = sorted(filter_nodes(g, 'type', 'GeneProduct'))[0]
    direct, rec = GOTerms(g, gp), GOTerms(g, gp, recursive=True)
    print(f"GOTerms({gp}): {len(direct)} direct, {len(rec)} with ancestors")
    assert set(direct) <= set(rec)
    gt = direct[0]
    direct, rec = GeneProducts(g, gt), GeneProducts(g, gt, recursive=True)
    print(f"GeneProducts({gt} {g['nodes'][gt]['name']}): {len(direct)} direct, {len(rec)} with descendants")
    assert gp in direct and set(direct) <= set(rec)
    root = 'GO:0008150'
    print(f"GeneProducts({root} biological_process, recursive): {len(GeneProducts(g, root, recursive=True))}")
    # cohérence : un GeneProduct est sous un terme (récursivement) ⇔ ce terme fait partie de ses GOTerms récursifs
    for t in (gt, root, 'GO:0005575', 'GO:0003674'):
        for p in filter_nodes(g, 'type', 'GeneProduct'):
            assert (p in GeneProducts(g, t, recursive=True)) == (t in GOTerms(g, p, recursive=True))
    print("consistency checks: OK")

    print("## GeneProducts recursive = GeneProducts of the more specific terms")
    # méthode de référence, propre au test : construire les arcs inverses (parent → enfants)
    # et DESCENDRE explicitement depuis le terme vers les termes plus spécifiques
    children = {}
    for u in g['nodes']:
        for v in neighbors(g, u):
            children.setdefault(v, []).append(u)
    def gene_products_by_descending(go_id):
        seen, stack = {go_id}, [go_id]
        while stack:
            for c in children.get(stack.pop(), []):
                if c not in seen:
                    seen.add(c)
                    stack.append(c)
        return sorted(n for n in seen if g['nodes'][n].get('type') == 'GeneProduct')
    # comparaison sur tous les GOTerms annotés et leurs ancêtres
    terms = { t for p in filter_nodes(g, 'type', 'GeneProduct') for t in GOTerms(g, p, recursive=True) }
    for t in terms:
        assert GeneProducts(g, t, recursive=True) == gene_products_by_descending(t), t
    print(f"same result as an explicit descent for {len(terms)} GOTerms: OK")
    if goa_file == "data/uniprot_sars-cov-2.gaf":
        # P0DTC9 n'est pas annotée 'viral capsid' mais 'viral nucleocapsid', terme plus spécifique (is a)
        assert edge_exists(g, 'GO:0019013', 'GO:0019028')     # viral nucleocapsid → viral capsid
        assert GeneProducts(g, 'GO:0019028') == []
        assert GeneProducts(g, 'GO:0019028', recursive=True) == ['P0DTC9']
        print("GeneProducts(GO:0019028 viral capsid): [] direct, ['P0DTC9'] recursive "
              "(via GO:0019013 viral nucleocapsid): OK")
