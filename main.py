"""CourierPlanner - integrated pipeline: sort -> knapsack -> Dijkstra -> NN-TSP -> benchmark.

Usage:  python src/main.py [--dataset small|large] [--capacity 50] [--pool 15] [--no-bench]
"""
import argparse, os, time, sys
sys.path.insert(0, os.path.dirname(__file__))
from models import load_parcels, load_graph
from sorting import merge_sort
from knapsack import knapsack, print_dp_table
from graph import build_adjacency, dijkstra, path_to
from route import nearest_neighbor_route
import benchmark

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEPOT = 0


def fmt(p):
    return (f"P{p.pid:<4d} node={p.node:<3d} wt={p.weight:<3d}kg deadline={p.deadline:<3d}h "
            f"prio={p.priority} value={p.value}")


def run(dataset, capacity, pool, bench, out):
    log = []
    def say(s=""):
        print(s); log.append(s)

    parcels = load_parcels(f"{ROOT}/data/parcels_{dataset}.csv")
    edges = load_graph(f"{ROOT}/data/graph_{dataset}.csv")
    num_nodes = max(max(u, v) for u, v, _ in edges) + 1
    adj = build_adjacency(edges, num_nodes)
    say(f"=== CourierPlanner | dataset={dataset} | parcels={len(parcels)} | "
        f"nodes={num_nodes} | edges={len(edges)} | capacity={capacity}kg ===\n")
    timings = {}

    t = time.perf_counter(); ordered = merge_sort(parcels); timings["merge sort"] = time.perf_counter() - t
    say("PHASE 2a - Top 10 parcels after merge sort (deadline, then priority):")
    for p in ordered[:10]: say("  " + fmt(p))

    candidates = ordered[:pool]
    t = time.perf_counter(); best, chosen, dp = knapsack(candidates, capacity); timings["knapsack DP"] = time.perf_counter() - t
    say(f"\nPHASE 2b - Knapsack over {len(candidates)} most urgent parcels, capacity {capacity}kg")
    say(print_dp_table(candidates, dp, capacity))
    say(f"\nSelected parcels (total value {best}, load {sum(p.weight for p in chosen)}/{capacity}kg):")
    for p in chosen: say("  " + fmt(p))
    left = [p for p in candidates if p not in chosen]
    say(f"Left for next trip: {[p.pid for p in left]}")

    say("\nPHASE 3a - Dijkstra shortest paths from depot (node 0) to each stop:")
    t = time.perf_counter(); dist, prev = dijkstra(adj, DEPOT); timings["dijkstra (1 source)"] = time.perf_counter() - t
    stops = sorted({p.node for p in chosen})
    for s in stops:
        say(f"  depot -> {s:<3d} {dist[s]:>4} km   path: {' -> '.join(map(str, path_to(prev, s)))}")
    t = time.perf_counter(); order, full, total = nearest_neighbor_route(adj, DEPOT, stops); timings["NN-TSP route"] = time.perf_counter() - t
    say("\nPHASE 3b - Nearest-neighbour delivery route")
    say("  Stop order : " + " -> ".join(map(str, order)))
    say("  Full path  : " + " -> ".join(map(str, full)))
    say(f"  Total route length: {total} km")
    say("  Parcels per stop: " + ", ".join(
        f"{n}:[{','.join('P'+str(p.pid) for p in chosen if p.node == n)}]" for n in order[1:-1]))

    say("\nSTEP TIMINGS (ms): " + ", ".join(f"{k}={v*1000:.3f}" for k, v in timings.items()))

    if bench:
        say("\nPHASE 4 - Running benchmarks (this takes ~20-60 s)...")
        res = benchmark.run_all(out)
        say(benchmark.summarize(res))
        say(f"\nChart saved to {out}/runtime_chart.png")
    with open(f"{out}/run_{dataset}.txt", "w") as f:
        f.write("\n".join(log))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", default="small", choices=["small", "large"])
    ap.add_argument("--capacity", type=int, default=50)
    ap.add_argument("--pool", type=int, default=15, help="how many most-urgent parcels enter the knapsack")
    ap.add_argument("--no-bench", action="store_true")
    a = ap.parse_args()
    os.makedirs(f"{ROOT}/outputs", exist_ok=True)
    run(a.dataset, a.capacity, a.pool, not a.no_bench, f"{ROOT}/outputs")
