import gurobipy as gp
from gurobipy import GRB

def solve_lower_upper_bounds_flow():
    """Multi-source/multi-sink routing with per-link lower/upper bounds and costs."""
    m = gp.Model("lower_upper_bounds_flow")

    num_nodes = 4
    sources = [4, 1]
    sinks = [2, 3]
    supplies = {4: 43, 1: 146}
    demands = {2: 121, 3: 68}
    edges = [(1, 2, 33, 43, 10), (1, 3, 25, 63, 14), (1, 4, 0, 40, 6), (2, 4, 0, 39, 15), (2, 1, 0, 37, 15), (2, 3, 0, 47, 14), (3, 2, 0, 38, 11), (3, 1, 0, 40, 14), (4, 1, 0, 31, 7), (4, 3, 30, 58, 14), (4, 2, 0, 53, 7)]  # (u, v, lo, up, cost)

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
