"""Regenerates the sample datasets in data/."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from models import *
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
save_graph(f"{D}/graph_small.csv", generate_graph(12, 1, seed=3))
save_parcels(f"{D}/parcels_small.csv", generate_parcels(20, 12, seed=3))
save_graph(f"{D}/graph_large.csv", generate_graph(300, 2, seed=11))
save_parcels(f"{D}/parcels_large.csv", generate_parcels(1000, 300, seed=11))
print("datasets written to", D)
