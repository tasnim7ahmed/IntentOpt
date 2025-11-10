import gurobipy as gp
from gurobipy import GRB

def solve_lower_upper_bounds_flow():
    """Multi-source/multi-sink routing with per-link lower/upper bounds and costs."""
    m = gp.Model("lower_upper_bounds_flow")

    num_nodes = 4
    sources = [4, 1, 3]
    sinks = [2]
    supplies = {4: 95, 1: 40, 3: 40}
    demands = {2: 175}
    edges = [(1, 3, 0, 34, 14), (1, 4, 0, 48, 13), (1, 2, 0, 69, 7), (2, 1, 0, 36, 9), (2, 3, 0, 56, 9), (3, 1, 0, 55, 15), (3, 4, 0, 34, 6), (3, 2, 0, 57, 14), (4, 2, 37, 51, 13), (4, 1, 0, 22, 11), (4, 3, 0, 55, 11)]  # (u, v, lo, up, cost)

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
