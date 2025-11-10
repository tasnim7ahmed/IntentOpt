import gurobipy as gp
from gurobipy import GRB

def solve_lower_upper_bounds_flow():
    """Multi-source/multi-sink routing with per-link lower/upper bounds and costs."""
    m = gp.Model("lower_upper_bounds_flow")

    num_nodes = 5
    sources = [2, 4, 5]
    sinks = [1]
    supplies = {2: 48, 4: 46, 5: 61}
    demands = {1: 155}
    edges = [(1, 4, 0, 41, 9), (1, 2, 0, 29, 5), (1, 3, 0, 34, 15), (2, 5, 0, 48, 10), (3, 4, 0, 60, 6), (3, 5, 0, 37, 7), (4, 5, 0, 30, 6), (4, 3, 2, 37, 6), (5, 1, 0, 155, 12), (5, 3, 0, 46, 11)]  # (u, v, lo, up, cost)

    x = {}
    for u, v, lo, up, cost in edges:
        x[u, v] = m.addVar(lb=lo, ub=up, name=f"x_{u}_{v}")

    m.setObjective(gp.quicksum(cost * x[u, v] for u, v, lo, up, cost in edges), GRB.MINIMIZE)

    for node in range(1, num_nodes + 1):
        inflow  = gp.quicksum(x[u, v] for u, v, lo, up, c in edges if v == node)
        outflow = gp.quicksum(x[u, v] for u, v, lo, up, c in edges if u == node)
        if node in sources:
            m.addConstr(outflow - inflow == supplies[node], f"src_{node}")
        elif node in sinks:
            m.addConstr(inflow - outflow == demands[node], f"snk_{node}")
        else:
            m.addConstr(inflow == outflow, f"bal_{node}")

    m.optimize()

    if m.status == GRB.OPTIMAL:
        print(f"Minimum total cost: {m.ObjVal:.3f}")
        for (u, v) in x:
            if x[u, v].X > 1e-6:
                print(f"edge {u}→{v}: flow={x[u, v].X:.2f}")
    elif m.status == GRB.INFEASIBLE:
        print("Infeasible: cannot satisfy all lower/upper bounds with supplies/demands.")

if __name__ == "__main__":
    solve_lower_upper_bounds_flow()
