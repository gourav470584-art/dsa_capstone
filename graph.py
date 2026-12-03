"""Phase 3a - Customer graph + Dijkstra's shortest path."""
import heapq


def build_adjacency(edges, num_nodes):
    adj = {i: [] for i in range(num_nodes)}
    for u, v, w in edges:
        adj[u].append((v, w)); adj[v].append((u, w))
    return adj


def dijkstra(adj, src):
    """Return (dist, prev). Binary-heap implementation, O((V+E) log V)."""
    dist = {n: float("inf") for n in adj}
    prev = {n: None for n in adj}
    dist[src] = 0
    pq = [(0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        for v, w in adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v], prev[v] = nd, u
                heapq.heappush(pq, (nd, v))
    return dist, prev


def path_to(prev, target):
    path = []
    while target is not None:
        path.append(target); target = prev[target]
    return path[::-1]
