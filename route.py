"""Phase 3b - Nearest-neighbour TSP approximation over Dijkstra distances."""
from graph import dijkstra, path_to


def nearest_neighbor_route(adj, depot, stops):
    """Visit every stop node starting/ending at depot.
    Returns (stop_order, full_node_path, total_km)."""
    stops = set(stops) - {depot}
    cache = {}
    def sp(u):
        if u not in cache:
            cache[u] = dijkstra(adj, u)
        return cache[u]

    order, full, total, cur = [depot], [depot], 0, depot
    while stops:
        dist, prev = sp(cur)
        nxt = min(stops, key=lambda s: (dist[s], s))
        total += dist[nxt]
        full.extend(path_to(prev, nxt)[1:])
        order.append(nxt); stops.remove(nxt); cur = nxt
    dist, prev = sp(cur)                      # return to depot
    total += dist[depot]
    full.extend(path_to(prev, depot)[1:])
    order.append(depot)
    return order, full, total
