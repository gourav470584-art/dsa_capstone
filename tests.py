"""Correctness tests: python tests.py"""
import sys, os, itertools, random
sys.path.insert(0, "src")
from models import generate_parcels, generate_graph
from sorting import merge_sort, insertion_sort, parcel_key
from knapsack import knapsack
from graph import build_adjacency, dijkstra
from route import nearest_neighbor_route

ps = generate_parcels(200, 30, seed=5)
assert merge_sort(ps) == sorted(ps, key=parcel_key) == insertion_sort(ps); print("sort OK")

small = generate_parcels(12, 10, seed=2)
best, chosen, _ = knapsack(small, 40)
brute = max(sum(p.value for p in c) for r in range(13) for c in itertools.combinations(small, r)
            if sum(p.weight for p in c) <= 40)
assert best == brute == sum(p.value for p in chosen) and sum(p.weight for p in chosen) <= 40; print("knapsack OK (matches brute force)")

n = 40; adj = build_adjacency(generate_graph(n, seed=9), n)
d, _ = dijkstra(adj, 0)
INF = float("inf"); fw = [[INF]*n for _ in range(n)]
for i in range(n): fw[i][i] = 0
for u in adj:
    for v, w in adj[u]: fw[u][v] = min(fw[u][v], w)
for k in range(n):
    for i in range(n):
        for j in range(n): fw[i][j] = min(fw[i][j], fw[i][k] + fw[k][j])
assert all(d[j] == fw[0][j] for j in range(n)); print("dijkstra OK (matches Floyd-Warshall)")

order, full, tot = nearest_neighbor_route(adj, 0, [5, 12, 20, 33])
assert order[0] == order[-1] == 0 and set(order) == {0, 5, 12, 20, 33}; print("route OK")
print("ALL TESTS PASSED")
