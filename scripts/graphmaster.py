#!/bin/env python

from pprint import pprint

# GRAPH MANIPULATION

def create_graph(directed = True, weighted = False, weight_attribute = None):
    """
    Create a dictionnary representing a graph and returns it.
    """
    g = {
        'nodes': {},
        'edges': {},
        'directed': directed,
        'weighted': weighted,
        'weight_attribute': weight_attribute
    }
    return g

def add_node(g, node_id, attributes = None):
    """
    Add a node with node_id (node id provided as a string or int) to the graph g.
    Attributes on the node can be provided by a dict.
    Returns the node node_id attributes (dict).
    """
    if not node_exists(g, node_id): # ensure node does not already exist
        if attributes is None: # create empty attributes if not provided
            attributes = {}
        g['nodes'][node_id] = attributes
        g['edges'][node_id] = {} # init outgoing edges
    return g['nodes'][node_id] # return node attributes

def add_edge(g, node_id1, node_id2, attributes = None, node1_attributes = None, node2_attributes = None):
    """
    Add an edge to g if not already present. Create nodes node_id1 and/or node_id2 if not present in g. 
    Attributes on the edge or nodes can be provided (dict).
    Returns the edge attributes (dict).
    """
    # create nodes if they do not exist
    if not node_exists(g, node_id1): add_node(g, node_id1, node1_attributes) # ensure node1 exists
    if not node_exists(g, node_id2): add_node(g, node_id2, node2_attributes) # ensure node2 exists
    # add edge(s) only if they do not exist
    if not edge_exists(g, node_id1, node_id2):
        if attributes is None: # create empty attributes if not provided
            attributes = {}
        g['edges'][node_id1][node_id2] = attributes
        if not g['directed']:
            g['edges'][node_id2][node_id1] = g['edges'][node_id1][node_id2] # share the same attributes as n1->n2
    return g['edges'][node_id1][node_id2] # return edge attributes

def read_delim(filename, column_separator='\t', directed=True, weighted=False, weight_attribute=None): 
    """
    Parse a text file which columns are separated by the specified column_separator and 
    returns a graph.

    line syntax: node_id1	node_id2	att1	att2	att3	...
    """
    g = create_graph(directed, weighted, weight_attribute)
    with open(filename) as f: 
        # GET COLUMNS NAMES
        tmp = f.readline().rstrip()
        attNames= tmp.split(column_separator)
        # REMOVES FIRST TWO COLUMNS WHICH CORRESPONDS TO THE LABELS OF THE CONNECTED VERTICES
        attNames.pop(0)  # remove first column name (source node not to be in attribute names)
        attNames.pop(0)  # remove second column (target node ...)
        # PROCESS THE REMAINING LINES
        row = f.readline().rstrip()
        while row:
            vals = row.split(column_separator)
            u = vals.pop(0)
            v = vals.pop(0)
            att = { attNames[i]: val for i, val in enumerate(attNames) }
            add_edge(g, u, v, att)
            row = f.readline().rstrip() # NEXT LINE
    return g

# QUERIES

def nodes(g):
    """
    Returns all node identifiers.
    """
    return sorted(list(g['nodes'].keys()))

def node_exists(g, node_id): 
    return node_id in nodes(g)

def edge_exists(g, src, dst):
    return src in neighbors(g, src)

def nb_nodes(g):
    return len(nodes(g));

def nb_edges(g):
    # TO DO
    return None;

def neighbors(g, node_id):
    if node_id in g['edges']:
        return sorted(list(g['edges'][node_id].keys()))

# GRAPH EXPLORATION/TRAVERSAL

def bfs(g, source_node):
    # TO DO
    return None

def dfs(g):
    # TO DO
    return None

def dfs_visit(g, node_id):
    # TO DO
    return None

def is_acyclic(g):
    # TO DO
    return None

def topological_sort(g):
    # TO DO
    return None

##### main → TESTS #####
if __name__ == "__main__":
    print("# Graph lib tests")
    # create_graph
    print("## create_graph")
    g = create_graph()
    pprint(g)
    # nodes(g)
    print("## nodes(g)")
    g1 = {
    'directed': True,
    'weighted': True,
    'nodes': {
        'A': { },
        'B': { }
        },
    'edges': {
        'A': { 
        'B': {
            'weight': 5
            }
        },
        'B': {}
    },
    'weight_attribute': 'weight'
    }
    print(nodes(g1))
    # read_delim
    print("## read_delim")
    filename = 'data/dressing.tsv'
    print(f"## Loading graph from {filename}")
    pprint(read_delim(filename, directed=True, weighted=False))
