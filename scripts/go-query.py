#!/bin/env python

import argparse
from graphmaster import *
from geneontology import *
from pprint import pprint


# SCRIPT PARAMETERS
parser = argparse.ArgumentParser(description='GeneOntology query script')
parser.add_argument('-o', '--obo',          required=False, default='data/go-basic.obo', help='OBO file to use for the Gene Ontology (e.g. go-basic.obo).')
parser.add_argument('-g', '--goa',          required=False, help='GOA/GAF annotation file.')
parser.add_argument('-t', '--goterms',      required=False, help='List of GOTerms associated to the provided GeneProduct identifier.')
parser.add_argument('-p', '--geneproducts', required=False, help='List of GeneProducts associated to the provided GOTerm identifier.')
parser.add_argument('-r', '--recursive',    required=False, action="store_true", help='Recursively search higher/lower GOTerms for goterms or geneproducts query.')
parser.add_argument('-m', '--depth',        required=False, action="store_true", help='Print the maximum depth of each ontology (BP, MF, CC).')
parser.add_argument('-d', '--delim',        required=False, default='\t', help='Delimiter for tabulated output (defaults to <tab>).')
parser.add_argument('-v', '--verbose', required=False, action="store_true", help='Verbose output.')
opt = parser.parse_args()
pprint(opt)

if opt.verbose:
	print(f'Loading OBO GeneOntology from {opt.obo} file')
go = load_OBO(opt.obo)

if opt.goa:
	if opt.verbose:
		print(f'loading GOA annotations from {opt.goa} file')
	load_GOA(go, opt.goa, warnings=False)

if opt.verbose:
	import psutil
	print(f'Memory used: {round(psutil.Process().memory_info().rss / (1024 * 1024), 1)} MB')

# GOTerms for a GeneProduct
if opt.goa and opt.goterms:
	if opt.verbose:
		print(f'# GOTerms for GeneProduct {opt.goterms} (recursive={opt.recursive})')
	print(f'id{opt.delim}namespace{opt.delim}name{opt.delim}def')
	for gt in GOTerms(go, gp_id=opt.goterms, recursive=opt.recursive):
		namespace, name, descr  = go['nodes'][gt]['namespace'], go['nodes'][gt]['name'], go['nodes'][gt]['def']
		print(f'{gt}{opt.delim}{namespace}{opt.delim}{name}{opt.delim}{descr}')

# GeneProducts for a GOTerm
if opt.goa and opt.geneproducts:
	if opt.verbose:
		print(f'# GeneProducts for GOTerm {opt.geneproducts} (recursive={opt.recursive})')
	print(f'id{opt.delim}name{opt.delim}desc{opt.delim}aliases')
	for gp in GeneProducts(go, go_id=opt.geneproducts, recursive=opt.recursive):
		a = go['nodes'][gp]
		print(f"{gp}{opt.delim}{a['name']}{opt.delim}{a['desc']}{opt.delim}{'|'.join(a['aliases'])}")

# Maximum depth of each ontology
if opt.depth:
	for namespace, depth in sorted(max_depth(go).items()):
		print(f'{namespace}{opt.delim}{depth}')

