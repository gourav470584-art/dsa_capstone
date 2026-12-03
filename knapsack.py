"""Phase 2b - Box filling with 0/1 Knapsack (Dynamic Programming)."""


def knapsack(parcels, capacity):
    """Return (best_value, chosen_parcels, dp_table).
    dp[i][w] = best value using the first i parcels with capacity w."""
    n = len(parcels)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        p = parcels[i - 1]
        for w in range(capacity + 1):
            dp[i][w] = dp[i - 1][w]
            if p.weight <= w:
                dp[i][w] = max(dp[i][w], dp[i - 1][w - p.weight] + p.value)
    chosen, w = [], capacity                 # backtrack
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            chosen.append(parcels[i - 1]); w -= parcels[i - 1].weight
    chosen.reverse()
    return dp[n][capacity], chosen, dp


def print_dp_table(parcels, dp, capacity, max_cols=21):
    cols = min(capacity, max_cols - 1)
    lines = ["DP table (rows = parcels considered, cols = capacity 0.." + str(cols) + ")"]
    lines.append("      " + "".join(f"{w:5d}" for w in range(cols + 1)))
    for i, row in enumerate(dp):
        label = "none " if i == 0 else f"P{parcels[i-1].pid:<4d}"
        lines.append(f"{label} " + "".join(f"{v:5d}" for v in row[:cols + 1]))
    return "\n".join(lines)
