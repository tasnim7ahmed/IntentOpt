# Minimum Latency (Traveling Repairman) — path from node 1, Euclidean distances
import math
import gurobipy as gp
from gurobipy import GRB

def solve_min_latency():
    coords = [(1489, 1220), (529, 1482), (744, 1806), (1653, 1669), (194, 549), (1763, 145), (1728, 726), (901, 628), (1241, 1874), (1102, 890)]
    n = len(coords)
    depot = 0  # node 1 in 0-based

    # --- Euclidean distance matrix from coordinates ---
    D = [[0.0]*n for _ in range(n)]
    for i in range(n):
        xi, yi = coords[i]
        for j in range(n):
            if i == j: 
                continue
            xj, yj = coords[j]
            D[i][j] = math.hypot(xi - xj, yi - yj)

    V = list(range(n))
    A = [(i, j) for i in V for j in V if i != j]

    m = gp.Model("minimum_latency_path")

    # x[i,j]=1 if we go i->j; u is visit order (1..n); T is arrival time
    x = m.addVars(A, vtype=GRB.BINARY, name="x")
    u = m.addVars(n, lb=1.0, ub=n, name="u")
    T = m.addVars(n, lb=0.0, name="T")

    # -------- Degree / path constraints (start at depot, end anywhere) --------
    # Out-degree ≤ 1 for every node
    for i in V:
        m.addConstr(gp.quicksum(x[i, j] for j in V if j != i) <= 1, f"out_{i}")

    # No incoming arc to the depot (we don't return)
    m.addConstr(gp.quicksum(x[i, depot] for i in V if i != depot) == 0, "in_depot_0")

    # Every non-depot node has exactly one incoming arc
    for j in V:
        if j == depot: 
            continue
        m.addConstr(gp.quicksum(x[i, j] for i in V if i != j) == 1, f"in_{j}")

    # Total arcs = n-1 ensures a single Hamiltonian path
    m.addConstr(gp.quicksum(x[i, j] for i, j in A) == n - 1, "n_minus_1_arcs")

    # -------- MTZ subtour elimination for a path --------
    m.addConstr(u[depot] == 1, "order_depot_is_1")
    for i, j in A:
        # If i->j is used then u[j] ≥ u[i] + 1; otherwise relaxed
        m.addConstr(u[j] >= u[i] + 1 - n * (1 - x[i, j]), f"mtz_{i}_{j}")

    # -------- Arrival-time propagation along chosen arcs --------
    m.addConstr(T[depot] == 0.0, "time_depot_0")
    maxD = max(D[i][j] for i, j in A) if A else 0.0
    M = maxD * n if maxD > 0 else 1.0  # safe big-M

    for i, j in A:
        m.addConstr(T[j] >= T[i] + D[i][j] - M * (1 - x[i, j]), f"time_{i}_{j}")

    # -------- Objective: minimize sum of arrival times --------
    m.setObjective(gp.quicksum(T[i] for i in V), GRB.MINIMIZE)

    # -------- Solve and report --------
    m.optimize()

    if m.status == GRB.OPTIMAL:
        print("Min total latency:", m.ObjVal)
        # Build the path starting at depot
        succ = {}
        for i, j in A:
            if x[i, j].X > 0.5:
                succ[i] = j
        tour = [depot]
        while len(tour) < n:
            tour.append(succ[tour[-1]])

        print("Order (1-based):", [v + 1 for v in tour])
        print("Arrival times (aligned):", [T[v].X for v in tour])
    else:
        print("No optimal solution; status:", m.status)

if __name__ == "__main__":
    solve_min_latency()
