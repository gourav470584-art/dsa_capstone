# CourierPlanner - Integrated Courier Planning System

A Python application that combines four classic algorithms into one delivery-planning pipeline:

| Stage | Algorithm | File |
|---|---|---|
| Parcel prioritisation | Merge sort | `src/sorting.py` |
| Box filling (one trip) | 0/1 Knapsack - Dynamic Programming | `src/knapsack.py` |
| Shortest paths | Dijkstra (binary heap) | `src/graph.py` |
| Overall route | Nearest-neighbour TSP approximation | `src/route.py` |
| Runtime comparison | Timing harness + charts | `src/benchmark.py` |

## Execution steps
```bash
pip install -r requirements.txt        # only matplotlib is needed
python src/make_data.py                # (optional) regenerate sample datasets
python tests.py                        # correctness tests
python src/main.py --dataset small --no-bench
python src/main.py --dataset large --capacity 100 --pool 25   # includes benchmarks + chart
```
Outputs are written to `outputs/` (`run_small.txt`, `run_large.txt`, `runtime_chart.png`).
Options: `--capacity` (box capacity in kg), `--pool` (how many most-urgent parcels enter the knapsack).

---
## Phase 1 - Problem design and planning

**Problem.** A courier starts at a depot (node 0) with a box of limited capacity. Many parcels are waiting. The courier must (1) decide which parcels are most urgent, (2) choose the best set that fits in the box for one trip, (3) find the shortest road distances to each customer, and (4) order the stops into a short round trip.

**Parcel attributes** (`data/parcels_*.csv`): `pid`, `node` (destination), `weight` (kg), `deadline` (hours), `priority` (1-3).
Urgency value used by the knapsack: `value = priority*10 + max(0, 48 - deadline)`.

**Graph format** (`data/graph_*.csv`): undirected weighted edge list `u,v,km`, node 0 = depot. Loaded into an adjacency list.

**Data flow**
```
parcels.csv --> Merge sort (deadline, priority) --> top-N urgent parcels
            --> Knapsack DP (capacity kg)       --> parcels for this trip
graph.csv   --> Dijkstra (distances + paths)    --> distance between any two stops
            --> Nearest-neighbour TSP           --> stop order + full path + km
            --> Benchmarks                      --> runtime tables + chart
```

**Why these techniques**
- *Merge sort*: guaranteed O(n log n), stable, easy to explain; insertion sort O(n^2) is benchmarked as a contrast.
- *Knapsack DP*: greedy by value/weight can miss the optimal set; DP gives the exact optimum in O(n*W).
- *Dijkstra*: all road lengths are non-negative, so it is correct and fast: O((V+E) log V).
- *Nearest-neighbour*: exact TSP is NP-hard; NN is a simple O(k^2) approximation (using Dijkstra distances between stops) that gives a reasonable route.

## Phase 2 - Prioritisation and box filling
Parcels are sorted by (earliest deadline, higher priority, lighter weight). The top `pool` parcels become knapsack candidates; DP maximises total urgency value within the weight limit. The full DP table (first 21 capacity columns) is printed in `outputs/run_small.txt`, and the chosen parcels are recovered by backtracking.

Sample (small dataset, 50 kg): 8 parcels chosen, load 50/50 kg, total value 443; 7 parcels deferred to the next trip.

## Phase 3 - Route maker and graph processing
Dijkstra gives the shortest path depot -> each stop. Nearest-neighbour then repeatedly travels (by shortest path) to the closest unvisited stop and finally returns to the depot.

Sample (small): stop order `0 -> 9 -> 7 -> 1 -> 10 -> 11 -> 2 -> 0`, total **87 km**.
Sample (large, 300 nodes, 100 kg): 18 stops, total **344 km**.
Full paths and per-stop parcels are in `outputs/run_*.txt`.

## Phase 4 - Performance testing and optimisation
Correctness tests (`tests.py`): merge sort = insertion sort = Python `sorted`; knapsack equals brute force; Dijkstra equals Floyd-Warshall; route starts/ends at the depot and visits all stops.

Runtime (ms, best of 3; see `outputs/runtime_chart.png`):

| Parcels | Merge sort | Insertion sort | `sorted()` |
|---|---|---|---|
| 100 | 0.12 | 0.29 | 0.01 |
| 400 | 0.62 | 4.38 | 0.06 |
| 1600 | 2.89 | 79.67 | 0.35 |

Knapsack grows linearly with candidates (10 -> 0.21 ms, 160 -> 3.32 ms at 100 kg). Dijkstra grows near-linearly with graph size (50 nodes -> 0.03 ms, 800 -> 0.77 ms). NN-TSP grows with the number of stops (5 -> 1.5 ms, 80 -> 20.7 ms), dominated by one Dijkstra run per stop.

**Observations**
- Insertion sort's O(n^2) behaviour is clear: 16x more parcels -> ~270x more time, while merge sort grows ~24x.
- Built-in `sorted` is fastest because it is implemented in C; merge sort is kept for the assignment to show the algorithm.
- Route planning is the most expensive step per trip; knapsack is cheap because only the `pool` most urgent parcels are considered.

**Future improvements**
1. Use 2-opt local search after nearest-neighbour to shorten routes.
2. Use the DP space-optimised 1-D array when the table is not needed (O(W) memory).
3. Run Dijkstra only once per stop and reuse results across trips (cache already used within a trip).
4. Add time windows and multi-trip scheduling so deferred parcels are automatically planned.
5. Use a real map/distance matrix (e.g. OpenStreetMap) instead of generated graphs.

## Evidence / screenshots
Capture your own terminal screenshots of the commands above and save them in `docs/screenshots/`. Text traces of every run are already in `outputs/`.
