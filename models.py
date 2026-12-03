"""Data models and dataset generation/loading for the Courier Planner."""
import csv, random
from dataclasses import dataclass


@dataclass
class Parcel:
    pid: int
    node: int          # destination node in the road graph
    weight: int        # kg
    deadline: int      # hours from now (smaller = more urgent)
    priority: int      # 1 (low) .. 3 (high)

    @property
    def value(self) -> int:
        """Urgency score used as the knapsack 'profit'.
        Higher priority and tighter deadline => more valuable to ship now."""
        return self.priority * 10 + max(0, 48 - self.deadline)


def generate_parcels(n, num_nodes, seed=1):
    rnd = random.Random(seed)
    return [Parcel(i + 1, rnd.randint(1, num_nodes - 1), rnd.randint(1, 15),
                   rnd.randint(2, 48), rnd.randint(1, 3)) for i in range(n)]


def generate_graph(num_nodes, extra_edges_factor=2, seed=1):
    """Connected undirected weighted graph. Node 0 is the depot.
    Returns list of (u, v, weight_km)."""
    rnd = random.Random(seed)
    edges, seen = [], set()
    def add(u, v):
        key = (min(u, v), max(u, v))
        if u != v and key not in seen:
            seen.add(key)
            edges.append((key[0], key[1], rnd.randint(1, 20)))
    for v in range(1, num_nodes):            # random spanning tree => connected
        add(v, rnd.randint(0, v - 1))
    for _ in range(num_nodes * extra_edges_factor):
        add(rnd.randrange(num_nodes), rnd.randrange(num_nodes))
    return edges


def save_parcels(path, parcels):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["pid", "node", "weight", "deadline", "priority"])
        for p in parcels:
            w.writerow([p.pid, p.node, p.weight, p.deadline, p.priority])


def load_parcels(path):
    with open(path) as f:
        return [Parcel(*(int(r[k]) for k in ("pid", "node", "weight", "deadline", "priority")))
                for r in csv.DictReader(f)]


def save_graph(path, edges):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["u", "v", "km"])
        w.writerows(edges)


def load_graph(path):
    with open(path) as f:
        return [(int(r["u"]), int(r["v"]), int(r["km"])) for r in csv.DictReader(f)]
