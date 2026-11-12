#!/bin/env python

from pprint import pprint
import pandas as pd
from collections import deque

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

# GRAPH I/O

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

def save_delim(g, filename, column_separator='\t'):
    # collect attribute names on edges
    attributes = set()
    edges = edge_tuples(g)
    for a in edges.values():
        attributes |= set(a.keys()) 
    # header
    line = 'node_id1'+column_separator+'node_id2'+column_separator+column_separator.join(attributes)
    with open(filename, "w") as f:
        # write headder
        f.write(line+'\n')
        # iterate over each source node, target node and attribute name and write their values
        for (u,v), atts in edges.items():
            line = u + column_separator + v
            for a in attributes:
                line += column_separator + str(atts.get(a, ""))
            f.write(line+'\n')

def create_graph_from_pandas(df, directed=True, weighted=False, weight_attribute=None):
    """
    Create graph from a pandas DataFrame.
    First two columns are used as source and destination nodes for edges.
    Other columns are loaded as attributes on edges.
    """
    g = create_graph(directed, weighted, weight_attribute)
    for row in df.itertuples(index=False):
        u = row[0]
        v = row[1]
        attributes = { df.columns[i]: row[i] for i in range(2, len(row))  } if len(df.columns)>2 else {}
        add_edge(g, u, v, attributes)
    return g


# QUERIES / ACCESSORS
## nodes

def nodes(g):
    """
    Returns all node identifiers.
    """
    return sorted(list(g['nodes'].keys()))

def node_exists(g, node_id): 
    return node_id in g['nodes']

def nb_nodes(g):
    return len(nodes(g));

def filter_nodes(g, attribute, value):
    return [ i for i,a in g['nodes'].items() if attribute in a and a[attribute] == value ]

## edges
def is_directed(g): return g['directed']

def neighbors(g, node_id):
    """
    Successors or adjacent node ids
    """
    if node_exists(g, node_id):
        return sorted(list(g['edges'][node_id].keys()))

def successors(g, node_id):
    return neighbors(g, node_id)

def edge_exists(g, src, dst):
    return node_exists(g, src) and dst in g['edges'][src]

def nb_edges(g):
    e = sum(len(neighbors(g, src)) for src in nodes(g))
    return e if is_directed(g) else int(e/2)

def edge_tuples(g):
    """
    All edges as tuples (u,v) → attributes dict
    """
    return { (u,v): g['edges'][u][v] for u in nodes(g) for v in neighbors(g,u) }

def filter_edges(g, attribute, value):
    et = edge_tuples(g)
    return [ (u,v) for (u,v),a in edge_tuples(g).items() if attribute in a and a[attribute] == value ]

# GRAPH EXPLORATION/TRAVERSAL

def bfs(g, source):
    """
    Performs BFS from source.
    returns state, distance and predecessor dict() with keys defined only for traversed nodes.
    """
    state, distance, predecessor = { source: 'discovered' }, { source: 0}, {}
    queue = deque([source])
    while len(queue) > 0:
        u = queue.popleft()
        for v in neighbors(g, u):
            if v not in state:
                state[v] = 'discovered'
                distance[v] = distance[u] + 1
                predecessor[v] = u
                queue.append(v)
        state[u] = 'finished'
    return { 'source': source, 'state': state, 'distance': distance, 'predecessor': predecessor}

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
    print()
    print("## read_delim")
    filename = 'data/dressing.tsv'
    print()
    print(f"## Loading graph from {filename}")
    pprint(read_delim(filename, directed=True, weighted=False))
    # from_pandas
    filename = "data/511145.protein.links.experimental.CC1.tsv"
    print()
    print(f"## Creating graph from pandas (for {filename})")
    df = pd.read_csv(filename, sep=None, engine='python')
    print("Dataframe:")
    print(df)
    experimental_cc1 = create_graph_from_pandas(df, directed = False)
    print(f"nb nodes: {nb_nodes(experimental_cc1)}, nb_edges: {nb_edges(experimental_cc1)}")
    # BFS
    print()
    print("## BFS(dressing, 'sous-vetements'")
    filename = 'data/dressing.tsv'
    dressing = read_delim(filename, directed=True, weighted=False)
    pprint(bfs(dressing, "sous-vetements"))