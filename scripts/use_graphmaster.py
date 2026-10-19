#!/bin/env python

import graphmaster as gm

print('Hi there!')

g0 = gm.create_graph(directed=False)
print('Created g1 as undirected:', g0)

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

print(gm.nodes(g1))

print("Is B in g1 nodes?", gm.node_exists(g1, 'B'))