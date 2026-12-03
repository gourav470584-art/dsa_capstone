"""Phase 4 - Runtime comparison of the algorithmic components."""
import time, random
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from models import generate_parcels, generate_graph
from sorting import merge_sort, insertion_sort, parcel_key
from knapsack import knapsack
from graph import build_adjacency, dijkstra
from route import nearest_neighbor_route


def timeit(fn, repeat=3):
    best = float("inf")
    for _ in range(repeat):
        t = time.perf_counter(); fn(); best = min(best, time.perf_counter() - t)
    return best * 1000  # ms


def run_all(outdir):
    res = {}
    sizes = [100, 200, 400, 800, 1600]
    res["sort"] = {"n": sizes, "merge": [], "insertion": [], "builtin": []}
    for n in sizes:
        ps = generate_parcels(n, 50, seed=n)
        res["sort"]["merge"].append(timeit(lambda: merge_sort(ps)))
        res["sort"]["insertion"].append(timeit(lambda: insertion_sort(ps)))
        res["sort"]["builtin"].append(timeit(lambda: sorted(ps, key=parcel_key)))

    ks = [10, 20, 40, 80, 160]
    res["knap"] = {"n": ks, "ms": []}
    for n in ks:
        ps = generate_parcels(n, 50, seed=n)
        res["knap"]["ms"].append(timeit(lambda: knapsack(ps, 100)))

    vs = [50, 100, 200, 400, 800]
    res["dij"] = {"v": vs, "ms": []}
    for v in vs:
        adj = build_adjacency(generate_graph(v, seed=v), v)
        res["dij"]["ms"].append(timeit(lambda: dijkstra(adj, 0)))

    stops = [5, 10, 20, 40, 80]
    res["tsp"] = {"k": stops, "ms": []}
    adj = build_adjacency(generate_graph(300, seed=7), 300)
    for k in stops:
        sel = random.Random(k).sample(range(1, 300), k)
        res["tsp"]["ms"].append(timeit(lambda: nearest_neighbor_route(adj, 0, sel), 2))

    fig, ax = plt.subplots(2, 2, figsize=(11, 8))
    a = ax[0][0]; s = res["sort"]
    a.plot(s["n"], s["merge"], "o-", label="Merge sort O(n log n)")
    a.plot(s["n"], s["insertion"], "s-", label="Insertion sort O(n²)")
    a.plot(s["n"], s["builtin"], "^-", label="Python sorted (Timsort)")
    a.set_title("Parcel sorting"); a.set_xlabel("parcels"); a.set_ylabel("ms"); a.legend()
    a = ax[0][1]; a.plot(res["knap"]["n"], res["knap"]["ms"], "o-", color="tab:green")
    a.set_title("Knapsack DP (capacity 100 kg)"); a.set_xlabel("candidate parcels"); a.set_ylabel("ms")
    a = ax[1][0]; a.plot(res["dij"]["v"], res["dij"]["ms"], "o-", color="tab:red")
    a.set_title("Dijkstra (single source)"); a.set_xlabel("graph nodes"); a.set_ylabel("ms")
    a = ax[1][1]; a.plot(res["tsp"]["k"], res["tsp"]["ms"], "o-", color="tab:purple")
    a.set_title("Nearest-neighbour TSP (300-node graph)"); a.set_xlabel("delivery stops"); a.set_ylabel("ms")
    for r in ax:
        for a in r: a.grid(alpha=.3)
    fig.suptitle("CourierPlanner - runtime of major steps", fontsize=14)
    fig.tight_layout(); fig.savefig(f"{outdir}/runtime_chart.png", dpi=130); plt.close(fig)
    return res


def summarize(res):
    L = ["RUNTIME SUMMARY (ms, best of repeats)", ""]
    s = res["sort"]
    L.append(f"{'n':>6} {'merge':>10} {'insertion':>11} {'sorted()':>10}")
    for i, n in enumerate(s["n"]):
        L.append(f"{n:>6} {s['merge'][i]:>10.2f} {s['insertion'][i]:>11.2f} {s['builtin'][i]:>10.2f}")
    for key, name, xk in (("knap", "Knapsack DP", "n"), ("dij", "Dijkstra", "v"), ("tsp", "NN-TSP", "k")):
        L += ["", name]
        for x, m in zip(res[key][xk], res[key]["ms"]):
            L.append(f"{x:>6} {m:>10.2f}")
    return "\n".join(L)
